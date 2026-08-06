import sys
from src.parsing.map_parser import MapParser
from src.data_models.map_data import MapData
from src.simulation.simulation import Simulation

# from src.models.drone import Drone


class Map:
    pass


def main():
    if len(sys.argv) == 2:
        map_path: str = sys.argv[1]
    else:
        print("Usage: python main.py <config_file_path>")
        sys.exit(1)

    config = MapParser()
    print("Config class is initiated, but no Path was shared yet")
    map_data: MapData = config.parse_from_file(map_path)
    print("WE are HERE")

    simulation = Simulation(map_data)
    simulation.create_drones()
    simulation.set_the_graph()
    simulation.run()


    # ------------------------------------------------- Returns validated input

    print(f"Number of drones: {map_data.nb_drones}")
    print(f"Start hub: {map_data.start_hub}")
    print(f"End hub: {map_data.end_hub}")
    print(f"Hubs: {map_data.hubs}")
    print(f"Connections: {map_data.connections}")


if __name__ == "__main__":
    main()
