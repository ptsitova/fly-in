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
        self.turn: int = 0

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
            # if drone.path:
            #     print(f"Drone {drone.id} path: {' -> '.join(drone.path)}")
            # else:
            #     print(f"Drone {drone.id} has no valid path!")
            if not drone.path:
                print(f"ERROR: Drone {drone.id} has NO PATH! Check graph connections.")
            else:
                print(f"Drone {drone.id} path: {' -> '.join(drone.path)}")

    def move_drone(self,
                   drone: Drone) -> bool:
        """
        Move a drone one step along its path.
        Returns True if the drone moved, False if Zone was blocked.
        """
        if not drone.path:
            # ---------------------------------------------------- No path left
            print(f"DEBUG: Drone {drone.id} has no path left!")
            return False
        # ------------------------------- Peek at the next zone (don't pop yet)
        next_zone_name: str = drone.path[0]

        if next_zone_name == drone.position.name:
            drone.path.pop(0)  # Skip the current zone
            if not drone.path:
                return False  # No more path left
            next_zone_name = drone.path[0]  # Get the next zone

        next_zone = self.zone_map[next_zone_name]

        print(f"DEBUG: Drone {drone.id} trying to move to {next_zone_name} (current drones: {self.zone_drone_count[next_zone_name]}, max: {next_zone.max_drones})")

        # ------------------------------ Check if the next zone can fit a drone
        if (next_zone.max_drones is not None and
            self.zone_drone_count[next_zone_name] >= next_zone.max_drones):
            print(f"DEBUG: Zone {next_zone_name} is FULL!")
            return False  # -------------------------------------- Zone is full

        # -------------------------------- If Zone is not full - move the drone
        drone.path.pop(0)
        self.zone_drone_count[drone.position.name] -= 1  # Decrement old zone
        drone.position = next_zone
        self.zone_drone_count[next_zone_name] += 1  # Increment new zone

        print(f"DRONE{drone.id} moves to {next_zone_name}")

        return True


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
