import json
import unittest
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory

import pandas as pd

from aoe2analytics.shared.settings import Settings
from aoe2analytics.studies.duration import research


class ResearchTest(unittest.TestCase):
    def test_export_cannot_replace_the_source_dataset(self) -> None:
        matches = pd.DataFrame(
            {
                "match_id": [1],
                "map": ["Arabia"],
                "elo": [900],
                "p1_civ": ["Britons"],
                "p2_civ": ["Goths"],
                "duration": [60],
            }
        )
        queries = Path(__file__).resolve().parents[2] / "sql/duration"
        with TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "overall.csv"
            matches.to_csv(source, index=False)
            original = source.read_bytes()
            with self.assertRaisesRegex(ValueError, "overwrite the source"):
                research.run(source, queries, root, Settings())
            self.assertEqual(source.read_bytes(), original)

    def test_verified_export_preserves_source_and_stops_on_sql_mismatch(
        self,
    ) -> None:
        matches = pd.DataFrame(
            {
                "match_id": [1, 2, 3],
                "map": ["Arabia", "Arena", "Arena"],
                "elo": [900, 1200, 1600],
                "p1_civ": ["Britons"] * 3,
                "p2_civ": ["Goths"] * 3,
                "duration": [60, 120, 0],
            }
        )
        queries = Path(__file__).resolve().parents[2] / "sql/duration"
        with TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "matches.csv"
            matches.to_csv(source, index=False)
            original = source.read_bytes()
            output = root / "results"
            report = root / "summaries/duration.md"
            research.run(
                source,
                queries,
                output,
                Settings(),
                figures=output / "figures",
                report=report,
            )
            manifest = json.loads((output / "run.json").read_text())
            self.assertEqual(manifest["excluded_zeros"], 1)
            self.assertEqual(source.read_bytes(), original)
            self.assertEqual(len(list(output.glob("*.csv"))), 5)
            self.assertEqual(len(list((output / "figures").glob("*.png"))), 3)
            self.assertIn(
                "../results/figures/duration.png",
                report.read_text(encoding="utf-8"),
            )
            broken = root / "queries"
            copytree(queries, broken)
            query = broken / "overall.sql"
            query.write_text(
                query.read_text().replace("matches,", "999 AS matches,"),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "SQL and pandas"):
                research.run(source, broken, root / "failed", Settings())
            self.assertFalse((root / "failed").exists())
