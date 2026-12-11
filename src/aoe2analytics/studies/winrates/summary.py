from __future__ import annotations

from functools import partial
from pathlib import Path

import pandas as pd

from aoe2analytics.shared import markdown
from aoe2analytics.shared.provenance import Record
from aoe2analytics.studies.winrates.analysis import Results
from aoe2analytics.studies.winrates.comparison import Views
from aoe2analytics.studies.winrates.settings import Settings


def render(
    results: Results,
    views: Views,
    record: Record,
    settings: Settings,
    target: Path,
    figures: Path | None,
) -> str:
    sizes = views.map_sizes
    maps_table = sizes.map(markdown.integer).rename("Матчи").reset_index()
    maps_table = maps_table.rename(columns={"map": "Карта"})
    elo = views.elo_sizes
    groups = elo.map(markdown.integer).rename("Матчи").reset_index()
    groups = groups.rename(columns={"elo_group": "Elo"})
    halves = views.stability.reset_index().drop(columns=["scope", "group"])
    image = partial(markdown.figure, figures=figures, target=target)
    matches = int(results.overall["matches"].sum()) // 2
    mirrors = record["source_matches"] - matches
    sections = [
        "# Винрейты цивилизаций: расчётная сводка",
        "Файл формируется программно. Авторские выводы хранятся отдельно.",
        markdown.parameters(record),
        f"Матчи без зеркал: {markdown.integer(matches)}. "
        f"Исключённые зеркала: {markdown.integer(mirrors)}.",
        f"Метрика: победы / матчи цивилизации против других цивилизаций. "
        f"Интервалы Уилсона: {settings.confidence:.0%}. "
        f"Порог отображения на графиках: n ≥ {settings.minimum_matches}.",
        f"Общий график: {settings.top_civilizations} самых распространённых "
        f"цивилизаций; остальные: {settings.focus_civilizations}. "
        f"Карт на графике: до {settings.top_maps}. "
        "В таблице ниже приведены все цивилизации.",
        "## В целом",
        _estimates(views.distribution.reset_index()),
        image("winrates"),
        "## Крупнейшие карты",
        markdown.table(maps_table),
        image("winrates_by_map"),
        "## Группы Elo",
        markdown.table(groups),
        image("winrates_by_elo"),
        f"## Elo на крупнейшей карте: {views.main_map}",
        image("winrates_main_map_by_elo"),
        "## Случайные половины",
        markdown.stability(results.stability),
        _estimates(halves),
        "Интервалы точечные, без поправки на множественные сравнения. "
        "Независимость повторных матчей одних игроков проверить нельзя.",
        "Полные срезы и параметры: CSV и `run.json` в папке результатов.",
    ]
    return "\n\n".join(section for section in sections if section) + "\n"


def _estimates(frame: pd.DataFrame) -> str:
    display = frame.copy()
    for column in ("matches", "wins"):
        display[column] = display[column].map(markdown.integer)
    for column in ("win_rate", "lower", "upper"):
        display[column] = display[column].map(markdown.percent)
    return markdown.table(
        display.rename(
            columns={
                "civilization": "Цивилизация",
                "matches": "Матчи",
                "wins": "Победы",
                "win_rate": "Винрейт",
                "lower": "ДИ снизу",
                "upper": "ДИ сверху",
                "sample": "Половина",
            }
        )
    )
