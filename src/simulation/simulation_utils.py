from typing import List, Dict
from src.data_models.connection import Connection
from src.data_models.drone import Drone
from src.data_models.zone import Zone
from rich.console import Console
from rich.text import Text

console = Console()


class ConnectionState:
    def __init__(self,
                 connection: Connection) -> None:
        """Initialize ConnectionState class"""

        self.connection = connection
        self.drones_in_transit: List[Drone] = []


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


class VisualizationManager:

    def get_terminal_color(self,
                           color_name: str) -> str:
        """
        Convert a color name from the map configuration into
        a color that Rich library can render.

        The Zone model accepts any single-word color name.
        This dictionary is ONLY for rendering and does not
        restrict which colors are valid in the configuration.
        """

        color_map = {
            "red": "#CD0000",
            "green": "#476A00",
            "blue": "#004D9A",
            "orange": "#E67200",
            "yellow": "#FFD403",
            "cyan": "#00CEAB",
            "magenta": "#FF00FF",
            "purple": "#6800CF",
            "pink": "#FF9BDE",
            "brown": "#832B00",
            "grey": "#808080",
            "gold": "#B69700",
            "lime": "#8BCF00",
            "maroon": "#800040",
            "darkred": "#670000",
            "violet": "#B468FF",
            "crimson": "#DC143C",
            "rainbow": "#FFD8B3",
            "white": "#FFFFFF",
            "black": "#000000",
        }

        return color_map.get(
            color_name.lower(),
            "#FFFFFF"
        )

    def print_movements(self,
                        zone_map: Dict[str, Zone],
                        movements: List[str]) -> None:
        """Print movements with the destination zone's color"""

        output = Text()

        for index, movement in enumerate(movements):
            if index > 0:
                output.append(" ")

            parts = movement.split("-")

            # ------------------------------------- Normal movement to the Zone
            if len(parts) == 2:
                drone_id = parts[0]
                zone_name = parts[1]
                zone = zone_map.get(zone_name)

                if zone is None:
                    output.append(movement)
                    continue

                terminal_color = self.get_terminal_color(zone.color)
                output.append(f"{drone_id}-{zone_name}", style=terminal_color)

            # ------------------------- Movement into connection (transit area)
            else:
                output.append(movement)

        console.print(output)
