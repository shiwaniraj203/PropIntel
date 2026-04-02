from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.database.db import Base


class Booking(Base):
    """
    Bookings table.
    - status: pending (default) → accepted or rejected by admin
    - Links user and apartment via foreign keys
    """
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    apartment_id = Column(Integer, ForeignKey("apartments.id"), nullable=False)
    status = Column(String, default="pending")    # pending / accepted / rejected

    # Relationships (optional but useful for joins)
    user = relationship("User")
    apartment = relationship("Apartment")