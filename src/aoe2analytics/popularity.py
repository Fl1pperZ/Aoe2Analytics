import pandas as pd


def picks(frame: pd.DataFrame) -> pd.DataFrame:
    return frame.melt(
        id_vars=["match_id", "map", "elo"],
        value_vars=["p1_civ", "p2_civ"],
        var_name="slot",
        value_name="civilization",
    )


def shares(frame: pd.DataFrame) -> pd.DataFrame:
    counts = frame["civilization"].value_counts().rename("count")

    return counts.to_frame().assign(share=counts / counts.sum())
