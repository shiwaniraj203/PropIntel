from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.database.db import get_db
from app.schemas.apartment import ApartmentOut
from app.services.apartment_service import get_apartments, get_apartment_by_id
from app.services.auth_service import get_current_user
from app.models.user import User

router = APIRouter(tags=["Apartments"])


@router.get("/apartments")
def list_apartments(
    apartment_type: Optional[str] = Query(None, description="Budget / Mid-range / Luxury"),
    min_price: Optional[float] = Query(None, description="Minimum price in lakhs"),
    max_price: Optional[float] = Query(None, description="Maximum price in lakhs"),
    location: Optional[str] = Query(None, description="Bangalore area, e.g. Whitefield"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=50, description="Results per page"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get all apartments with optional filters.
    Supports filtering by type, price range, location.
    Results are paginated.

    Example: GET /apartments?apartment_type=Luxury&location=Whitefield&page=1
    """
    return get_apartments(
        db=db,
        apartment_type=apartment_type,
        min_price=min_price,
        max_price=max_price,
        location=location,
        page=page,
        page_size=page_size
    )


@router.get("/apartments/{apartment_id}", response_model=ApartmentOut)
def get_apartment(
    apartment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get full details of a single apartment by ID.
    Includes ML-predicted apartment_type.
    """
    return get_apartment_by_id(apartment_id, db)