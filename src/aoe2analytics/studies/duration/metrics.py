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


def halves(matches: pd.DataFrame, seed: int) -> pd.DataFrame:
    shuffled = matches.sample(frac=1, random_state=seed)
    midpoint = len(shuffled) // 2
    samples = ["A"] * midpoint + ["B"] * (len(shuffled) - midpoint)
    return summarize(
        shuffled.assign(sample=samples), ("sample", "map", "elo_group")
    )
