import re
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from aoe2analytics.shared import markdown


class MarkdownTest(unittest.TestCase):
    def test_link_preserves_readable_heading_anchor(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            link = markdown.link(
                "Запуск",
                root / "README.md",
                root / "reports/summary.md",
                anchor="запуск",
            )

        self.assertEqual(link, "[Запуск](../README.md#запуск)")

    def test_figure_uses_plain_relative_url_with_escaped_path(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            image = markdown.figure(
                "winrates", root / "figure files", root / "summaries/report.md"
            )
        self.assertEqual(image, "![winrates](../figure%20files/winrates.png)")

    def test_table_keeps_aligned_borders_and_solid_separator(self) -> None:
        frame = pd.DataFrame({"Цивилизация": ["A|B"], "Матчи": [2]})
        lines = markdown.table(frame).splitlines()

        self.assertRegex(lines[1], r"^\|[-|]+\|$")
        self.assertIn("A\\|B", lines[2])
        borders = [
            [match.start() for match in re.finditer(r"(?<!\\)\|", line)]
            for line in lines
        ]
        self.assertEqual(borders[0], borders[1])
        self.assertEqual(borders[0], borders[2])
