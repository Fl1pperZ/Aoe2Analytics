import os
from pathlib import Path
from urllib.parse import quote

import pandas as pd

from aoe2analytics.shared.provenance import Record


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
    image = (figures / f"{name}.png").resolve()
    try:
        reference = quote(
            Path(os.path.relpath(image, target.parent.resolve())).as_posix(),
            safe="/",
        )
    except ValueError:
        reference = image.as_uri()
    return f"![{name}]({reference})"
