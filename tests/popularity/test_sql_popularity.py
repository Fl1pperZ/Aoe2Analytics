import unittest
from pathlib import Path

import pandas as pd
from pandas.testing import assert_frame_equal

from aoe2analytics.shared import database
from aoe2analytics.shared.settings import Settings


class SqlPopularityTest(unittest.TestCase):
    def test_mirror_matches_preserve_both_participations(self) -> None:
        path = (
            Path(__file__).resolve().parents[2]
            / "sql/popularity"
            / "popularity.sql"
        )
        frame = pd.DataFrame(
            [
                [1, "Arabia", 1200, "Franks", "Britons"],
                [2, "Arena", 1500, "Goths", "Goths"],
            ],
            columns=["match_id", "map", "elo", "p1_civ", "p2_civ"],
        )
        expected = pd.DataFrame(
            {
                "civilization": ["Goths", "Britons", "Franks"],
                "count": [2, 1, 1],
                "share": [0.5, 0.25, 0.25],
            }
        )

        with database.connect(frame, Settings()) as connection:
            result = database.query(connection, path)

        assert_frame_equal(result, expected)
