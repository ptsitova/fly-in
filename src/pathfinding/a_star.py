def heuristic(a: Zone, b: Zone) -> int:
    return abs(a.x - b.x) + abs(a.y - b.y)


def a_star(start: Zone, goal: Zone, graph: Graph) -> list[Zone]:
    open_set = {start}
    came_from = {}
    g_score = {start: 0}
    f_score = {start: heuristic(start, goal)}

    while open_set:
        current = node in open_set with lowest f_score
        if current == goal:
            return reconstruct_path(came_from, current)

        for neighbor in graph.neighbors(current):
            tentative_g = g_score[current] + graph.weight(current, neighbor)
            if tentative_g < g_score.get(neighbor, float('inf')):
                came_from[neighbor] = current
                g_score[neighbor] = tentative_g
                f_score[neighbor] = tentative_g + heuristic(neighbor, goal)
                open_set.add(neighbor)

    return []  # No path found