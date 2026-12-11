from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

import pandas as pd

from aoe2analytics.studies.winrates.analysis import Results
from aoe2analytics.studies.winrates.settings import Settings


@dataclass(frozen=True)
class Panel:
    group: str | pd.Interval[float] | None
    table: pd.DataFrame


@dataclass(frozen=True)
class Views:
    overall: Panel
    maps: tuple[Panel, ...]
    elo: tuple[Panel, ...]
    main_map_elo: tuple[Panel, ...]
    main_map: str


def prepare(
    results: Results, settings: Settings, boundaries: Sequence[float]
) -> Views:
    selected = main_map(results.by_map)
    return Views(
        overall=overall(results, settings),
        maps=maps(results, settings),
        elo=elo(results, settings, boundaries),
        main_map_elo=elo(results, settings, boundaries, selected),
        main_map=selected,
    )


def overall(results: Results, settings: Settings) -> Panel:
    names = _leaders(results.overall, settings.top_civilizations)
    selected = results.overall.reindex(names).sort_values(
        "win_rate", ascending=False, kind="stable"
    )
    return _panel(selected, selected.index, None, settings.minimum_matches)


def maps(results: Results, settings: Settings) -> tuple[Panel, ...]:
    sizes = results.by_map.groupby(level="map")["matches"].sum()
    sizes = sizes.sort_index().sort_values(ascending=False, kind="stable")
    names = _leaders(results.overall, settings.focus_civilizations)
    groups = results.by_map.index.get_level_values("map")

    return tuple(
        _panel(
            results.by_map.loc[groups == name, :].droplevel("map"),
            names,
            name,
            settings.minimum_matches,
        )
        for name in sizes.head(settings.top_maps).index.astype(str).tolist()
    )


def elo(
    results: Results,
    settings: Settings,
    boundaries: Sequence[float],
    map_name: str | None = None,
) -> tuple[Panel, ...]:
    distribution = results.by_elo
    if map_name is not None:
        map_names = results.by_map_and_elo.index.get_level_values("map")
        distribution = results.by_map_and_elo.loc[
            map_names == map_name, :
        ].droplevel("map")
    names = _leaders(results.overall, settings.focus_civilizations)
    groups = distribution.index.get_level_values("elo_group")

    return tuple(
        _panel(
            distribution.loc[groups == interval, :].droplevel("elo_group"),
            names,
            interval,
            settings.minimum_matches,
        )
        for interval in pd.IntervalIndex.from_breaks(boundaries, closed="left")
    )


def main_map(distribution: pd.DataFrame) -> str:
    sizes = distribution.groupby(level="map")["matches"].sum()
    return str(
        sizes.sort_index().sort_values(ascending=False, kind="stable").index[0]
    )


def _leaders(frame: pd.DataFrame, limit: int) -> pd.Index:
    return (
        frame.sort_values(["matches", "civilization"], ascending=[False, True])
        .head(limit)
        .index
    )


def _panel(
    frame: pd.DataFrame,
    names: pd.Index,
    group: str | pd.Interval[float] | None,
    minimum: int,
) -> Panel:
    selected = frame.reindex(names)
    return Panel(group, selected.loc[selected["matches"].ge(minimum), :])
