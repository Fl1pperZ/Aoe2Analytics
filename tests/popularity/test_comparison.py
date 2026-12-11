import unittest

import pandas as pd

from aoe2analytics.shared.settings import Settings
from aoe2analytics.studies.popularity import analysis, comparison, metrics
from aoe2analytics.studies.popularity.settings import (
    Settings as DisplaySettings,
)


class ComparisonTest(unittest.TestCase):
    def test_prepare_uses_shared_display_limits_for_tables_and_charts(
        self,
    ) -> None:
        matches = pd.DataFrame(
            {
                "match_id": [1, 2, 3],
                "map": ["Arena", "Arabia", "Arabia"],
                "elo": [900, 1200, 1600],
                "p1_civ": ["Britons"] * 3,
                "p2_civ": ["Goths", "Franks", "Franks"],
            }
        )
        research = Settings()
        results = analysis.calculate(matches, research)
        settings = DisplaySettings(
            top_maps=1,
            top_civilizations=1,
            focus_civilizations=1,
        )

        views = comparison.prepare(results, settings, research.elo_boundaries)

        self.assertEqual(views.distribution.index.tolist(), ["Britons"])
        self.assertEqual(views.overall.shares.index.tolist(), ["Britons"])
        self.assertEqual(views.maps.matches.index.tolist(), ["Arabia"])
        names = views.stability.index.get_level_values("civilization")
        self.assertEqual(set(names), {"Britons"})

    def test_zero_shares_differ_from_empty_groups(self) -> None:
        matches = pd.DataFrame(
            [
                [1, "Arabia", 900, "Franks", "Franks"],
                [2, "Arabia", 1200, "Britons", "Britons"],
            ],
            columns=["match_id", "map", "elo", "p1_civ", "p2_civ"],
        )
        participants = metrics.picks(matches)
        settings = Settings()
        overall = metrics.overall(participants)
        grouped = metrics.by_elo(participants, settings.elo_boundaries)
        display = DisplaySettings()
        panels = comparison.elo(
            overall,
            grouped,
            grouped,
            "Arabia",
            settings.elo_boundaries,
            display,
        )

        for panel in panels:
            self.assertEqual(panel.shares.iloc[0, 1], 0)
            self.assertTrue(panel.shares.iloc[:, 2].isna().all())
            self.assertEqual(panel.matches.tolist(), [1, 1, 0])

        maps = comparison.maps(
            matches["map"].value_counts().astype(int),
            overall,
            metrics.by_map(participants),
            display,
        )
        self.assertEqual(maps.shares.iloc[0, 0], 0.5)
