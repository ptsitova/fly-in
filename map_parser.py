import sys
from importlib import metadata, util
from pathlib import Path
from typing import NamedTuple


def check_dependencies() -> bool:
    print("\nChecking dependencies:")
    result: bool = True
    MODULES: dict[str, str] = {
        'pydantic': 'Data validation using Python type hints ready',
        }
    for module, description in MODULES.items():
        spec = util.find_spec(module)
        if spec is None:
            result = False
            print(f"[MISSING] {module}")
        else:
            version = metadata.version(module)
            print(f"[OK] {module} ({version}) - {description}")
    print()
    return result


if check_dependencies() is True:
    from pydantic import (BaseModel,
                          PositiveInt,
                          Field,
                          model_validator,
                          ValidationError)  # type:ignore
else:
    print("Install dependencies with:")
    print("pip:\t\tpip install -U pydantic")
    sys.exit(1)


class ConfigError(Exception):
    pass


# The first line must define the number of drones using nb_drones: <positive_integer>.
# The program must be able to handle any number of drones.
# There must be exactly one start_hub: zone and one end_hub: zone.
# Each zone must have a unique name and valid integer coordinates.
# Zone names can use any valid characters except dashes and spaces.
# Connections must link only previously defined zones using connection: <zone1>-<zone2>[metadata].
# The same connection must not appear more than once (e.g., a-b and b-a are considered duplicates).
# Any metadata block (e.g., [zone=... color=...] for zones, [max_link_capacity=...] for connections) must be syntactically valid.
# Zone types must be one of: normal, blocked, restricted, priority. Any invalid type must raise a parsing error.
# Capacity values (max_drones for zones, max_link_capacity for connections) must be positive integers.
# Any other parsing error must stop the program and return a clear error message indicating the line and cause.

# class ValidateConfig(BaseModel):
#   nb_drones: PositiveInt
#   start_hub: 


# def parse_map_file(file_path: Path) -> Input[NamedTuple]:
def parse_map_file(file_path: Path) -> None:
    # validated_data: Input
    raw_data: dict[str,str] = dict()

    print("Map validation")
    print("=".center(30, "="))

    try:
        with file_path.open("r") as map_file:
            for i, map_line in enumerate(map_file, start=1):
                line = map_line.strip()

                if not line or line.startswith("#"):
                    continue
                if ":" not in line:
                    raise ConfigError(f"Check the line {i}.")

                key, value = line.split(":", maxsplit=1)

                if key == "hub" or key == "connection":
                    key = key.strip()
                    if key in raw_data:
                        if not isinstance(raw_data[key], list):
                            raw_data[key] = [raw_data[key]]
                        raw_data[key].append(value.strip())
                        continue

                if key in raw_data and (key != "hub" or key != "connection"):
                    raise ConfigError("Duplicate data is not allowed in the " +
                                      "configuration file. " +
                                      "Exception: hub, connection")
                raw_data[key.strip()] = value.strip()

    except FileNotFoundError:
        print("ERROR: Configuration file is not found. " +
              f"Check the path: [{file_path}]")
        sys.exit()

    except ConfigError as e:
        print(f"ERROR: Configuration file is not valid. {e}")
        sys.exit()

    except PermissionError:
        raise ConfigError(f"Permissions to file {file_path} are denied.")

    print(raw_data)
    # for i, line in enumerate(raw_data, start=1):
    #   try:
    #       validated_data = ValidateConfig(**line) # dict >>> kwargs
    #       print(f"nb_drones: {validated_data.nb_drones}")
    #       print(f"start_hub_name: {validated_data.start_hub_name}")
    #       print(f"start_hub_coord: {validated_data.start_hub_coord}")
    #       print(f"start_hub_color: {validated_data.start_hub_color}")
    #   except ValidationError as e:
    #       print(f"Invalid configuration. Check the line {i}:"
    #             f"\n{e.errors()[0]['msg']}")


if __name__ == "__main__":
    parse_map_file(Path(sys.argv[1]))
