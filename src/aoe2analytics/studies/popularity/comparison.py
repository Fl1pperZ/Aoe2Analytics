from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

import pandas as pd

from aoe2analytics.studies.popularity.analysis import Results
from aoe2analytics.studies.popularity.settings import Settings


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
    focus_civilizations: int


@dataclass(frozen=True)
class EloPanel:
    map_name: str | None
    shares: pd.DataFrame
    matches: pd.Series[int]


@dataclass(frozen=True)
class Views:
    overall: Ranking
    maps: MapComparison
    elo: tuple[EloPanel, EloPanel]
    distribution: pd.DataFrame
    stability: pd.DataFrame


def prepare(
    results: Results,
    settings: Settings,
    boundaries: Sequence[float],
) -> Views:
    sizes: pd.Series[int] = (
        results.by_map.groupby(level="map")["count"]
        .sum()
        .floordiv(2)
        .astype(int)
    )
    sizes = sizes.sort_index().sort_values(ascending=False, kind="stable")
    distribution = results.overall.head(settings.top_civilizations)
    halves = results.stability
    groups = halves.index.get_level_values("scope")
    names = halves.index.get_level_values("civilization")
    return Views(
        overall=overall(results.overall, settings.top_civilizations),
        maps=maps(sizes, results.overall, results.by_map, settings),
        elo=elo(
            results.overall,
            results.by_elo,
            results.by_elo_main_map,
            results.main_map,
            boundaries,
            settings,
        ),
        distribution=distribution,
        stability=halves.loc[
            (groups == "overall")
            & names.isin(
                results.overall.head(settings.focus_civilizations).index
            ),
            :,
        ],
    )


def overall(frame: pd.DataFrame, limit: int) -> Ranking:
    total = int(frame["count"].sum())
    shares: pd.Series[float] = (
        frame.head(limit)["share"].iloc[::-1].astype(float)
    )

    return Ranking(shares=shares, matches=total // 2, participations=total)


def maps(
    sizes: pd.Series[int],
    ranking: pd.DataFrame,
    distribution: pd.DataFrame,
    settings: Settings,
) -> MapComparison:
    sizes = sizes.head(settings.top_maps)
    grouped = distribution.loc[sizes.index, :]
    leaders = (
        grouped.groupby(level="map")
        .head(settings.map_leaders)
        .index.get_level_values("civilization")
    )
    selected = ranking.head(settings.focus_civilizations).index.union(
        leaders, sort=False
    )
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
        coverage=float(sizes.sum() / (ranking["count"].sum() / 2)),
        focus_civilizations=settings.focus_civilizations,
    )


def elo(
    ranking: pd.DataFrame,
    grouped: pd.DataFrame,
    main_map_distribution: pd.DataFrame,
    main_map: str,
    boundaries: Sequence[float],
    settings: Settings,
) -> tuple[EloPanel, EloPanel]:
    groups = grouped.index.get_level_values("elo_group")
    high = grouped.loc[groups == groups.max(), :].droplevel("elo_group")
    selected = ranking.head(settings.elo_leaders).index.union(
        high.head(settings.high_elo_leaders).index, sort=False
    )
    names = ranking.index[ranking.index.isin(selected)]
    intervals = pd.IntervalIndex.from_breaks(boundaries, closed="left")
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
