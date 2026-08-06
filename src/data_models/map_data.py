from typing import NamedTuple, List
from .zone import Zone
from .connection import Connection

class MapData(NamedTuple):
    """Immutable container for validated map data."""
    nb_drones: int
    start_hub: Zone
    hubs: List[Zone]
    end_hub: Zone
    connections: List[Connection]
