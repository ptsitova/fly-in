from typing import NamedTuple, List
from src.data_models.zone import Zone
from src.data_models.connection import Connection


class MapData(NamedTuple):
    """Immutable container for validated map data"""
    nb_drones: int
    start_hub: Zone
    hubs: List[Zone]
    end_hub: Zone
    connections: List[Connection]
