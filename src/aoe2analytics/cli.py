import argparse
from pathlib import Path

from aoe2analytics.shared.settings import Settings
from aoe2analytics.studies.popularity import research as popularity
from aoe2analytics.studies.winrates import research as winrates


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Reproducible analysis of Age of Empires II matches.",
    )
    root = Path(__file__).resolve().parents[2]
    parser.add_argument(
        "question",
        nargs="?",
        choices=("popularity", "winrates"),
        default="popularity",
    )
    parser.add_argument(
        "--data", type=Path, default=root / "data/raw/aoe2/matches.csv"
    )
    parser.add_argument("--output", type=Path)
    parser.add_argument("--figures", type=Path)
    arguments = parser.parse_args()
    output = arguments.output or root / "data/processed" / arguments.question
    queries = root / "sql" / arguments.question
    runner = (
        winrates.run if arguments.question == "winrates" else popularity.run
    )

    runner(
        arguments.data,
        queries,
        output,
        Settings(),
        figures=arguments.figures or output / "figures",
    )
    print(f"Verified {arguments.question} results saved to {output}")
