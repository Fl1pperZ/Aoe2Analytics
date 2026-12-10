from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from aoe2analytics.settings import Settings


@dataclass(frozen=True)
class Ranking:
    shares: pd.Series[float]
    matches: int
    participations: int


@dataclass(frozen=True)
class MapComparison:
    shares: pd.DataFrame
    matches: pd.Series[int]
    coverage: float


@dataclass(frozen=True)
class EloPanel:
    map: str | None
    shares: pd.DataFrame
    matches: pd.Series[int]


def overall(frame: pd.DataFrame) -> Ranking:
    total = int(frame["count"].sum())
    shares = frame.head(10).iloc[::-1]["share"]

    return Ranking(shares=shares, matches=total // 2, participations=total)


def maps(
    matches: pd.DataFrame,
    overall: pd.DataFrame,
    distribution: pd.DataFrame,
) -> MapComparison:
    sizes = matches["map"].value_counts().head(5)
    grouped = distribution.loc[sizes.index]
    leaders = (
        grouped.groupby(level="map")
        .head(3)
        .index.get_level_values("civilization")
    )
    selected = overall.index[:5].union(leaders, sort=False)
    names = overall.index[overall.index.isin(selected)]
    shares = (
        grouped["share"]
        .unstack("map")
        .reindex(index=names, columns=sizes.index)
        .fillna(0)
    )

    return MapComparison(
        shares=shares,
        matches=sizes,
        coverage=float(sizes.sum() / len(matches)),
    )


def elo(
    overall: pd.DataFrame,
    grouped: pd.DataFrame,
    main_map_distribution: pd.DataFrame,
    main_map: str,
    settings: Settings,
) -> tuple[EloPanel, EloPanel]:
    high = grouped.loc[grouped.index.get_level_values("elo_group").max()]
    selected = overall.index[:3].union(high.index[:2], sort=False)
    names = overall.index[overall.index.isin(selected)]
    intervals = pd.IntervalIndex.from_breaks(
        settings.elo_boundaries, closed="left"
    )
    return (
        _panel(grouped, names, intervals),
        _panel(main_map_distribution, names, intervals, map=main_map),
    )


def _panel(
    frame: pd.DataFrame,
    names: pd.Index,
    intervals: pd.IntervalIndex,
    map: str | None = None,
) -> EloPanel:
    shares = (
        frame["share"]
        .unstack("elo_group")
        .reindex(index=names, columns=intervals)
    )
    sizes = frame["count"].groupby(level="elo_group", observed=True).sum()
    counts = sizes.reindex(intervals, fill_value=0) // 2
    shares = shares.fillna(0).where(counts.gt(0), axis="columns")

    return EloPanel(map=map, shares=shares, matches=counts)
