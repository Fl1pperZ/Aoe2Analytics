from dataclasses import dataclass

import pandas as pd

from aoe2analytics.shared.settings import Settings
from aoe2analytics.studies.duration import metrics, stability


@dataclass(frozen=True)
class Results:
    overall: pd.DataFrame
    by_map: pd.DataFrame
    by_elo: pd.DataFrame
    by_map_and_elo: pd.DataFrame
    stability: pd.DataFrame
    excluded_zeros: int

    def tables(self) -> dict[str, pd.DataFrame]:
        return {
            "overall": self.overall,
            "by_map": self.by_map,
            "by_elo": self.by_elo,
            "by_map_and_elo": self.by_map_and_elo,
            "stability": self.stability,
        }


def calculate(matches: pd.DataFrame, settings: Settings) -> Results:
    prepared = _prepare(matches, settings)
    return Results(
        overall=metrics.summarize(prepared),
        by_map=metrics.summarize(prepared, ("map",)),
        by_elo=metrics.summarize(prepared, ("elo_group",)),
        by_map_and_elo=metrics.summarize(prepared, ("map", "elo_group")),
        stability=stability.halves(prepared, settings.seed),
        excluded_zeros=len(matches) - len(prepared),
    )


def _prepare(matches: pd.DataFrame, settings: Settings) -> pd.DataFrame:
    if "duration" not in matches.columns:
        raise ValueError("Missing match column: duration")
    durations = matches["duration"]
    if not pd.api.types.is_numeric_dtype(durations):
        raise ValueError("Durations must contain numeric seconds")
    if (
        durations.isna().any()
        or durations.isin([float("inf"), float("-inf")]).any()
        or durations.lt(0).any()
    ):
        raise ValueError("Durations must be finite nonnegative seconds")
    intervals = pd.cut(matches["elo"], settings.elo_boundaries, right=False)
    if intervals.isna().any():
        raise ValueError("Elo boundaries must cover all ratings")
    selected = matches.loc[durations.gt(0), :]
    if selected.empty:
        raise ValueError("No matches with positive duration")
    return selected.assign(
        minutes=selected["duration"] / 60,
        elo_group=intervals.loc[selected.index],
    )
