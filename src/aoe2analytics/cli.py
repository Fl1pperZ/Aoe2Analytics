import argparse
from pathlib import Path

from aoe2analytics import research
from aoe2analytics.settings import Settings


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Reproducible analysis of Age of Empires II matches.",
    )
    root = Path(__file__).resolve().parents[2]
    parser.add_argument(
        "--data", type=Path, default=root / "data/raw/aoe2/matches.csv"
    )
    parser.add_argument(
        "--output", type=Path, default=root / "data/processed/popularity"
    )
    parser.add_argument(
        "--figures", type=Path, default=root / "reports/figures"
    )
    arguments = parser.parse_args()

    research.run(
        arguments.data,
        root / "sql",
        arguments.output,
        Settings(),
        figures=arguments.figures,
    )
    print(f"Verified popularity results saved to {arguments.output}")
