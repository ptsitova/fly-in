# Each zone must have a unique name and valid integer coordinates.
# Connections must link only previously defined zones using connection: <zone1>-<zone2>[metadata].
# The same connection must not appear more than once (e.g., a-b and b-a are considered duplicates).
# Any metadata block (e.g., [zone=... color=...] for zones, [max_link_capacity=...] for connections) must be syntactically valid.
# Zone types must be one of: normal, blocked, restricted, priority. Any invalid type must raise a parsing error.
# Capacity values (max_drones for zones, max_link_capacity for connections) must be positive integers.
# Any other parsing error must stop the program and return a clear error message indicating the line and cause.
import sys
from importlib import metadata, util
from pathlib import Path
from typing import NamedTuple, Optional
from typing_extensions import Self


def check_dependencies() -> bool:
    result: bool = True
    MODULES: dict[str, str] = {
        'pydantic': 'Data validation using Python type hints ready',
        'flake8': 'Python linting tool',
        'mypy': 'Static type checker for Python'
        }
    for module, description in MODULES.items():
        spec = util.find_spec(module)
        if spec is None:
            result = False
            print(f"[MISSING] {module}")
    return result


if check_dependencies() is True:
    from pydantic import (BaseModel,
                          PositiveInt,
                          Field,
                          ValidationError,
                          model_validator)  # type:ignore
else:
    print("Install dependencies with:")
    print("Makefile:\tmake install")
    sys.exit(1)


class ConfigError(Exception):
    pass


class Zone(BaseModel):
    # Regular Expression: asserts the string starts (^) and ends ($) with one
    # or more (+) characters that are not (^) whitespace (\s) or dashes (-)
    name: str = Field(pattern=r"^[^\s-]+$")
    x: int
    y: int
    color: Optional[str] = None
    zone_type: Optional[str] = "normal"
    max_drones: Optional[int] = 1


class Connection(BaseModel):
    start: str
    end: str
    max_link_capacity: Optional[int] = 1


class ValidateConfig(BaseModel):
    nb_drones: PositiveInt
    start_hub: Zone
    hubs: list[Zone]
    end_hub: Zone
    connections: list[Connection]


class Input(NamedTuple):
    nb_drones: int
    start_hub: Zone
    hubs: list[Zone]
    end_hub: Zone
    connections: list[Connection]


def parse_zone(zone_str: str, start_end_hub: bool = False) -> Zone:
    parts = zone_str.split()

    if len(parts) < 3:
        raise ConfigError(f"Invalid zone format: '{zone_str}'. " +
                          "Expected at least 3 parts (name, x, y).")

    name = parts[0]
    x = int(parts[1])
    y = int(parts[2])

    # --------------------------------------------------- Define default values
    color = None
    zone_type = "normal"
    max_drones = 1 if not start_end_hub else None  # Not for start/endhub

    # ---------------------------------------------------------- Parse metadata
    metadata_parts = parts[3:] if len(parts) > 3 else []
    for metadata in metadata_parts:
        if not (metadata.startswith("[") and metadata.endswith("]")):
            raise ConfigError(f"Invalid metadata format in zone '{zone_str}'. "
                              "Expected [key=value key=value].")

        metadata_content = metadata[1:-1].strip()
        if "=" not in metadata_content:
            raise ConfigError(f"Invalid metadata format in zone '{zone_str}'. "
                              "Expected [key=value].")

        key, value = metadata_content.split("=", maxsplit=1)
        key = key.strip()
        value = value.strip()

        if key == "color":
            color = value
        elif key == "zone":
            if value not in {"normal", "blocked", "restricted", "priority"}:
                raise ConfigError(f"Invalid zone type: '{value}'. Must be one "
                                  "of: normal, blocked, restricted, priority.")
            zone_type = value
        elif key == "max_drones":
            try:
                max_drones = int(value)
                if max_drones <= 0:
                    raise ConfigError(f"Invalid max_drones: '{value}'. "
                                      "Must be a positive integer.")
            except ValueError:
                raise ConfigError(f"Invalid max_drones: '{value}'. "
                                  "Must be an integer.")
        else:
            raise ConfigError("Invalid metadata key in zone "
                              f"'{zone_str}': '{key}'.")

    return Zone(
        name=name,
        x=x,
        y=y,
        color=color,
        zone_type=zone_type,
        max_drones=max_drones,
        )


def parse_connection(conn_str: str) -> Connection:
    parts = conn_str.split(maxsplit=1)
    connection = parts[0]

    try:
        start, end = connection.split("-")
    except ValueError:
        raise ConfigError(f"Invalid connection format: '{connection}'. "
                          "Expected 'start-end'.")

    # ---------------------------------------------------- Define default value
    max_link_capacity = 1

    # ---------------------------------------------------------- Parse metadata
    if len(parts) > 1:
        metadata = parts[1].strip()
        if not (metadata.startswith("[") and metadata.endswith("]")):
            raise ConfigError("Invalid metadata format in connection "
                              f"'{conn_str}'. Expected '[key=value]'.")

        metadata_content = metadata[1:-1].strip()  # ---------- Remove brackets
        if "=" not in metadata_content:
            raise ConfigError("Invalid metadata format in connection "
                              f"'{conn_str}'. Expected 'key=value'.")

        key, value = metadata_content.split("=", maxsplit=1)
        key = key.strip()
        value = value.strip()

        if key == "max_link_capacity":
            try:
                max_link_capacity = int(value)
                if max_link_capacity <= 0:
                    raise ConfigError(f"Invalid max_link_capacity: '{value}'. "
                                      "Must be a positive integer.")
            except ValueError:
                raise ConfigError(f"Invalid max_link_capacity: '{value}'. "
                                  "Must be an integer.")
        else:
            raise ConfigError("Invalid metadata key in connection "
                              f"'{conn_str}': '{key}'.")

    return Connection(
        start=start,
        end=end,
        max_link_capacity=max_link_capacity,
        )


def parse_map_file(file_path: Path) -> Input:
    raw_data: dict = dict()

    print("Map validation")
    print("=".center(30, "="))
    # -------- read from the config file and place all lines in a dict raw_data
    try:
        with file_path.open("r") as map_file:
            for i, map_line in enumerate(map_file, start=1):
                line = map_line.strip()
                # ---------------------------------- check if the line is valid
                if not line or line.startswith("#"):
                    continue  # Skip empty lines and comments
                if ":" not in line:
                    raise ConfigError(f"Check the line {i}: Missing ':'")
                # ----------------------------------------- get and clean input
                key, value = line.split(":", maxsplit=1)
                key = key.strip()
                value = value.strip()
                # -------------------------- place hub and connections in lists
                if key in ("hub", "connection"):
                    if key not in raw_data:
                        raw_data[key] = []  # creates a list
                    raw_data[key].append(value)  # appends to it
                    continue
                # ---------------------------------------- check for duplicates
                if key in raw_data:
                    raise ConfigError("Duplicate data is not allowed in the " +
                                      "configuration file. " +
                                      "Exception: hub, connection")
                if key == "nb_drones" and raw_data:
                    raise ConfigError(f"Check the line {i}: " +
                                      "'nb_drones' must be the first non-" +
                                      "comment line in the config file.")
                raw_data[key] = value

    except FileNotFoundError:
        print("ERROR: Configuration file is not found. " +
              f"Check the path: [{file_path}]")
        sys.exit(1)

    except ConfigError as e:
        print(f"ERROR: Configuration file is not valid. {e}")
        sys.exit(1)

    except PermissionError:
        print(f"ERROR: Permissions for file {file_path} are denied.")
        sys.exit(1)

    print(f"Raw Data: {raw_data}\n")

    required_fields = ["nb_drones", "start_hub", "end_hub"]
    for field in required_fields:
        if field not in raw_data:
            raise ConfigError(f"Missing required field: '{field}'")

    try:
        nb_drones = raw_data.get("nb_drones", 0)
        start_hub = parse_zone(raw_data.get("start_hub", ""), start_end_hub=True)
        end_hub = parse_zone(raw_data.get("end_hub", ""), start_end_hub=True)
        hubs = [parse_zone(hub_str) for hub_str in raw_data.get("hub", [])]
        connections = [parse_connection(conn_str)
                       for conn_str in raw_data.get("connection", [])]

        # ----------------------------------------- Check for unique zone names
        all_zones = [start_hub] + hubs + [end_hub]
        zone_names = [zone.name for zone in all_zones]
        unique_zone_names: set = set(zone_names)

        if len(zone_names) != len(unique_zone_names):
            # duplicates = [name for name in zone_names if zone_names.count(name) > 1]
            # raise ConfigError(f"Duplicate zone names found: {', '.join(duplicates)}")
            raise ConfigError(f"Duplicate zone names found. "
                              "All zone names must be unique.")
        # --------------------------- Check if all connection zones are defined
        for conn in connections:
            if conn.start not in unique_zone_names:
                raise ConfigError(f"Connection '{conn.start}-{conn.end}': "
                                  f"Zone '{conn.start}' is not defined.")
            if conn.end not in unique_zone_names:
                raise ConfigError(f"Connection '{conn.start}-{conn.end}': "
                                  f"Zone '{conn.end}' is not defined.")
        # ------------------------------------- Check for duplicate connections
        unique_connections = set()

        for conn in connections:
            connection_pair = frozenset({conn.start, conn.end})
            if connection_pair in unique_connections:
                raise ConfigError(f"Duplicate connection: '{conn.start}-"
                                  f"{conn.end}' (or '{conn.end}-"
                                  f"{conn.start}') is already defined.")
            unique_connections.add(connection_pair)

        # ---------------------------------------------- Validate with pydantic
        validated_data = ValidateConfig(
            nb_drones=nb_drones,
            start_hub=start_hub,
            hubs=hubs,
            end_hub=end_hub,
            connections=connections,
        )

        return Input(
            nb_drones=validated_data.nb_drones,
            start_hub=validated_data.start_hub,
            hubs=validated_data.hubs,
            end_hub=validated_data.end_hub,
            connections=validated_data.connections,
        )

    except ValidationError as e:
        print(f"ERROR: Validation failed. {e}")
        sys.exit(1)
    except Exception as e:
        print(f"ERROR: Unexpected error. {e}")
        sys.exit(1)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python script.py <config_file_path>")
        sys.exit(1)
    validated_input = parse_map_file(Path(sys.argv[1]))
    print("Validated Input:", validated_input)
