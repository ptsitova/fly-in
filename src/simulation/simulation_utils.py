from typing import List, Dict
from src.data_models.connection import Connection
from src.data_models.drone import Drone
from src.data_models.zone import Zone


class ConnectionState:
    def __init__(self,
                 connection: Connection):
        """Initialize ConnectionState class"""

        self.connection = connection
        self.drones_in_transit: List[Drone] = []

    def add_drone_in_transit(self,
                             drone: Drone) -> bool:
        """Remember that current drone is in transit between Zones"""

        if self.connection.is_full():
            return False

        self.connection.current_drones += 1
        self.drones_in_transit.append(drone)

        return True

    def remove_drone_in_transit(self,
                                drone: Drone) -> None:
        """Sign the drone out of the transit area between Zones"""

        if drone in self.drones_in_transit:
            self.drones_in_transit.remove(drone)
            self.connection.current_drones -= 1


class CapacityManager:
    def __init__(self,
                 zones: Dict[str, Zone],
                 connections: Dict[str, ConnectionState]) -> None:
        """Initialize CapacityManager class"""

        self.zones = zones
        # key: connection name, value: ConnectionState
        self.connections = connections

    def can_enter_zone(self,
                       zone_name: str) -> bool:
        """Check if the drone can enter the Zone"""

        zone = self.zones[zone_name]
        return zone.max_drones is None or zone.current_drones < zone.max_drones

    def can_use_connection(self,
                           connection_name: str) -> bool:
        """Check if the drone can enter the Connection"""

        return not self.connections[connection_name].connection.is_full()
