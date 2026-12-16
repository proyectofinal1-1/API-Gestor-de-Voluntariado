from pydantic import BaseModel, Field, EmailStr
from typing import Optional


class ClassCreate(BaseModel):
    name: str = Field(min_length=1, max_length=50)


class VolunteerCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    phone: Optional[str] = None
    empresa: str = Field(min_length=1, max_length=150)
    description: Optional[str] = None
    privacidad: bool
    activities: list[int] = Field(min_length=1, max_length=3)
    disponibilidad: Optional[list[str]] = Field(min_length=1, max_length=7)


class VolunteerUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    empresa: Optional[str] = None
    description: Optional[str] = None
    privacidad: Optional[bool] = None
    disponibilidad: Optional[list[str]] = None