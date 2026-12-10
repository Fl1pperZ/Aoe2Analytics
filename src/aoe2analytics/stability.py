import pandas as pd

from aoe2analytics import popularity
from aoe2analytics.settings import Settings


def halves(frame: pd.DataFrame, settings: Settings) -> pd.DataFrame:
    shuffled = frame.sample(frac=1, random_state=settings.seed)
    midpoint = len(shuffled) // 2
    samples = (shuffled.iloc[:midpoint], shuffled.iloc[midpoint:])
    results = []

    for name, sample in zip(("A", "B"), samples, strict=True):
        participants = popularity.picks(sample)
        overall = popularity.overall(participants).reset_index()
        overall = overall.assign(scope="overall", group="all")
        groups = popularity.by_elo(
            participants, settings.elo_boundaries
        ).reset_index()
        groups = groups.rename(columns={"elo_group": "group"})
        groups = groups.assign(scope="elo", group=groups["group"].astype(str))
        maps = popularity.by_map(participants).reset_index()
        maps = maps.rename(columns={"map": "group"}).assign(scope="map")
        result = pd.concat([overall, groups, maps], ignore_index=True)
        result["sample"] = name
        result["matches"] = (
            result.groupby(["scope", "group"])["count"].transform("sum") // 2
        )
        result["rank"] = (
            result.groupby(["scope", "group"])["count"]
            .rank(method="min", ascending=False)
            .astype(int)
        )
        results.append(result)

    return pd.concat(results, ignore_index=True)
