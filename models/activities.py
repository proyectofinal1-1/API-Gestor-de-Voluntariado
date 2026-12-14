from pydantic import BaseModel, Field
from typing import Optional, List


class Activity(BaseModel):
    title: str = Field(min_length=1)
    description: str = Field(min_length=1)
    date: str
    start_time: str
    location: str = Field(min_length=1)
    spots: int = Field(ge=1)
    category: str = Field(min_length=1)
    modality: str = Field(min_length=1)
    image: str = Field(min_length=1)

    class_ids: list[int] = Field(default_factory=list)