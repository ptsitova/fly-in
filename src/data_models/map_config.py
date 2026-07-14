from pydantic import BaseModel, PositiveInt
from .zone import Zone
from .connection import Connection


class MapConfig(BaseModel):
    """Validated map configuration model."""
    nb_drones: PositiveInt
    start_hub: Zone
    hubs: list[Zone]
    end_hub: Zone
    connections: list[Connection]
