import sys
from src.parsing.map_parser import Config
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

    config = Config()
    print("Config class is initiated, but no Path was shared yet")
    config.parse_from_file(map_path)
    print("WE are HERE")

    simulation = Simulation(config)
    simulation.create_drones()

    # ------------------------------------------------- Returns validated input

    print(f"Number of drones: {config.nb_drones}")
    print(f"Start hub: {config.start_hub}")
    print(f"End hub: {config.end_hub}")
    print(f"Hubs: {config.hubs}")
    print(f"Connections: {config.connections}")


if __name__ == "__main__":
    main()
