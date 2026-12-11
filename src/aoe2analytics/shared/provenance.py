import hashlib
import json
from collections.abc import Mapping
from pathlib import Path
from typing import TypedDict

from aoe2analytics.shared.settings import Settings


class Record(TypedDict):
    source_sha256: str
    source_matches: int
    seed: int
    elo_boundaries: list[str]


def describe(source: Path, matches: int, settings: Settings) -> Record:
    with source.open("rb") as file:
        digest = hashlib.file_digest(file, "sha256").hexdigest()

    return {
        "source_sha256": digest,
        "source_matches": matches,
        "seed": settings.seed,
        "elo_boundaries": [f"{value:g}" for value in settings.elo_boundaries],
    }


def save(record: Mapping[str, object], path: Path) -> None:
    path.write_text(
        json.dumps(dict(record), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
