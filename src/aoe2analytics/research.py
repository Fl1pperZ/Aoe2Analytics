from collections.abc import Mapping
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from aoe2analytics import (
    comparison,
    database,
    dataset,
    popularity,
    publication,
    stability,
    visualization,
)
from aoe2analytics.settings import Settings


def run(
    source: Path,
    queries: Path,
    output: Path,
    settings: Settings,
    figures: Path | None = None,
) -> None:
    matches = dataset.load(source)
    participants = popularity.picks(matches)
    results = _results(participants, settings)
    main_map = str(matches["map"].value_counts().index[0])

    _verify(matches, results, queries, settings)
    checks = _robustness(matches, participants, main_map, settings)

    with TemporaryDirectory(prefix="aoe2-") as directory:
        staged = Path(directory)
        _save(results | checks, staged)
        files = {path: output / path.name for path in staged.glob("*.csv")}

        if figures is not None:
            ranking = comparison.overall(results["popularity"])
            maps = comparison.maps(
                matches, results["popularity"], results["popularity_by_map"]
            )
            elo = comparison.elo(
                results["popularity"],
                results["popularity_by_elo"],
                checks["popularity_by_elo_main_map"],
                main_map,
                settings,
            )
            visualization.save(ranking, maps, elo, staged / "figures")
            files.update(
                {
                    path: figures / path.name
                    for path in (staged / "figures").glob("*.png")
                }
            )

        publication.save(files)


def _results(
    participants: pd.DataFrame, settings: Settings
) -> dict[str, pd.DataFrame]:
    return {
        "popularity": popularity.overall(participants),
        "popularity_by_map": popularity.by_map(participants),
        "popularity_by_elo": popularity.by_elo(
            participants, settings.elo_boundaries
        ),
    }


def _verify(
    matches: pd.DataFrame,
    results: Mapping[str, pd.DataFrame],
    queries: Path,
    settings: Settings,
) -> None:
    with database.connect(matches, settings) as connection:
        for name, expected in results.items():
            actual = database.query(connection, queries / f"{name}.sql")
            actual = _index(actual, expected, settings)

            if not actual.sort_index().equals(expected.sort_index()):
                raise ValueError(f"{name}: SQL and pandas results differ")


def _robustness(
    matches: pd.DataFrame,
    participants: pd.DataFrame,
    main_map: str,
    settings: Settings,
) -> dict[str, pd.DataFrame]:
    selected = participants[participants["map"].eq(main_map)]

    return {
        "popularity_by_elo_main_map": popularity.by_elo(
            selected, settings.elo_boundaries
        ),
        "stability": stability.halves(matches, settings).set_index(
            ["sample", "scope", "group", "civilization"]
        ),
    }


def _save(results: Mapping[str, pd.DataFrame], output: Path) -> None:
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
