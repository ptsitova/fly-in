from src.parsing.map_parser import Config


class Simulation:
    config: Config

    def __init__(self, config: Config) -> None:
        self.config = config

    def run(self) -> None:
        pass

    def visualize(self) -> None:
        pass
