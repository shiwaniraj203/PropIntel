"""
Apartment Service — PropIntel
------------------------------
All business logic for apartments.
ML prediction is called here — routes stay thin.
"""

from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.apartment import Apartment
from app.schemas.apartment import ApartmentCreate, ApartmentUpdate
from app.ml.predictor import predict_apartment_type


def create_apartment(data: ApartmentCreate, db: Session) -> Apartment:
    """
    Create a new apartment.
    Automatically predicts apartment_type using K-Means before saving.
    """
    # 🔮 ML classification happens here
    predicted_type = predict_apartment_type(
        price=data.price,
        area=data.area,
        bedrooms=data.bedrooms,
        location_score=data.location_score
    )

    apartment = Apartment(
        title=data.title,
        price=data.price,
        area=data.area,
        bedrooms=data.bedrooms,
        location=data.location,
        location_score=data.location_score,
        amenities_score=data.amenities_score,
        apartment_type=predicted_type   # set by ML, not by admin input
    )
    db.add(apartment)
    db.commit()
    db.refresh(apartment)
    return apartment


def get_apartments(
    db: Session,
    apartment_type: str = None,
    min_price: float = None,
    max_price: float = None,
    location: str = None,
    page: int = 1,
    page_size: int = 10
) -> dict:
    """
    Get all apartments with optional filters and pagination.
    Returns a dict with items, total count, page info.
    """
    query = db.query(Apartment)

    # Apply filters if provided
    if apartment_type:
        query = query.filter(Apartment.apartment_type == apartment_type)
    if min_price is not None:
        query = query.filter(Apartment.price >= min_price)
    if max_price is not None:
        query = query.filter(Apartment.price <= max_price)
    if location:
        # Case-insensitive partial match
        query = query.filter(Apartment.location.ilike(f"%{location}%"))

    total = query.count()
    offset = (page - 1) * page_size
    items = query.offset(offset).limit(page_size).all()

    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size,
        "items": items
    }


def get_apartment_by_id(apartment_id: int, db: Session) -> Apartment:
    """Fetch single apartment or raise 404."""
    apt = db.query(Apartment).filter(Apartment.id == apartment_id).first()
    if not apt:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Apartment {apartment_id} not found"
        )
    return apt


def update_apartment(apartment_id: int, data: ApartmentUpdate, db: Session) -> Apartment:
    """
    Update apartment fields.
    If price/area/bedrooms/location_score changed → re-run ML prediction.
    """
    apt = get_apartment_by_id(apartment_id, db)

    # Apply only the fields that were sent
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(apt, field, value)

    # Re-classify if any ML-relevant field changed
    ml_fields = {"price", "area", "bedrooms", "location_score"}
    if ml_fields.intersection(update_data.keys()):
        apt.apartment_type = predict_apartment_type(
            price=apt.price,
            area=apt.area,
            bedrooms=apt.bedrooms,
            location_score=apt.location_score
        )

    db.commit()
    db.refresh(apt)
    return apt


def delete_apartment(apartment_id: int, db: Session):
    """Delete apartment or raise 404."""
    apt = get_apartment_by_id(apartment_id, db)
    db.delete(apt)
    db.commit()
    return {"message": f"Apartment {apartment_id} deleted successfully"}


def get_ml_insights(db: Session) -> dict:
    """
    Admin analytics powered by ML classification.
    Returns count and average price per apartment type.
    """
    results = (
        db.query(
            Apartment.apartment_type,
            func.count(Apartment.id).label("count"),
            func.avg(Apartment.price).label("avg_price"),
            func.min(Apartment.price).label("min_price"),
            func.max(Apartment.price).label("max_price"),
        )
        .group_by(Apartment.apartment_type)
        .all()
    )

    insights = []
    for row in results:
        insights.append({
            "type": row.apartment_type,
            "count": row.count,
            "avg_price_lakhs": round(row.avg_price, 2) if row.avg_price else 0,
            "min_price_lakhs": round(row.min_price, 2) if row.min_price else 0,
            "max_price_lakhs": round(row.max_price, 2) if row.max_price else 0,
        })

    # Also fetch apartment lists per type
    luxury     = db.query(Apartment).filter(Apartment.apartment_type == "Luxury").all()
    midrange   = db.query(Apartment).filter(Apartment.apartment_type == "Mid-range").all()
    budget     = db.query(Apartment).filter(Apartment.apartment_type == "Budget").all()

    return {
        "summary": insights,
        "luxury_count": len(luxury),
        "midrange_count": len(midrange),
        "budget_count": len(budget),
    }