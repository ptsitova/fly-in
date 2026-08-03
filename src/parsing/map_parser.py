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
#     │   └───zone.py
#     │
#     └───parsing
#     │   │ 
#     │   │───__init__.py
#     │   │───map_parser.py
#     │   └───map_validate.py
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


# import sys
# from pathlib import Path
# from typing import Any
# from .map_validate import ValidateConfig
# from src.data_models.zone import Zone
# from src.data_models.connection import Connection


# class ConfigError(Exception):
#     """Custom error class for parsing errors."""
#     def __init__(self, message: str, line: int) -> None:
#         """Initialize parent Exception class with a custom message."""
#         if line != 0:
#             super().__init__(f"{message} (line {line})")
#         if line == 0:
#             super().__init__(f"{message}")


# class Config:
#     nb_drones: int
#     start_hub: Zone
#     hubs: list[Zone]
#     end_hub: Zone
#     connections: list[Connection]

#     def file_check(self, map_path: str) -> Path:
#         path = Path(map_path)
#         if not bool(path.is_file):
#             raise ValueError("'map' argument is not a file")
#         if not path.suffix == ".txt":
#             raise ValueError("map file extension should be '.txt'")
#         return path

#     def parse_from_file(self, map_path: str) -> None:
#         path = self.file_check(map_path)
#         raw_data: dict[str, Any] = dict()

#         try:
#             with path.open("r") as map_file:
#                 for i, map_line in enumerate(map_file, start=1):
#                     line = map_line.strip()
#                     # ------------------------------ check if the line is valid
#                     if not line or line.startswith("#"):
#                         continue  # Skip empty lines and comments
#                     if ":" not in line:
#                         raise ConfigError("Missing ':' separator", i)
#                     # ------------------------------------- get and clean input
#                     key, value = line.split(":", maxsplit=1)
#                     key = key.strip()
#                     value = value.strip()
#                     # ---------------------- place hub and connections in lists
#                     if key in ("hub", "connection"):
#                         if key not in raw_data:
#                             raw_data[key] = []  # creates a list
#                         raw_data[key].append(value)  # appends to it
#                         continue
#                     # ------------------------------------ check for duplicates
#                     if key in raw_data:
#                         raise ConfigError("Duplicate data is not allowed in "
#                                           "the configuration file. "
#                                           "Exception: hub, connection", i)
#                     if key == "nb_drones" and raw_data:
#                         raise ConfigError("'nb_drones' must be the first non-"
#                                           "comment line in the config file.", i)
#                     raw_data[key] = value

#         except FileNotFoundError:
#             print("ERROR: Configuration file is not found. " +
#                   f"Check the path: [{path}]")
#             sys.exit(1)

#         except ConfigError as e:
#             print(f"ERROR: Configuration file is not valid. {e}")
#             sys.exit(1)

#         except PermissionError:
#             print(f"ERROR: Permissions for file {path} are denied.")
#             sys.exit(1)

#         # print(f"Raw Data: {raw_data}\n")

#         try:
#             required_fields = ["nb_drones", "start_hub", "end_hub"]
#             for field in required_fields:
#                 if field not in raw_data:
#                     message: str = f"Missing required field: '{field}'"
#                     raise ConfigError(message, 0)

#             nb_drones = raw_data.get("nb_drones", 0)
#             start_hub = parse_zone(
#                 raw_data.get("start_hub", ""),
#                 start_end_hub=True
#                 )
#             end_hub = parse_zone(
#                 raw_data.get("end_hub", ""),
#                 start_end_hub=True
#                 )
#             hubs = [parse_zone(hub_str)
#                     for hub_str
#                     in raw_data.get("hub", [])]
#             connections = [parse_connection(conn_str)
#                            for conn_str
#                            in raw_data.get("connection", [])]

#             # ------------------------------------- Check for unique zone names
#             all_zones = [start_hub] + hubs + [end_hub]
#             zone_names = [zone.name for zone in all_zones]
#             unique_zone_names: set[str] = set(zone_names)

#             if len(zone_names) != len(unique_zone_names):
#                 duplicates = [name for name in zone_names
#                               if zone_names.count(name) > 1]
#                 raise ConfigError("Duplicate zone names found: "
#                                   f"{', '.join(duplicates)}", 0)
#             # ----------------------- Check if all connection zones are defined
#             for conn in connections:
#                 if conn.start not in unique_zone_names:
#                     raise ConfigError(f"Connection '{conn.start}-{conn.end}': "
#                                       f"Zone '{conn.start}' is not defined", 0)
#                 if conn.end not in unique_zone_names:
#                     raise ConfigError(f"Connection '{conn.start}-{conn.end}': "
#                                       f"Zone '{conn.end}' is not defined.", 0)
#             # --------------------------------- Check for duplicate connections
#             unique_connections = set()

#             for conn in connections:
#                 connection_pair = frozenset({conn.start, conn.end})
#                 if connection_pair in unique_connections:
#                     raise ConfigError(f"Duplicate connection: '{conn.start}-"
#                                       f"{conn.end}' (or '{conn.end}-"
#                                       f"{conn.start}') is already defined.", 0)
#                 unique_connections.add(connection_pair)

#             # ------------------------------------------ Validate with pydantic
#             validated_data = ValidateConfig(
#                 nb_drones=nb_drones,
#                 start_hub=start_hub,
#                 hubs=hubs,
#                 end_hub=end_hub,
#                 connections=connections,
#             )

#         except Exception as e:
#             print(f"ERROR: Configuration error. {e}")
#             sys.exit(1)

#         # ------------------------------------------ Store data in Config class
#         self.nb_drones = validated_data.nb_drones
#         self.start_hub = validated_data.start_hub
#         self.hubs = validated_data.hubs
#         self.end_hub = validated_data.end_hub
#         self.connections = validated_data.connections


# def parse_zone(zone_str: str, start_end_hub: bool = False) -> Zone:
#     parts = zone_str.split()

#     if len(parts) < 3:
#         raise ConfigError(f"Invalid zone format: '{zone_str}'. " +
#                           "Expected at least 3 parts (name, x, y).", 0)

#     name = parts[0]
#     x = int(parts[1])
#     y = int(parts[2])

#     # # ------------------------------------------------- Define default values
#     color = None
#     zone_type = "normal"
#     max_drones = 1 if not start_end_hub else None  # Not for start/endhub

#     # ---------------------------------------------------------- Parse metadata
#     metadata_parts = parts[3:] if len(parts) > 3 else []
#     for metadata in metadata_parts:
#     # -------------------------------------------------------- Check the syntax
#         if not (metadata.startswith("[") and metadata.endswith("]")):
#             raise ConfigError(f"Invalid metadata format in zone '{zone_str}'. "
#                               "Expected [key=value key=value].", 0)

#         metadata_content = metadata[1:-1].strip()
#         if "=" not in metadata_content:
#             raise ConfigError(f"Invalid metadata format in zone '{zone_str}'. "
#                               "Expected [key=value].", 0)
#     # -------------------------------------------- Get metadata's key and value
#         key, value = metadata_content.split("=", maxsplit=1)
#         key = key.strip()
#         value = value.strip()
#     # ----------------------------------------------------------- Set the color
#         if key == "color":
#             color = value
#     # ------------------------------------------------------- Set the zone type
#         elif key == "zone":
#             if value not in {"normal", "blocked", "restricted", "priority"}:
#                 raise ConfigError(f"Invalid zone type: '{value}'. Must be one "
#                                   "of: normal, blocked, restricted, priority."
#                                   , 0)
#             zone_type = value
#     # ------------------------------------------------ Set the Max drones value
#         elif key == "max_drones":
#             try:
#                 max_drones = int(value)
#                 if max_drones <= 0:
#                     raise ConfigError(f"Invalid max_drones: '{value}'. "
#                                       "Must be a positive integer.", 0)
#     # ------------------------------------------------------------ Catch errors
#             except ValueError:
#                 raise ConfigError(f"Invalid max_drones: '{value}'. "
#                                   "Must be an integer.", 0)
#         else:
#             raise ConfigError("Invalid metadata key in zone "
#                               f"'{zone_str}': '{key}'.", 0)
#     return Zone(
#         name=name,
#         x=x,
#         y=y,
#         color=color,
#         zone_type=zone_type,
#         max_drones=max_drones,
#         )


# def parse_connection(conn_str: str) -> Connection:
#     parts = conn_str.split(maxsplit=1)
#     connection = parts[0]

#     try:
#         start, end = connection.split("-")
#     except ValueError:
#         raise ConfigError(f"Invalid connection format: '{connection}'. "
#                           "Expected 'start-end'.", 0)

#     # ---------------------------------------------------- Define default value
#     max_link_capacity = 1

#     # ---------------------------------------------------------- Parse metadata
#     if len(parts) > 1:
#         metadata = parts[1].strip()
#         if not (metadata.startswith("[") and metadata.endswith("]")):
#             raise ConfigError("Invalid metadata format in connection "
#                               f"'{conn_str}'. Expected '[key=value]'.", 0)

#         metadata_content = metadata[1:-1].strip()  # ---------- Remove brackets
#         if "=" not in metadata_content:
#             raise ConfigError("Invalid metadata format in connection "
#                               f"'{conn_str}'. Expected 'key=value'.", 0)

#         key, value = metadata_content.split("=", maxsplit=1)
#         key = key.strip()
#         value = value.strip()

#         if key == "max_link_capacity":
#             try:
#                 max_link_capacity = int(value)
#                 if max_link_capacity <= 0:
#                     raise ConfigError(f"Invalid max_link_capacity: '{value}'. "
#                                       "Must be a positive integer.", 0)
#             except ValueError:
#                 raise ConfigError(f"Invalid max_link_capacity: '{value}'. "
#                                   "Must be an integer.", 0)
#         else:
#             raise ConfigError("Invalid metadata key in connection "
#                               f"'{conn_str}': '{key}'.", 0)

#     return Connection(
#         start=start,
#         end=end,
#         max_link_capacity=max_link_capacity,
#         )

from pathlib import Path
from typing import Any
from src.data_models.map_data import MapData
from src.data_models.zone import Zone
from src.data_models.connection import Connection
from .map_validate import ValidateConfig
from .utils import parse_zone, parse_connection


class ConfigError(Exception):
    def __init__(self,
                 message: str,
                 line: int) -> None:
        super().__init__(f"{message} (line {line})")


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
                      path: Path) -> dict[str, Any]:
        raw_data: dict[str, Any] = dict()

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
                    # ---------------------- place hub and connections in lists
                    if key in ("hub", "connection"):
                        if key not in raw_data:
                            raw_data[key] = []  # creates a list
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
                       raw_data: dict[str, Any]) -> ValidateConfig:
        try:
            required_fields = ["nb_drones", "start_hub", "end_hub"]
            for field in required_fields:
                if field not in raw_data:
                    raise ConfigError(f"Missing required field: '{field}'", 0)

            nb_drones = int(raw_data["nb_drones"])
            start_hub = parse_zone(raw_data["start_hub"], start_end_hub=True)
            end_hub = parse_zone(raw_data["end_hub"], start_end_hub=True)
            hubs = [parse_zone(hub_str) for hub_str in raw_data.get("hub", [])]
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
                        hubs: list[Zone],
                        end_hub: Zone) -> None:
        # ----------------------------------------- Check for unique zone names
        all_zones = [start_hub] + hubs + [end_hub]
        zone_names = [zone.name for zone in all_zones]
        unique_zone_names: set[str] = set(zone_names)

        if len(zone_names) != len(unique_zone_names):
            duplicates = [name for name in zone_names
                          if zone_names.count(name) > 1]
            raise ConfigError("Duplicate zone names found: "
                              f"{', '.join(duplicates)}", 0)

    def _validate_connections(self,
                              connections: list[Connection],
                              start_hub: Zone,
                              hubs: list[Zone],
                              end_hub: Zone) -> None:
        all_zones = [start_hub] + hubs + [end_hub]
        zone_names = [zone.name for zone in all_zones]
        unique_zone_names: set[str] = set(zone_names)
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
