from __future__ import annotations

from functools import partial
from pathlib import Path

import pandas as pd

from aoe2analytics.shared import markdown
from aoe2analytics.shared.provenance import Record
from aoe2analytics.studies.popularity.analysis import Results
from aoe2analytics.studies.popularity.comparison import Views


def render(
    results: Results,
    views: Views,
    record: Record,
    target: Path,
    figures: Path | None,
) -> str:
    image = partial(markdown.figure, figures=figures, target=target)
    coverage = markdown.percent(views.maps.coverage)
    sections = [
        "# Популярность цивилизаций: расчётная сводка",
        "Файл формируется программно. Авторские выводы хранятся отдельно.",
        markdown.parameters(record),
        f"Матчи: {markdown.integer(record['source_matches'])}. "
        f"Участия: {markdown.integer(2 * record['source_matches'])}. "
        f"Карты: {results.by_map.index.get_level_values('map').nunique()}. "
        f"Цивилизации: {len(results.overall)}.",
        "Метрика: участия цивилизации / все участия в том же срезе. "
        "Зеркала включены; каждый матч даёт два участия.",
        "## В целом",
        _distribution(views.distribution.reset_index()),
        image("popularity"),
        "## Крупнейшие карты",
        f"Покрытие показанных карт: {coverage}.",
        _maps(views.maps.matches, record["source_matches"]),
        image("popularity_by_map"),
        "## Группы Elo",
        _groups(results.by_elo),
        image("popularity_by_elo"),
        "## Случайные половины",
        markdown.stability(results.stability),
        _distribution(
            views.stability.reset_index()[
                ["sample", "civilization", "count", "share"]
            ]
        ),
        "Полные расчёты и параметры: CSV и `run.json` в папке результатов.",
    ]
    return "\n\n".join(section for section in sections if section) + "\n"


def _distribution(frame: pd.DataFrame) -> str:
    display = frame.copy()
    display["count"] = display["count"].map(markdown.integer)
    display["share"] = display["share"].map(markdown.percent)
    return markdown.table(
        display.rename(
            columns={
                "civilization": "Цивилизация",
                "count": "Участия",
                "share": "Доля",
                "sample": "Половина",
            }
        )
    )


def _maps(sizes: pd.Series[int], total: int) -> str:
    shares: pd.Series[float] = (sizes / total).astype(float)
    display = (
        sizes.rename("matches")
        .to_frame()
        .assign(share=shares.map(markdown.percent))
        .reset_index(names="map")
    )
    display["matches"] = display["matches"].map(markdown.integer)
    return markdown.table(
        display.rename(
            columns={
                "map": "Карта",
                "matches": "Матчи",
                "share": "Доля матчей",
            }
        )
    )


def _groups(frame: pd.DataFrame) -> str:
    sizes: pd.Series[int] = (
        frame.groupby(level="elo_group", observed=True)["count"]
        .sum()
        .astype(int)
    )
    counts: pd.Series[int] = (sizes // 2).astype(int)
    display = counts.map(markdown.integer).rename("Матчи")
    return markdown.table(
        display.reset_index().rename(columns={"elo_group": "Elo"})
    )
