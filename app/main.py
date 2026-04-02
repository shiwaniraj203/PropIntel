"""
PropIntel — Apartment Intelligence Platform
============================================
FastAPI entry point.
- Creates DB tables on startup
- Loads ML model on startup
- Registers all routers
"""

from fastapi import FastAPI
from contextlib import asynccontextmanager

from app.database.db import Base, engine
from app.routes import auth, apartments, bookings, admin
from app.ml.predictor import load_model

# Import models so SQLAlchemy knows about them before create_all
from app.models import user, apartment, booking  # noqa: F401


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Runs on startup:
    1. Create all DB tables (safe — does nothing if they exist)
    2. Load the trained K-Means model into memory
    """
    print("🚀 Starting PropIntel...")
    Base.metadata.create_all(bind=engine)
    print("✅ Database tables ready.")
    load_model()
    yield
    print("👋 PropIntel shutting down.")


app = FastAPI(
    title="PropIntel — Apartment Intelligence Platform",
    description="""
    A real-world apartment rental backend for Bangalore,
    enhanced with K-Means ML for auto-classification of apartments
    into **Budget**, **Mid-range**, and **Luxury** tiers.

    ## Features
    - JWT Authentication (register / login)
    - Browse & filter apartments by type, price, location
    - Book apartments (admin approve/reject)
    - Admin: manage listings, view ML insights
    - ML auto-classifies every apartment on creation
    """,
    version="1.0.0",
    lifespan=lifespan
)

# Register all routers
app.include_router(auth.router)
app.include_router(apartments.router)
app.include_router(bookings.router)
app.include_router(admin.router)


@app.get("/", tags=["Health"])
def root():
    """Health check endpoint."""
    return {
        "project": "PropIntel",
        "status": "running",
        "docs": "/docs",
        "version": "1.0.0"
    }