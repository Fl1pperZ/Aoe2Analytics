# AoE2 Analytics

Воспроизводимый анализ популярности и винрейтов цивилизаций Age of Empires II:
Python/pandas, SQLite, расчётные сводки и графики.

- Популярность: [выводы](reports/popularity.md) · [расчёты и графики](reports/summaries/popularity.md).
- Винрейты: [выводы](reports/winrates.md) · [расчёты и графики](reports/summaries/winrates.md).

[Аудит исходной выборки](reports/audit.md).

![Доли десяти самых распространённых цивилизаций](reports/figures/popularity.png)

## Окружение

Требуется uv. Версия Python зафиксирована в `.python-version`.

```shell
uv sync --locked
uv run aoe2analytics
```

Команда без аргумента последовательно пересчитывает оба вопроса.
Популярность рассчитывается в целом, по картам и Elo; винрейты без зеркал —
также совместно по карте и Elo, с доверительными интервалами Уилсона.
Основные расчёты сверяются между pandas и SQL; расхождение останавливает запуск.
Проверка устойчивости сохраняет пары участников в одной случайной половине.

Отдельные вопросы можно запустить явно:

```shell
uv run aoe2analytics popularity
uv run aoe2analytics winrates
```

Рабочие результаты находятся в `data/processed/popularity/` и
`data/processed/winrates/`: CSV, `summary.md`, параметры запуска `run.json`
и графики в `figures/`. Они не включаются в Git. Свежая сводка содержит
расчётные числа, параметры и SHA-256 исходника, без авторских интерпретаций.

Пути можно передать явно:

```shell
uv run aoe2analytics --data path/to/matches.csv --output path/to/results
```

Для общего запуска `--output` задаёт корневую папку с подпапками вопросов;
для отдельного — непосредственно папку результатов. `--figures` выбирает
папку изображений, `--summaries` — дополнительную папку сводок с именами вопросов.

После проверки результатов расчётную часть для GitHub можно обновить командой:

```shell
uv run aoe2analytics --figures reports/figures --summaries reports/summaries
```

Авторские выводы в `reports/popularity.md` и `reports/winrates.md`
и аудит исходной выборки не перезаписываются программой. После смены
данных или методики их нужно проверить заново. Публикация сводок сама
по себе не подтверждает прежние выводы.

Для каждого вопроса файлы подготавливаются перед заменой; при ошибке замены
восстанавливаются предыдущие. Общий запуск не является транзакцией между
вопросами: завершённый вопрос может обновиться до ошибки в следующем.

## Проверки

```shell
uv run check.py
```

Эта же команда запускается в GitHub Actions при push и pull request
на Windows, Linux и macOS. Версия Python берётся из `.python-version`,
зависимости устанавливаются через `uv sync --locked`.

## Структура

- `src/aoe2analytics/cli.py` — выбор исследования и точка входа.
- `src/aoe2analytics/shared/` — данные, аудит, SQLite, общие настройки,
  сверка расчётов, стиль графиков и сохранение файлов.
- `src/aoe2analytics/studies/popularity/` — популярность цивилизаций.
- `src/aoe2analytics/studies/winrates/` — винрейты и доверительные интервалы.
- В каждом исследовании свои расчёты, сравнения, устойчивость и визуализация.
- `sql/popularity/`, `sql/winrates/` — SQL-запросы соответствующих вопросов.
- `tests/shared/`, `tests/popularity/`, `tests/winrates/` — тесты общих
  модулей и каждого исследования на встроенном unittest.
- `reports/` — авторские выводы и аудит исходной выборки.
- `reports/summaries/` — опубликованные расчётные сводки, созданные программой.
- `reports/figures/` — готовые графики для чтения на GitHub.
- `check.py` — единый запуск Ruff, проверки форматирования, mypy и тестов.
- `data/raw/aoe2/` — исходные данные и сведения об их происхождении.
- `pyproject.toml` — зависимости и настройки инструментов.
- `uv.lock` — зафиксированные версии зависимостей; хранится в Git.

## Параметры исследования

Границы групп Elo и seed задаются в `src/aoe2analytics/shared/settings.py`.
Группы условные, Elo в данных — средний рейтинг участников матча.

`Settings.seed` фиксирует разбиение для проверки устойчивости: матчи
перемешиваются и делятся на две половины, оба участия остаются вместе.

Параметры интервалов и отображения винрейтов находятся в
`studies/winrates/settings.py`. Порог выборки влияет только на отображение.
Использованные параметры каждого запуска зафиксированы в `run.json` и сводке.
Для расчётов без файлов у обоих вопросов есть `analysis.calculate`,
возвращающая `Results` с именованными таблицами. `research.run` отвечает
за загрузку данных, SQL-сверку и экспорт. Например:

```python
from pathlib import Path

from aoe2analytics.shared import dataset
from aoe2analytics.shared.settings import Settings
from aoe2analytics.studies.popularity import analysis

matches = dataset.load(Path("data/raw/aoe2/matches.csv"))
results = analysis.calculate(matches, Settings())
```

Границы должны строго возрастать и покрывать все рейтинги выборки.
SQLite-база создаётся в памяти; данные и интервалы загружаются одной
транзакцией через параметризованные вставки. Аналитические запросы
выполняются после переключения соединения в режим только для чтения.

## Данные

Источник: [Age of Empires 2: DE Match Data — Nico Elbert](https://www.kaggle.com/datasets/nicoelbert/aoe-matchups).
Исходный коммит, URL и SHA-256 файла сохранены в `data/raw/aoe2/source.json`.
