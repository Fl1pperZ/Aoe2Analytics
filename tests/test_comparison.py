import unittest

import pandas as pd

from aoe2analytics import comparison, popularity
from aoe2analytics.settings import Settings


class ComparisonTest(unittest.TestCase):
    def test_zero_shares_differ_from_empty_groups(self) -> None:
        matches = pd.DataFrame(
            [
                [1, "Arabia", 900, "Franks", "Franks"],
                [2, "Arabia", 1200, "Britons", "Britons"],
            ],
            columns=["match_id", "map", "elo", "p1_civ", "p2_civ"],
        )
        participants = popularity.picks(matches)
        settings = Settings()
        overall = popularity.overall(participants)
        grouped = popularity.by_elo(participants, settings.elo_boundaries)
        panels = comparison.elo(overall, grouped, grouped, "Arabia", settings)

        for panel in panels:
            self.assertEqual(panel.shares.iloc[0, 1], 0)
            self.assertTrue(panel.shares.iloc[:, 2].isna().all())
            self.assertEqual(panel.matches.tolist(), [1, 1, 0])

        maps = comparison.maps(
            matches, overall, popularity.by_map(participants)
        )
        self.assertEqual(maps.shares.iloc[0, 0], 0.5)
