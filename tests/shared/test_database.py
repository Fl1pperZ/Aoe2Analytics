import unittest

import pandas as pd

from aoe2analytics.shared import database
from aoe2analytics.shared.settings import Settings


class DatabaseTest(unittest.TestCase):
    def test_staging_does_not_apply_study_specific_validation(self) -> None:
        matches = pd.DataFrame(
            {
                "match_id": [1],
                "map": ["Arabia"],
                "elo": [900],
                "p1_civ": ["Britons"],
                "p2_civ": ["Goths"],
                "winner": [2],
                "duration": ["unknown"],
            }
        )

        with database.connect(matches, Settings()) as connection:
            count = connection.execute(
                "SELECT COUNT(*) FROM matches"
            ).fetchone()

        self.assertEqual(count, (1,))
