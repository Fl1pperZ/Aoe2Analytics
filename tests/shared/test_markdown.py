import re
import unittest

import pandas as pd

from aoe2analytics.shared import markdown


class MarkdownTest(unittest.TestCase):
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
