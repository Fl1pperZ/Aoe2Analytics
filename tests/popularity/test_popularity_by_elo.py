import unittest

import pandas as pd

from aoe2analytics.studies.popularity.metrics import by_elo


class EloTest(unittest.TestCase):
    def test_boundaries_assign_ratings_to_the_correct_groups(self) -> None:
        frame = pd.DataFrame(
            {
                "elo": [999, 1000, 1200, 1499, 1500],
                "civilization": [
                    "Goths",
                    "Franks",
                    "Goths",
                    "Goths",
                    "Britons",
                ],
            }
        )
        expected = {
            (pd.Interval(0, 1000, closed="left"), "Goths"): {
                "count": 1,
                "share": 1.0,
            },
            (pd.Interval(1000, 1500, closed="left"), "Goths"): {
                "count": 2,
                "share": 2 / 3,
            },
            (pd.Interval(1000, 1500, closed="left"), "Franks"): {
                "count": 1,
                "share": 1 / 3,
            },
            (pd.Interval(1500, 2000, closed="left"), "Britons"): {
                "count": 1,
                "share": 1.0,
            },
        }

        self.assertEqual(
            by_elo(frame, [0, 1000, 1500, 2000]).to_dict("index"), expected
        )

    def test_uncovered_ratings_are_rejected(self) -> None:
        frame = pd.DataFrame({"elo": [2000], "civilization": ["Goths"]})

        with self.assertRaisesRegex(ValueError, "cover all ratings"):
            by_elo(frame, [0, 1000, 2000])
