from src.pathfinding.a_star import a_star, build_graph
from src.data_models.map_data import MapData
from src.data_models.drone import Drone


class Simulation:
    config: MapData
    drones: list[Drone]

    def __init__(self, config: MapData) -> None:
        self.config = config

    def create_drones(self) -> None:
        self.drones = list()

        print("\ncreating drones...")

        for i in range(1, self.config.nb_drones + 1):
            self.drones.append(Drone(id=i, position=self.config.start_hub))
        print(self.drones)

    def set_the_graph(self) -> None:

        print("\nsetting the graph...")

        graph, zone_map = build_graph(self.config.start_hub,
                                      self.config.end_hub,
                                      self.config.hubs,
                                      self.config.connections)
        print(graph)
        print()
        print(zone_map)

        print("\ncalculating the shortest path with A*...")

        path = a_star(graph,
                      zone_map,
                      self.config.start_hub,
                      self.config.end_hub)
        print(path)

    def run(self) -> None:
        pass

    def visualize(self) -> None:
        pass
