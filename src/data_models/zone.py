from pydantic import BaseModel, Field
from typing import Optional


class Zone(BaseModel):
    # Regular Expression: asserts the string starts (^) and ends ($) with one
    # or more (+) characters that are not (^) whitespace (\s) or dashes (-)
    name: str = Field(pattern=r"^[^\s-]+$")
    x: int
    y: int
    color: Optional[str] = None
    zone_type: Optional[str] = "normal"
    max_drones: Optional[int] = 1

    print("I am validating the Zone")
