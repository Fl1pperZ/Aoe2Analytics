from collections.abc import Sequence

import pandas as pd


def prepare(
    matches: pd.DataFrame, boundaries: Sequence[float]
) -> pd.DataFrame:
    if "winner" not in matches.columns:
        raise ValueError("Missing match column: winner")
    if not matches["winner"].isin([0, 1]).all():
        raise ValueError("Winner must be 0 for player one or 1 for player two")

    groups = pd.cut(matches["elo"], bins=boundaries, right=False)
    if groups.isna().any():
        raise ValueError("Elo boundaries must cover all ratings")

    selected = matches.loc[matches["p1_civ"].ne(matches["p2_civ"]), :]
    if selected.empty:
        raise ValueError("No non-mirror matches available")

    participants = selected.assign(elo_group=groups).melt(
        id_vars=["match_id", "map", "elo", "elo_group", "winner"],
        value_vars=["p1_civ", "p2_civ"],
        var_name="slot",
        value_name="civilization",
    )
    players = participants["slot"].map({"p1_civ": 0, "p2_civ": 1})

    return participants.drop(columns=["slot", "winner"]).assign(
        won=players.eq(participants["winner"]).astype(int)
    )
