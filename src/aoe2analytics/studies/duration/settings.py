from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    top_maps: int = 5

    def __post_init__(self) -> None:
        if self.top_maps < 1:
            raise ValueError("Number of displayed maps must be positive")
