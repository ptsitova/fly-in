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


from src.parsing.map_parser import parse_map_file
from src.data_models.input import Input
from src.models.drone import Drone
import sys
from pathlib import Path


def main():
    if len(sys.argv) != 2:
        print("Usage: python main.py <config_file_path>")
        sys.exit(1)

    map_file = Path(sys.argv[1])
    if not bool(map_file.is_file):
        raise ValueError("'map' argument is not a file")
    if not map_file.suffix == ".txt":
        raise ValueError("map file extension should be '.txt'")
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
