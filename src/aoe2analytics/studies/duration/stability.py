import pandas as pd

from aoe2analytics.studies.duration import metrics


def halves(matches: pd.DataFrame, seed: int) -> pd.DataFrame:
    shuffled = matches.sample(frac=1, random_state=seed)
    midpoint = len(shuffled) // 2
    samples = ["A"] * midpoint + ["B"] * (len(shuffled) - midpoint)
    return metrics.summarize(
        shuffled.assign(sample=samples), ("sample", "map", "elo_group")
    )
