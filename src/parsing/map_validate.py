from pydantic import BaseModel, PositiveInt
from src.data_models.zone import Zone
from src.data_models.connection import Connection
from typing import List


class ValidateConfig(BaseModel):
    """Validates map configuration model using pydantic."""
    nb_drones: PositiveInt
    start_hub: Zone
    hubs: List[Zone]
    end_hub: Zone
    connections: List[Connection]

    print("I am validating config")
