from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    confidence: float = 0.95
    minimum_matches: int = 200
    top_civilizations: int = 12
    focus_civilizations: int = 8
    top_maps: int = 5

    def __post_init__(self) -> None:
        if not 0 < self.confidence < 1:
            raise ValueError("Confidence must be between 0 and 1")
        limits = (
            self.minimum_matches,
            self.top_civilizations,
            self.focus_civilizations,
            self.top_maps,
        )
        if any(value < 1 for value in limits):
            raise ValueError("Sample and display limits must be positive")
