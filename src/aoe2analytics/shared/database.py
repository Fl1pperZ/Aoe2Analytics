import sqlite3
from collections.abc import Iterator
from contextlib import closing, contextmanager
from itertools import pairwise
from pathlib import Path

import pandas as pd

from aoe2analytics.shared.settings import Settings


@contextmanager
def connect(
    frame: pd.DataFrame,
    settings: Settings,
    preparation: Path | None = None,
) -> Iterator[sqlite3.Connection]:
    boundaries = settings.elo_boundaries
    covered = frame["elo"].between(
        boundaries[0], boundaries[-1], inclusive="left"
    )

    if not covered.all():
        raise ValueError("Elo boundaries must cover all ratings")

    with closing(sqlite3.connect(":memory:", autocommit=False)) as connection:
        with connection:
            _matches(connection, frame)
            _groups(connection, settings)
            if preparation is not None:
                connection.execute(preparation.read_text(encoding="utf-8"))

        connection.execute("PRAGMA query_only = ON")
        yield connection


def query(connection: sqlite3.Connection, path: Path) -> pd.DataFrame:
    statement = path.read_text(encoding="utf-8")

    return pd.read_sql_query(statement, connection)


def _matches(connection: sqlite3.Connection, frame: pd.DataFrame) -> None:
    connection.execute(
        """
        CREATE TABLE matches (
            match_id INTEGER PRIMARY KEY,
            map TEXT NOT NULL,
            elo REAL NOT NULL,
            p1_civ TEXT NOT NULL,
            p2_civ TEXT NOT NULL,
            winner INTEGER CHECK (winner IN (0, 1)),
            duration REAL
        )
        """
    )
    records = frame.reindex(
        columns=[
            "match_id",
            "map",
            "elo",
            "p1_civ",
            "p2_civ",
            "winner",
            "duration",
        ]
    )
    connection.executemany(
        """
        INSERT INTO matches (
            match_id, map, elo, p1_civ, p2_civ, winner, duration
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        records.itertuples(index=False, name=None),
    )


def _groups(connection: sqlite3.Connection, settings: Settings) -> None:
    connection.execute(
        """
        CREATE TABLE elo_groups (
            group_id INTEGER PRIMARY KEY,
            lower_bound REAL NOT NULL,
            upper_bound REAL NOT NULL,
            CHECK (lower_bound < upper_bound)
        )
        """
    )
    records = (
        (index, lower, upper)
        for index, (lower, upper) in enumerate(
            pairwise(settings.elo_boundaries)
        )
    )
    connection.executemany(
        """
        INSERT INTO elo_groups (group_id, lower_bound, upper_bound)
        VALUES (?, ?, ?)
        """,
        records,
    )
