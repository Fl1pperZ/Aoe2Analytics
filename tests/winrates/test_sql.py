import unittest
from pathlib import Path

import pandas as pd

from aoe2analytics.shared import database
from aoe2analytics.shared.settings import Settings


class SqlTest(unittest.TestCase):
    def test_all_slices_preserve_wins_and_exclude_mirrors(self) -> None:
        matches = pd.DataFrame(
            [
                [1, "Arabia", 999, "Franks", "Britons", 0],
                [2, "Arabia", 1000, "Franks", "Britons", 1],
                [3, "Arena", 1500, "Britons", "Goths", 0],
                [4, "Arena", 1600, "Goths", "Goths", 0],
            ],
            columns=["match_id", "map", "elo", "p1_civ", "p2_civ", "winner"],
        )
        queries = Path(__file__).resolve().parents[2] / "sql/winrates"
        with database.connect(
            matches, Settings(), preparation=queries / "outcomes.sql"
        ) as connection:
            for name in ("overall", "by_map", "by_elo", "by_map_and_elo"):
                with self.subTest(query=name):
                    result = database.query(
                        connection, queries / f"{name}.sql"
                    )
                    self.assertEqual(int(result["matches"].sum()), 6)
                    self.assertEqual(int(result["wins"].sum()), 3)
                    self.assertEqual(
                        result["win_rate"].tolist(),
                        (result["wins"] / result["matches"]).tolist(),
                    )
            overall = database.query(connection, queries / "overall.sql")

        self.assertEqual(
            overall.set_index("civilization")["wins"].to_dict(),
            {"Britons": 2, "Franks": 1, "Goths": 0},
        )
