from enum import Enum
from typing import List, Tuple

from redis_om import Field, JsonModel


class Recipe(JsonModel):
    name: str = Field(index=True, full_text_search=False)
    ingredients: List[str]
    img_url: str
    instructions: str = Field(index=True)
