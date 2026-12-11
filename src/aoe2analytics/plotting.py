from collections.abc import Mapping
from pathlib import Path

import matplotlib as mpl
from matplotlib.figure import Figure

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


def save(figures: Mapping[str, Figure], output: Path) -> None:
    output.mkdir(parents=True, exist_ok=True)
    for name, figure in figures.items():
        figure.savefig(output / f"{name}.png", dpi=180, facecolor="white")
        figure.clear()
