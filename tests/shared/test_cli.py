import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd


class CliTest(unittest.TestCase):
    def test_authored_conclusions_are_protected_from_publication(self) -> None:
        reports = Path(__file__).resolve().parents[2] / "reports"
        with TemporaryDirectory() as directory:
            missing = Path(directory) / "missing.csv"
            result = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "aoe2analytics",
                    "--data",
                    str(missing),
                    "--summaries",
                    str(reports),
                ],
                capture_output=True,
                text=True,
                timeout=30,
                check=False,
            )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("overwrite authored conclusions", result.stderr)

    def test_default_run_refreshes_all_summaries_and_publication_links(
        self,
    ) -> None:
        matches = pd.DataFrame(
            [
                [1, "Arabia", 900, "Alpha|Beta", "Britons", 0],
                [2, "Arabia", 1200, "Alpha|Beta", "Goths", 1],
                [3, "Arena", 1600, "Britons", "Goths", 0],
            ],
            columns=["match_id", "map", "elo", "p1_civ", "p2_civ", "winner"],
        )
        matches = matches.assign(duration=[60, 120, 180])
        with TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "matches.csv"
            matches.to_csv(source, index=False)
            subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "aoe2analytics",
                    "--data",
                    str(source),
                    "--output",
                    str(root / "results"),
                    "--figures",
                    str(root / "figures"),
                    "--summaries",
                    str(root / "summaries"),
                ],
                check=True,
                capture_output=True,
                timeout=30,
            )
            for question in ("popularity", "winrates", "duration"):
                with self.subTest(question=question):
                    local = root / "results" / question / "summary.md"
                    published = root / "summaries" / f"{question}.md"
                    self.assertTrue(local.exists())
                    content = published.read_text(encoding="utf-8")
                    self.assertIn(f"../figures/{question}.png", content)
                    if question != "duration":
                        self.assertIn("Alpha\\|Beta", content)
