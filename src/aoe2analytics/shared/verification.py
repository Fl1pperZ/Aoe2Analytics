import sqlite3
from collections.abc import Mapping, Sequence
from pathlib import Path

import pandas as pd

from aoe2analytics.shared import database


def check(
    connection: sqlite3.Connection,
    results: Mapping[str, pd.DataFrame],
    queries: Path,
    boundaries: Sequence[float],
    *,
    tolerance: float = 0.0,
) -> None:
    for name, expected in results.items():
        actual = database.query(connection, queries / f"{name}.sql")
        actual = _index(actual, expected, boundaries)

        try:
            pd.testing.assert_frame_equal(
                actual.sort_index(),
                expected.sort_index(),
                check_exact=False,
                rtol=tolerance,
                atol=tolerance,
            )
        except AssertionError as error:
            raise ValueError(
                f"{name}: SQL and pandas results differ"
            ) from error


def _index(
    frame: pd.DataFrame,
    expected: pd.DataFrame,
    boundaries: Sequence[float],
) -> pd.DataFrame:
    if "elo_group" in frame.columns:
        if frame["elo_group"].isna().any():
            raise ValueError("Elo boundaries must cover all ratings")

        intervals = pd.IntervalIndex.from_breaks(boundaries, closed="left")
        frame = frame.assign(
            elo_group=pd.Categorical.from_codes(
                frame["elo_group"].to_numpy(),
                dtype=pd.CategoricalDtype(intervals, ordered=True),
            )
        )

    return frame.set_index(list(expected.index.names))
