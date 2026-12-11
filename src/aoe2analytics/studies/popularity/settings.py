from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    top_civilizations: int = 10
    top_maps: int = 5
    focus_civilizations: int = 5
    map_leaders: int = 3
    elo_leaders: int = 3
    high_elo_leaders: int = 2

    def __post_init__(self) -> None:
        limits = (
            self.top_civilizations,
            self.top_maps,
            self.focus_civilizations,
            self.map_leaders,
            self.elo_leaders,
            self.high_elo_leaders,
        )
        if any(value < 1 for value in limits):
            raise ValueError("Display limits must be positive")
