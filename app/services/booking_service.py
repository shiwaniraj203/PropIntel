"""
Booking Service — PropIntel
----------------------------
Handles booking creation, user booking history,
and admin approve/reject actions.
"""

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.booking import Booking
from app.models.apartment import Apartment


def create_booking(user_id: int, apartment_id: int, db: Session) -> Booking:
    """
    User books an apartment.
    - Checks apartment exists
    - Checks user hasn't already booked the same apartment
    - Status starts as 'pending'
    """
    # Check apartment exists
    apt = db.query(Apartment).filter(Apartment.id == apartment_id).first()
    if not apt:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Apartment not found"
        )

    # Prevent duplicate bookings
    existing = db.query(Booking).filter(
        Booking.user_id == user_id,
        Booking.apartment_id == apartment_id
    ).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You have already booked this apartment"
        )

    booking = Booking(
        user_id=user_id,
        apartment_id=apartment_id,
        status="pending"
    )
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking


def get_user_bookings(user_id: int, db: Session) -> list:
    """Return all bookings for a specific user."""
    return db.query(Booking).filter(Booking.user_id == user_id).all()


def get_all_bookings(db: Session) -> list:
    """Admin: return all bookings across all users."""
    return db.query(Booking).all()


def update_booking_status(booking_id: int, new_status: str, db: Session) -> Booking:
    """
    Admin: approve or reject a booking.
    new_status must be 'accepted' or 'rejected'.
    """
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
        )

    if new_status not in ("accepted", "rejected"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Status must be 'accepted' or 'rejected'"
        )

    booking.status = new_status
    db.commit()
    db.refresh(booking)
    return booking