from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from aoe2analytics.shared.settings import Settings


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
    map_name: str | None
    shares: pd.DataFrame
    matches: pd.Series[int]


def overall(frame: pd.DataFrame) -> Ranking:
    total = int(frame["count"].sum())
    shares: pd.Series[float] = frame.head(10)["share"].iloc[::-1].astype(float)

    return Ranking(shares=shares, matches=total // 2, participations=total)


def maps(
    matches: pd.DataFrame,
    ranking: pd.DataFrame,
    distribution: pd.DataFrame,
) -> MapComparison:
    sizes: pd.Series[int] = matches["map"].value_counts().head(5).astype(int)
    grouped = distribution.loc[sizes.index, :]
    leaders = (
        grouped.groupby(level="map")
        .head(3)
        .index.get_level_values("civilization")
    )
    selected = ranking.index[:5].union(leaders, sort=False)
    names = ranking.index[ranking.index.isin(selected)]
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
    ranking: pd.DataFrame,
    grouped: pd.DataFrame,
    main_map_distribution: pd.DataFrame,
    main_map: str,
    settings: Settings,
) -> tuple[EloPanel, EloPanel]:
    groups = grouped.index.get_level_values("elo_group")
    high = grouped.loc[groups == groups.max(), :].droplevel("elo_group")
    selected = ranking.index[:3].union(high.index[:2], sort=False)
    names = ranking.index[ranking.index.isin(selected)]
    intervals = pd.IntervalIndex.from_breaks(
        settings.elo_boundaries, closed="left"
    )
    return (
        _panel(grouped, names, intervals),
        _panel(main_map_distribution, names, intervals, map_name=main_map),
    )


def _panel(
    frame: pd.DataFrame,
    names: pd.Index,
    intervals: pd.IntervalIndex,
    map_name: str | None = None,
) -> EloPanel:
    shares = (
        frame["share"]
        .unstack("elo_group")
        .reindex(index=names, columns=intervals)
    )
    sizes = frame.groupby(level="elo_group", observed=True)["count"].sum()
    counts: pd.Series[int] = (
        sizes.reindex(intervals, fill_value=0) // 2
    ).astype(int)
    shares = shares.fillna(0).where(counts.gt(0), axis="columns")

    return EloPanel(map_name=map_name, shares=shares, matches=counts)
