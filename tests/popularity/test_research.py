import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from aoe2analytics.shared.settings import Settings
from aoe2analytics.studies.popularity import research


class ResearchTest(unittest.TestCase):
    def test_failed_figure_export_preserves_previous_results(self) -> None:
        frame = pd.DataFrame(
            [
                [1, "Arabia", 900, "Franks", "Britons"],
                [2, "Arabia", 1200, "Britons", "Britons"],
            ],
            columns=["match_id", "map", "elo", "p1_civ", "p2_civ"],
        )
        queries = Path(__file__).resolve().parents[2] / "sql/popularity"

        with TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "matches.csv"
            output = root / "results"
            output.mkdir()
            previous = output / "popularity.csv"
            previous.write_text("previous results", encoding="utf-8")
            figures = root / "figures"
            figures.write_text("occupied", encoding="utf-8")
            frame.to_csv(source, index=False)

            with self.assertRaises(OSError):
                research.run(source, queries, output, Settings(), figures)

            self.assertEqual(
                previous.read_text(encoding="utf-8"), "previous results"
            )
            self.assertEqual(list(output.iterdir()), [previous])
            self.assertEqual(figures.read_text(encoding="utf-8"), "occupied")

    def test_run_saves_all_verified_popularity_results(self) -> None:
        frame = pd.DataFrame(
            [
                [1, "Arabia", 999, "Franks", "Britons"],
                [2, "Arena", 1000, "Goths", "Goths"],
                [3, "Arabia", 1500, "Britons", "Goths"],
            ],
            columns=["match_id", "map", "elo", "p1_civ", "p2_civ"],
        )
        queries = Path(__file__).resolve().parents[2] / "sql/popularity"

        with TemporaryDirectory() as directory:
            source = Path(directory) / "matches.csv"
            output = Path(directory) / "results"
            frame.to_csv(source, index=False)

            research.run(source, queries, output, Settings())
            summary = (output / "summary.md").read_text(encoding="utf-8")
            manifest = json.loads((output / "run.json").read_text())
            self.assertIn("Матчи: 3", summary)
            self.assertIn("Goths", summary)
            self.assertIn("50,00%", summary)
            self.assertIn(manifest["source_sha256"], summary)
            totals = {
                path.stem: int(pd.read_csv(path)["count"].sum())
                for path in output.glob("*.csv")
            }

        self.assertEqual(
            totals,
            {
                "popularity": 6,
                "popularity_by_map": 6,
                "popularity_by_elo": 6,
                "popularity_by_elo_main_map": 4,
                "stability": 18,
            },
        )
