from sqlalchemy import Column, Integer, String, Boolean
from app.database.db import Base


class User(Base):
    """
    Users table.
    - role: 'user' or 'admin'
    - is_active: can be used to ban users in future
    """
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(String, default="user")        # 'user' or 'admin'
    is_active = Column(Boolean, default=True)