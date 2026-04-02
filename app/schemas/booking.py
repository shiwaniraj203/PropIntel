from pydantic import BaseModel
from typing import Optional


class BookingCreate(BaseModel):
    """Used internally — user just hits POST /book/{apartment_id}"""
    apartment_id: int


class BookingOut(BaseModel):
    """Booking response with nested user/apartment info"""
    id: int
    user_id: int
    apartment_id: int
    status: str

    class Config:
        from_attributes = True