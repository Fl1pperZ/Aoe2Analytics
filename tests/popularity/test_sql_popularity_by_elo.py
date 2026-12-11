import unittest
from pathlib import Path

import pandas as pd
from pandas.testing import assert_frame_equal

from aoe2analytics.shared import database
from aoe2analytics.shared.settings import Settings


class SqlEloTest(unittest.TestCase):
    def test_boundaries_assign_every_participation(self) -> None:
        path = (
            Path(__file__).resolve().parents[2]
            / "sql/popularity"
            / "popularity_by_elo.sql"
        )
        frame = pd.DataFrame(
            [
                [1, "Arabia", 999, "Goths", "Goths"],
                [2, "Arabia", 1000, "Franks", "Goths"],
                [3, "Arena", 1499, "Goths", "Goths"],
                [4, "Arena", 1500, "Britons", "Britons"],
            ],
            columns=["match_id", "map", "elo", "p1_civ", "p2_civ"],
        )
        expected = pd.DataFrame(
            {
                "elo_group": [0, 1, 1, 2],
                "civilization": ["Goths", "Goths", "Franks", "Britons"],
                "count": [2, 3, 1, 2],
                "share": [1.0, 0.75, 0.25, 1.0],
            }
        )

        with database.connect(
            frame, Settings(elo_boundaries=(0, 1000, 1500, 2000))
        ) as connection:
            result = database.query(connection, path)

        assert_frame_equal(result, expected)

    def test_uncovered_ratings_are_rejected(self) -> None:
        frame = pd.DataFrame(
            [[1, "Arabia", 2000, "Goths", "Goths"]],
            columns=["match_id", "map", "elo", "p1_civ", "p2_civ"],
        )
        settings = Settings(elo_boundaries=(0, 1000, 2000))

        with (
            self.assertRaisesRegex(ValueError, "cover all ratings"),
            database.connect(frame, settings),
        ):
            self.fail("Uncovered ratings were accepted")
