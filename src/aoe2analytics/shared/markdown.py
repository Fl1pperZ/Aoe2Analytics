import json
import os
from pathlib import Path

import pandas as pd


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
    rows.insert(1, ["-" * width for width in widths])
    return "\n".join(
        "| "
        + " | ".join(
            value.ljust(width)
            for value, width in zip(row, widths, strict=True)
        )
        + " |"
        for row in rows
    )


def parameters(record: dict[str, object]) -> str:
    boundaries = json.dumps(record["elo_boundaries"], ensure_ascii=False)
    return (
        f"SHA-256 исходника: `{record['source_sha256']}`.\n\n"
        f"Seed: `{record['seed']}`. Границы Elo: `{boundaries}`. "
        "Левая граница включена, правая исключена."
    )


def figure(name: str, figures: Path | None, target: Path) -> str:
    if figures is None:
        return ""
    image = (figures / f"{name}.png").resolve()
    try:
        reference = Path(
            os.path.relpath(image, target.parent.resolve())
        ).as_posix()
    except ValueError:
        reference = image.as_uri()
    return f"![{name}](<{reference}>)"
