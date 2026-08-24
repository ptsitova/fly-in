import sys
from src.parsing.map_parser import MapParser
from src.data_models.map_data import MapData
from src.simulation.simulation import Simulation


class Map:
    pass


def main() -> None:
    if len(sys.argv) == 2:
        map_path: str = sys.argv[1]
    else:
        print("Usage: python main.py <config_file_path>")
        sys.exit(1)

    config = MapParser()

    map_data: MapData = config.parse_from_file(map_path)

    simulation = Simulation(map_data)
    simulation.create_drones()
    simulation.set_the_graph()
    simulation.calculate_shortest_path()
    simulation.run()


if __name__ == "__main__":
    main()
