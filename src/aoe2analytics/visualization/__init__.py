from pathlib import Path

import matplotlib as mpl

from aoe2analytics.comparison import EloPanel, MapComparison, Ranking
from aoe2analytics.visualization import elo, maps, overall

STYLE = mpl.RcParams(
    {
        "font.family": "DejaVu Sans",
        "font.size": 11,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.spines.bottom": False,
        "axes.labelcolor": "#52616B",
        "text.color": "#233440",
        "xtick.color": "#52616B",
        "ytick.color": "#233440",
        "xtick.major.size": 0,
        "ytick.major.size": 0,
        "grid.color": "#E7ECEF",
    }
)


def save(
    ranking: Ranking,
    map_comparison: MapComparison,
    elo_comparison: tuple[EloPanel, EloPanel],
    output: Path,
) -> None:
    output.mkdir(parents=True, exist_ok=True)

    with mpl.rc_context(STYLE):
        figures = {
            "popularity": overall.plot(ranking),
            "popularity_by_map": maps.plot(map_comparison),
            "popularity_by_elo": elo.plot(elo_comparison),
        }

        for name, figure in figures.items():
            figure.savefig(output / f"{name}.png", dpi=180, facecolor="white")
            figure.clear()
