from pydantic import BaseModel
from typing import Optional


class ApartmentCreate(BaseModel):
    """
    Request body when admin creates an apartment.
    apartment_type is NOT included — ML will predict it automatically.
    """
    title: str
    price: float          # in lakhs
    area: float           # sq ft
    bedrooms: int
    location: str         # Bangalore area name
    location_score: int   # 1-5
    amenities_score: int  # 1-5


class ApartmentUpdate(BaseModel):
    """All fields optional for partial updates (PUT)"""
    title: Optional[str] = None
    price: Optional[float] = None
    area: Optional[float] = None
    bedrooms: Optional[int] = None
    location: Optional[str] = None
    location_score: Optional[int] = None
    amenities_score: Optional[int] = None


class ApartmentOut(BaseModel):
    """Full apartment response including ML-predicted type"""
    id: int
    title: str
    price: float
    area: float
    bedrooms: int
    location: str
    location_score: int
    amenities_score: int
    apartment_type: Optional[str]

    class Config:
        from_attributes = True


class ApartmentFilter(BaseModel):
    """Query params for GET /apartments filtering"""
    apartment_type: Optional[str] = None   # Budget / Mid-range / Luxury
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    location: Optional[str] = None
    page: int = 1
    page_size: int = 10