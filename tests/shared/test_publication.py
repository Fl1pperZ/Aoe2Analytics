import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from aoe2analytics.shared import publication


class PublicationTest(unittest.TestCase):
    def test_failed_replacement_restores_previous_files(self) -> None:
        replace = os.replace

        def fail(staged: Path, target: Path) -> None:
            if (
                staged.name.startswith(".aoe2-new-")
                and target.name == "second.csv"
            ):
                raise OSError("Replacement failed")
            replace(staged, target)

        with TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.csv"
            source.write_text("new", encoding="utf-8")
            copy = root / "copy.csv"
            copy.write_text("new", encoding="utf-8")
            first = root / "first.csv"
            second = root / "second.csv"
            first.write_text("previous", encoding="utf-8")

            with (
                patch("aoe2analytics.shared.publication.os.replace", new=fail),
                self.assertRaises(OSError),
            ):
                publication.save({source: first, copy: second})

            self.assertEqual(first.read_text(encoding="utf-8"), "previous")
            self.assertFalse(second.exists())
