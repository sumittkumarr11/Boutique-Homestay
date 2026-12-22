
from pydantic import BaseModel, Field


class PropertyCreate(BaseModel):
    title: str = Field(min_length=3, max_length=150)
    description: str = Field(min_length=10)
    location: str = Field(min_length=3, max_length=200)
    price_per_night: float = Field(gt=0)
    max_guests: int = Field(gt=0)
