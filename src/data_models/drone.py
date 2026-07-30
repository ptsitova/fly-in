from src.data_models.zone import Zone
from dataclasses import dataclass


@dataclass
class Drone:
    id: int
    position: Zone

    def __init__(self, id: int, position: Zone) -> None:
        self.id = id
        self.position = position
