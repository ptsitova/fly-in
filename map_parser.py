import sys
from importlib import metadata, util
from pathlib import Path
from typing import NamedTuple, Optional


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
                          ValidationError)  # type:ignore
else:
    print("Install dependencies with:")
    print("Makefile:\tmake install")
    sys.exit(1)


# Each zone must have a unique name and valid integer coordinates.
# Connections must link only previously defined zones using connection: <zone1>-<zone2>[metadata].
# The same connection must not appear more than once (e.g., a-b and b-a are considered duplicates).
# Any metadata block (e.g., [zone=... color=...] for zones, [max_link_capacity=...] for connections) must be syntactically valid.
# Zone types must be one of: normal, blocked, restricted, priority. Any invalid type must raise a parsing error.
# Capacity values (max_drones for zones, max_link_capacity for connections) must be positive integers.
# Any other parsing error must stop the program and return a clear error message indicating the line and cause.


class ConfigError(Exception):
    pass


class Zone(BaseModel):
    name: str = Field(pattern=r"^[^\s-]+$")  # asserts the string starts (^) and ends ($) with one or more (+) characters that are not (^) whitespace (\s) or dashes (-)
    x: int
    y: int
    color: Optional[str] = None


class Connection(BaseModel):
    c_start: str
    c_end: str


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


def parse_zone(zone_str: str) -> Zone:
    parts = zone_str.split()
    name = parts[0]
    x = int(parts[1])
    y = int(parts[2])
    color = parts[3].strip("[]") if len(parts) > 3 else None
    return Zone(name=name, x=x, y=y, color=color)


def parse_connection(conn_str: str) -> Connection:
    start, end = conn_str.split("-")
    return Connection(c_start=start, c_end=end)


def parse_map_file(file_path: Path) -> Input[NamedTuple]:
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
                    continue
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
                raw_data[key] = value

    except FileNotFoundError:
        print("ERROR: Configuration file is not found. " +
              f"Check the path: [{file_path}]")
        sys.exit()

    except ConfigError as e:
        print(f"ERROR: Configuration file is not valid. {e}")
        sys.exit()

    except PermissionError:
        print(f"Permissions for file {file_path} are denied.")
        sys.exit()

    print(f"Raw Data: {raw_data}\n")

    try:
        nb_drones = raw_data.get("nb_drones", 0)
        start_hub = parse_zone(raw_data.get("start_hub", ""))
        end_hub = parse_zone(raw_data.get("end_hub", ""))
        hubs = [parse_zone(hub_str) for hub_str in raw_data.get("hub", [])]
        connections = [parse_connection(conn_str) for conn_str in raw_data.get("connection", [])]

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
