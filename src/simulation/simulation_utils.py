from typing import List, Dict
from src.data_models.connection import Connection
from src.data_models.drone import Drone
from src.data_models.zone import Zone
# from colorama import Fore, Style
# import colorama

# colorama.init()


class ConnectionState:
    def __init__(self,
                 connection: Connection):
        self.connection = connection
        self.drones_in_transit: List[Drone] = []

    def add_drone_in_transit(self,
                             drone: Drone) -> bool:
        if self.connection.is_full():
            return False

        self.connection.current_drones += 1
        self.drones_in_transit.append(drone)
        return True

    def remove_drone_in_transit(self,
                                drone: Drone) -> None:
        if drone in self.drones_in_transit:
            self.drones_in_transit.remove(drone)
            self.connection.current_drones -= 1


class CapacityManager:
    def __init__(self,
                 zones: Dict[str, Zone],
                 connections: Dict[str, ConnectionState]) -> None:
        self.zones = zones
        # key: connection name, value: ConnectionState
        self.connections = connections

    def can_enter_zone(self,
                       zone_name: str) -> bool:
        zone = self.zones[zone_name]
        return zone.max_drones is None or zone.current_drones < zone.max_drones

    def can_use_connection(self,
                           connection_name: str) -> bool:
        return not self.connections[connection_name].connection.is_full()


# def get_color_code(color_name: str) -> str:
#     """Map a color name to a colorama Fore color code"""
#     color_mapping = {
#         "red": Fore.RED,
#         "green": Fore.GREEN,
#         "yellow": Fore.LIGHTYELLOW_EX,
#         "blue": Fore.BLUE,
#         "cyan": Fore.CYAN,
#         "white": Fore.WHITE,
#         "orange": Fore.YELLOW,
#         "purple": Fore.MAGENTA,
#     }
#     # --------------------------------- Default to white if color not found
#     return color_mapping.get(color_name.lower(), Fore.WHITE)


# def color_text(text: str,
#                color_name: str) -> str:
#     """Return text displayed in the requested color"""

#     color = get_color_code(color_name)

#     return f"{color}{text}{Style.RESET_ALL}"