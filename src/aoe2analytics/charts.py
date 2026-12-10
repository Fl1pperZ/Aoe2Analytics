from __future__ import annotations

from collections.abc import Mapping
from math import ceil, isinf
from pathlib import Path

import matplotlib as mpl
import pandas as pd
from matplotlib.figure import Figure
from matplotlib.ticker import PercentFormatter

from aoe2analytics.settings import Settings


def save(
    matches: pd.DataFrame,
    results: Mapping[str, pd.DataFrame],
    output: Path,
    settings: Settings,
) -> None:
    output.mkdir(parents=True, exist_ok=True)

    with mpl.rc_context(
        {
            "font.family": "DejaVu Sans",
            "font.size": 11,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.spines.left": False,
            "axes.spines.bottom": False,
            "axes.labelcolor": "#52616B",
            "text.color": "#233440",
            "xtick.color": "#52616B",
            "ytick.color": "#233440",
            "xtick.major.size": 0,
            "ytick.major.size": 0,
            "grid.color": "#E7ECEF",
        }
    ):
        figures = {
            "popularity": _overall(results["popularity"]),
            "popularity_by_map": _maps(matches, results),
            "popularity_by_elo": _elo(matches, results, settings),
        }

        for name, figure in figures.items():
            figure.savefig(output / f"{name}.png", dpi=180, facecolor="white")
            figure.clear()


def _overall(frame: pd.DataFrame) -> Figure:
    selected = frame.head(10).iloc[::-1]
    figure = Figure(figsize=(10, 6.4), layout="constrained")
    axis = figure.subplots()
    figure.suptitle("Самые распространённые цивилизации", fontsize=19)
    total = int(frame["count"].sum())
    subtitle = (
        f"{total // 2:,} матчей · {total:,} участий · топ-{len(selected)}"
    )
    axis.set_title(
        subtitle.replace(",", " "),
        fontsize=11,
        color="#52616B",
        pad=18,
    )
    bars = axis.barh(selected.index, selected["share"] * 100, color="#477B98")
    axis.bar_label(
        bars,
        labels=[
            f"{share:.2%}".replace(".", ",") for share in selected["share"]
        ],
        padding=8,
        fontsize=11,
    )
    axis.margins(x=0.15)
    axis.set_xlim(left=0)
    axis.xaxis.set_major_formatter(PercentFormatter(xmax=100, decimals=0))
    axis.set_xlabel("Доля от всех участий игроков", labelpad=12)
    axis.set_axisbelow(True)
    axis.grid(axis="x")

    return figure


def _maps(
    matches: pd.DataFrame, results: Mapping[str, pd.DataFrame]
) -> Figure:
    sizes = matches["map"].value_counts().head(5)
    grouped = results["popularity_by_map"].loc[sizes.index]
    leaders = (
        grouped.groupby(level="map")
        .head(3)
        .index.get_level_values("civilization")
    )
    overall = results["popularity"]
    selected = overall.index[:5].union(leaders, sort=False)
    names = overall.index[overall.index.isin(selected)]
    shares = (
        grouped["share"]
        .unstack("map")
        .reindex(index=names, columns=sizes.index)
        .fillna(0)
        * 100
    )
    figure = Figure(figsize=(10.5, 6.4), layout="constrained")
    axis = figure.subplots()
    figure.suptitle("Популярность на крупнейших картах", fontsize=19)
    coverage = sizes.sum() / len(matches)
    subtitle = (
        f"{len(sizes)} карт покрывают {coverage:.2%} матчей"
        " · общий топ-5 и лидеры карт"
    )
    axis.set_title(
        subtitle.replace(".", ","),
        fontsize=11,
        color="#52616B",
        pad=17,
    )
    values = shares.to_numpy(dtype=float)
    ceiling = float(values.max())
    image = axis.imshow(
        values, cmap="Blues", vmin=0, vmax=ceiling, aspect="auto"
    )
    axis.set_xticks(
        range(len(sizes)),
        labels=[
            f"{name}\n{int(size):,} матчей".replace(",", " ")
            for name, size in sizes.items()
        ],
    )
    axis.set_yticks(range(len(names)), labels=names)

    for row in range(len(names)):
        for column in range(len(sizes)):
            share = float(values[row, column])
            axis.text(
                column,
                row,
                f"{share:.1f}%".replace(".", ","),
                ha="center",
                va="center",
                color="white" if share > ceiling * 0.6 else "#233440",
            )

    figure.colorbar(
        image, ax=axis, label="Доля участий на карте, %", shrink=0.8
    )

    return figure


def _elo(
    matches: pd.DataFrame,
    results: Mapping[str, pd.DataFrame],
    settings: Settings,
) -> Figure:
    overall = results["popularity"]
    grouped = results["popularity_by_elo"]
    high = grouped.loc[grouped.index.get_level_values("elo_group").max()]
    selected = overall.index[:3].union(high.index[:2], sort=False)
    names = overall.index[overall.index.isin(selected)]
    main_map = str(matches["map"].value_counts().index[0])
    comparisons = (
        ("Все карты", grouped),
        (f"Только {main_map}", results["popularity_by_elo_main_map"]),
    )
    intervals = pd.IntervalIndex.from_breaks(
        settings.elo_boundaries, closed="left"
    )
    figure = Figure(figsize=(11, 5.8), layout="constrained")
    axes = figure.subplots(1, 2, sharey=True)
    figure.suptitle("Популярность и средний Elo матча", fontsize=19)
    colors = ("#28658C", "#B16C39", "#387D70", "#82689F", "#6B7E3D")
    ceiling = 0.0

    for axis, (title, frame) in zip(axes, comparisons, strict=True):
        shares = (
            frame["share"]
            .unstack("elo_group")
            .reindex(index=names, columns=intervals)
        )
        sizes = frame["count"].groupby(level="elo_group", observed=True).sum()
        ceiling = max(ceiling, float(shares.max().max()) * 100)

        for name, color in zip(names, colors[: len(names)], strict=True):
            axis.plot(
                range(len(intervals)),
                shares.loc[name].to_numpy() * 100,
                marker="o",
                color=color,
                linewidth=2,
                label=name,
            )

        labels = []

        counts = (
            sizes.reindex(intervals, fill_value=0).to_numpy(dtype=int) // 2
        )

        for interval, count in zip(intervals, counts, strict=True):
            labels.append(
                f"{_label(interval)}\n{int(count):,} матчей".replace(",", " ")
            )
        axis.set_xticks(range(len(intervals)), labels=labels, fontsize=10)
        axis.set_title(title, fontsize=12, pad=15)
        axis.set_xlabel("Средний Elo матча", labelpad=12)
        axis.yaxis.set_major_formatter(PercentFormatter(xmax=100, decimals=0))
        axis.set_axisbelow(True)
        axis.grid(axis="y")
        axis.margins(x=0.12)

    axes[0].set_ylabel("Доля участий цивилизации", labelpad=10)
    axes[0].set_ylim(0, ceil(ceiling / 2) * 2)
    handles, labels = axes[0].get_legend_handles_labels()
    figure.legend(
        handles,
        labels,
        loc="outside lower center",
        ncols=len(names),
        frameon=False,
    )

    return figure


def _label(interval: pd.Interval[float]) -> str:
    if isinf(interval.right):
        return f"≥ {interval.left:g}"

    if interval.left == 0:
        return f"< {interval.right:g}"

    return f"{interval.left:g}–< {interval.right:g}"
