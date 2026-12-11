from dataclasses import asdict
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
from aoe2analytics.shared.settings import Settings as ResearchSettings
from aoe2analytics.studies.winrates import (
    analysis,
    comparison,
    summary,
    visualization,
)
from aoe2analytics.studies.winrates.settings import Settings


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
    results = analysis.calculate(matches, research, settings)
    expected = {
        name: table[["wins", "matches", "win_rate"]]
        for name, table in results.tables().items()
        if name != "stability"
    }
    with database.connect(
        matches, research, preparation=queries / "outcomes.sql"
    ) as connection:
        verification.check(
            connection, expected, queries, research.elo_boundaries
        )

    with TemporaryDirectory(prefix="aoe2-winrates-") as directory:
        staged = Path(directory)
        for name, table in results.tables().items():
            table.to_csv(staged / f"{name}.csv")
        manifest = _manifest(source, matches, research, settings)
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
                        results, manifest, settings, target, figures
                    ),
                    encoding="utf-8",
                )
                files[path] = target
        if figures is not None:
            views = comparison.prepare(
                results, settings, research.elo_boundaries
            )
            visualization.save(views, settings, staged / "figures")
            files.update(
                {
                    path: figures / path.name
                    for path in (staged / "figures").glob("*.png")
                }
            )
        publication.save(files)


def _manifest(
    source: Path,
    matches: pd.DataFrame,
    research: ResearchSettings,
    settings: Settings,
) -> dict[str, object]:
    mirrors = int(matches["p1_civ"].eq(matches["p2_civ"]).sum())

    return provenance.describe(source, len(matches), research) | {
        "excluded_mirrors": mirrors,
        "non_mirror_matches": len(matches) - mirrors,
        "parameters": asdict(settings),
        "interval_method": "Wilson",
        "winner_encoding": {"0": "player one", "1": "player two"},
    }
