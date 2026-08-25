from pydantic import BaseModel, Field, PrivateAttr
from typing import Optional, Any


class Zone(BaseModel):
    # Regular Expression(r): asserts the string starts (^), ends ($) with one
    # or more (+) characters that are not (^) whitespace (\s) or dashes (-)
    name: str = Field(pattern=r"^[^\s-]+$")
    x: int
    y: int
    # ------------------------------------------ Accept only single-word colors
    color: str = Field(pattern=r"^\S+$")
    zone_type: Optional[str] = Field(
        default="normal",
        pattern=r"^(normal|blocked|restricted|priority)$"
        )
    # ---------------------------------------------- Default to 1, must be >= 1
    max_drones: Optional[int] = Field(default=1, ge=1)
    # ------------------------------- Runtime state (not validated by Pydantic)
    _current_drones: int = PrivateAttr(default=0)

    def __init__(self,
                 **data: Any) -> None:
        """Initialize runtime state"""
        super().__init__(**data)
        self._current_drones = 0

    @property
    def current_drones(self) -> int:
        """Public property to access _current_drones"""
        return self._current_drones

    @current_drones.setter
    def current_drones(self,
                       value: int) -> None:
        """Setter for _current_drones"""
        self._current_drones = value
