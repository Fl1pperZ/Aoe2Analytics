from collections.abc import Sequence

import pandas as pd


def summarize(
    matches: pd.DataFrame, groups: Sequence[str] = ()
) -> pd.DataFrame:
    frame = matches if groups else matches.assign(sample="all")
    grouped = frame.groupby(list(groups) or ["sample"], observed=True)
    durations = grouped["minutes"]
    result = grouped.agg(
        matches=("minutes", "size"),
        mean_minutes=("minutes", "mean"),
        median_minutes=("minutes", "median"),
    )
    return result.assign(
        q25_minutes=durations.quantile(0.25),
        q75_minutes=durations.quantile(0.75),
    )
