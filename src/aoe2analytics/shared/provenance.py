import hashlib
import json
from pathlib import Path

from aoe2analytics.shared.settings import Settings


def describe(
    source: Path, matches: int, settings: Settings
) -> dict[str, object]:
    with source.open("rb") as file:
        digest = hashlib.file_digest(file, "sha256").hexdigest()

    return {
        "source_sha256": digest,
        "source_matches": matches,
        "seed": settings.seed,
        "elo_boundaries": [f"{value:g}" for value in settings.elo_boundaries],
    }


def save(record: dict[str, object], path: Path) -> None:
    path.write_text(
        json.dumps(record, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
