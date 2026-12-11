from pathlib import Path
from tempfile import TemporaryDirectory

from aoe2analytics.shared import (
    database,
    dataset,
    provenance,
    publication,
    verification,
)
from aoe2analytics.shared.settings import Settings
from aoe2analytics.studies.popularity import (
    analysis,
    comparison,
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
    results = analysis.calculate(matches, settings)
    expected = {
        "popularity": results.overall,
        "popularity_by_map": results.by_map,
        "popularity_by_elo": results.by_elo,
    }
    with database.connect(matches, settings) as connection:
        verification.check(
            connection, expected, queries, settings.elo_boundaries
        )
    record = provenance.describe(source, len(matches), settings)
    manifest = {
        **record,
        "participations": int(results.overall["count"].sum()),
        "mirrors_included": True,
    }

    with TemporaryDirectory(prefix="aoe2-") as directory:
        staged = Path(directory)
        for name, table in results.tables().items():
            table.to_csv(staged / f"{name}.csv")
        provenance.save(manifest, staged / "run.json")
        files = {path: output / path.name for path in staged.iterdir()}
        for name, target in (
            ("summary.md", output / "summary.md"),
            ("published.md", report),
        ):
            if target is not None:
                path = staged / name
                path.write_text(
                    summary.render(matches, results, record, target, figures),
                    encoding="utf-8",
                )
                files[path] = target

        if figures is not None:
            ranking = comparison.overall(results.overall)
            maps = comparison.maps(matches, results.overall, results.by_map)
            elo = comparison.elo(
                results.overall,
                results.by_elo,
                results.by_elo_main_map,
                results.main_map,
                settings,
            )
            visualization.save(ranking, maps, elo, staged / "figures")
            files.update(
                {
                    path: figures / path.name
                    for path in (staged / "figures").glob("*.png")
                }
            )

        publication.save(files, source=source)
