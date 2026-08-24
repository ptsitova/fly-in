# g_fly_in
# │
# │───README.md
# │───Makefile
# │───.gitignore
# │───requirements.txt
# │───main.py
# │
# └───maps
# │   │
# │   └───test_map.txt
# │ 
# │   
# └───src
#     │
#     └───data_models
#     │   │ 
#     │   │───__init__.py
#     │   │───connection.py
#     │   │───drone.py
#     │   │───map_data.py
#     │   └───zone.py
#     │
#     └───parsing
#     │   │ 
#     │   │───__init__.py
#     │   │───map_parser.py
#     │   │───map_validate.py
#     │   └───utils.py
#     │
#     └───pathfinding
#     │   │ 
#     │   │───__init__.py
#     │   │───a_star.py
#     │   └───pathfinding_utils.py
#     │
#     └───simulation
#         │ 
#         │───__init__.py
#         └───simulation.py

import sys
from pathlib import Path
from typing import Any, List, Dict, Set
from src.data_models.map_data import MapData
from src.data_models.zone import Zone
from src.data_models.connection import Connection
from src.parsing.map_validate import ValidateConfig
from src.parsing.utils import parse_zone, parse_connection, ConfigError


class MapParser:
    def __init__(self) -> None:
        # --------------------------- initiate MapData class and set it to None
        self.data: MapData | None = None

    def parse_from_file(self,
                        map_path: str) -> MapData:
        path = self._file_check(map_path)
        raw_data = self._get_raw_data(path)
        validated_data = self._validate_data(raw_data)
        self.data = MapData(
            nb_drones=validated_data.nb_drones,
            start_hub=validated_data.start_hub,
            hubs=validated_data.hubs,
            end_hub=validated_data.end_hub,
            connections=validated_data.connections,
        )
        # print(self.data)
        return self.data

    def _file_check(self,
                    map_path: str) -> Path:
        path = Path(map_path)
        if not path.is_file():
            raise ConfigError("'map' argument is not a file", 0)
        if path.suffix != ".txt":
            raise ConfigError("map file extension should be '.txt'", 0)
        return path

    def _get_raw_data(self,
                      path: Path) -> Dict[str, Any]:
        raw_data: Dict[str, Any] = dict()

        try:
            with path.open("r") as map_file:
                for i, map_line in enumerate(map_file, start=1):
                    line = map_line.strip()
                    # ------------------------------ check if the line is valid
                    if not line or line.startswith("#"):
                        continue  # Skip empty lines and comments
                    if ":" not in line:
                        raise ConfigError("Missing ':' separator", i)
                    # ------------------------------------- get and clean input
                    key, value = line.split(":", maxsplit=1)
                    key = key.strip()
                    value = value.strip()
                    # ---------------------- place hub and connections in Lists
                    if key in ("hub", "connection"):
                        if key not in raw_data:
                            raw_data[key] = []  # creates a List
                        raw_data[key].append(value)  # appends to it
                        continue
                    # ------------------------------------ check for duplicates
                    if key in raw_data:
                        raise ConfigError("Duplicate data is not allowed in the configuration file. Exception: hub, connection", i)
                    if key == "nb_drones" and raw_data:
                        raise ConfigError("'nb_drones' must be the first non-comment line in the config file.", i)
                    raw_data[key] = value

        except FileNotFoundError:
            print("ERROR: Configuration file is not found. " +
                  f"Check the path: [{path}]")
            sys.exit(1)

        except ConfigError as e:
            print(f"ERROR: Configuration file is not valid. {e}")
            sys.exit(1)

        except PermissionError:
            print(f"ERROR: Permissions for file {path} are denied.")
            sys.exit(1)

        # print(f"Raw Data: {raw_data}\n")

        return raw_data

    def _validate_data(self,
                       raw_data: Dict[str, Any]) -> ValidateConfig:
        try:
            required_fields = ["nb_drones", "start_hub", "end_hub"]
            for field in required_fields:
                if field not in raw_data:
                    raise ConfigError(f"Missing required field: '{field}'", 0)

            nb_drones = int(raw_data["nb_drones"])
            start_hub = parse_zone(raw_data["start_hub"], nb_drones, start_end_hub=True)
            end_hub = parse_zone(raw_data["end_hub"], nb_drones, start_end_hub=True)
            hubs = [parse_zone(hub_str,  nb_drones) for hub_str in raw_data.get("hub", [])]
            connections = [parse_connection(conn_str)
                           for conn_str in raw_data.get("connection", [])]

            self._validate_zones(start_hub, hubs, end_hub)
            self._validate_connections(connections, start_hub, hubs, end_hub)

        except Exception as e:
            print(f"ERROR: Configuration error. {e}")
            sys.exit(1)

        return ValidateConfig(
            nb_drones=nb_drones,
            start_hub=start_hub,
            hubs=hubs,
            end_hub=end_hub,
            connections=connections,
        )

    def _validate_zones(self,
                        start_hub: Zone,
                        hubs: List[Zone],
                        end_hub: Zone) -> None:
        # ----------------------------------------- Check for unique zone names
        all_zones = [start_hub] + hubs + [end_hub]
        zone_names = [zone.name for zone in all_zones]
        unique_zone_names: Set[str] = set(zone_names)

        if len(zone_names) != len(unique_zone_names):
            duplicates = [name for name in zone_names
                          if zone_names.count(name) > 1]
            raise ConfigError("Duplicate zone names found: "
                              f"{', '.join(duplicates)}", 0)

    def _validate_connections(self,
                              connections: List[Connection],
                              start_hub: Zone,
                              hubs: List[Zone],
                              end_hub: Zone) -> None:
        all_zones = [start_hub] + hubs + [end_hub]
        zone_names = [zone.name for zone in all_zones]
        unique_zone_names: Set[str] = set(zone_names)
        unique_connections = set()

        for conn in connections:
            # ----------------------- Check if all connection zones are defined
            if conn.start not in unique_zone_names:
                raise ConfigError(f"Connection '{conn.start}-{conn.end}': "
                                  f"Zone '{conn.start}' is not defined", 0)
            if conn.end not in unique_zone_names:
                raise ConfigError(f"Connection '{conn.start}-{conn.end}': "
                                  f"Zone '{conn.end}' is not defined.", 0)

            # --------------------------------- Check for duplicate connections
            connection_pair = frozenset({conn.start, conn.end})

            if connection_pair in unique_connections:
                raise ConfigError(f"Duplicate connection: '{conn.start}-"
                                  f"{conn.end}' (or '{conn.end}-"
                                  f"{conn.start}') is already defined.", 0)
            unique_connections.add(connection_pair)
