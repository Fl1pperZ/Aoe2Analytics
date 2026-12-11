import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from aoe2analytics.shared import dataset


class DatasetTest(unittest.TestCase):
    def test_invalid_matches_are_rejected_before_analysis(self) -> None:
        valid = pd.DataFrame(
            [[1, "Arabia", 900, "Franks", "Britons"]],
            columns=["match_id", "map", "elo", "p1_civ", "p2_civ"],
        )
        cases = [
            valid.iloc[:0],
            valid.drop(columns="p2_civ"),
            valid.assign(match_id=None),
            pd.concat([valid, valid]),
            valid.assign(elo="invalid"),
            valid.assign(map=None),
        ]

        with TemporaryDirectory() as directory:
            path = Path(directory) / "matches.csv"
            for frame in cases:
                with self.subTest(frame=frame.to_dict()):
                    frame.to_csv(path, index=False)
                    with self.assertRaises(ValueError):
                        dataset.load(path)

    def test_additional_columns_are_preserved(self) -> None:
        frame = pd.DataFrame(
            [[1, "Arabia", 900, "Franks", "Britons", "extra"]],
            columns=["match_id", "map", "elo", "p1_civ", "p2_civ", "note"],
        )
        with TemporaryDirectory() as directory:
            path = Path(directory) / "matches.csv"
            frame.to_csv(path, index=False)
            actual = dataset.load(path)

        pd.testing.assert_frame_equal(actual, frame)
