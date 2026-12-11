from pathlib import Path

import matplotlib as mpl

from aoe2analytics.shared import plotting
from aoe2analytics.studies.popularity.comparison import (
    EloPanel,
    MapComparison,
    Ranking,
)
from aoe2analytics.studies.popularity.visualization import elo, maps, overall


def save(
    ranking: Ranking,
    map_comparison: MapComparison,
    elo_comparison: tuple[EloPanel, EloPanel],
    output: Path,
) -> None:
    with mpl.rc_context(plotting.STYLE):
        figures = {
            "popularity": overall.plot(ranking),
            "popularity_by_map": maps.plot(map_comparison),
            "popularity_by_elo": elo.plot(elo_comparison),
        }

        plotting.save(figures, output)
