import unittest

import pandas as pd

from aoe2analytics.studies.winrates import outcomes, stability


class StabilityTest(unittest.TestCase):
    def test_halves_keep_opponents_together(self) -> None:
        matches = pd.DataFrame(
            [
                [index, "Arabia", 1200, f"A{index}", f"B{index}", 0]
                for index in range(6)
            ],
            columns=["match_id", "map", "elo", "p1_civ", "p2_civ", "winner"],
        )
        participants = outcomes.prepare(matches, (0, 1000, 1500, float("inf")))
        result = stability.halves(participants, 0.95, 42).reset_index()
        overall = result.loc[result["scope"].eq("overall"), :]

        self.assertEqual(int(overall["matches"].sum()), 12)
        self.assertEqual(int(overall["wins"].sum()), 6)
        self.assertEqual(
            overall.groupby("civilization")["sample"].nunique().tolist(),
            [1] * 12,
        )
        single = stability.halves(
            participants.loc[participants["match_id"].eq(0), :], 0.95, 42
        )
        self.assertEqual(set(single.index.get_level_values("sample")), {"B"})
