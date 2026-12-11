import unittest

import pandas as pd

from aoe2analytics.shared.settings import Settings as ResearchSettings
from aoe2analytics.studies.winrates import analysis, comparison
from aoe2analytics.studies.winrates.settings import Settings


class ComparisonTest(unittest.TestCase):
    def test_sparse_groups_stay_empty_without_invented_rates(self) -> None:
        matches = pd.DataFrame(
            [
                [1, "Arabia", 900, "Franks", "Britons", 0],
                [2, "Arabia", 900, "Britons", "Franks", 1],
                [3, "Arena", 1200, "Goths", "Britons", 0],
            ],
            columns=["match_id", "map", "elo", "p1_civ", "p2_civ", "winner"],
        )
        research = ResearchSettings()
        settings = Settings(minimum_matches=2)
        results = analysis.calculate(matches, research, settings)
        panels = comparison.elo(results, settings, research.elo_boundaries)

        self.assertEqual(panels[0].table.index.tolist(), ["Britons", "Franks"])
        self.assertTrue(panels[1].table.empty)
        self.assertTrue(panels[2].table.empty)
        views = comparison.prepare(results, settings, research.elo_boundaries)
        self.assertEqual(views.main_map, "Arabia")
        self.assertEqual(int(results.by_elo["matches"].sum()), 6)
