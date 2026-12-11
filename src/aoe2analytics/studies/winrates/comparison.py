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
    distribution: pd.DataFrame
    map_sizes: pd.Series[int]
    elo_sizes: pd.Series[int]
    stability: pd.DataFrame


def prepare(
    results: Results, settings: Settings, boundaries: Sequence[float]
) -> Views:
    counts = results.by_map.groupby(level="map")["matches"].sum()
    sizes = (counts // 2).astype(int).sort_index()
    sizes = sizes.sort_values(ascending=False, kind="stable")
    selected = str(sizes.index[0])
    maps_table = sizes.head(settings.top_maps)
    ranking = results.overall.sort_values(
        ["matches", "civilization"], ascending=[False, True]
    )
    halves = results.stability
    scopes = halves.index.get_level_values("scope")
    names = halves.index.get_level_values("civilization")
    counts = results.by_elo.groupby(level="elo_group", observed=True)[
        "matches"
    ].sum()
    return Views(
        overall=overall(results, settings),
        maps=maps(results, settings, maps_table),
        elo=elo(results, settings, boundaries),
        main_map_elo=elo(results, settings, boundaries, selected),
        main_map=selected,
        distribution=ranking,
        map_sizes=maps_table,
        elo_sizes=(counts // 2).astype(int),
        stability=halves.loc[
            (scopes == "overall")
            & names.isin(ranking.head(settings.focus_civilizations).index),
            :,
        ],
    )


def overall(results: Results, settings: Settings) -> Panel:
    names = _leaders(results.overall, settings.top_civilizations)
    selected = results.overall.reindex(names).sort_values(
        "win_rate", ascending=False, kind="stable"
    )
    return _panel(selected, selected.index, None, settings.minimum_matches)


def maps(
    results: Results, settings: Settings, sizes: pd.Series[int]
) -> tuple[Panel, ...]:
    names = _leaders(results.overall, settings.focus_civilizations)
    groups = results.by_map.index.get_level_values("map")

    return tuple(
        _panel(
            results.by_map.loc[groups == name, :].droplevel("map"),
            names,
            name,
            settings.minimum_matches,
        )
        for name in sizes.index.astype(str).tolist()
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
