import unittest

import pandas as pd

from aoe2analytics.studies.winrates.intervals import wilson


class IntervalsTest(unittest.TestCase):
    def test_extreme_outcomes_have_exact_boundary_limits(self) -> None:
        result = wilson(pd.Series([0, 5]), pd.Series([5, 5]), 0.95)

        self.assertEqual(result["lower"].iloc[0], 0)
        self.assertEqual(result["upper"].iloc[1], 1)
        self.assertTrue(
            result["win_rate"].between(result["lower"], result["upper"]).all()
        )

    def test_wilson_limits_cover_balanced_and_extreme_outcomes(self) -> None:
        result = wilson(pd.Series([0, 5, 10]), pd.Series([10, 10, 10]), 0.95)

        for actual, expected in zip(
            result["lower"], [0, 0.2365930905, 0.7224672001], strict=True
        ):
            self.assertAlmostEqual(actual, expected)
        for actual, expected in zip(
            result["upper"], [0.2775327999, 0.7634069095, 1], strict=True
        ):
            self.assertAlmostEqual(actual, expected)

    def test_invalid_trials_and_confidence_are_rejected(self) -> None:
        for wins, matches, confidence in [
            (0, 0, 0.95),
            (2, 1, 0.95),
            (0, 1, 1),
        ]:
            with (
                self.subTest(
                    wins=wins, matches=matches, confidence=confidence
                ),
                self.assertRaises(ValueError),
            ):
                wilson(pd.Series([wins]), pd.Series([matches]), confidence)
