from collections.abc import Mapping
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from aoe2analytics.shared import (
    database,
    dataset,
    provenance,
    publication,
    verification,
)
from aoe2analytics.shared.settings import Settings
from aoe2analytics.studies.popularity import (
    comparison,
    metrics,
    stability,
    summary,
    visualization,
)


def run(
    source: Path,
    queries: Path,
    output: Path,
    settings: Settings,
    figures: Path | None = None,
    *,
    report: Path | None = None,
) -> None:
    matches = dataset.load(source)
    participants = metrics.picks(matches)
    results = _results(participants, settings)
    main_map = str(matches["map"].value_counts().index[0])

    _verify(matches, results, queries, settings)
    checks = _robustness(matches, participants, main_map, settings)
    record = provenance.describe(source, len(matches), settings)
    manifest = {
        **record,
        "participations": len(participants),
        "mirrors_included": True,
    }

    with TemporaryDirectory(prefix="aoe2-") as directory:
        staged = Path(directory)
        _save(results | checks, staged)
        provenance.save(manifest, staged / "run.json")
        files = {path: output / path.name for path in staged.iterdir()}
        for name, target in (
            ("summary.md", output / "summary.md"),
            ("published.md", report),
        ):
            if target is not None:
                path = staged / name
                path.write_text(
                    summary.render(
                        matches, results | checks, record, target, figures
                    ),
                    encoding="utf-8",
                )
                files[path] = target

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
        "popularity": metrics.overall(participants),
        "popularity_by_map": metrics.by_map(participants),
        "popularity_by_elo": metrics.by_elo(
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
        verification.check(
            connection, results, queries, settings.elo_boundaries
        )


def _robustness(
    matches: pd.DataFrame,
    participants: pd.DataFrame,
    main_map: str,
    settings: Settings,
) -> dict[str, pd.DataFrame]:
    selected = participants[participants["map"].eq(main_map)]

    return {
        "popularity_by_elo_main_map": metrics.by_elo(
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
