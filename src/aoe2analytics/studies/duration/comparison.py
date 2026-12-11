from dataclasses import dataclass

import pandas as pd

from aoe2analytics.studies.duration.analysis import Results
from aoe2analytics.studies.duration.settings import Settings


@dataclass(frozen=True)
class Views:
    maps: pd.DataFrame
    elo: pd.DataFrame
    map_and_elo: pd.DataFrame
    stability: pd.DataFrame


def prepare(results: Results, settings: Settings) -> Views:
    maps = (
        results.by_map.sort_index()
        .sort_values("matches", ascending=False, kind="stable")
        .head(settings.top_maps)
    )
    names = maps.index
    joint = results.by_map_and_elo
    halves = results.stability
    return Views(
        maps=maps,
        elo=results.by_elo,
        map_and_elo=joint.loc[
            joint.index.get_level_values("map").isin(names), :
        ],
        stability=halves.loc[
            halves.index.get_level_values("map").isin(names), :
        ],
    )
