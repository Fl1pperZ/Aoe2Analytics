import sqlite3
import unittest
from contextlib import closing
from pathlib import Path

import pandas as pd
from pandas.testing import assert_frame_equal


class SqlPopularityTest(unittest.TestCase):
    def test_mirror_matches_preserve_both_participations(self) -> None:
        path = Path(__file__).resolve().parents[1] / "sql" / "popularity.sql"
        query = path.read_text(encoding="utf-8")
        expected = pd.DataFrame(
            {
                "civilization": ["Goths", "Britons", "Franks"],
                "count": [2, 1, 1],
                "share": [0.5, 0.25, 0.25],
            }
        )

        with closing(
            sqlite3.connect(":memory:", autocommit=False)
        ) as connection:
            with connection:
                connection.execute(
                    "CREATE TABLE matches "
                    "(p1_civ TEXT NOT NULL, p2_civ TEXT NOT NULL)"
                )
                connection.executemany(
                    "INSERT INTO matches (p1_civ, p2_civ) VALUES (?, ?)",
                    [("Franks", "Britons"), ("Goths", "Goths")],
                )

            result = pd.read_sql_query(query, connection)

        assert_frame_equal(result, expected)
