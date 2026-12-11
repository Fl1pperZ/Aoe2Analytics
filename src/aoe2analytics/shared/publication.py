import os
from collections.abc import Mapping
from contextlib import ExitStack
from pathlib import Path
from shutil import copy2
from tempfile import NamedTemporaryFile


def save(files: Mapping[Path, Path], *, source: Path | None = None) -> None:
    destinations = [target.resolve() for target in files.values()]
    if len(set(destinations)) != len(destinations):
        raise ValueError("Duplicate publication destination")
    if source is not None and source.resolve() in destinations:
        raise ValueError("Output would overwrite the source dataset")

    with ExitStack() as stack:
        prepared = []
        retained: set[Path] = set()

        for source, target in files.items():
            target.parent.mkdir(parents=True, exist_ok=True)
            staged = _temporary(target.parent, "new", stack, retained)
            backup = (
                _temporary(target.parent, "previous", stack, retained)
                if target.exists()
                else None
            )
            copy2(source, staged)
            if backup is not None:
                if not target.is_file():
                    raise IsADirectoryError(target)
                copy2(target, backup)
            prepared.append((staged, target, backup))

        replaced: list[tuple[Path, Path | None]] = []

        try:
            for staged, target, backup in prepared:
                os.replace(staged, target)
                replaced.append((target, backup))
        except OSError as error:
            failures: list[Exception] = [error]
            for target, backup in reversed(replaced):
                try:
                    if backup is None:
                        target.unlink()
                    else:
                        os.replace(backup, target)
                except OSError as failure:
                    if backup is not None:
                        retained.add(backup)
                        failure.add_note(f"Previous file retained at {backup}")
                    failures.append(failure)
            if len(failures) > 1:
                raise ExceptionGroup(
                    "Result restoration failed", failures
                ) from error
            raise


def _temporary(
    parent: Path, name: str, stack: ExitStack, retained: set[Path]
) -> Path:
    with NamedTemporaryFile(
        prefix=f".aoe2-{name}-", dir=parent, delete=False
    ) as file:
        path = Path(file.name)
    stack.callback(_cleanup, path, retained)
    return path


def _cleanup(path: Path, retained: set[Path]) -> None:
    if path not in retained:
        path.unlink(missing_ok=True)
