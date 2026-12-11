import pandas as pd


def profile(frame: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "dtype": frame.dtypes.astype(str),
            "missing": frame.isna().sum(),
            "unique": frame.nunique(),
        }
    )


def duplicates(frame: pd.DataFrame) -> int:
    return int(frame.duplicated().sum())


def ranges(frame: pd.DataFrame) -> pd.DataFrame:
    return frame.select_dtypes(include="number").agg(["min", "max"]).T
