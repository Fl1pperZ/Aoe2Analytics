import unittest

import pandas as pd

from aoe2analytics.shared.settings import Settings
from aoe2analytics.studies.popularity import analysis


class AnalysisTest(unittest.TestCase):
    def test_main_map_ties_are_resolved_by_name(self) -> None:
        matches = pd.DataFrame(
            {
                "match_id": [1, 2],
                "map": ["Arena", "Arabia"],
                "elo": [900, 1200],
                "p1_civ": ["Britons"] * 2,
                "p2_civ": ["Goths"] * 2,
            }
        )

        first = analysis.calculate(matches, Settings())
        second = analysis.calculate(matches.iloc[::-1], Settings())

        self.assertEqual(first.main_map, "Arabia")
        self.assertEqual(second.main_map, "Arabia")

    def test_calculate_returns_named_slices_without_changing_matches(
        self,
    ) -> None:
        matches = pd.DataFrame(
            [
                [1, "Arabia", 999, "Franks", "Britons"],
                [2, "Arena", 1000, "Goths", "Goths"],
                [3, "Arabia", 1500, "Britons", "Goths"],
            ],
            columns=["match_id", "map", "elo", "p1_civ", "p2_civ"],
        )
        original = matches.copy(deep=True)

        result = analysis.calculate(matches, Settings())

        self.assertEqual(result.main_map, "Arabia")
        self.assertEqual(
            result.overall["count"].to_dict(),
            {"Goths": 3, "Britons": 2, "Franks": 1},
        )
        self.assertEqual(int(result.by_elo_main_map["count"].sum()), 4)
        pd.testing.assert_frame_equal(matches, original)
