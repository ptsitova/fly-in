from typing import NamedTuple
from .zone import Zone
from .connection import Connection

class MapData(NamedTuple):
    """Immutable container for validated map data."""
    nb_drones: int
    start_hub: Zone
    hubs: list[Zone]
    end_hub: Zone
    connections: list[Connection]
