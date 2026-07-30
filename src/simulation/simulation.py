from src.parsing.map_parser import Config
from src.data_models.drone import Drone


class Simulation:
    config: Config
    drones: list[Drone]

    def __init__(self, config: Config) -> None:
        self.config = config

    def create_drones(self) -> None:
        self.drones = list()
        for i in range(1, self.config.nb_drones + 1):
            self.drones.append(Drone(id=i, position=self.config.start_hub))
        print(self.drones)

    def run(self) -> None:
        pass

    def visualize(self) -> None:
        pass
