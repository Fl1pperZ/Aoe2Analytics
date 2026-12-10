import argparse


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Reproducible analysis of Age of Empires II matches.",
    )
    parser.parse_args()
    parser.print_help()
