import unittest

import pandas as pd
from pandas.testing import assert_frame_equal

from aoe2analytics.studies.popularity.metrics import overall


class OverallTest(unittest.TestCase):
    def test_shares_use_total_participations(self) -> None:
        frame = pd.DataFrame(
            {"civilization": ["Franks", "Goths", "Britons", "Goths"]}
        )
        expected = pd.DataFrame(
            {"count": [2, 1, 1], "share": [0.5, 0.25, 0.25]},
            index=pd.Index(
                ["Goths", "Franks", "Britons"], name="civilization"
            ),
        )

        assert_frame_equal(overall(frame), expected)
