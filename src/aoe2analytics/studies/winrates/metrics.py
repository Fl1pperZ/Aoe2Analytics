import pandas as pd

from aoe2analytics.studies.winrates.intervals import wilson


def summarize(
    participants: pd.DataFrame,
    groups: tuple[str, ...] = (),
    confidence: float = 0.95,
) -> pd.DataFrame:
    counts = participants.groupby(
        [*groups, "civilization"], observed=True, sort=True
    ).agg(wins=("won", "sum"), matches=("won", "size"))
    counts = counts.astype({"wins": int, "matches": int})
    estimates = wilson(counts["wins"], counts["matches"], confidence)

    return counts.join(estimates)
