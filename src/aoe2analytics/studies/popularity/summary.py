from collections.abc import Mapping
from functools import partial
from pathlib import Path

import pandas as pd

from aoe2analytics.shared import markdown


def render(
    matches: pd.DataFrame,
    tables: Mapping[str, pd.DataFrame],
    record: dict[str, object],
    target: Path,
    figures: Path | None,
) -> str:
    sizes = matches["map"].value_counts().head(5)
    image = partial(markdown.figure, figures=figures, target=target)
    coverage = markdown.percent(float(sizes.sum() / len(matches)))
    sections = [
        "# Популярность цивилизаций: расчётная сводка",
        "Файл формируется программно. Авторские выводы хранятся отдельно.",
        markdown.parameters(record),
        f"Матчи: {markdown.integer(len(matches))}. "
        f"Участия: {markdown.integer(2 * len(matches))}. "
        f"Карты: {matches['map'].nunique()}. "
        f"Цивилизации: {len(tables['popularity'])}.",
        "Метрика: участия цивилизации / все участия в том же срезе. "
        "Зеркала включены; каждый матч даёт два участия.",
        "## В целом",
        _distribution(tables["popularity"].head(10).reset_index()),
        image("popularity"),
        "## Крупнейшие карты",
        f"Покрытие показанных карт: {coverage}.",
        _maps(matches),
        image("popularity_by_map"),
        "## Группы Elo",
        _groups(tables["popularity_by_elo"]),
        image("popularity_by_elo"),
        "## Случайные половины",
        _halves(tables["stability"], tables["popularity"].head(5).index),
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


def _maps(matches: pd.DataFrame) -> str:
    sizes = matches["map"].value_counts().head(5)
    display = (
        sizes.rename("matches")
        .to_frame()
        .assign(share=(sizes / len(matches)).map(markdown.percent))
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
    sizes = frame.groupby(level="elo_group", observed=True)["count"].sum()
    display = (sizes.astype(int) // 2).map(markdown.integer).rename("Матчи")
    return markdown.table(
        display.reset_index().rename(columns={"elo_group": "Elo"})
    )


def _halves(frame: pd.DataFrame, names: pd.Index) -> str:
    display = frame.reset_index()
    selected = display.loc[
        display["scope"].eq("overall") & display["civilization"].isin(names),
        ["sample", "civilization", "count", "share"],
    ]
    return _distribution(selected)
