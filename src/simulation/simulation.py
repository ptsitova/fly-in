from typing import Optional, List, Dict, Tuple, Set
from src.data_models.map_data import MapData
from src.data_models.zone import Zone
from src.data_models.connection import Connection
from src.data_models.drone import Drone, DroneState
from src.simulation.simulation_utils import CapacityManager, ConnectionState
from src.pathfinding.a_star import a_star, build_graph
from rich.console import Console
from rich.text import Text

console = Console()


class Simulation:
    def __init__(self,
                 config: MapData) -> None:
        """Initialize Simulation class, create all the needed variables"""

        self.config = config
        self.drones: List[Drone] = []
        self.graph: Dict[str, List[Tuple[str, int]]] = {}
        self.zone_map: Dict[str, Zone] = {}
        self.connection_map: Dict[str, Connection] = {}
        self.connection_states: Dict[str, ConnectionState] = {}
        self.capacity_manager: Optional[CapacityManager] = None
        self.turn: int = 1

    def get_terminal_color(self, color_name: str) -> str:
        """
        Convert a color name from the map configuration into
        a color that Rich can render.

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
                zone = self.zone_map.get(zone_name)

                if zone is None:
                    output.append(movement)
                    continue

                terminal_color = self.get_terminal_color(zone.color)
                output.append(f"{drone_id}-{zone_name}", style=terminal_color)

            # ------------------------- Movement into connection (transit area)
            else:
                output.append(movement)

        console.print(output)

    def can_move_to_zone(self,
                         drone: Drone,
                         zone_name: str) -> bool:
        """Check if a drone can move to a zone (respect zone capacity)"""

        if not self.capacity_manager:
            return False

        return self.capacity_manager.can_enter_zone(zone_name)

    def can_use_connection(self,
                           drone: Drone,
                           connection_name: str) -> bool:
        """Check if drone can use connection (respect connection capacity)"""

        if not self.capacity_manager:
            return False

        return self.capacity_manager.can_use_connection(connection_name)

    def get_connection_name(self,
                            first_zone: str,
                            second_zone: str) -> str:
        """Return the correct connection key"""

        direct_name = f"{first_zone}-{second_zone}"
        reverse_name = f"{second_zone}-{first_zone}"

        if direct_name in self.connection_map:
            return direct_name

        if reverse_name in self.connection_map:
            return reverse_name

        raise ValueError("No connection exists between "
                         f"{first_zone} and {second_zone}.")

    def start_transit(self,
                      drone: Drone,
                      connection_name: str) -> bool:
        """Start a drone's transit over a connection to a restricted zone"""

        if connection_name not in self.connection_states:
            return False

        connection_state = self.connection_states[connection_name]

        if (connection_state.connection.current_drones
                >= connection_state.connection.max_link_capacity):
            return False

        # ---------------------------------------------- Reserve the connection
        connection_state.connection.current_drones += 1
        drone.current_connection = connection_state.connection
        drone.state = DroneState.IN_TRANSIT

        return True

    def start_restricted_move(self,
                              drone: Drone) -> bool:
        """
        Start a restricted transit.

        This does NOT complete the transit.
        Completion happens during the next turn.
        """

        # A drone already in transit cannot start another movement
        if not drone.path or drone.state == DroneState.IN_TRANSIT:
            return False

        if drone.path[0] == drone.position.name:
            drone.path.pop(0)

        if not drone.path:
            return False

        next_zone_name = drone.path[0]
        next_zone = self.zone_map[next_zone_name]

        # ------------------------- This function only handles restricted zones
        if next_zone.zone_type != "restricted":
            return False

        connection_name = self.get_connection_name(drone.position.name,
                                                   next_zone_name)
        # --------------------------------------- Check the connection capacity
        if not self.can_use_connection(drone, connection_name):
            return False

        return self.start_transit(drone, connection_name)

    def complete_transit(self,
                         drone: Drone) -> bool:
        """Complete a drone's transit to a restricted zone"""

        if drone.current_connection is None:
            return False

        if not drone.path:
            return False

        destination_name = drone.path[0]

        # --------------------- Check destination BEFORE leaving the connection
        if not self.can_move_to_zone(drone, destination_name):
            return False

        destination = self.zone_map[destination_name]
        old_position = drone.position

        # -------------------------------------------------- Leave the old zone
        old_position.current_drones -= 1

        if old_position.current_drones < 0:
            old_position.current_drones = 0

        # --------------------------------------------------- Enter destination
        destination.current_drones += 1

        # ------------------------------------------------- Free the connection
        connection_name = self.get_connection_name(
            drone.current_connection.start,
            drone.current_connection.end
        )

        self.connection_states[connection_name].connection.current_drones -= 1

        # -------------------------------------------------------- Safety check
        if (self.connection_states[
                connection_name
                ].connection.current_drones < 0):

            self.connection_states[
                connection_name
            ].connection.current_drones = 0

        # ---------------------------------------------------- Update the drone
        drone.previous_position = old_position
        drone.position = destination

        drone.path.pop(0)

        drone.current_connection = None
        drone.state = DroneState.AT_ZONE

        return True

    def move_normal_drone(self,
                          drone: Drone) -> bool:
        """
        Move a drone only if its next destination is NOT restricted.

        This is used in Phase 1 of simulate_turn().
        Restricted movements are started later in Phase 3.
        """

        if not drone.path or drone.state == DroneState.IN_TRANSIT:
            return False

        # -------------- Remove the current position from the path if necessary
        if drone.path[0] == drone.position.name:
            drone.path.pop(0)

        if not drone.path:
            return False

        next_zone_name = drone.path[0]
        next_zone = self.zone_map[next_zone_name]

        # Do not enter blocked zones, restricted movement is handled separately
        if (next_zone.zone_type == "blocked"
                or next_zone.zone_type == "restricted"):
            return False

        connection_name = self.get_connection_name(drone.position.name,
                                                   next_zone_name)

        # ---------------------------------- Check connection & zone capacities
        if not self.can_use_connection(drone, connection_name):
            return False

        if not self.can_move_to_zone(drone, next_zone_name):
            return False

        old_position = drone.position

        # ------------------------------------------------------ Move the drone
        old_position.current_drones -= 1

        if old_position.current_drones < 0:
            old_position.current_drones = 0

        next_zone.current_drones += 1
        drone.previous_position = old_position
        drone.position = next_zone
        drone.state = DroneState.AT_ZONE
        # -------------------------------- Remove the destination from the path
        drone.path.pop(0)

        return True

    def simulate_turn(self) -> List[str]:
        """
        Simulate one turn and return a list of drone movements.

        Turn order:
        PHASE 1:
            Move drones already standing in zones to normal,
            priority, or goal zones.
        PHASE 2:
            Complete drones that were already travelling through
            restricted connections.
        PHASE 3:
            Start new restricted transits.

        Each drone can perform only ONE action per turn.
        """

        movements: List[str] = []

        # ---------- Get info about drones in transit at the start of this turn
        drones_in_transit_at_start: Set[int] = {
            drone.id
            for drone in self.drones
            if drone.state == DroneState.IN_TRANSIT
        }

        # ------ Keep track of drones that performed an action during this turn
        drones_that_moved: Set[int] = set()

        # ---------------------- PHASE 1: Complete all restricted-zone transits
        for drone in self.drones:

            # ------------------------------------------- Skip delivered drones
            if drone.position.name == self.config.end_hub.name:
                continue

            # ----------------------------- Skip drones currently in transition
            if drone.id in drones_in_transit_at_start:
                continue

            old_position_name = drone.position.name
            moved = self.move_normal_drone(drone)

            if not moved:
                continue

            # --------------------- Remember this drone, cause it already moved
            drones_that_moved.add(drone.id)

            movements.append(f"D{drone.id}-{drone.position.name}")

        # ----------- PHASE 2: Complete transits from the beginning of the turn
        # ------------------------------------------------- Release connections
        for drone in self.drones:

            # -------------- Only complete drones that were in transit at start
            if drone.id not in drones_in_transit_at_start:
                continue

            old_position_name = drone.position.name
            moved = self.complete_transit(drone)

            if not moved:
                continue

            # ------------------------------ Register the drone, cause it moved
            drones_that_moved.add(drone.id)

            # ------------------------------------- Normal movement into a Zone
            if drone.position.name != old_position_name:
                movements.append(f"D{drone.id}-{drone.position.name}")

        # ------------------------------ PHASE 3: Start new restricted transits
        for drone in self.drones:
            if drone.position.name == self.config.end_hub.name:
                continue

            if drone.id in drones_that_moved:
                continue

            if drone.state == DroneState.IN_TRANSIT:
                continue

            moved = self.start_restricted_move(drone)

            if not moved:
                continue

            drones_that_moved.add(drone.id)
            connection = drone.current_connection

            if connection is not None:
                connection_name = self.get_connection_name(connection.start,
                                                           connection.end)
                movements.append(f"D{drone.id}-{connection_name}")

        # ------------------------- Sort by drone ID, just for the clean output
        movements.sort(key=lambda movement: int(movement.split("-")[0][1:]))

        return movements

    def run(self) -> None:
        """Run the full simulation until all drones reach the end_hub"""

        while not all(
                drone.position.name == self.config.end_hub.name
                for drone in self.drones
                ):
            movements = self.simulate_turn()

            # --------------------- If no drones moved the simulation is locked
            if not movements:
                print("ERROR: Simulation deadlock detected.\n")

                for drone in self.drones:
                    if drone.position.name != self.config.end_hub.name:
                        print(
                            f"Drone {drone.id}: "
                            f"position={drone.position.name}, "
                            f"state={drone.state}, "
                            f"path={drone.path}"
                        )

                return
            # ----------------- Print drone movements for this turn in one line
            self.print_movements(movements)
            # ------------------------------------------- Move to the next turn
            self.turn += 1

        print("\nAll drones reached the goal!")
        print(f"Total amount of turns: {self.turn - 1}")

    def calculate_shortest_path(self) -> None:
        """Assign the shortest path to each drone using A* algorithm"""

        for drone in self.drones:
            drone.path = a_star(self.graph,
                                self.zone_map,
                                self.config.start_hub,
                                self.config.end_hub)

            if not drone.path:
                print(f"ERROR: Drone {drone.id} has NO PATH! " +
                      "Check graph connections.")

    def set_the_graph(self) -> None:
        """Build the graph and zone_map for pathfinding"""

        self.graph, self.zone_map = build_graph(self.config.start_hub,
                                                self.config.end_hub,
                                                self.config.hubs,
                                                self.config.connections)
        # --------------------- Initialize connection_map and connection_states
        self.connection_map = {}
        self.connection_states = {}

        for conn in self.config.connections:
            connection_name = f"{conn.start}-{conn.end}"
            self.connection_map[connection_name] = conn
            self.connection_states[connection_name] = ConnectionState(conn)

            # ------------------------------------------ Add reverse connection
            reverse_connection_name = f"{conn.end}-{conn.start}"

            self.connection_map[reverse_connection_name] = conn

            self.connection_states[
                reverse_connection_name
                ] = ConnectionState(conn)

        # ------------------------------------------ Initialize CapacityManager
        self.capacity_manager = CapacityManager(self.zone_map,
                                                self.connection_states)

    def create_drones(self) -> None:
        """Create drones at the start_hub and assign them IDs"""

        for i in range(1, self.config.nb_drones + 1):
            drone = Drone(id=i, position=self.config.start_hub)
            drone.state = DroneState.INACTIVE  # Initialize drone state
            self.drones.append(drone)

        # ---------- Initialize zone_drone_count: all zones start with 0 drones
        all_zones: List[Zone] = [self.config.start_hub,
                                 self.config.end_hub,
                                 *self.config.hubs]
        for zone in all_zones:
            zone.current_drones = 0

        self.config.start_hub.current_drones = len(self.drones)
