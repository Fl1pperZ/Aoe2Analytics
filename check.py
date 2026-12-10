import subprocess
import sys
from pathlib import Path


def run(*arguments: str) -> None:
    print(f"\n{' '.join(arguments)}", flush=True)
    subprocess.run(
        [sys.executable, "-m", *arguments],
        cwd=Path(__file__).resolve().parent,
        check=True,
        timeout=120,
    )


def main() -> None:
    run("ruff", "check", ".")
    run("ruff", "format", "--check", ".")
    run("mypy")
    run("unittest", "discover", "-s", "tests")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        raise SystemExit(error.returncode) from None
