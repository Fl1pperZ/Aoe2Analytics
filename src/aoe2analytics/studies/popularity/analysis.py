from dataclasses import dataclass

import pandas as pd

from aoe2analytics.shared.settings import Settings
from aoe2analytics.studies.popularity import metrics, stability


@dataclass(frozen=True)
class Results:
    overall: pd.DataFrame
    by_map: pd.DataFrame
    by_elo: pd.DataFrame
    by_elo_main_map: pd.DataFrame
    stability: pd.DataFrame
    main_map: str

    def tables(self) -> dict[str, pd.DataFrame]:
        return {
            "popularity": self.overall,
            "popularity_by_map": self.by_map,
            "popularity_by_elo": self.by_elo,
            "popularity_by_elo_main_map": self.by_elo_main_map,
            "stability": self.stability,
        }


def calculate(matches: pd.DataFrame, settings: Settings) -> Results:
    participants = metrics.picks(matches)
    sizes = matches["map"].value_counts().sort_index()
    main_map = str(sizes.sort_values(ascending=False, kind="stable").index[0])
    selected = participants.loc[participants["map"].eq(main_map), :]

    return Results(
        overall=metrics.overall(participants),
        by_map=metrics.by_map(participants),
        by_elo=metrics.by_elo(participants, settings.elo_boundaries),
        by_elo_main_map=metrics.by_elo(selected, settings.elo_boundaries),
        stability=stability.halves(matches, settings).set_index(
            ["sample", "scope", "group", "civilization"]
        ),
        main_map=main_map,
    )
