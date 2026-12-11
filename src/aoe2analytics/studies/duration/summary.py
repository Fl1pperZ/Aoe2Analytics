from functools import partial
from pathlib import Path

import pandas as pd

from aoe2analytics.shared import markdown
from aoe2analytics.shared.provenance import Record
from aoe2analytics.studies.duration.analysis import Results
from aoe2analytics.studies.duration.comparison import Views


def render(
    results: Results,
    views: Views,
    record: Record,
    target: Path,
    figures: Path | None,
) -> str:
    image = partial(markdown.figure, figures=figures, target=target)
    included = int(results.overall["matches"].sum())
    coverage = markdown.percent(float(views.maps["matches"].sum() / included))
    sections = [
        "# Длительность матчей: расчётная сводка",
        markdown.parameters(record),
        f"Исходные матчи: {markdown.integer(record['source_matches'])}. "
        f"В расчёте: {markdown.integer(included)}. "
        f"Исключены нулевые длительности: {results.excluded_zeros}.",
        "Один матч — одно наблюдение; зеркала включены. "
        "Минуты = duration / 60. Ненулевые длительности не обрезаются. "
        "Квартили рассчитаны с линейной интерполяцией; "
        "25–75-й процентили описывают разброс, не доверительный интервал. "
        "Это время сохранённого поля, "
        "не подтверждённое реальное время игрока.",
        "## В целом",
        _table(results.overall),
        "## Крупнейшие карты",
        f"Покрытие показанных карт: {coverage}. Все карты доступны в CSV.",
        _table(views.maps),
        image("duration"),
        "## Группы Elo",
        _table(views.elo),
        image("duration_by_elo"),
        "## Карта и Elo",
        _table(views.map_and_elo),
        image("duration_by_map_and_elo"),
        "## Случайные половины",
        markdown.stability(results.stability),
        "Разбиение положительных длительностей с фиксированным seed. "
        "Для редких срезов одной из половин может не быть. "
        "Одно разбиение не доказывает устойчивость наблюдений.",
        _table(views.stability[["matches", "median_minutes"]]),
        "Число матчей, среднее и медиана сверены с SQL. "
        "Полные расчёты и параметры: CSV и `run.json` в папке результатов. "
        "Авторские выводы хранятся отдельно и требуют пересмотра "
        "после изменения данных или методики.",
    ]
    return "\n\n".join(section for section in sections if section) + "\n"


def _table(frame: pd.DataFrame) -> str:
    display = frame.reset_index()
    for column in display.columns:
        if column.endswith("_minutes"):
            display[column] = display[column].map(
                lambda value: f"{value:.2f}".replace(".", ",")
            )
    display["matches"] = display["matches"].map(markdown.integer)
    return markdown.table(
        display.rename(
            columns={
                "sample": "Выборка",
                "map": "Карта",
                "elo_group": "Elo",
                "matches": "Матчи",
                "mean_minutes": "Среднее, мин",
                "median_minutes": "Медиана, мин",
                "q25_minutes": "P25, мин",
                "q75_minutes": "P75, мин",
            }
        )
    )
