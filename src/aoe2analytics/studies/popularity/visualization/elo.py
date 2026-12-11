from __future__ import annotations

from math import ceil, isinf

import pandas as pd
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.ticker import PercentFormatter

from aoe2analytics.studies.popularity.comparison import EloPanel

COLORS = ("#28658C", "#B16C39", "#387D70", "#82689F", "#6B7E3D")


def plot(data: tuple[EloPanel, EloPanel]) -> Figure:
    figure = Figure(figsize=(11, 5.8), layout="constrained")
    axes = figure.subplots(1, 2, sharey=True)
    figure.suptitle("Популярность и средний Elo матча", fontsize=19)
    ceiling = 0.0

    for axis, panel in zip(axes, data, strict=True):
        maximum = _panel(axis, panel)
        ceiling = max(ceiling, maximum)

    axes[0].set_ylabel("Доля участий цивилизации", labelpad=10)
    axes[0].set_ylim(0, ceil(ceiling / 2) * 2)
    handles, labels = axes[0].get_legend_handles_labels()
    figure.legend(
        handles,
        labels,
        loc="outside lower center",
        ncols=len(handles),
        frameon=False,
    )

    return figure


def _panel(axis: Axes, data: EloPanel) -> float:
    title = "Все карты" if data.map_name is None else f"Только {data.map_name}"

    _lines(axis, data.shares)
    _ticks(axis, data.matches)

    axis.set_title(title, fontsize=12, pad=15)
    axis.set_xlabel("Средний Elo матча", labelpad=12)
    axis.yaxis.set_major_formatter(PercentFormatter(xmax=100, decimals=0))
    axis.set_axisbelow(True)
    axis.grid(axis="y")
    axis.margins(x=0.12)

    return float(data.shares.max().max()) * 100


def _lines(axis: Axes, shares: pd.DataFrame) -> None:
    for name, values, color in zip(
        shares.index.astype(str).tolist(),
        shares.to_numpy(dtype=float),
        COLORS[: len(shares)],
        strict=True,
    ):
        axis.plot(
            range(len(shares.columns)),
            values * 100,
            marker="o",
            color=color,
            linewidth=2,
            label=name,
        )


def _ticks(axis: Axes, matches: pd.Series[int]) -> None:
    intervals = matches.index
    if not isinstance(intervals, pd.IntervalIndex):
        raise TypeError("Elo groups must use an IntervalIndex")

    counts = matches.to_numpy(dtype=int)
    labels = [
        f"{_label(interval)}\n{int(count):,} матчей".replace(",", " ")
        for interval, count in zip(intervals, counts, strict=True)
    ]
    axis.set_xticks(range(len(matches)), labels=labels, fontsize=10)


def _label(interval: pd.Interval[float]) -> str:
    if isinf(interval.right):
        return f"≥ {interval.left:g}"

    if interval.left == 0:
        return f"< {interval.right:g}"

    return f"{interval.left:g}–< {interval.right:g}"
