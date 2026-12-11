import argparse
from pathlib import Path

from aoe2analytics.shared.settings import Settings
from aoe2analytics.studies.duration import research as duration
from aoe2analytics.studies.popularity import research as popularity
from aoe2analytics.studies.winrates import research as winrates


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Reproducible analysis of Age of Empires II matches.",
    )
    root = Path(__file__).resolve().parents[2]
    studies = {
        "popularity": popularity,
        "winrates": winrates,
        "duration": duration,
    }
    parser.add_argument(
        "question",
        nargs="?",
        choices=("all", *studies),
        default="all",
    )
    parser.add_argument(
        "--data", type=Path, default=root / "data/raw/aoe2/matches.csv"
    )
    parser.add_argument("--output", type=Path)
    parser.add_argument("--figures", type=Path)
    parser.add_argument("--summaries", type=Path)
    arguments = parser.parse_args()
    if (
        arguments.summaries is not None
        and arguments.summaries.resolve() == (root / "reports").resolve()
    ):
        parser.error(
            "Summary destination would overwrite authored conclusions"
        )
    questions = (
        tuple(studies)
        if arguments.question == "all"
        else (arguments.question,)
    )
    settings = Settings()
    for question in questions:
        output = arguments.output or root / "data/processed"
        if arguments.question == "all" or arguments.output is None:
            output = output / question
        runner = studies[question].run
        report = (
            arguments.summaries / f"{question}.md"
            if arguments.summaries is not None
            else None
        )

        runner(
            arguments.data,
            root / "sql" / question,
            output,
            settings,
            figures=arguments.figures or output / "figures",
            report=report,
        )
        print(f"Verified {question} results saved to {output}")
