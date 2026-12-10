import sqlite3
import unittest
from contextlib import closing
from pathlib import Path

import pandas as pd
from pandas.testing import assert_frame_equal


class SqlEloTest(unittest.TestCase):
    def test_boundaries_assign_every_participation(self) -> None:
        path = (
            Path(__file__).resolve().parents[1]
            / "sql"
            / "popularity_by_elo.sql"
        )
        query = path.read_text(encoding="utf-8")
        expected = pd.DataFrame(
            {
                "elo_group": [float("nan"), 0.0, 1.0, 1.0, 2.0],
                "civilization": [
                    "Goths",
                    "Goths",
                    "Goths",
                    "Franks",
                    "Britons",
                ],
                "count": [2, 2, 3, 1, 2],
                "share": [1.0, 1.0, 0.75, 0.25, 1.0],
            }
        )

        with closing(
            sqlite3.connect(":memory:", autocommit=False)
        ) as connection:
            with connection:
                connection.execute(
                    "CREATE TABLE matches "
                    "(elo REAL NOT NULL, p1_civ TEXT NOT NULL, "
                    "p2_civ TEXT NOT NULL)"
                )
                connection.execute(
                    "CREATE TABLE elo_groups "
                    "(group_id INTEGER PRIMARY KEY, "
                    "lower_bound REAL NOT NULL, upper_bound REAL NOT NULL, "
                    "CHECK (lower_bound < upper_bound))"
                )
                connection.executemany(
                    "INSERT INTO matches (elo, p1_civ, p2_civ) "
                    "VALUES (?, ?, ?)",
                    [
                        (999, "Goths", "Goths"),
                        (1000, "Franks", "Goths"),
                        (1499, "Goths", "Goths"),
                        (1500, "Britons", "Britons"),
                        (2000, "Goths", "Goths"),
                    ],
                )
                connection.executemany(
                    "INSERT INTO elo_groups "
                    "(group_id, lower_bound, upper_bound) VALUES (?, ?, ?)",
                    [(0, 0, 1000), (1, 1000, 1500), (2, 1500, 2000)],
                )

            result = pd.read_sql_query(query, connection)

        assert_frame_equal(result, expected)
