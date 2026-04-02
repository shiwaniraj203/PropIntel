from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from app.database.db import get_db
from app.schemas.apartment import ApartmentCreate, ApartmentUpdate, ApartmentOut
from app.schemas.booking import BookingOut
from app.services.apartment_service import (
    create_apartment, update_apartment,
    delete_apartment, get_ml_insights
)
from app.services.booking_service import get_all_bookings, update_booking_status
from app.services.auth_service import get_current_admin
from app.models.user import User

router = APIRouter(prefix="/admin", tags=["Admin"])


# ─── Apartment Management ───────────────────────────────────────────────────

@router.post("/apartment", response_model=ApartmentOut, status_code=201)
def add_apartment(
    data: ApartmentCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
):
    """
    Admin: Add a new apartment listing.
    ML model automatically predicts and sets apartment_type
    (Budget / Mid-range / Luxury) — no need to specify it manually.
    """
    return create_apartment(data, db)


@router.put("/apartment/{apartment_id}", response_model=ApartmentOut)
def edit_apartment(
    apartment_id: int,
    data: ApartmentUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
):
    """
    Admin: Update apartment details.
    If price, area, bedrooms, or location_score changes,
    the ML model re-classifies the apartment automatically.
    """
    return update_apartment(apartment_id, data, db)


@router.delete("/apartment/{apartment_id}")
def remove_apartment(
    apartment_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
):
    """Admin: Delete an apartment listing."""
    return delete_apartment(apartment_id, db)


# ─── Booking Management ─────────────────────────────────────────────────────

@router.get("/bookings", response_model=List[BookingOut])
def all_bookings(
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
):
    """Admin: View all bookings across all users."""
    return get_all_bookings(db)


@router.post("/booking/{booking_id}/approve", response_model=BookingOut)
def approve_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
):
    """Admin: Approve a pending booking."""
    return update_booking_status(booking_id, "accepted", db)


@router.post("/booking/{booking_id}/reject", response_model=BookingOut)
def reject_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
):
    """Admin: Reject a pending booking."""
    return update_booking_status(booking_id, "rejected", db)


# ─── ML Insights ────────────────────────────────────────────────────────────

@router.get("/insights")
def ml_insights(
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
):
    """
    Admin: View ML-powered analytics.
    Returns:
    - Count of apartments per category
    - Average, min, max price per category
    - Total counts for Budget / Mid-range / Luxury
    """
    return get_ml_insights(db)