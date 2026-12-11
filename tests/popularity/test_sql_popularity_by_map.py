import unittest
from pathlib import Path

import pandas as pd
from pandas.testing import assert_frame_equal

from aoe2analytics.shared import database
from aoe2analytics.shared.settings import Settings


class SqlMapTest(unittest.TestCase):
    def test_shares_use_participations_on_each_map(self) -> None:
        path = (
            Path(__file__).resolve().parents[2]
            / "sql/popularity"
            / "popularity_by_map.sql"
        )
        frame = pd.DataFrame(
            [
                [1, "Arabia", 1000, "Franks", "Britons"],
                [2, "Arabia", 1200, "Franks", "Franks"],
                [3, "Arena", 1500, "Goths", "Goths"],
            ],
            columns=["match_id", "map", "elo", "p1_civ", "p2_civ"],
        )
        expected = pd.DataFrame(
            {
                "map": ["Arabia", "Arabia", "Arena"],
                "civilization": ["Franks", "Britons", "Goths"],
                "count": [3, 1, 2],
                "share": [0.75, 0.25, 1.0],
            }
        )

        with database.connect(frame, Settings()) as connection:
            result = database.query(connection, path)

        assert_frame_equal(result, expected)
