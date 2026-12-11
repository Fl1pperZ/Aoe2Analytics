from pathlib import Path

import pandas as pd


def load(path: Path) -> pd.DataFrame:
    frame = pd.read_csv(path)
    columns = ["match_id", "map", "elo", "p1_civ", "p2_civ"]
    missing = set(columns).difference(frame.columns)

    if missing:
        names = ", ".join(sorted(missing))
        raise ValueError(f"Missing match columns: {names}")
    if frame.empty:
        raise ValueError("Match dataset is empty")
    if frame[columns].isna().any().any():
        raise ValueError("Match columns must not contain missing values")
    if not pd.api.types.is_integer_dtype(frame["match_id"]):
        raise ValueError("Match IDs must be integers")
    if frame["match_id"].duplicated().any():
        raise ValueError("Match IDs must be unique")
    if not pd.api.types.is_numeric_dtype(frame["elo"]):
        raise ValueError("Elo must contain numeric ratings")
    if frame["elo"].isin([float("inf"), float("-inf")]).any():
        raise ValueError("Elo ratings must be finite")

    return frame
