import unittest

import pandas as pd

from aoe2analytics.studies.winrates import metrics, outcomes


class MetricsTest(unittest.TestCase):
    def test_outcomes_preserve_winners_and_exclude_mirrors(self) -> None:
        matches = pd.DataFrame(
            [
                [1, "Arabia", 999, "Franks", "Britons", 0],
                [2, "Arabia", 1000, "Franks", "Goths", 1],
                [3, "Arena", 1500, "Britons", "Goths", 0],
                [4, "Arena", 1600, "Goths", "Goths", 1],
            ],
            columns=["match_id", "map", "elo", "p1_civ", "p2_civ", "winner"],
        )
        participants = outcomes.prepare(matches, (0, 1000, 1500, float("inf")))
        overall = metrics.summarize(participants)
        joint = metrics.summarize(participants, ("map", "elo_group"))

        self.assertEqual(len(participants), 6)
        self.assertEqual(
            overall["wins"].to_dict(),
            {
                "Britons": 1,
                "Franks": 1,
                "Goths": 1,
            },
        )
        self.assertEqual(overall["matches"].tolist(), [2, 2, 2])
        self.assertEqual(overall["win_rate"].tolist(), [0.5, 0.5, 0.5])
        self.assertEqual(int(joint["matches"].sum()), 6)
        self.assertEqual(int(joint["wins"].sum()), 3)
        self.assertEqual(
            participants.groupby("match_id")["won"].sum().tolist(), [1, 1, 1]
        )

    def test_invalid_outcomes_and_uncovered_ratings_are_rejected(self) -> None:
        matches = pd.DataFrame(
            [[1, "Arabia", 1000, "Franks", "Britons", 0]],
            columns=["match_id", "map", "elo", "p1_civ", "p2_civ", "winner"],
        )
        cases = [
            matches.drop(columns="winner"),
            matches.assign(winner=None),
            matches.assign(winner=2),
            matches.assign(elo=2000),
            matches.assign(p2_civ="Franks"),
        ]
        for frame in cases:
            with (
                self.subTest(frame=frame.to_dict()),
                self.assertRaises(ValueError),
            ):
                outcomes.prepare(frame, (0, 1000, 2000))
