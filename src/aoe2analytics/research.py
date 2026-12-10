from pathlib import Path

import pandas as pd

from aoe2analytics import database, dataset, popularity
from aoe2analytics.settings import Settings


def run(
    source: Path,
    queries: Path,
    output: Path,
    settings: Settings,
) -> None:
    matches = dataset.load(source)
    participants = popularity.picks(matches)
    results = {
        "popularity": popularity.overall(participants),
        "popularity_by_map": popularity.by_map(participants),
        "popularity_by_elo": popularity.by_elo(
            participants, settings.elo_boundaries
        ),
    }

    with database.connect(matches, settings) as connection:
        for name, expected in results.items():
            actual = database.query(connection, queries / f"{name}.sql")
            actual = _index(actual, expected, settings)

            if not actual.sort_index().equals(expected.sort_index()):
                raise ValueError(f"{name}: SQL and pandas results differ")

    output.mkdir(parents=True, exist_ok=True)

    for name, result in results.items():
        result.to_csv(output / f"{name}.csv")


def _index(
    frame: pd.DataFrame,
    expected: pd.DataFrame,
    settings: Settings,
) -> pd.DataFrame:
    if "elo_group" in frame.columns:
        if frame["elo_group"].isna().any():
            raise ValueError("Elo boundaries must cover all ratings")

        intervals = pd.IntervalIndex.from_breaks(
            settings.elo_boundaries, closed="left"
        )
        frame = frame.assign(
            elo_group=pd.Categorical.from_codes(
                frame["elo_group"].to_numpy(),
                dtype=pd.CategoricalDtype(intervals, ordered=True),
            )
        )

    return frame.set_index(list(expected.index.names))
