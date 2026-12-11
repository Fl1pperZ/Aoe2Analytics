import unittest
from pathlib import Path

import pandas as pd

from aoe2analytics.shared import database, verification
from aoe2analytics.shared.settings import Settings
from aoe2analytics.studies.duration import analysis


class SqlTest(unittest.TestCase):
    def test_sql_matches_pandas_for_even_odd_and_singleton_groups(
        self,
    ) -> None:
        matches = pd.DataFrame(
            {
                "match_id": [1, 2, 3, 4, 5, 6],
                "map": ["Arabia"] * 3 + ["Arena"] * 3,
                "elo": [999, 1000, 1000, 1500, 1500, 900],
                "p1_civ": ["Britons"] * 6,
                "p2_civ": ["Goths"] * 6,
                "duration": [61, 121, 181, 241, 301, 0],
            }
        )
        settings = Settings()
        results = analysis.calculate(matches, settings)
        expected = {
            name: table[["matches", "mean_minutes", "median_minutes"]]
            for name, table in results.tables().items()
            if name != "stability"
        }
        queries = Path(__file__).resolve().parents[2] / "sql/duration"
        with database.connect(
            matches, settings, preparation=queries / "durations.sql"
        ) as connection:
            verification.check(
                connection,
                expected,
                queries,
                settings.elo_boundaries,
                tolerance=1e-12,
            )
            incorrect = {"overall": expected["overall"].assign(matches=999)}
            with self.assertRaisesRegex(ValueError, "SQL and pandas"):
                verification.check(
                    connection,
                    incorrect,
                    queries,
                    settings.elo_boundaries,
                    tolerance=1e-12,
                )
