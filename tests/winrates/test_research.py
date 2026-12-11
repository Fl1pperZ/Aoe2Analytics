import json
import unittest
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory

import pandas as pd

from aoe2analytics.shared.settings import Settings
from aoe2analytics.studies.winrates import research
from aoe2analytics.studies.winrates.settings import Settings as WinrateSettings


class ResearchTest(unittest.TestCase):
    def test_run_saves_verified_slices_and_reproducibility_parameters(
        self,
    ) -> None:
        matches = pd.DataFrame(
            [
                [1, "Arabia", 999, "Franks", "Britons", 0],
                [2, "Arabia", 1000, "Franks", "Goths", 1],
                [3, "Arena", 1500, "Britons", "Goths", 0],
                [4, "Arena", 1600, "Goths", "Goths", 1],
            ],
            columns=["match_id", "map", "elo", "p1_civ", "p2_civ", "winner"],
        )
        queries = Path(__file__).resolve().parents[2] / "sql/winrates"
        with TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "matches.csv"
            output = root / "results"
            matches.to_csv(source, index=False)
            research.run(
                source,
                queries,
                output,
                Settings(seed=7),
                parameters=WinrateSettings(confidence=0.8, minimum_matches=1),
                figures=output / "figures",
            )
            self.assertEqual(len(list((output / "figures").glob("*.png"))), 4)
            summary = (output / "summary.md").read_text(encoding="utf-8")
            self.assertIn("Матчи без зеркал: 3", summary)
            self.assertIn("Исключённые зеркала: 1", summary)
            self.assertIn("50,00%", summary)
            self.assertIn("figures/winrates.png", summary)
            self.assertIn("Уилсона: 80%", summary)
            self.assertIn("Seed: `7`", summary)
            self.assertIn("n ≥ 1", summary)

            for name in ("overall", "by_map", "by_elo", "by_map_and_elo"):
                with self.subTest(table=name):
                    result = pd.read_csv(output / f"{name}.csv")
                    self.assertEqual(int(result["matches"].sum()), 6)
                    self.assertEqual(int(result["wins"].sum()), 3)
                    self.assertTrue(
                        result["win_rate"]
                        .between(result["lower"], result["upper"])
                        .all()
                    )

            manifest = json.loads((output / "run.json").read_text())
            self.assertEqual(manifest["non_mirror_matches"], 3)
            self.assertEqual(manifest["excluded_mirrors"], 1)
            self.assertEqual(manifest["parameters"]["confidence"], 0.8)
            self.assertEqual(len(manifest["source_sha256"]), 64)

            broken = root / "queries"
            copytree(queries, broken)
            statement = (broken / "overall.sql").read_text()
            (broken / "overall.sql").write_text(
                statement.replace("SUM(won) AS wins", "0 AS wins")
            )
            with self.assertRaisesRegex(ValueError, "SQL and pandas"):
                research.run(source, broken, root / "failed", Settings())
            self.assertFalse((root / "failed").exists())
