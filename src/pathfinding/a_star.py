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
    """Build an adjacency list graph from zones and connections."""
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
    """Implements the A algorithm* to find the shortest path from start to goal in the graph."""
    # --------------------- Creates an empty list to store nodes to be explored
    priority_queue: list = []

    # ------------- Priority queue: (f_score, g_score, current_zone_name, path)
    heapq.heappush(priority_queue,
                   (0 + heuristic(start, goal),0 , start.name, [start.name]))

    # Track the best path to each node: {zone_name: (g_score, path)}
    best_paths = {start.name: (0, [start.name])}

    while priority_queue:
        _, g_score, current, path = heapq.heappop(priority_queue)

        if current == goal.name:
            return path  # Path found

        # - Sorted is implemented for testing, so A* will return the same resut
        for neighbor, weight in sorted(graph.get(current, [])):
            tentative_g = g_score + weight
            # If neighbor not in best_paths or new path is better
            if neighbor not in best_paths or tentative_g < best_paths[neighbor][0]:
                best_paths[neighbor] = (tentative_g, path + [neighbor])
                f_score = tentative_g + heuristic(zone_map[neighbor], goal)
                heapq.heappush(priority_queue, (f_score, tentative_g, neighbor, path + [neighbor]))

    return None  # No path found
