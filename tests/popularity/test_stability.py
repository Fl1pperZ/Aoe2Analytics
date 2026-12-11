import unittest

import pandas as pd

from aoe2analytics.shared.settings import Settings
from aoe2analytics.studies.popularity.stability import halves


class StabilityTest(unittest.TestCase):
    def test_split_keeps_match_participations_together(self) -> None:
        names = ["A", "B", "C", "D", "E", "F"]
        frame = pd.DataFrame(
            [
                [index, "Arabia", 1200, name, name]
                for index, name in enumerate(names)
            ],
            columns=["match_id", "map", "elo", "p1_civ", "p2_civ"],
        )

        result = halves(frame, Settings())
        overall = result[result["scope"].eq("overall")]

        self.assertEqual(
            overall.groupby("civilization")["count"]
            .agg(lambda counts: counts.tolist())
            .to_dict(),
            {name: [2] for name in names},
        )
