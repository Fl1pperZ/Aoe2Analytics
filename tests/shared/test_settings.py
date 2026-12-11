import unittest

from aoe2analytics.shared.settings import Settings


class SettingsTest(unittest.TestCase):
    def test_defaults_define_research_elo_boundaries(self) -> None:
        self.assertEqual(
            Settings().elo_boundaries,
            (0.0, 1000.0, 1500.0, float("inf")),
        )

    def test_rejects_boundaries_that_could_overlap_or_drop_ratings(
        self,
    ) -> None:
        for boundaries in (
            (),
            (0.0,),
            (0.0, 1000.0, 1000.0),
            (0.0, 1500.0, 1000.0, 2000.0),
            (0.0, float("nan"), float("inf")),
        ):
            with (
                self.subTest(boundaries=boundaries),
                self.assertRaises(ValueError),
            ):
                Settings(elo_boundaries=boundaries)
