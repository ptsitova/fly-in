# 1. Pathfinding Algorithm:

# 	- Dijkstra’s Algorithm (Modified for Constraints)
# 		Logic:
# 		Treat the map as a weighted graph where:
# 			Nodes = Zones (with x, y coordinates).
# 			Edges = Connections (with max_link_capacity).
# 			Weights = Movement cost (1 turn for normal/priority, 2 turns for restricted, blocked = infinite cost).
# 		Use Dijkstra’s to find the shortest path (lowest total cost) for each drone.

# 		Pros:
# 		Simple to implement.
# 		Guarantees the shortest path for a single drone.

# 		Cons:
# 		Doesn’t account for dynamic constraints (e.g., zone/connection capacities, other drones).
# 		May need recalculation if paths are blocked.

# 	- A Algorithm (Optimized for Goals)*
# 		Logic:
# 		Like Dijkstra’s, but uses a heuristic (e.g., Euclidean distance to end_hub) to prioritize paths.
# 		Better for large maps where Dijkstra’s might be slow.

# 		Pros:
# 		Faster than Dijkstra’s for large graphs.
# 		Can prioritize paths that head toward the goal.

# 		Cons:
# 		Still doesn’t handle dynamic constraints (e.g., other drones blocking paths).

# 	- Multi-Agent Pathfinding (MAPF)
# 		Logic:
# 		Treat drones as agents that need to avoid collisions and respect capacities.
# 		Use MAPF algorithms like:

# 		Prioritized Planning: Assign paths to drones one by one, avoiding conflicts.
# 		Conflict-Based Search (CBS): Find paths for all drones, then resolve conflicts iteratively.
# 		Token Passing: Drones "pass tokens" to coordinate movement.

# 		Pros:
# 		Handles multiple drones and dynamic constraints (e.g., capacities, collisions).

# 		Cons:
# 		More complex to implement.

# ____________________________________________________________________________



# 2. Handling Movement Constraints:

# 	- Option 1: Turn-Based Simulation with State Tracking

# 		Logic:
# 		Represent the current state of the simulation:
# 			Drone positions (zone or connection).
# 			Zone occupancies (how many drones are in each zone).
# 			Connection occupancies (how many drones are traversing each connection).

# 		For each turn:
# 			Plan movements: Use pathfinding to decide where each drone should move.
# 			Check constraints: Ensure movements don’t violate capacities.
# 			Resolve conflicts: If two drones try to enter the same zone, delay one or reroute.
# 			Update state: Move drones, update occupancies.

# 	- Option 2: Time-Expanded Graph (For Multi-Turn Movements)

# 		Logic:
# 		Model the simulation as a time-expanded graph, where:
# 			Nodes = (zone, turn) (e.g., roof1 at turn 3).
# 			Edges = Possible movements between zones across turns.
# 		Use pathfinding on this graph to avoid conflicts and respect capacities.



# ____________________________________________________________________________



# 3. Handling Zone Types and Movement Costs:

# 	- Option 1: Precompute Movement Costs

# 		Logic:
# 		Assign a cost to each zone:
# 			normal/priority = 1.
# 			restricted = 2.
# 			blocked = ∞ (or a very high number).
# 		Use these costs in pathfinding (e.g., Dijkstra’s/A*).

# 	- Option 2: Two-Phase Movement

# 		Logic:
# 		For restricted zones:
# 			First turn: Drone moves to the connection leading to the zone (occupies the connection).
# 			Second turn: Drone moves into the zone (if capacity allows).
# 		For other zones: Move directly in 1 turn.

# Recommendation for Zone Types
# Use Option 1 (Precompute Costs) for simplicity. If you need to handle restricted zones more precisely, use Option 2.



# ____________________________________________________________________________



# 4. Handling Drone Scheduling:

# 	- Option 1: Greedy Scheduling

# 		Logic:
# 		Assign paths to drones one by one (prioritize drones closer to the goal).
# 		For each drone, find the shortest path (ignoring other drones), then lock the path (reserve zones/connections).
# 		If a path is blocked, wait or reroute.

# 	- Option 2: Round-Robin Scheduling

# 		Logic:
# 		In each turn, move all drones one step (if possible).
# 		If a drone cannot move (e.g., zone full), it waits.

# 	- Option 3: Priority-Based Scheduling

# 		Logic:
# 		Assign priorities to drones (e.g., based on distance to goal, ID).
# 		Higher-priority drones move first, lower-priority drones wait or reroute.



# ____________________________________________________________________________



# 5. Visual Representation:

# 	- Option 1: Terminal-Based Visualization
# 	- Option 2: Graphical Interface (e.g., Pygame, Tkinter)
# 	- Option 3: Hybrid (Terminal + Graphical)

# Recommendation for Visualization
# Start with Option 1 (Terminal-Based). It’s the simplest and meets the requirement. If you want to go further, add Option 2 (Graphical) later.

from src.parsing.map_parser import MapParser
from src.data_models.input import Input
from src.models.drone import Drone
import sys
from pathlib import Path


class Map():
    pass


class Simulation():
    config: Config

    def __init__(self, config: Config) -> None:
        self.config = config

    def run(self) -> None:
        pass

    def visualize(self) -> None:
        pass

class Config():
    nb_drones: int
    start_hub: Zone
    hubs: list[Zone]
    end_hub: Zone
    connections: list[Connection]

    def __init__(self) -> None:
        pass

    def file_check(self, map_path: str) -> Path:
        path = Path(map_path)
        if not bool(path.is_file):
            raise ValueError("'map' argument is not a file")
        if not path.suffix == ".txt":
            raise ValueError("map file extension should be '.txt'")
        return path


    def parse_from_file(self, map_path: str) -> None:
        path = self.file_check(map_path)
        raw_data: dict[str, Any] = dict()

        try:
            with file_path.open("r") as map_file:
                for i, map_line in enumerate(map_file, start=1):
                    line = map_line.strip()
                    # ---------------------------------- check if the line is valid
                    if not line or line.startswith("#"):
                        continue  # Skip empty lines and comments
                    if ":" not in line:
                        raise ConfigError("Missing ':' separator", i)
                    # ----------------------------------------- get and clean input
                    key, value = line.split(":", maxsplit=1)
                    key = key.strip()
                    value = value.strip()
                    # -------------------------- place hub and connections in lists
                    if key in ("hub", "connection"):
                        if key not in raw_data:
                            raw_data[key] = []  # creates a list
                        raw_data[key].append(value)  # appends to it
                        continue
                    # ---------------------------------------- check for duplicates
                    if key in raw_data:
                        raise ConfigError("Duplicate data is not allowed in the " +
                                          "configuration file. " +
                                          "Exception: hub, connection", i)
                    if key == "nb_drones" and raw_data:
                        raise ConfigError("'nb_drones' must be the first non-" +
                                          "comment line in the config file.", i)
                    raw_data[key] = value

        except FileNotFoundError:
            print("ERROR: Configuration file is not found. " +
                  f"Check the path: [{file_path}]")
            sys.exit(1)

        except ConfigError as e:
            print(f"ERROR: Configuration file is not valid. {e}")
            sys.exit(1)

        except PermissionError:
            print(f"ERROR: Permissions for file {file_path} are denied.")
            sys.exit(1)

        print(f"Raw Data: {raw_data}\n")

        try:
            required_fields = ["nb_drones", "start_hub", "end_hub"]
            for field in required_fields:
                if field not in raw_data:
                    message: str = f"Missing required field: '{field}'"
                    raise ConfigError(message, 0)

            nb_drones = raw_data.get("nb_drones", 0)
            start_hub = parse_zone(
                raw_data.get("start_hub", ""),
                start_end_hub=True
                )
            end_hub = parse_zone(
                raw_data.get("end_hub", ""),
                start_end_hub=True
                )
            hubs = [parse_zone(hub_str)
                    for hub_str
                    in raw_data.get("hub", [])]
            connections = [parse_connection(conn_str)
                           for conn_str
                           in raw_data.get("connection", [])]

            # ----------------------------------------- Check for unique zone names
            all_zones = [start_hub] + hubs + [end_hub]
            zone_names = [zone.name for zone in all_zones]
            unique_zone_names: set[str] = set(zone_names)

            if len(zone_names) != len(unique_zone_names):
                duplicates = [name for name in zone_names
                              if zone_names.count(name) > 1]
                raise ConfigError("Duplicate zone names found: "
                                  f"{', '.join(duplicates)}", 0)
            # --------------------------- Check if all connection zones are defined
            for conn in connections:
                if conn.start not in unique_zone_names:
                    raise ConfigError(f"Connection '{conn.start}-{conn.end}': "
                                      f"Zone '{conn.start}' is not defined.", 0)
                if conn.end not in unique_zone_names:
                    raise ConfigError(f"Connection '{conn.start}-{conn.end}': "
                                      f"Zone '{conn.end}' is not defined.", 0)
            # ------------------------------------- Check for duplicate connections
            unique_connections = set()

            for conn in connections:
                connection_pair = frozenset({conn.start, conn.end})
                if connection_pair in unique_connections:
                    raise ConfigError(f"Duplicate connection: '{conn.start}-"
                                      f"{conn.end}' (or '{conn.end}-"
                                      f"{conn.start}') is already defined.", 0)
                unique_connections.add(connection_pair)

            # ---------------------------------------------- Validate with pydantic
            validated_data = MapConfig(
                nb_drones=nb_drones,
                start_hub=start_hub,
                hubs=hubs,
                end_hub=end_hub,
                connections=connections,
            )
            # ------------------------------------------ Convert MapConfig to Input
            return Input(
                nb_drones=validated_data.nb_drones,
                start_hub=validated_data.start_hub,
                hubs=validated_data.hubs,
                end_hub=validated_data.end_hub,
                connections=validated_data.connections,
            )

        except ValidationError as e:
            print(f"ERROR: Validation failed. {e}")
            sys.exit(1)
        except Exception as e:
            print(f"ERROR: Configuration error. {e}")
            sys.exit(1)


def main():
    if len(sys.argv) == 2:
        map_path: str = sys.argv[1]
    else:
        print("Usage: python main.py <config_file_path>")
        sys.exit(1)

    config = Config()
    config.parse_from_file(map_path)


    simulation = Simulation(config)



    # ------------------------------------------------- Returns validated input
    parsed_input: Input = parse_map_file(map_file)

    print(f"Number of drones: {parsed_input.nb_drones}")
    print(f"Start hub: {parsed_input.start_hub}")
    print(f"End hub: {parsed_input.end_hub}")
    print(f"Hubs: {parsed_input.hubs}")
    print(f"Connections: {parsed_input.connections}")

    # -------------------------------- Create drones (D1, D2, ...) at start_hub
    drones = []
    for i in range(parsed_input.nb_drones):
        drone = Drone(id=f"D{i+1}", current_zone=parsed_input.start_hub)
        drones.append(drone)

if __name__ == "__main__":
    main()