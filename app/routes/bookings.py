from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from app.database.db import get_db
from app.schemas.booking import BookingOut
from app.services.booking_service import create_booking, get_user_bookings
from app.services.auth_service import get_current_user
from app.models.user import User

router = APIRouter(tags=["Bookings"])


@router.post("/book/{apartment_id}", response_model=BookingOut, status_code=201)
def book_apartment(
    apartment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Book an apartment.
    - Booking starts with status 'pending'
    - Admin must approve or reject it
    - Cannot book the same apartment twice
    """
    return create_booking(
        user_id=current_user.id,
        apartment_id=apartment_id,
        db=db
    )


@router.get("/my-bookings", response_model=List[BookingOut])
def my_bookings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get all bookings made by the currently logged-in user.
    Shows status: pending / accepted / rejected
    """
    return get_user_bookings(user_id=current_user.id, db=db)