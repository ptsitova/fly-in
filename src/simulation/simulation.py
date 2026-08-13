from src.pathfinding.a_star import a_star, build_graph
from src.data_models.map_data import MapData
from src.data_models.drone import Drone
from src.data_models.zone import Zone
from typing import Optional, List, Dict


class Simulation:
    def __init__(self, config: MapData) -> None:
        self.config = config
        self.drones: List[Drone] = []
        self.graph: Dict[str, List[tuple[str, int]]] = {}
        self.zone_map: Dict[str, Zone] = {}
        self.zone_drone_count: Dict[str, int] = {}
        self.turn: int = 1

    def create_drones(self) -> None:
        """Create drones at the start_hub and assign them IDs."""
        print("\ncreating drones...")

        for i in range(1, self.config.nb_drones + 1):
            self.drones.append(Drone(id=i, position=self.config.start_hub))
        print(f"Created {len(self.drones)} drones")
        print(self.drones)

        # ---------- Initialize zone_drone_count: all zones start with 0 drones
        all_zones: List = [self.config.start_hub,
                           self.config.end_hub,
                           *self.config.hubs]
        # ------------------------------- Set drone count to 0 in all the Zones
        self.zone_drone_count = {zone.name: 0 for zone in all_zones}
        # --------------------- Change the count of the Start Zone to nb_drones
        self.zone_drone_count[self.config.start_hub.name] = len(self.drones)

    def set_the_graph(self) -> None:
        """Build the graph and zone_map for pathfinding."""
        print("\nsetting up the graph...")

        self.graph, self.zone_map = build_graph(self.config.start_hub,
                                                self.config.end_hub,
                                                self.config.hubs,
                                                self.config.connections)
        print(f"Graph: {self.graph}")
        print()
        print(f"Zone Map: {self.zone_map}")

    def calculate_shortest_path(self) -> None:
        """Assign the shortest path to each drone using A* algorithm"""
        print("\ncalculating shortest paths with A*...")

        for drone in self.drones:
            drone.path = a_star(
                self.graph,
                self.zone_map,
                self.config.start_hub,
                self.config.end_hub
            )

            if not drone.path:
                print(f"ERROR: Drone {drone.id} has NO PATH! Check graph connections.")
            else:
                print(f"Drone {drone.id} path: {' -> '.join(drone.path)}")

    def calculate_path_cost(self, path: List[str]) -> int:
        """Calculate the total cost of a path."""
        total_cost = 0

        for current_zone, next_zone in zip(
            path,
            path[1:]
        ):
            for neighbor, weight in self.graph.get(
                current_zone,
                []
            ):
                if neighbor == next_zone:
                    total_cost += weight
                    break

        return total_cost

    def get_best_available_path(
        self,
        drone: Drone
    ) -> Optional[List[str]]:
        """
        Find the cheapest currently available route.

        When multiple routes have the same cost, prefer
        the route whose next zone is less occupied.
        """
        current_zone_name = drone.position.name

        candidates = []

        for neighbor, weight in self.graph.get(
            current_zone_name,
            []
        ):
            # Don't immediately go back to the zone the drone just came from
            if (drone.previous_position is not None and neighbor == drone.previous_position.name):
                continue

            next_zone = self.zone_map[neighbor]

            # -----------------------------------------------------
            # Check zone capacity.
            # -----------------------------------------------------
            if (
                next_zone.max_drones is not None
                and
                self.zone_drone_count[neighbor]
                >= next_zone.max_drones
            ):
                continue

            # -----------------------------------------------------
            # Find cheapest path from this candidate to goal.
            # -----------------------------------------------------
            path_from_neighbor = a_star(
                self.graph,
                self.zone_map,
                next_zone,
                self.config.end_hub
            )

            if not path_from_neighbor:
                continue

            full_path = [
                current_zone_name,
                *path_from_neighbor
            ]

            cost = self.calculate_path_cost(full_path)

            # -----------------------------------------------------
            # Calculate how full the candidate zone is.
            # -----------------------------------------------------
            if next_zone.max_drones:
                load_ratio = (
                    self.zone_drone_count[neighbor]
                    / next_zone.max_drones
                )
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

        # Cheapest route first.
        # Then least-loaded route.
        # Then alphabetical order for deterministic behaviour.
        candidates.sort(
            key=lambda candidate: (
                candidate[0],
                candidate[1],
                candidate[2]
            )
        )

        return candidates[0][3]

    def move_drone(self,
                   drone: Drone) -> bool:
        """
        Move a drone one step along its path.

        If the next zone is full, find another available
        cheapest route.
        """
        if not drone.path:
            print(
                f"DEBUG: Drone {drone.id} has no path left!"
            )
            return False

        # ---------------------------------------------------------
        # Remove current position from path.
        # ---------------------------------------------------------
        if drone.path[0] == drone.position.name:
            drone.path.pop(0)

        if not drone.path:
            return False

        next_zone_name = drone.path[0]
        next_zone = self.zone_map[next_zone_name]

        print(
            f"DEBUG: Drone {drone.id} trying to move to "
            f"{next_zone_name} "
            f"(current drones: "
            f"{self.zone_drone_count[next_zone_name]}, "
            f"max: {next_zone.max_drones})"
        )

        # ---------------------------------------------------------
        # Preferred zone is full.
        # ---------------------------------------------------------
        if (
            next_zone.max_drones is not None
            and
            self.zone_drone_count[next_zone_name]
            >= next_zone.max_drones
        ):
            print(
                f"DEBUG: Zone {next_zone_name} is FULL!"
            )

            # -----------------------------------------------------
            # Find another route.
            # -----------------------------------------------------
            alternative_path = self.get_best_available_path(
                drone
            )

            if alternative_path is None:
                return False

            # -----------------------------------------------------
            # Replace the current path with the alternative path.
            # -----------------------------------------------------
            drone.path = alternative_path

            # Remove current zone.
            drone.path.pop(0)

            if not drone.path:
                return False

            next_zone_name = drone.path[0]
            next_zone = self.zone_map[next_zone_name]

            print(
                f"DEBUG: Drone {drone.id} trying to move to "
                f"{next_zone_name} "
                f"(current drones: "
                f"{self.zone_drone_count[next_zone_name]}, "
                f"max: {next_zone.max_drones})"
            )

            # -----------------------------------------------------
            # Double-check capacity.
            # -----------------------------------------------------
            if (
                next_zone.max_drones is not None
                and
                self.zone_drone_count[next_zone_name]
                >= next_zone.max_drones
            ):
                print(
                    f"DEBUG: Zone {next_zone_name} is FULL!"
                )
                return False

        # ---------------------------------------------------------
        # Move the drone.
        # ---------------------------------------------------------
        drone.path.pop(0)

        old_position = drone.position

        self.zone_drone_count[old_position.name] -= 1

        # Remember where the drone came from
        drone.previous_position = old_position
        # Move the drone
        drone.position = next_zone

        self.zone_drone_count[next_zone_name] += 1

        print(
            f"DRONE{drone.id} moves to {next_zone_name}"
        )

        return True

    # def move_drone(self,
    #                drone: Drone) -> bool:
    #     """
    #     Move a drone one step along its path.
    #     Returns True if the drone moved, False if Zone was blocked.
    #     """
    #     if not drone.path:
    #         # ---------------------------------------------------- No path left
    #         print(f"DEBUG: Drone {drone.id} has no path left!")
    #         return False
    #     # ------------------------------- Peek at the next zone (don't pop yet)
    #     next_zone_name: str = drone.path[0]

    #     if next_zone_name == drone.position.name:
    #         drone.path.pop(0)  # Skip the current zone
    #         if not drone.path:
    #             return False  # No more path left
    #         next_zone_name = drone.path[0]  # Get the next zone

    #     next_zone = self.zone_map[next_zone_name]

    #     print(f"DEBUG: Drone {drone.id} trying to move to {next_zone_name} (current drones: {self.zone_drone_count[next_zone_name]}, max: {next_zone.max_drones})")

    #     # ------------------------------ Check if the next zone can fit a drone
    #     if (next_zone.max_drones is not None and
    #         self.zone_drone_count[next_zone_name] >= next_zone.max_drones):
    #         print(f"DEBUG: Zone {next_zone_name} is FULL!")
    #         return False  # -------------------------------------- Zone is full

    #     # -------------------------------- If Zone is not full - move the drone
    #     drone.path.pop(0)
    #     self.zone_drone_count[drone.position.name] -= 1  # Decrement old zone
    #     drone.position = next_zone
    #     self.zone_drone_count[next_zone_name] += 1  # Increment new zone

    #     print(f"DRONE{drone.id} moves to {next_zone_name}")

    #     return True


    def simulate_turn(self) -> None:
        """Simulate one turn: move all drones one step (if possible)."""
        print(f"\n--- Turn {self.turn} ---")
        for drone in self.drones:
            if drone.position.name == self.config.end_hub.name:
                print(f"DRONE{drone.id} already at goal.")
                continue
            if not self.move_drone(drone):
                print(f"DRONE{drone.id} delayed (zone full or no path).")

    def run(self) -> None:
        """Run the full simulation until all drones reach the end_hub."""
        self.calculate_shortest_path()

        while not all(drone.position.name == self.config.end_hub.name for drone in self.drones):
            self.simulate_turn()
            self.turn += 1

        print("\nAll drones reached the goal!")

    def visualize(self) -> None:
        """Visualize the current state of the simulation (placeholder)."""
        pass
