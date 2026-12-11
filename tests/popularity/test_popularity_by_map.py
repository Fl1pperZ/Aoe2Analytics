import unittest

import pandas as pd
from pandas.testing import assert_frame_equal

from aoe2analytics.studies.popularity.metrics import by_map


class MapTest(unittest.TestCase):
    def test_shares_use_participations_on_each_map(self) -> None:
        frame = pd.DataFrame(
            {
                "map": ["Arabia", "Arabia", "Arabia", "Arena"],
                "civilization": ["Goths", "Franks", "Goths", "Britons"],
            }
        )
        expected = pd.DataFrame(
            {"count": [2, 1, 1], "share": [2 / 3, 1 / 3, 1.0]},
            index=pd.MultiIndex.from_tuples(
                [
                    ("Arabia", "Goths"),
                    ("Arabia", "Franks"),
                    ("Arena", "Britons"),
                ],
                names=["map", "civilization"],
            ),
        )

        assert_frame_equal(by_map(frame), expected)
