from src.data_models.zone import Zone
from src.data_models.connection import Connection


class ConfigError(Exception):
    def __init__(self,
                 message: str,
                 line: int) -> None:
        if line != 0:
            super().__init__(f"{message} (line {line})")
        else:
            super().__init__(message)


def parse_zone(zone_str: str, nb_drones: int, start_end_hub: bool = False) -> Zone:

    parts = zone_str.split()

    if len(parts) < 3:
        raise ConfigError(f"Invalid zone format: '{zone_str}'. " +
                          "Expected at least 3 parts (name, x, y).", 0)

    # --------------------------------------------------- Define default values
    name = parts[0]
    x = int(parts[1])
    y = int(parts[2])
    color = "none"
    zone_type = "normal"
    max_drones = 1
    if start_end_hub == True:
        max_drones = nb_drones
    # --------------------------------- Exit earlier cause no metadata detected
    if len(parts) == 3:
        return Zone(
            name=name,
            x=x,
            y=y,
            color="none",
            zone_type="normal",
            max_drones=1,
            )
    if not (parts[3].startswith("[") and parts[-1].endswith("]")):
        raise ConfigError(f"Invalid metadata format in zone '{zone_str}'. "
                      "Expected [key=value key=value].", 0)

    # ---------------------------------------------------------- Parse metadata
    metadata_parts = zone_str.split("[")[1].strip("]")
    # print(metadata_parts)
    metadata_list = metadata_parts.split()

    # --------------------------- Splits on spaces and takes 3rd part(metadata)
    for metadata in metadata_list:
    # -------------------------------------------------------- Check the syntax
        if "=" not in metadata:
            raise ConfigError(f"Invalid metadata format in zone '{zone_str}'. "
                              "Expected [key=value].", 0)
    # -------------------------------------------- Get metadata's key and value
        key, value = metadata.split("=", maxsplit=1)
        key = key.strip()
        value = value.strip()
    # ----------------------------------------------------------- Set the color
        if key == "color":
            color = value
    # ------------------------------------------------------- Set the zone type
        elif key == "zone":
            if value not in {"normal", "blocked", "restricted", "priority"}:
                raise ConfigError(f"Invalid zone type: '{value}'. Must be one "
                                  "of: normal, blocked, restricted, priority."
                                  , 0)
            zone_type = value
    # ------------------------------------------------ Set the Max drones value
        elif key == "max_drones":
            try:
                if start_end_hub == True:
                    continue
                int_value = int(value) 
                if int_value <= 0:
                    raise ConfigError(f"Invalid max_drones: '{value}'. "
                                      "Must be a positive integer.", 0)
            except ValueError:
                raise ConfigError(f"Invalid max_drones: '{value}'. "
                                  "Must be an integer.", 0)
            max_drones = int_value
    # ------------------------------------------------------------ Catch errors
        else:
            raise ConfigError("Invalid metadata key in zone "
                              f"'{zone_str}': '{key}'.", 0)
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
                          "Expected 'start-end'.", 0)

    # ---------------------------------------------------- Define default value
    max_link_capacity = 1

    # ---------------------------------------------------------- Parse metadata
    if len(parts) > 1:
        metadata = parts[1].strip()
        if not (metadata.startswith("[") and metadata.endswith("]")):
            raise ConfigError("Invalid metadata format in connection "
                              f"'{conn_str}'. Expected '[key=value]'.", 0)

        metadata_content = metadata[1:-1].strip()  # ---------- Remove brackets
        if "=" not in metadata_content:
            raise ConfigError("Invalid metadata format in connection "
                              f"'{conn_str}'. Expected 'key=value'.", 0)

        key, value = metadata_content.split("=", maxsplit=1)
        key = key.strip()
        value = value.strip()

        if key == "max_link_capacity":
            try:
                max_link_capacity = int(value)
                if max_link_capacity <= 0:
                    raise ConfigError(f"Invalid max_link_capacity: '{value}'. "
                                      "Must be a positive integer.", 0)
            except ValueError:
                raise ConfigError(f"Invalid max_link_capacity: '{value}'. "
                                  "Must be an integer.", 0)
        else:
            raise ConfigError("Invalid metadata key in connection "
                              f"'{conn_str}': '{key}'.", 0)

    return Connection(
        start=start,
        end=end,
        max_link_capacity=max_link_capacity,
        )
