import unittest

from aoe2analytics.settings import Settings


class SettingsTest(unittest.TestCase):
    def test_defaults_define_research_elo_boundaries(self) -> None:
        self.assertEqual(
            Settings().elo_boundaries,
            (0.0, 1000.0, 1500.0, float("inf")),
        )
