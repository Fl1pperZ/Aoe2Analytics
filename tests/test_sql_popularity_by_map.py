import sqlite3
import unittest
from contextlib import closing
from pathlib import Path

import pandas as pd
from pandas.testing import assert_frame_equal


class SqlMapTest(unittest.TestCase):
    def test_shares_use_participations_on_each_map(self) -> None:
        path = (
            Path(__file__).resolve().parents[1]
            / "sql"
            / "popularity_by_map.sql"
        )
        query = path.read_text(encoding="utf-8")
        expected = pd.DataFrame(
            {
                "map": ["Arabia", "Arabia", "Arena"],
                "civilization": ["Franks", "Britons", "Goths"],
                "count": [3, 1, 2],
                "share": [0.75, 0.25, 1.0],
            }
        )

        with closing(
            sqlite3.connect(":memory:", autocommit=False)
        ) as connection:
            with connection:
                connection.execute(
                    "CREATE TABLE matches "
                    "(map TEXT NOT NULL, p1_civ TEXT NOT NULL, "
                    "p2_civ TEXT NOT NULL)"
                )
                connection.executemany(
                    "INSERT INTO matches (map, p1_civ, p2_civ) "
                    "VALUES (?, ?, ?)",
                    [
                        ("Arabia", "Franks", "Britons"),
                        ("Arabia", "Franks", "Franks"),
                        ("Arena", "Goths", "Goths"),
                    ],
                )

            result = pd.read_sql_query(query, connection)

        assert_frame_equal(result, expected)
