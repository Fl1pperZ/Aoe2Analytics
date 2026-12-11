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
        markdown.navigation("winrates", target),
        f"Матчи без зеркал: {markdown.integer(matches)}. "
        f"Исключённые зеркала: {markdown.integer(mirrors)}.",
        f"Метрика: победы / матчи цивилизации против других цивилизаций. "
        f"Интервалы Уилсона: {settings.confidence:.0%}. "
        f"Порог отображения на графиках: n ≥ {settings.minimum_matches}.",
        f"Общий график: {settings.top_civilizations} самых распространённых "
        f"цивилизаций; остальные: {settings.focus_civilizations}. "
        f"Карт на графике: до {settings.top_maps}. "
        "Полная таблица доступна под общим графиком.",
        "## В целом",
        image("winrates"),
        markdown.details(
            "Таблица винрейтов: все цивилизации",
            _estimates(views.distribution.reset_index()),
        ),
        "## Крупнейшие карты",
        image("winrates_by_map"),
        markdown.table(maps_table),
        "## Группы Elo",
        image("winrates_by_elo"),
        markdown.table(groups),
        f"## Elo на крупнейшей карте: {views.main_map}",
        image("winrates_main_map_by_elo"),
        markdown.details(
            "Проверка устойчивости: случайные половины",
            markdown.stability(results.stability)
            + "\n\n"
            + _estimates(halves),
        ),
        "Интервалы точечные, без поправки на множественные сравнения. "
        "Независимость повторных матчей одних игроков проверить нельзя.",
        markdown.details("Параметры расчёта", markdown.parameters(record)),
        markdown.outputs(target),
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
