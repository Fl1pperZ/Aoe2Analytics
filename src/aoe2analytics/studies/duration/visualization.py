from __future__ import annotations

from math import isinf
from pathlib import Path

import matplotlib as mpl
import pandas as pd
from matplotlib.axes import Axes
from matplotlib.figure import Figure

from aoe2analytics.shared import markdown, plotting
from aoe2analytics.studies.duration.comparison import Views


def save(views: Views, output: Path) -> None:
    with mpl.rc_context(plotting.STYLE):
        plotting.save(
            {
                "duration": _chart(views.maps, "Длительность по картам"),
                "duration_by_elo": _chart(views.elo, "Длительность по Elo"),
                "duration_by_map_and_elo": _joint(views),
            },
            output,
        )


def _chart(table: pd.DataFrame, title: str) -> Figure:
    figure = Figure(figsize=(9, 4.5), layout="constrained")
    axis = figure.subplots()
    axis.set_title(title, fontsize=18, pad=20)
    _panel(axis, table)
    return figure


def _joint(views: Views) -> Figure:
    count = len(views.maps)
    figure = Figure(figsize=(9, 2.4 * count), layout="constrained")
    figure.suptitle("Длительность по карте и Elo", fontsize=18)
    for position, name in enumerate(views.maps.index, start=1):
        axis = figure.add_subplot(count, 1, position)
        groups = views.map_and_elo.index.get_level_values("map")
        table = views.map_and_elo.loc[groups == name, :].droplevel("map")
        axis.set_title(str(name), loc="left", fontsize=12)
        _panel(axis, table)
        axis.set_xlim(0, float(views.map_and_elo["q75_minutes"].max()) * 1.08)
    return figure


def _panel(axis: Axes, table: pd.DataFrame) -> None:
    median = table["median_minutes"].to_numpy(dtype=float)
    lower = table["q25_minutes"].to_numpy(dtype=float)
    upper = table["q75_minutes"].to_numpy(dtype=float)
    positions = range(len(table))
    axis.errorbar(
        median,
        positions,
        xerr=[median - lower, upper - median],
        fmt="o",
        color="#28658C",
        capsize=3,
        markersize=5,
    )
    labels = [
        f"{_label(name)} · n={markdown.integer(int(size))}"
        for name, size in zip(table.index, table["matches"], strict=True)
    ]
    axis.set_yticks(positions, labels=labels)
    axis.invert_yaxis()
    axis.set_xlim(left=0)
    axis.set_xlabel("Минуты по duration · медиана и 25–75-й процентили")
    axis.grid(axis="x")
    axis.set_axisbelow(True)
    axis.margins(y=0.25)


def _label(group: str | pd.Interval[float]) -> str:
    if isinstance(group, pd.Interval):
        if isinf(group.right):
            return f"Elo ≥ {group.left:g}"
        return f"Elo {group.left:g}–<{group.right:g}"
    return group
