from __future__ import annotations

from statistics import NormalDist

import pandas as pd


def wilson(
    wins: pd.Series[int], matches: pd.Series[int], confidence: float
) -> pd.DataFrame:
    if not 0 < confidence < 1:
        raise ValueError("Confidence must be between 0 and 1")
    if not matches.gt(0).all() or not wins.between(0, matches).all():
        raise ValueError(
            "Wins must be between zero and a positive match count"
        )

    quantile = NormalDist().inv_cdf((1 + confidence) / 2)
    squared = quantile**2
    rate = wins / matches
    denominator = 1 + squared / matches
    center = (rate + squared / (2 * matches)) / denominator
    margin = (
        quantile
        * ((rate * (1 - rate) + squared / (4 * matches)) / matches) ** 0.5
        / denominator
    )

    return pd.DataFrame(
        {
            "win_rate": rate,
            "lower": (center - margin).clip(0, 1).where(wins.ne(0), 0),
            "upper": (center + margin).clip(0, 1).where(wins.ne(matches), 1),
        }
    )
