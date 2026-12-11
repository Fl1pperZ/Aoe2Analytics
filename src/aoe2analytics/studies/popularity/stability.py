import pandas as pd

from aoe2analytics.shared.settings import Settings
from aoe2analytics.studies.popularity import metrics


def halves(frame: pd.DataFrame, settings: Settings) -> pd.DataFrame:
    shuffled = frame.sample(frac=1, random_state=settings.seed)
    midpoint = len(shuffled) // 2
    first = _sample(shuffled.iloc[:midpoint], "A", settings)
    second = _sample(shuffled.iloc[midpoint:], "B", settings)

    return pd.concat([first, second], ignore_index=True)


def _sample(
    matches: pd.DataFrame, name: str, settings: Settings
) -> pd.DataFrame:
    participants = metrics.picks(matches)
    tables = _tables(participants, settings)
    result = pd.concat(tables, ignore_index=True)
    groups = result.groupby(["scope", "group"])["count"]

    result["sample"] = name
    result["matches"] = groups.transform("sum") // 2
    result["rank"] = groups.rank(method="min", ascending=False).astype(int)

    return result


def _tables(
    participants: pd.DataFrame, settings: Settings
) -> list[pd.DataFrame]:
    overall = metrics.overall(participants).reset_index()
    overall = overall.assign(scope="overall", group="all")

    groups = metrics.by_elo(
        participants, settings.elo_boundaries
    ).reset_index()
    groups = groups.rename(columns={"elo_group": "group"})
    groups = groups.assign(scope="elo", group=groups["group"].astype(str))

    maps = metrics.by_map(participants).reset_index()
    maps = maps.rename(columns={"map": "group"}).assign(scope="map")

    return [overall, groups, maps]
