import uuid
from pydantic import BaseModel, EmailStr


class UserBase(BaseModel):
    email: EmailStr
    name: str | None = None
    avatar_url: str | None = None


class UserCreate(UserBase):
    google_id: str | None = None      # <- ya no es obligatorio
    microsoft_id: str | None = None   # <- nuevo
    provider: str | None = None       # <- nuevo


class User(UserBase):
    id: uuid.UUID

    class Config:
        from_attributes = True