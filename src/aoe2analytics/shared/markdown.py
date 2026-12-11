import os
from pathlib import Path
from urllib.parse import quote

import pandas as pd

from aoe2analytics.shared.provenance import Record

ROOT = Path(__file__).resolve().parents[3]


def integer(value: int) -> str:
    return f"{value:,}".replace(",", " ")


def percent(value: float) -> str:
    return f"{value:.2%}".replace(".", ",")


def table(frame: pd.DataFrame) -> str:
    rows = [frame.columns.astype(str).tolist()]
    rows.extend(
        [str(value).replace("|", "\\|").replace("\n", " ") for value in row]
        for row in frame.itertuples(index=False, name=None)
    )
    widths = [
        max(3, *(len(row[index]) for row in rows))
        for index in range(len(frame.columns))
    ]
    lines = [
        "| "
        + " | ".join(
            value.ljust(width)
            for value, width in zip(row, widths, strict=True)
        )
        + " |"
        for row in rows
    ]
    lines.insert(
        1, "|" + "|".join("-" * (width + 2) for width in widths) + "|"
    )
    return "\n".join(lines)


def parameters(record: Record) -> str:
    boundaries = ", ".join(record["elo_boundaries"])
    return (
        f"SHA-256 исходника: `{record['source_sha256']}`.\n\n"
        f"Seed: `{record['seed']}`. Границы Elo: `[{boundaries}]`. "
        "Левая граница включена, правая исключена."
    )


def stability(frame: pd.DataFrame) -> str:
    if frame.index.get_level_values("sample").nunique() < 2:
        return "Недостаточно матчей для двух половин: устойчивость не оценена."
    return ""


def figure(name: str, figures: Path | None, target: Path) -> str:
    if figures is None:
        return ""
    return "!" + link(name, figures / f"{name}.png", target)


def link(label: str, source: Path, target: Path, anchor: str = "") -> str:
    try:
        reference = quote(
            Path(
                os.path.relpath(source.resolve(), target.parent.resolve())
            ).as_posix(),
            safe="/",
        )
    except ValueError:
        reference = source.resolve().as_uri()
    if anchor:
        reference += f"#{quote(anchor)}"
    return f"[{label}]({reference})"


def navigation(question: str, target: Path) -> str:
    conclusions = link("Выводы", ROOT / f"reports/{question}.md", target)
    studies = link("Все исследования", ROOT / "README.md", target)
    return f"{conclusions} · {studies}"


def outputs(target: Path) -> str:
    command = link("запуска", ROOT / "README.md", target, anchor="запуск")
    return f"Полные CSV и `run.json` создаются локально после {command}."


def details(title: str, content: str) -> str:
    body = content.strip()
    return f"<details>\n<summary>{title}</summary>\n\n{body}\n\n</details>"
