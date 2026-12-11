from dataclasses import asdict
from pathlib import Path
from tempfile import TemporaryDirectory

from aoe2analytics.shared import (
    database,
    dataset,
    provenance,
    publication,
    verification,
)
from aoe2analytics.shared.settings import Settings as ResearchSettings
from aoe2analytics.studies.duration import (
    analysis,
    comparison,
    summary,
    visualization,
)
from aoe2analytics.studies.duration.settings import Settings


def run(
    source: Path,
    queries: Path,
    output: Path,
    research: ResearchSettings,
    figures: Path | None = None,
    *,
    parameters: Settings | None = None,
    report: Path | None = None,
) -> None:
    settings = parameters or Settings()
    matches = dataset.load(source)
    results = analysis.calculate(matches, research)
    expected = {
        name: table[["matches", "mean_minutes", "median_minutes"]]
        for name, table in results.tables().items()
        if name != "stability"
    }
    with database.connect(
        matches, research, preparation=queries / "durations.sql"
    ) as connection:
        verification.check(
            connection,
            expected,
            queries,
            research.elo_boundaries,
            tolerance=1e-12,
        )
    record = provenance.describe(source, len(matches), research)
    manifest = {
        **record,
        "excluded_zeros": results.excluded_zeros,
        "duration_unit": "seconds",
        "output_unit": "minutes",
        "quantile_interpolation": "linear",
        "mirrors_included": True,
        "parameters": asdict(settings),
    }
    views = comparison.prepare(results, settings)
    with TemporaryDirectory(prefix="aoe2-duration-") as directory:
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
                    summary.render(results, views, record, target, figures),
                    encoding="utf-8",
                )
                files[path] = target
        if figures is not None:
            visualization.save(views, staged / "figures")
            files.update(
                {
                    path: figures / path.name
                    for path in (staged / "figures").glob("*.png")
                }
            )
        if source.resolve() in {target.resolve() for target in files.values()}:
            raise ValueError("Output would overwrite the source dataset")
        publication.save(files)
