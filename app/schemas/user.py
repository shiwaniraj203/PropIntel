from pydantic import BaseModel, EmailStr


class UserRegister(BaseModel):
    """Request body for POST /register"""
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    """Request body for POST /login"""
    email: EmailStr
    password: str


class UserOut(BaseModel):
    """What we return about a user (never expose password)"""
    id: int
    email: str
    role: str

    class Config:
        from_attributes = True


class Token(BaseModel):
    """JWT token response"""
    access_token: str
    token_type: str = "bearer"