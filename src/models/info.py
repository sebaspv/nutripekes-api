from enum import Enum
from typing import List, Tuple

from redis_om import Field, JsonModel


class Color(str, Enum):
    RED = "R"
    YELLOW = "Y"
    GREEN = "G"


class Tarjeta(JsonModel):
    title: str = Field(index=True, full_text_search=False)
    content: List[Tuple[str, str]]
    color: Color = Field(index=True)
