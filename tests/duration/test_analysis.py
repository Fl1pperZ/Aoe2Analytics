import unittest

import pandas as pd

from aoe2analytics.shared.settings import Settings
from aoe2analytics.studies.duration import analysis


class AnalysisTest(unittest.TestCase):
    def test_slices_count_matches_once_and_exclude_zero_duration(self) -> None:
        matches = pd.DataFrame(
            {
                "match_id": [1, 2, 3, 4, 5],
                "map": ["Arabia", "Arabia", "Arena", "Arena", "Arena"],
                "elo": [999, 1000, 1500, 1600, 900],
                "duration": [60, 120, 180, 600, 0],
            }
        )
        original = matches.copy(deep=True)

        results = analysis.calculate(matches, Settings())

        self.assertEqual(results.excluded_zeros, 1)
        row = results.overall.loc["all"]
        self.assertEqual(row["matches"], 4)
        self.assertEqual(row["median_minutes"], 2.5)
        self.assertEqual(row["mean_minutes"], 4)
        self.assertEqual(row["q25_minutes"], 1.75)
        self.assertEqual(row["q75_minutes"], 4.75)
        self.assertEqual(results.by_map.loc["Arena", "median_minutes"], 6.5)
        for table in (results.by_elo, results.by_map_and_elo):
            self.assertEqual(int(table["matches"].sum()), 4)
        pd.testing.assert_frame_equal(matches, original)

        repeated = analysis.calculate(matches, Settings())
        pd.testing.assert_frame_equal(results.stability, repeated.stability)
        self.assertEqual(int(results.stability["matches"].sum()), 4)
        self.assertEqual(
            set(results.stability.index.get_level_values("sample")),
            {"A", "B"},
        )

    def test_invalid_durations_and_uncovered_ratings_fail(self) -> None:
        for value in (None, "bad", float("inf"), -1, 0):
            with self.subTest(duration=value):
                matches = pd.DataFrame(
                    {"map": ["Arabia"], "elo": [900], "duration": [value]}
                )
                with self.assertRaises(ValueError):
                    analysis.calculate(matches, Settings())
        with self.assertRaisesRegex(ValueError, "cover all ratings"):
            analysis.calculate(
                pd.DataFrame(
                    {"map": ["Arabia"], "elo": [-1], "duration": [60]}
                ),
                Settings(),
            )
