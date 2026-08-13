from src.data_models.zone import Zone
from typing import List


class Drone:
    """Represents a drone in the simulation."""
    id: int
    position: Zone
    path: List[str] | None
    previous_position: Zone | None

    def __init__(self, id: int, position: Zone) -> None:
        self.id = id
        self.position = position
        self.path = []
        self.previous_position = None
