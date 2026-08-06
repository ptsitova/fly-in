from src.data_models.zone import Zone
from typing import List


class Drone:
    """Represents a drone in the simulation."""
    id: int
    position: Zone
    path: List[str] | None = list()

    def __init__(self, id: int, position: Zone) -> None:
        self.id = id
        self.position = position
        if self.path is None:
            self.path = []
