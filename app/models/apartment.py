from sqlalchemy import Column, Integer, String, Float
from app.database.db import Base


class Apartment(Base):
    """
    Apartments table.
    - apartment_type: auto-classified by K-Means as Budget / Mid-range / Luxury
    - location_score: 1-5, mapped from Bangalore area name
    - amenities_score: 1-5, based on features
    """
    __tablename__ = "apartments"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    price = Column(Float, nullable=False)          # price in lakhs
    area = Column(Float, nullable=False)            # total sq ft
    bedrooms = Column(Integer, nullable=False)
    location = Column(String, nullable=False)       # e.g. "Whitefield"
    location_score = Column(Integer, nullable=False)  # 1-5
    amenities_score = Column(Integer, nullable=False)  # 1-5
    apartment_type = Column(String, nullable=True)  # Budget / Mid-range / Luxury (set by ML)