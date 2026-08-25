from src.data_models.zone import Zone
from src.data_models.connection import Connection
from typing import List
from enum import Enum, auto


class DroneState(Enum):
    INACTIVE = auto()
    IN_TRANSIT = auto()
    AT_ZONE = auto()


class Drone:
    """Represents a drone in the simulation"""
    id: int
    path: List[str] | None
    position: Zone
    previous_position: Zone | None
    state: DroneState
    current_connection: Connection | None

    def __init__(self,
                 id: int,
                 position: Zone) -> None:
        """Initialize the drone"""
        self.id = id
        self.position = position
        self.path = []
        self.previous_position = None
        self.state = DroneState.INACTIVE
        self.current_connection = None
