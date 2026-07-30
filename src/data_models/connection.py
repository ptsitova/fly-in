from typing import Optional
from pydantic import BaseModel


class Connection(BaseModel):
    start: str
    end: str
    max_link_capacity: Optional[int] = 1

    print("I am validating the connection")
