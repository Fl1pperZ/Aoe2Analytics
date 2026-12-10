# AoE2 Analytics

Пет-проект по анализу матчей Age of Empires II для портфолио игрового аналитика.
Подготовлены окружение и [первичный аудит данных](reports/audit.md).
Исследование и визуализации будут добавляться поэтапно.

## Окружение

Требуется uv. Версия Python зафиксирована в `.python-version`.

```shell
uv sync --locked
uv run aoe2analytics --help
```

## Проверки

```shell
uv run check.py
```

## Структура

- `src/aoe2analytics/` — Python-пакет и точка входа CLI.
- `tests/` — проверки основной аналитической логики на встроенном unittest.
- `reports/` — отчёты и ограничения исследования.
- `check.py` — единый запуск Ruff, проверки форматирования, mypy и тестов.
- `data/raw/aoe2/` — исходные данные и сведения об их происхождении.
- `pyproject.toml` — зависимости и настройки инструментов.
- `uv.lock` — зафиксированные версии зависимостей; хранится в Git.

## Параметры исследования

Границы групп Elo задаются в классе `Settings` в
`src/aoe2analytics/settings.py`: `[0, 1000)`, `[1000, 1500)` и `[1500, ∞)`.
Левая граница включается, правая — нет. Это условные группы для сравнения,
а не официальные ранги. Elo в данных — средний рейтинг участников матча.

## Данные

Источник: [Nico Elbert, Game State Evaluation in Real Time Strategy Games](https://github.com/nicoelbert/rtsgamestates).
Исходный коммит, URL и SHA-256 файла сохранены в `data/raw/aoe2/source.json`.
