from __future__ import annotations

from collections.abc import Sequence
from math import ceil, isinf

import pandas as pd
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator, PercentFormatter

from aoe2analytics.studies.winrates.comparison import Panel


def plot(
    panels: Sequence[Panel], title: str, confidence: float, minimum: int
) -> Figure:
    columns = min(len(panels), 2)
    rows = ceil(len(panels) / columns)
    width = 9 if columns == 1 else 6 * columns
    height = 7 if columns == 1 else 5.2 * rows
    figure = Figure(figsize=(width, height), layout="constrained")
    figure.suptitle(title, fontsize=19)
    limits = _limits(panels)

    for position, panel in enumerate(panels, start=1):
        axis = figure.add_subplot(rows, columns, position)
        _panel(axis, panel, confidence, minimum)
        axis.set_xlim(*limits)

    return figure


def _panel(axis: Axes, panel: Panel, confidence: float, minimum: int) -> None:
    axis.set_title(_label(panel.group), fontsize=12, pad=15)
    axis.set_xlabel(
        f"Доля побед · {confidence:.0%} ДИ Уилсона · n ≥ {minimum}",
        fontsize=10,
        labelpad=12,
    )
    axis.xaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
    axis.xaxis.set_major_locator(MaxNLocator(nbins=5, steps=[1, 2, 5, 10]))
    axis.axvline(0.5, color="#AAB5BD", linestyle="--", linewidth=1)
    axis.grid(axis="x")
    axis.set_axisbelow(True)

    if panel.table.empty:
        axis.text(
            0.5,
            0.5,
            "Недостаточно наблюдений",
            ha="center",
            transform=axis.transAxes,
            color="#52616B",
        )
        axis.set_yticks([])
        return

    table = panel.table
    rates = table["win_rate"].to_numpy(dtype=float)
    lower = table["lower"].to_numpy(dtype=float)
    upper = table["upper"].to_numpy(dtype=float)
    labels = [
        f"{name} · n={count:,}".replace(",", " ")
        for name, count in zip(
            table.index.astype(str).tolist(),
            table["matches"].to_numpy(dtype=int),
            strict=True,
        )
    ]
    positions = range(len(table))
    axis.errorbar(
        rates,
        positions,
        xerr=[rates - lower, upper - rates],
        fmt="o",
        color="#28658C",
        capsize=3,
        markersize=5,
        elinewidth=1.5,
    )
    axis.set_yticks(positions, labels=labels, fontsize=10)
    axis.invert_yaxis()
    axis.margins(y=0.12)


def _limits(panels: Sequence[Panel]) -> tuple[float, float]:
    populated = [panel.table for panel in panels if not panel.table.empty]
    if not populated:
        return 0.35, 0.65
    values = pd.concat(populated)
    return (
        max(0, min(0.5, float(values["lower"].min())) - 0.03),
        min(1, max(0.5, float(values["upper"].max())) + 0.03),
    )


def _label(group: str | pd.Interval[float] | None) -> str:
    if group is None:
        return "Все карты и группы Elo"
    if isinstance(group, str):
        return group
    if isinf(group.right):
        return f"Elo ≥ {group.left:g}"
    return f"Elo {group.left:g}–<{group.right:g}"
