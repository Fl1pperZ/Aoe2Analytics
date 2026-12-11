import pandas as pd

from aoe2analytics.studies.winrates import metrics


def halves(
    participants: pd.DataFrame, confidence: float, seed: int
) -> pd.DataFrame:
    identifiers = participants["match_id"].drop_duplicates()
    if len(identifiers) < 2:
        raise ValueError("Stability requires at least two non-mirror matches")

    shuffled = identifiers.sample(frac=1, random_state=seed)
    midpoint = len(shuffled) // 2
    tables: list[pd.DataFrame] = []

    for name, selected in (
        ("A", shuffled.iloc[:midpoint]),
        ("B", shuffled.iloc[midpoint:]),
    ):
        sample = participants.loc[participants["match_id"].isin(selected), :]
        for scope, groups in (
            ("overall", ()),
            ("map", ("map",)),
            ("elo", ("elo_group",)),
        ):
            result = metrics.summarize(
                sample, groups, confidence
            ).reset_index()
            if groups:
                result = result.rename(columns={groups[0]: "group"})
                result["group"] = result["group"].astype(str)
            else:
                result["group"] = "all"
            tables.append(result.assign(sample=name, scope=scope))

    combined: pd.DataFrame = pd.concat(tables, ignore_index=True)
    return combined.set_index(["sample", "scope", "group", "civilization"])
