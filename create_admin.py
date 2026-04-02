"""
create_admin.py
----------------
Run this ONCE after starting the server to create your first admin user.

Usage:
    python create_admin.py

Change ADMIN_EMAIL and ADMIN_PASSWORD below before running.
"""

import sys
import os

# Make sure app is importable
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database.db import SessionLocal
from app.models.user import User
from app.core.security import hash_password

ADMIN_EMAIL    = "admin@propintel.com"
ADMIN_PASSWORD = "admin123"   # ← change this!


def create_admin():
    db = SessionLocal()
    try:
        existing = db.query(User).filter(User.email == ADMIN_EMAIL).first()
        if existing:
            print(f"⚠️  Admin already exists: {ADMIN_EMAIL}")
            return

        admin = User(
            email=ADMIN_EMAIL,
            hashed_password=hash_password(ADMIN_PASSWORD),
            role="admin"
        )
        db.add(admin)
        db.commit()
        print(f"✅ Admin created successfully!")
        print(f"   Email   : {ADMIN_EMAIL}")
        print(f"   Password: {ADMIN_PASSWORD}")
        print(f"   Login at: POST /login")
    finally:
        db.close()


if __name__ == "__main__":
    create_admin()