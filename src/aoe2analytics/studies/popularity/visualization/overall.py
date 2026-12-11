from matplotlib.figure import Figure
from matplotlib.ticker import PercentFormatter

from aoe2analytics.studies.popularity.comparison import Ranking


def plot(data: Ranking) -> Figure:
    subtitle = (
        f"{data.matches:,} матчей · {data.participations:,} участий"
        f" · топ-{len(data.shares)}"
    )
    figure = Figure(figsize=(10, 6.4), layout="constrained")
    axis = figure.subplots()
    figure.suptitle("Самые распространённые цивилизации", fontsize=19)
    axis.set_title(
        subtitle.replace(",", " "),
        fontsize=11,
        color="#52616B",
        pad=18,
    )

    bars = axis.barh(data.shares.index, data.shares * 100, color="#477B98")
    labels = [f"{share:.2%}".replace(".", ",") for share in data.shares]
    axis.bar_label(bars, labels=labels, padding=8, fontsize=11)

    axis.margins(x=0.15)
    axis.set_xlim(left=0)
    axis.xaxis.set_major_formatter(PercentFormatter(xmax=100, decimals=0))
    axis.set_xlabel("Доля от всех участий игроков", labelpad=12)
    axis.set_axisbelow(True)
    axis.grid(axis="x")

    return figure
