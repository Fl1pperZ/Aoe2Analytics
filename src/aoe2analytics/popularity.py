import pandas as pd


def picks(frame: pd.DataFrame) -> pd.DataFrame:
    return frame.melt(
        id_vars=["match_id", "map", "elo"],
        value_vars=["p1_civ", "p2_civ"],
        var_name="slot",
        value_name="civilization",
    )
