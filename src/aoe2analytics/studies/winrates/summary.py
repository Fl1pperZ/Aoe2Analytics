from functools import partial
from pathlib import Path

import pandas as pd

from aoe2analytics.shared import markdown
from aoe2analytics.studies.winrates.analysis import Results
from aoe2analytics.studies.winrates.settings import Settings


def render(
    results: Results,
    record: dict[str, object],
    settings: Settings,
    target: Path,
    figures: Path | None,
) -> str:
    ranking = results.overall.sort_values(
        ["matches", "civilization"], ascending=[False, True]
    )
    maps = (
        results.by_map.groupby(level="map")["matches"].sum().astype(int) // 2
    )
    maps = maps.sort_index().sort_values(ascending=False, kind="stable")
    sizes = maps.head(settings.top_maps).map(markdown.integer).rename("Матчи")
    maps_table = sizes.reset_index().rename(columns={"map": "Карта"})
    elo = (
        results.by_elo.groupby(level="elo_group", observed=True)["matches"]
        .sum()
        .astype(int)
        // 2
    )
    groups = elo.map(markdown.integer).rename("Матчи").reset_index()
    groups = groups.rename(columns={"elo_group": "Elo"})
    halves = results.stability.reset_index()
    halves = halves.loc[
        halves["scope"].eq("overall")
        & halves["civilization"].isin(
            ranking.head(settings.focus_civilizations).index
        ),
        :,
    ].drop(columns=["scope", "group"])
    image = partial(markdown.figure, figures=figures, target=target)
    sections = [
        "# Винрейты цивилизаций: расчётная сводка",
        "Файл формируется программно. Авторские выводы хранятся отдельно.",
        markdown.parameters(record),
        (
            f"Матчи без зеркал: {record['non_mirror_matches']:,}. "
            f"Исключённые зеркала: {record['excluded_mirrors']:,}."
        ).replace(",", " "),
        f"Метрика: победы / матчи цивилизации против других цивилизаций. "
        f"Интервалы Уилсона: {settings.confidence:.0%}. "
        f"Порог отображения на графиках: n ≥ {settings.minimum_matches}.",
        f"Общий график: {settings.top_civilizations} самых распространённых "
        f"цивилизаций; остальные: {settings.focus_civilizations}. "
        f"Карт на графике: до {settings.top_maps}. "
        "В таблице ниже приведены все цивилизации.",
        "## В целом",
        _estimates(ranking.reset_index()),
        image("winrates"),
        "## Крупнейшие карты",
        markdown.table(maps_table),
        image("winrates_by_map"),
        "## Группы Elo",
        markdown.table(groups),
        image("winrates_by_elo"),
        f"## Elo на крупнейшей карте: {maps.index[0]}",
        image("winrates_main_map_by_elo"),
        "## Случайные половины",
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
