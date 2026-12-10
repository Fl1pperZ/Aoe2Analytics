from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    elo_boundaries: tuple[float, ...] = (
        0.0,
        1000.0,
        1500.0,
        float("inf"),
    )
