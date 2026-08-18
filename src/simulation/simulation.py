from src.pathfinding.a_star import a_star, build_graph
from src.data_models.map_data import MapData
from src.data_models.drone import Drone
from src.data_models.zone import Zone
from typing import Optional, List, Dict

from colorama import Fore, Style, init
import colorama

colorama.init()

class Simulation:
    def __init__(self,
                 config: MapData) -> None:
        self.config = config
        self.drones: List[Drone] = []
        self.graph: Dict[str, List[tuple[str, int]]] = {}
        self.zone_map: Dict[str, Zone] = {}
        self.zone_drone_count: Dict[str, int] = {}
        self.turn: int = 1

    def create_drones(self) -> None:
        """Create drones at the start_hub and assign them IDs"""

        # print("\ncreating drones...")

        for i in range(1, self.config.nb_drones + 1):
            self.drones.append(Drone(id=i, position=self.config.start_hub))
        # print(f"Created {len(self.drones)} drones")

        # ---------- Initialize zone_drone_count: all zones start with 0 drones
        all_zones: List = [self.config.start_hub,
                           self.config.end_hub,
                           *self.config.hubs]
        # ------------------------------- Set drone count to 0 in all the Zones
        self.zone_drone_count = {zone.name: 0 for zone in all_zones}
        # --------------------- Change the count of the Start Zone to nb_drones
        self.zone_drone_count[self.config.start_hub.name] = len(self.drones)

    def set_the_graph(self) -> None:
        """Build the graph and zone_map for pathfinding"""

        # print("\nsetting up the graph...")

        self.graph, self.zone_map = build_graph(self.config.start_hub,
                                                self.config.end_hub,
                                                self.config.hubs,
                                                self.config.connections)

    def calculate_shortest_path(self) -> None:
        """Assign the shortest path to each drone using A* algorithm"""

        # print("\ncalculating shortest paths with A*...")

        for drone in self.drones:
            drone.path = a_star(self.graph,
                                self.zone_map,
                                self.config.start_hub,
                                self.config.end_hub)

            if not drone.path:
                print(f"ERROR: Drone {drone.id} has NO PATH! Check graph connections.")
            # else:
            #     print(f"Drone {drone.id} path: {' -> '.join(drone.path)}")

    def calculate_path_cost(self,
                            path: List[str]) -> int:
        """Calculate the total cost of a path"""
        total_cost = 0

        for current_zone, next_zone in zip(path, path[1:]):
            for neighbor, weight in self.graph.get(current_zone, []):
                if neighbor == next_zone:
                    total_cost += weight
                    break

        return total_cost

    def get_best_available_path(self,
                                drone: Drone) -> Optional[List[str]]:
        """
        Find the cheapest currently available route.

        When multiple routes have the same cost, prefer
        the route whose next zone is less occupied.
        """
        current_zone_name = drone.position.name

        candidates = []

        for neighbor, weight in self.graph.get(current_zone_name, []):
            # -- Don't immediately go back to the zone the drone just came from
            if (drone.previous_position is not None
                and neighbor == drone.previous_position.name):
                continue

            next_zone = self.zone_map[neighbor]

            # --------------------------------------------- Check zone capacity
            if (next_zone.max_drones is not None
                and self.zone_drone_count[neighbor] >= next_zone.max_drones):
                continue

            # ------------- Use A* to find cheapest path from this Zone to goal
            path_from_neighbor = a_star(self.graph,
                                        self.zone_map,
                                        next_zone,
                                        self.config.end_hub)
            if not path_from_neighbor:
                continue

            full_path = [current_zone_name, *path_from_neighbor]
            cost = self.calculate_path_cost(full_path)

            # ----------------------------- Calculate how full the next zone is
            if next_zone.max_drones:
                load_ratio = (self.zone_drone_count[neighbor]
                              / next_zone.max_drones)
            else:
                load_ratio = 0

            candidates.append(
                (
                    cost,
                    load_ratio,
                    neighbor,
                    full_path
                )
            )

        if not candidates:
            return None

        # Cheapest route first
        # Then least-loaded route
        # Then alphabetical order for deterministic behaviour
        candidates.sort(key=lambda candidate: (candidate[0],
                                               candidate[1],
                                               candidate[2]))

        return candidates[0][3]

    def move_drone(self,
                   drone: Drone) -> bool:
        """
        Move a drone one step along its path.

        If the next zone is full, find another available
        cheapest route.
        """
        if drone.in_transit and drone.path != None:
            # ------------------ Complete the transition to the restricted zone
            next_zone_name = drone.path[0]
            next_zone = self.zone_map[next_zone_name]
            # --------------------------- Move the drone to the restricted zone
            drone.path.pop(0)
            old_position = drone.position
            self.zone_drone_count[old_position.name] -= 1
            drone.previous_position = old_position
            drone.position = next_zone
            self.zone_drone_count[next_zone_name] += 1
            # ----------------------------------------- Reset transition status
            drone.in_transit = False
            drone.connection = None
            return True

        if not drone.path:
            # ---------------------------------------------------- No path left

            # print(f"DEBUG: Drone {drone.id} has no path left!")
            return False

        # ----------------------------------- Remove current position from path
        if drone.path[0] == drone.position.name:
            drone.path.pop(0)

            if not drone.path:
                return False

        next_zone_name = drone.path[0]
        next_zone = self.zone_map[next_zone_name]

        # print(f"DEBUG: Drone {drone.id} trying to move to {next_zone_name} (current drones: {self.zone_drone_count[next_zone_name]}, max: {next_zone.max_drones})")

        # Check if the next zone is restricted
        if next_zone.zone_type == "restricted":
            # Drone starts transit to the restricted zone
            drone.in_transit = True
            drone.connection = f"{drone.position.name}-{next_zone_name}"
            return True

        # ------------------------------ Check if the next zone can fit a drone
        if (next_zone.max_drones is not None
            and self.zone_drone_count[next_zone_name] >= next_zone.max_drones):

            # print(f"DEBUG: Zone {next_zone_name} is FULL!")

            # ------------------------------------ Look for another cheap route
            alternative_path = self.get_best_available_path(drone)

            if alternative_path is None:
                return False

            # -------------- Replace the current path with the alternative path
            drone.path = alternative_path

            # --------------------------------------------- Remove current zone
            drone.path.pop(0)

            if not drone.path:
                return False

            next_zone_name = drone.path[0]
            next_zone = self.zone_map[next_zone_name]

            # print(f"DEBUG: Drone {drone.id} trying to move to {next_zone_name} (current drones: {self.zone_drone_count[next_zone_name]}, max: {next_zone.max_drones})")

            # ------------------------------- Double-check capacity of the zone
            if (next_zone.max_drones is not None and
                self.zone_drone_count[next_zone_name] >= next_zone.max_drones):

                # print(f"DEBUG: Zone {next_zone_name} is FULL!")

                return False  # ---------------------------------- Zone is full

        # -------------------------------- If Zone is not full - move the drone
        drone.path.pop(0)
        old_position = drone.position
        self.zone_drone_count[old_position.name] -= 1
        drone.previous_position = old_position
        drone.position = next_zone
        self.zone_drone_count[next_zone_name] += 1

        # print(f"DRONE{drone.id} moves to {next_zone_name}")

        return True

    def get_color_code(self, color_name: str) -> int:
        """Map a color name to a colorama Fore color code."""
        color_mapping = {
            "red": Fore.RED,
            "green": Fore.GREEN,
            "yellow": Fore.LIGHTYELLOW_EX,
            "blue": Fore.BLUE,
            "cyan": Fore.CYAN,
            "white": Fore.WHITE,
            "orange": Fore.YELLOW,
            "purple": Fore.MAGENTA,
        }
        return color_mapping.get(color_name.lower(), Fore.WHITE)  # Default to white if color not found

    def simulate_turn(self) -> List[str]:
        """Simulate one turn and return a list of drone movements"""

        movements = []

        # print(f"\n--- Turn {self.turn} ---")

        for drone in self.drones:
            if drone.position.name == self.config.end_hub.name:
                continue  # ---------- Skip drones that are already at the goal

            # ------------------------ Store drone's old position before moving
            old_position = drone.position.name
            # ------------------------------------------- Try to move the drone
            moved = self.move_drone(drone)

            if moved:
                if drone.in_transit:
                    movements.append(f"D{drone.id}-{drone.connection}")
                elif drone.position.name != old_position:
                    zone = self.zone_map[drone.position.name]
                    color = getattr(zone, 'color', None)  # Get the color attribute from the zone

                    if color:
                        # Use the zone's color
                        color_code = self.get_color_code(color)
                        movements.append(f"{Fore.WHITE}D{drone.id}-{color_code}{zone.name}{Style.RESET_ALL}")
                    else:
                        # No color specified, use default
                        movements.append(f"D{drone.id}-{zone.name}")
                        # # ---- Add to drone movements only if the drone managed to move
                        # movements.append(f"D{drone.id}-{drone.position.name}")

        return movements


    def run(self) -> None:
        """Run the full simulation until all drones reach the end_hub"""
        while not all(drone.position.name == self.config.end_hub.name
                      for drone in self.drones):
            movements = self.simulate_turn()
            # ----------------- Print drone movements for this turn in one line
            if movements:
                print(" ".join(movements))
            self.turn += 1

        print("\nAll drones reached the goal!")
        print(f"Total amount of turns: {self.turn - 1}")

    def visualize(self) -> None:
        """Visualize the current state of the simulation (placeholder)"""
        pass
