from pydantic import BaseModel, Field
from datetime import date


class BookingCreate(BaseModel):
    property_id: int
    check_in: date
    check_out: date
    guests: int = Field(gt=0)