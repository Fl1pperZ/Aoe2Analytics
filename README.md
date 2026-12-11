# AoE2 Analytics

Воспроизводимый анализ матчей Age of Empires II:
Python/pandas, SQLite, расчётные сводки и графики.

Начните с выводов, затем откройте графики и расчёты выбранного исследования.

- [Популярность цивилизаций](reports/popularity.md)
- [Винрейты цивилизаций с учётом карты и Elo](reports/winrates.md)
- [Длительность матчей по картам и Elo](reports/duration.md)

[Аудит исходной выборки](reports/audit.md)

![Доли десяти самых распространённых цивилизаций](reports/figures/popularity.png)

## Запуск

Требуется uv. Выполняйте команды из корня клонированного репозитория.
Версия Python зафиксирована в `.python-version`.

```shell
uv sync --locked
uv run aoe2analytics
```

Команда пересчитывает все три вопроса и сверяет основные расчёты с SQL.
Результаты создаются локально в папках:

- `data/processed/popularity/` — популярность;
- `data/processed/winrates/` — винрейты;
- `data/processed/duration/` — длительность.

В каждой папке — CSV, `summary.md`, параметры `run.json` и графики в `figures/`.
Эти результаты не включаются в Git.

Для отдельного исследования:

```shell
uv run aoe2analytics popularity
uv run aoe2analytics winrates
uv run aoe2analytics duration
```

Например, для анализа файла `matches.csv` из корня проекта:

```shell
uv run aoe2analytics --data matches.csv --output results
```

При общем запуске `--output` задаёт корень с подпапками вопросов,
при отдельном — непосредственно папку результатов.

## Обновление сводок для GitHub

```shell
uv run aoe2analytics --figures reports/figures --summaries reports/summaries
```

`--figures` выбирает папку изображений, `--summaries` — папку расчётных сводок.
Авторские выводы и аудит не перезаписываются. После изменения данных или
методики их нужно пересмотреть. Каждый вопрос обновляется отдельно.

## Проверки

```shell
uv run check.py
```

Ruff, проверка форматирования, mypy и тесты. Эта же команда запускается
в GitHub Actions при push и pull request на Windows, Linux и macOS.

## Код и настройки

[Исследования](src/aoe2analytics/studies) · [SQL](sql) · [Тесты](tests)

Границы Elo и seed: [общие настройки](src/aoe2analytics/shared/settings.py).
Elo — средний рейтинг участников матча; группы условные.
Настройки исследований: [популярность](src/aoe2analytics/studies/popularity/settings.py),
[винрейты](src/aoe2analytics/studies/winrates/settings.py),
[длительность](src/aoe2analytics/studies/duration/settings.py).

<details>
<summary>Технические детали</summary>

`analysis.calculate` возвращает `Results`, `comparison.prepare` готовит
`Views` для сводок и графиков, `research.run` отвечает за загрузку и экспорт.
SQLite работает в памяти; аналитические запросы выполняются в режиме чтения.
При ошибке замены файлов восстанавливаются предыдущие результаты вопроса.
Общий запуск не является транзакцией: завершённые вопросы могут обновиться
до ошибки в следующем.

</details>

## Данные

Источник: [Age of Empires 2: DE Match Data — Nico Elbert](https://www.kaggle.com/datasets/nicoelbert/aoe-matchups).
Происхождение файла и SHA-256: [source.json](data/raw/aoe2/source.json).
