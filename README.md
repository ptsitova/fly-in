*This project has been created as part of the 42 curriculum by <ptsitova>.*

# Fly-in

## Description

**Fly-in** is a drone routing and simulation project in which a fleet of drones must travel from a central **start hub** to an **end hub** through a network of connected zones.

The map is represented as a graph:

- **Zones** are the graph nodes.
- **Connections** are the graph edges.
- Drones move through the graph in discrete turns.
- Multiple drones may move during the same turn.
- Zone and connection capacities must be respected.
- Different zone types affect whether and how drones can move.

The goal is to route all drones from the start zone to the destination while respecting all movement, occupancy, and connection constraints.


The project is implemented entirely in Python using an object-oriented design.
Graph libraries such as `networkx` and `graphlib` are not used.

The project also uses:

- `mypy` for static type checking.
- `flake8` for code quality checking.
- `pydantic` for data validation.
- `rich` for colored terminal output.

The project focuses on:

- Graph construction without graph libraries.
- Pathfinding using a custom A* implementation.
- Turn-based simulation.
- Simultaneous drone movement.
- Zone occupancy management.
- Connection capacity management.
- Restricted zones requiring multi-turn movement.
- Object-oriented design.
- Static type checking with `mypy`.
- Code quality checking with `flake8`.
- Colored terminal output for visual feedback.

---

## Features

### Map format

The map is parsed into a graph where zones are nodes and connections define possible movement between them.

Example:

```text
nb_drones: 5

start_hub: hub 0 0 [color=green]

end_hub: goal 10 10 [color=yellow]

hub: roof1 3 4 [zone=restricted color=red]
hub: roof2 6 2 [zone=normal color=blue]
hub: corridorA 4 3 [zone=priority color=green max_drones=2]
hub: tunnelB 7 4 [zone=normal color=red]
hub: obstacleX 5 5 [zone=blocked color=gray]

connection: hub-roof1
connection: hub-corridorA
connection: roof1-roof2
connection: roof2-goal
connection: corridorA-tunnelB [max_link_capacity=2]
connection: tunnelB-goal
```

Each zone has:

A unique name.
x and y coordinates.
A color.
A zone type.
An optional maximum number of drones.

Supported zone types are:

Zone type	Behaviour
normal	Can be entered in one turn.
restricted	Requires two turns to enter.
priority	Can be entered in one turn.
blocked	Cannot be entered.

By default, a zone can contain one drone. This can be changed using:

max_drones=N

For example:

hub: bottleneck 1 0 [color=orange max_drones=2]

allows two drones to occupy bottleneck at the same time.

The start and end hubs are special:

All drones can initially occupy the start hub.
Multiple drones can occupy the end hub once they arrive.

Connections may also have a capacity:

connection: zoneA-zoneB [max_link_capacity=2]

This limits how many drones can use the connection simultaneously.

Algorithm choices
Graph representation

The network is represented using an adjacency list.

The graph type is:

Dict[str, List[Tuple[str, int]]]

Each dictionary key is the name of a zone. Its value is a list of connected neighboring zones and the movement cost required to enter them.

For example:

start
 └── waypoint1

waypoint1
 ├── start
 └── waypoint2

waypoint2
 ├── waypoint1
 └── goal

The graph is built manually from the parsed Zone and Connection objects.

Blocked zones are excluded from the graph, meaning that the pathfinding algorithm cannot route drones through them.

Movement costs

Movement costs depend on the destination zone.

The current implementation uses:

Normal zone: 1
Priority zone: 1
Restricted zone: 2
Blocked zone: inaccessible

When building the graph, the cost of an edge depends on the zone being entered.

For example:

A -> B

If B is restricted, the movement cost is 2.

Because connections are stored in both directions, the reverse direction may have a different cost. For example, leaving a restricted zone and entering a normal zone costs 1.

A* pathfinding

The project uses a custom implementation of the A* algorithm to find the cheapest path between zones.

A* uses:

f(n) = g(n) + h(n)

where:

g(n) is the movement cost from the starting zone to the current zone.
h(n) is an estimate of the remaining cost to reach the goal.
f(n) is the estimated total path cost.

The heuristic used in this project is Manhattan distance:

|x1 - x2| + |y1 - y2|

The coordinates stored in the Zone objects are used to calculate this value.

The implementation maintains a priority queue using Python's heapq module. The queue always explores the zone with the lowest estimated total cost first.

For deterministic behavior, neighbors are sorted before being processed:

for neighbor, weight in sorted(graph.get(current_zone, [])):

This helps the algorithm return the same result when multiple paths are otherwise equivalent.

The A* algorithm stores the best known path to each zone. A zone is only updated when a cheaper path is found.

The resulting path is returned as a list of zone names.

For example:

start -> waypoint1 -> waypoint2 -> goal
Simulation strategy

The simulation progresses in discrete turns.

Each drone can perform at most one action during a turn.

A drone may:

Move to an adjacent normal or priority zone.
Start moving through a connection toward a restricted zone.
Complete a restricted transit started during the previous turn.
Stay in its current position if movement is not possible.

The simulation uses phases to separate these actions.

Phase 1: Normal movement

Drones that are currently standing in zones can move to:

Normal zones.
Priority zones.
The end hub.

Restricted movements are not handled in this phase.

Before moving, the simulation checks:

Whether the destination is blocked.
Whether the connection has available capacity.
Whether the destination zone has available capacity.

If all checks pass, the drone leaves its current zone and enters the destination zone during the same turn.

Phase 2: Complete restricted transits

Restricted zones require two turns to enter.

During the first turn, the drone starts transit and occupies the connection.

During the next turn, the drone completes the transit and enters the restricted zone.

For example:

Turn 1:
Drone starts transit from A to restricted zone B.

Turn 2:
Drone leaves the connection and enters B.

Only drones that were already in transit at the beginning of the turn are completed during this phase.

This prevents a drone from starting and completing a restricted movement during the same turn.

When the drone reaches the destination:

It leaves its previous zone.
It enters the restricted zone.
The connection capacity is released.
The drone state changes back to AT_ZONE.
Phase 3: Start restricted transits

Drones that have not already performed an action during the current turn may start moving toward a restricted zone.

Starting the transit occupies the connection immediately.

The drone remains in the IN_TRANSIT state until the following turn, when Phase 2 completes the movement.

Capacity management

The simulation tracks the number of drones currently occupying each zone.

Before entering a zone, the simulation checks whether the maximum capacity has been reached.

Conceptually:

current_drones < max_drones

If the zone is full, the drone must wait.

Connections are managed in a similar way.

Before using a connection:

current_drones < max_link_capacity

must be true.

This allows multiple drones to move simultaneously while preventing them from exceeding zone or connection limits.

Simultaneous movement

Multiple drones can move during the same simulation turn.

The simulation processes every drone and allows valid movements as long as capacity constraints are respected.

A set of drone IDs is used to ensure that a drone cannot perform more than one action during the same turn.

The simulation also records which drones were already in transit at the beginning of the turn. This is important because only those drones are allowed to complete restricted movements during Phase 2.

This approach allows the simulation to create movement pipelines while keeping each drone's actions limited to one action per turn.

Waiting and deadlock detection

A drone does not move when its movement is currently impossible.

For example:

The next zone is full.
The connection is full.
The next zone is blocked.
The drone is already in transit.

In these cases, the drone remains in place and waits for a future turn.

If an entire turn completes without any drone performing an action while some drones have not reached the goal, the simulation reports a deadlock.

The program then prints information about the drones that have not reached the destination, including their:

ID.
Position.
State.
Remaining path.
Visual representation

The project provides visual feedback through colored terminal output.

Each zone contains a color field that is parsed from the map metadata.

For example:

start_hub: start 0 0 [color=green]
hub: waypoint1 1 0 [color=blue zone=restricted]
hub: waypoint2 2 0 [color=orange]
end_hub: goal 3 0 [color=red]

The color associated with the destination zone is used when displaying drone movements.

Example simulation output:

D1-start-waypoint1
D1-waypoint1(in blue) D2-start-waypoint1
D1-waypoint2(in orange) D2-waypoint1(in blue)
D1-goal(in red) D2-waypoint2(in orange)
D2-goal(in red)

All drones reached the goal!
Total amount of turns: 5

Colored terminal output makes the simulation easier to follow by providing immediate visual information about the zones drones are entering.

It helps the user:

Follow drone movements.
Identify different areas of the map.
Distinguish zone destinations visually.
Understand the progress of multiple drones during the same turn.

The map accepts single-word color values. The visual output layer converts supported color values into terminal styles.

Instructions
Requirements

The project requires Python 3 and uses a virtual environment.

Dependencies are installed from requirements.txt, with additional installation of:

pydantic
rich

The project Makefile also provides commands for running the simulation, debugging, linting, and cleaning generated files.

Installation

Clone the repository:

git clone <repository-url>
cd fly-in

Install the project dependencies:

make install

This command:

Creates the .venv virtual environment.
Upgrades pip.
Installs dependencies from requirements.txt.
Installs or upgrades pydantic.
Installs rich.

The resulting virtual environment is located in:

.venv/
Running the simulation

The default map configured in the Makefile is:

maps/test_map.txt

Run the simulation with:

make

or:

make run

The Makefile executes:

.venv/bin/python main.py "maps/test_map.txt"

To run the program manually:

.venv/bin/python main.py "maps/test_map.txt"

To use another map, update the CONFIG variable in the Makefile:

CONFIG = "maps/your_map.txt"

Then run:

make run
Debugging

The project can be run with Python's built-in debugger:

make debug

This executes:

.venv/bin/python -m pdb main.py "maps/test_map.txt"
Code quality and type checking

The project uses both flake8 and mypy.

Run the standard checks with:

make lint

This runs flake8 while excluding non-Python files, map files, cache directories, and the virtual environment.

It also runs mypy with the following options:

--warn-return-any
--warn-unused-ignores
--ignore-missing-imports
--disallow-untyped-defs
--check-untyped-defs

For stricter type checking:

make lint-strict

This runs:

mypy --strict
Cleaning generated files

Remove Python cache directories and the mypy cache:

make clean

Remove the caches and the virtual environment:

make fclean

Recreate the project environment and run the project:

make re
Resources
Python
Python Documentation:
Python Documentation
Python typing Documentation:
Python typing documentation
Python heapq Documentation:
heapq — Heap queue algorithm
Python pdb Documentation:
pdb — The Python Debugger
Algorithms and graph theory
A* Search Algorithm:
A* search algorithm — Wikipedia
Manhattan Distance:
Manhattan distance — Wikipedia
Libraries and tools
Pydantic Documentation:
Pydantic Documentation
Rich Documentation:
Rich Documentation
Mypy Documentation:
Mypy Documentation
Flake8 Documentation:
Flake8 Documentation
Use of Artificial Intelligence

Artificial intelligence was used as a learning and development assistant during this project.

AI was used for:

Explaining Python concepts.
Explaining type annotations and mypy errors.
Explaining flake8 errors and code-quality issues.
Discussing object-oriented design choices.
Reviewing the structure of the simulation.
Discussing possible approaches to capacity management.
Reasoning about turn scheduling and simultaneous drone movement.
Debugging unexpected behavior involving restricted-zone movement.
Discussing A* pathfinding and graph representation.
Discussing colored terminal output and the use of the rich library.
Assisting with the structure and wording of this README.

AI was used as a support and learning tool. The project implementation, integration of the suggested approaches, testing, debugging, and final technical decisions were performed and reviewed by the author.


One thing I deliberately changed from the previous README: I **did not claim that `priority` zones are preferred by your current A\***.

Based on the A* code you shared, the graph gives `priority` zones the same movement cost as `normal` zones:

```python
forward_cost = (
    2 if end_zone.zone_type == "restricted" else 1
)

So currently:

normal = 1
priority = 1
restricted = 2
blocked = excluded

That means your README now describes your actual implementation rather than claiming a priority behavior that isn't present in the code.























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
