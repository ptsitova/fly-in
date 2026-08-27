*This project has been created as part of the 42 curriculum by ptsitova.*

# Fly-in

## Description
**Fly-in** is a drone routing and simulation project in which a fleet of drones must travel from a central `start hub` to an `end hub` through a network of connected zones.

The map is represented as a graph:

- `Zones` are the graph nodes.
- `Connections` are the graph edges.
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


                Zone type	     Behaviour

                normal	         Can be entered in one turn
                restricted	     Requires two turns to enter
                priority	     Can be entered in one turn
                blocked	         Cannot be entered

By default, a zone can contain one drone. This can be changed using:
```python
max_drones=N
```
For example:
```text
hub: bottleneck 1 0 [color=orange max_drones=2]
```
allows two drones to occupy `bottleneck` at the same time.

The start and end hubs are special:
        - All drones can initially occupy the start hub.
        - Multiple drones can occupy the end hub once they arrive.

Connections may also have a capacity:
```text
connection: zoneA-zoneB [max_link_capacity=2]
```
This limits how many drones can use the connection simultaneously.

### Algorithm choices
#### Graph representation

The network is represented using an adjacency list.

The graph type is:
```python
Dict[str, List[Tuple[str, int]]]
```
Each dictionary key is the name of a zone.
Its value is a list of connected neighboring zones and the movement cost required to enter them.

For example:
```text
start
 └── waypoint1

waypoint1
 ├── start
 └── waypoint2

waypoint2
 ├── waypoint1
 └── goal
```
The graph is built manually from the parsed `Zone` and `Connection` objects.

Blocked zones are excluded from the graph, meaning that the pathfinding algorithm cannot route drones through them.

#### Movement costs

Movement costs depend on the destination zone.

The current implementation uses:

        - Normal zone: 1
        - Priority zone: 1
        - Restricted zone: 2
        - Blocked zone: inaccessible

When building the graph, the cost of an edge depends on the zone being entered.

For example:
```text
A -> B
```
If B is restricted, the movement cost is 2.

Because connections are stored in both directions, the reverse direction may have a different cost.
For example, leaving a restricted zone and entering a normal zone costs 1.

#### A* pathfinding

The project uses a custom implementation of the A* algorithm to find the cheapest path between zones.

A* uses:
```text
f(n) = g(n) + h(n)
```
where:

        - g(n) is the movement cost from the starting zone to the current zone.
        - h(n) is an estimate of the remaining cost to reach the goal.
        - f(n) is the estimated total path cost.

The heuristic used in this project is Manhattan distance:
```text
|x1 - x2| + |y1 - y2|
```
The coordinates stored in the `Zone` objects are used to calculate this value.

The implementation maintains a priority queue using Python's `heapq` module.
The queue always explores the zone with the lowest estimated total cost first.

For deterministic behavior, neighbors are sorted before being processed:
```python
for neighbor, weight in sorted(graph.get(current_zone, [])):
```
This helps the algorithm return the same result when multiple paths are otherwise equivalent.

The A* algorithm stores the best known path to each zone. A zone is only updated when a cheaper path is found.

The resulting path is returned as a list of zone names.

### Simulation strategy

The simulation progresses in discrete turns.
Each drone can perform at most one action during a turn.

A drone may:

        - Move to an adjacent normal or priority zone.
        - Start moving through a connection toward a restricted zone.
        - Complete a restricted transit started during the previous turn.
        - Stay in its current position if movement is not possible.

The simulation uses phases to separate these actions.

#### Phase 1: Normal movement

Drones that are currently standing in zones can move to:

        - Normal zones.
        - Priority zones.
        - The end hub.

Restricted movements are not handled in this phase.

Before moving, the simulation checks:

        - Whether the destination is blocked.
        - Whether the connection has available capacity.
        - Whether the destination zone has available capacity.

If all checks pass, the drone leaves its current zone and enters the destination zone during the same turn.

#### Phase 2: Complete restricted transits

Restricted zones require two turns to enter.
During the first turn, the drone starts transit and occupies the connection.
During the next turn, the drone completes the transit and enters the restricted zone.

For example:
```text
Turn 1:
Drone starts transit from A to restricted zone B.

Turn 2:
Drone leaves the connection and enters B.
```
Only drones that were already in transit at the beginning of the turn are completed during this phase.
This prevents a drone from starting and completing a restricted movement during the same turn.

When the drone reaches the destination:

        - It leaves its previous zone.
        - It enters the restricted zone.
        - The connection capacity is released.
        - The drone state changes back to `AT_ZONE`.

#### Phase 3: Start restricted transits

Drones that have not already performed an action during the current turn may start moving toward a restricted zone.

Starting the transit occupies the connection immediately.
The drone remains in the `IN_TRANSIT` state until the following turn, when Phase 2 completes the movement.


## Instructions
### Requirements

The project requires Python 3 and uses a virtual environment.

Dependencies are installed from `requirements.txt`, with additional installation of:

        - pydantic
        - rich

The project Makefile also provides commands for running the simulation, debugging, linting, and cleaning generated files.

### Installation

Clone the repository:
```bash
git clone <repository-url>
cd fly-in
```
Install the project dependencies:
```bash
make install
```
This command:

        - Creates the .venv virtual environment.
        - Upgrades pip.
        - Installs dependencies from requirements.txt.
        - Installs or upgrades pydantic.
        - Installs rich.

The resulting virtual environment is located in:
```text
.venv/
```

### Running the simulation

The default map configured in the Makefile is:
```text
maps/test_map.txt
```
Run the simulation with:
```bash
make
```
or:
```bash
make run
```
To run the program manually:
```bash
.venv/bin/python main.py "maps/test_map.txt"
```
To use another map, update the CONFIG variable in the Makefile:
```Makefile
CONFIG = "maps/your_map.txt"
```
Then run:
```bash
make run
```

### Debugging

The project can be run with Python's built-in debugger:
```bash
make debug
```

### Code quality and type checking

The project uses both `flake8` and `mypy`.

Run the standard checks with:
```bash
make lint
```
This runs flake8 while excluding non-Python files, map files, cache directories, and the virtual environment.

It also runs mypy with the following options:

        --warn-return-any
        --warn-unused-ignores
        --ignore-missing-imports
        --disallow-untyped-defs
        --check-untyped-defs

For stricter type checking:
```bash
make lint-strict
```

### Cleaning generated files

Remove Python cache directories and the mypy cache:
```bash
make clean
```
Remove the caches and the virtual environment:
```bash
make fclean
```
Recreate the project environment and run the project:
```bash
make re
```

## Resources

#### Python:
[Python Documentation](https://docs.python.org/3/)

#### Algorithms and graph theory:
[Grids and Graphs in Graph Theory](https://www.redblobgames.com/pathfinding/grids/graphs.html)

[A* Search Algorithm](https://en.wikipedia.org/wiki/A*_search_algorithm)

[Manhattan distance](https://en.wikipedia.org/wiki/Taxicab_geometry)

[Implementation of A*](https://www.redblobgames.com/pathfinding/a-star/implementation.html)

#### Libraries and tools:
[Pydantic Documentation](https://pydantic.dev/docs/)

[Rich Documentation](https://rich.readthedocs.io/en/stable/)

        
## Use of Artificial Intelligence

Artificial intelligence was used as a learning and development assistant during this project.

AI was used for:

        - Explaining Python concepts.
        - Explaining code-quality issues.
        - Explaining object-oriented design choices.
        - Providing examples of turn scheduling and simultaneous drone movement.
        - Debugging unexpected behavior involving restricted-zone movement.
        - Assisting with the structure and wording of this README.

AI was used as a support and learning tool.
The project implementation, integration of the suggested approaches, testing, debugging, and final technical decisions were performed and reviewed by the author.
