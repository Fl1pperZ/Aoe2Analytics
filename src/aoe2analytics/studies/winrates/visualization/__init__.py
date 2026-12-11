from pathlib import Path

import matplotlib as mpl

from aoe2analytics.shared import plotting
from aoe2analytics.studies.winrates.comparison import Views
from aoe2analytics.studies.winrates.settings import Settings
from aoe2analytics.studies.winrates.visualization import forest


def save(
    data: Views,
    settings: Settings,
    output: Path,
) -> None:
    panels = {
        "winrates": (
            (data.overall,),
            "Винрейты наиболее распространённых цивилизаций",
        ),
        "winrates_by_map": (
            data.maps,
            "Винрейты на крупнейших картах",
        ),
        "winrates_by_elo": (
            data.elo,
            "Винрейты по среднему Elo матча",
        ),
        "winrates_main_map_by_elo": (
            data.main_map_elo,
            f"Винрейты по Elo · только {data.main_map}",
        ),
    }

    with mpl.rc_context(plotting.STYLE):
        figures = {
            name: forest.plot(
                selected, title, settings.confidence, settings.minimum_matches
            )
            for name, (selected, title) in panels.items()
        }
        plotting.save(figures, output)
