from __future__ import annotations

import pandas as pd


def picks(frame: pd.DataFrame) -> pd.DataFrame:
    return frame.melt(
        id_vars=["match_id", "map", "elo"],
        value_vars=["p1_civ", "p2_civ"],
        var_name="slot",
        value_name="civilization",
    )


def overall(frame: pd.DataFrame) -> pd.DataFrame:
    counts = frame["civilization"].value_counts()

    return _distribution(counts, int(counts.sum()))


def by_map(frame: pd.DataFrame) -> pd.DataFrame:
    counts = frame.groupby("map")["civilization"].value_counts()
    totals = counts.groupby(level="map").transform("sum")

    return _distribution(counts, totals)


def _distribution(
    counts: pd.Series[int],
    totals: int | pd.Series[int],
) -> pd.DataFrame:
    return counts.rename("count").to_frame().assign(share=counts / totals)
