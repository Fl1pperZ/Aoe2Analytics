from __future__ import annotations

import pandas as pd
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.image import AxesImage

from aoe2analytics.studies.popularity.comparison import MapComparison


def plot(data: MapComparison) -> Figure:
    subtitle = (
        f"{len(data.matches)} карт покрывают {data.coverage:.2%} матчей"
        f" · общий топ-{data.focus_civilizations} и лидеры карт"
    )

    figure = Figure(figsize=(10.5, 6.4), layout="constrained")
    axis = figure.subplots()
    figure.suptitle("Популярность на крупнейших картах", fontsize=19)
    axis.set_title(
        subtitle.replace(".", ","),
        fontsize=11,
        color="#52616B",
        pad=17,
    )

    image = _heatmap(axis, data.shares)
    labels = [
        f"{name}\n{int(size):,} матчей".replace(",", " ")
        for name, size in zip(
            data.matches.index.astype(str).tolist(),
            data.matches.to_numpy(dtype=int),
            strict=True,
        )
    ]
    axis.set_xticks(range(len(data.matches)), labels=labels)
    axis.set_yticks(range(len(data.shares)), labels=data.shares.index)
    figure.colorbar(
        image, ax=axis, label="Доля участий на карте, %", shrink=0.8
    )

    return figure


def _heatmap(axis: Axes, shares: pd.DataFrame) -> AxesImage:
    values = shares.to_numpy(dtype=float) * 100
    ceiling = float(values.max())
    image = axis.imshow(
        values, cmap="Blues", vmin=0, vmax=ceiling, aspect="auto"
    )

    for row in range(len(shares)):
        for column in range(len(shares.columns)):
            share = float(values[row, column])
            axis.text(
                column,
                row,
                f"{share:.1f}%".replace(".", ","),
                ha="center",
                va="center",
                color="white" if share > ceiling * 0.6 else "#233440",
            )

    return image
