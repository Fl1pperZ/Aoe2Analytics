from pathlib import Path

import matplotlib as mpl

from aoe2analytics.shared import plotting
from aoe2analytics.studies.popularity.comparison import Views
from aoe2analytics.studies.popularity.visualization import elo, maps, overall


def save(
    views: Views,
    output: Path,
) -> None:
    with mpl.rc_context(plotting.STYLE):
        figures = {
            "popularity": overall.plot(views.overall),
            "popularity_by_map": maps.plot(views.maps),
            "popularity_by_elo": elo.plot(views.elo),
        }

        plotting.save(figures, output)
