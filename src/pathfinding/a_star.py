from typing import Optional
from src.data_models.zone import Zone
from src.data_models.connection import Connection
import heapq


def heuristic(a: Zone,
              b: Zone) -> float:
    """Manhattan distance heuristic for grid-based movement."""
    # abs returns the absolute value of the argument

    # This function is essential for tasks requiring, distance calculations,
    # as it ensures consistent positive values regardless of the input's sign.

    # Computes the absolute difference between x & y-coordinates of zones a & b
    # Example: |1-4| + |2-6| = 3 + 4 = 7
    return abs(a.x - b.x) + abs(a.y - b.y)


def build_graph(start_hub: Zone,
                end_hub: Zone,
                hubs: list[Zone],
                connections: list[Connection]
                ) -> tuple[dict[str, list[tuple[str, int]]], dict[str, Zone]]:
    """Build an adjacency list graph and a zone mapping dictionary.

    Args:
        start_hub: The starting Zone object (the hub where drones begin)
        end_hub: The target Zone object (the hub where drones must arrive)
        hubs: A list of intermediate Zone objects representing the map's zones
        connections: A list of Connection objects - the links between zones

    Returns:
        A tuple containing:
        - graph: An adjacency list. Keys - zone names, values - lists of tuples
                 Each tuple contains: neighbor_zone_name, weight(1 for normal
                 zone and 2 for restricted zones)
        - zone_map: A dict mapping zone names to corresponding Zone objects
    """
    # --------------------------------------------------- Create an empty graph
    # --------------- (each tuple stores a neighbor zone and connection weight)
    graph: dict[str, list[tuple[str, int]]] = {}
    all_zones: list = [start_hub, end_hub, *hubs]
    # --- Creates a dict with the name of the zone that returns the Zone object
    zone_map: dict = {zone.name: zone for zone in all_zones}

    # ------------------------------------ Initialize empty lists for each zone
    for zone in all_zones:
        graph[zone.name] = []

    # ------------------- Add weights for zones(1 for normal, 2 for restricted)
    for conn in connections:
        # ---------------------------------- Assign Zone objects using zone_map
        start_zone = zone_map[conn.start]
        end_zone = zone_map[conn.end]
        # ------------------------------------------------------ Assign weights
        weight = 2 if end_zone.zone_type == "restricted" else 1
        # --------------------------------------- Adds connections to the graph
        graph[conn.start].append((conn.end, weight))
        graph[conn.end].append((conn.start, weight))  # Connected in both ways

    return graph, zone_map


def a_star(graph: dict[str, list[tuple[str, int]]],
           zone_map: dict[str, Zone],
           start: Zone,
           goal: Zone) -> Optional[list[str]]:
    """Find the shortest path from start to goal in a weighted graph using the
    A* algorithm.

    Args:
        graph: Dictionary representing the graph.
               Keys - zone names
               Values - lists of tuples (neighbor_zone_name, weight)
        zone_map: Dictionary with zone names and corresponding Zone objects.
        start: The starting Zone object for the path.
        goal: The target Zone object for the path.

    Returns:
        A list of zone names representing the cheapest path from start to goal.
    """
    # --------------------- Creates an empty list to store nodes to be explored
    priority_queue: list = []

    # Pushes the initial(start) node to queue:
    # ------------------ estimated_total_cost = 0(cause start node) + heuristic
    # ------------------ current_cost_from_start = 0 (from start to start)
    # ------------------ current_zone_name = start.name
    # ------------------ path = for now the path is just a starting Zone
    heapq.heappush(priority_queue,
                   (0 + heuristic(start, goal),0 , start.name, [start.name]))

    # -------------- Dictionary to keep track of the cheapest path to each Zone
    # ----------------------- {zone_name: tuple(current_cost_from_start, path)}
    best_paths: dict = {start.name: (0, [start.name])}

    while priority_queue:
        # Removes and returns a node with the lowest estimated_total_cost
        # from priority_queue:
        # "_" - Eestimated_total_cost(ignored - it is not needed after popping)
        # current_cost_from_start - The cost from start to current
        # current_zone - The name of the zone being explored
        # path - The path taken to reach current
        (_,
         current_cost_from_start,
         current_zone,
         path) = heapq.heappop(priority_queue)

        if current_zone == goal.name:
            return path  # Path found (goal check)

        # - Get the list of neighbors for current from the graph(with weights)
        # - Sorted is implemented for testing, so A* will return the same resut
        for neighbor, weight in sorted(graph.get(current_zone, [])):
            # -------- Calculates cost_from_start to neighbour via current Zone
            cost_from_start = current_cost_from_start + weight
            # ------------------------------------------ Check for bettter path
            if neighbor not in best_paths or (
                cost_from_start < best_paths[neighbor][0]
                ):
                # ----------- Update best_path if found a better path(tuple it)
                best_paths[neighbor] = (cost_from_start, path + [neighbor])
                # -------------------- Calculate estimated_total_cost(tuple it)
                estimated_total_cost = (cost_from_start + heuristic(
                    zone_map[neighbor],
                    goal)
                )
                # --------------------- Add the neighbour to the priority queue
                heapq.heappush(priority_queue, (estimated_total_cost,
                                                cost_from_start,
                                                neighbor,
                                                path + [neighbor]))

    return None  # No path found
