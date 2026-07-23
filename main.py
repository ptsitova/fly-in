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
    config.parse_from_file(map_path)

    simulation = Simulation(config)

    # ------------------------------------------------- Returns validated input

    print(f"Number of drones: {config.nb_drones}")
    print(f"Start hub: {config.start_hub}")
    print(f"End hub: {config.end_hub}")
    print(f"Hubs: {config.hubs}")
    print(f"Connections: {config.connections}")

    # -------------------------------- Create drones (D1, D2, ...) at start_hub
    # drones = []
    # for i in range(config.nb_drones):
    #     drone = Drone(id=f"D{i+1}", current_zone=config.start_hub)
    #     drones.append(drone)

if __name__ == "__main__":
    main()
