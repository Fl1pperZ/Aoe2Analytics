import unittest

import pandas as pd
from pandas.testing import assert_frame_equal

from aoe2analytics.popularity import picks, shares


class PicksTest(unittest.TestCase):
    def test_each_match_has_two_participations(self) -> None:
        frame = pd.DataFrame(
            [
                [1, "Arabia", 1200, "Franks", "Britons"],
                [2, "Arena", 1500, "Goths", "Goths"],
            ],
            columns=["match_id", "map", "elo", "p1_civ", "p2_civ"],
        )
        expected = pd.DataFrame(
            [
                [1, "Arabia", 1200, "p1_civ", "Franks"],
                [2, "Arena", 1500, "p1_civ", "Goths"],
                [1, "Arabia", 1200, "p2_civ", "Britons"],
                [2, "Arena", 1500, "p2_civ", "Goths"],
            ],
            columns=["match_id", "map", "elo", "slot", "civilization"],
        )

        assert_frame_equal(picks(frame), expected)


class SharesTest(unittest.TestCase):
    def test_shares_use_total_participations(self) -> None:
        frame = pd.DataFrame({"civilization": ["Franks", "Goths", "Britons", "Goths"]})
        expected = pd.DataFrame(
            {"count": [2, 1, 1], "share": [0.5, 0.25, 0.25]},
            index=pd.Index(["Goths", "Franks", "Britons"], name="civilization"),
        )

        assert_frame_equal(shares(frame), expected)
