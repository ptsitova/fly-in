from typing import Any
from pydantic import BaseModel, Field, PrivateAttr


class Connection(BaseModel):
    start: str
    end: str
    max_link_capacity: int = Field(default=1, ge=1)  # Default 1, must be >= 1
    _current_drones: int = PrivateAttr(default=0)  # Runtime state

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

    def is_full(self) -> bool:
        return self.current_drones >= self.max_link_capacity
