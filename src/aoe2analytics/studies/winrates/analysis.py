from dataclasses import dataclass

import pandas as pd

from aoe2analytics.shared.settings import Settings as ResearchSettings
from aoe2analytics.studies.winrates import metrics, outcomes, stability
from aoe2analytics.studies.winrates.settings import Settings


@dataclass(frozen=True)
class Results:
    overall: pd.DataFrame
    by_map: pd.DataFrame
    by_elo: pd.DataFrame
    by_map_and_elo: pd.DataFrame
    stability: pd.DataFrame

    def tables(self) -> dict[str, pd.DataFrame]:
        return {
            "overall": self.overall,
            "by_map": self.by_map,
            "by_elo": self.by_elo,
            "by_map_and_elo": self.by_map_and_elo,
            "stability": self.stability,
        }


def calculate(
    matches: pd.DataFrame, research: ResearchSettings, settings: Settings
) -> Results:
    participants = outcomes.prepare(matches, research.elo_boundaries)
    confidence = settings.confidence

    return Results(
        overall=metrics.summarize(participants, confidence=confidence),
        by_map=metrics.summarize(participants, ("map",), confidence),
        by_elo=metrics.summarize(participants, ("elo_group",), confidence),
        by_map_and_elo=metrics.summarize(
            participants, ("map", "elo_group"), confidence
        ),
        stability=stability.halves(participants, confidence, research.seed),
    )
