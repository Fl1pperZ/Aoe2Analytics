from dataclasses import dataclass
from itertools import pairwise


@dataclass(frozen=True)
class Settings:
    seed: int = 42
    elo_boundaries: tuple[float, ...] = (
        0.0,
        1000.0,
        1500.0,
        float("inf"),
    )

    def __post_init__(self) -> None:
        if len(self.elo_boundaries) < 2 or not all(
            lower < upper for lower, upper in pairwise(self.elo_boundaries)
        ):
            raise ValueError("Elo boundaries must be strictly increasing")
