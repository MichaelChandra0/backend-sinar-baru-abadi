from pydantic import BaseModel
from typing import Optional
from datetime import datetime


# --- SKEMA ADMIN & AUTH ---
class AdminCreate(BaseModel):
    username: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str


# --- SKEMA PRODUK (FR1.1) ---
class ProductResponse(BaseModel):
    id: int
    name: str
    category: str
    estimated_price: str  # Contoh: "Rp 150.000 - Rp 250.000 / meter"
    description: Optional[str] = None
    image_url: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# --- SKEMA TESTIMONI ---
class TestimonialResponse(BaseModel):
    id: int
    client_name: str
    project_category: str
    location: Optional[str] = None
    review_text: str
    image_url: str
    created_at: datetime

    class Config:
        from_attributes = True


class AboutUsCreate(BaseModel):
    title: str
    content: str
    image_url: Optional[str] = None


class AboutUsUpdate(AboutUsCreate):
    pass


class AboutUsResponse(AboutUsCreate):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ContactUsCreate(BaseModel):
    address: str
    phone: str
    email: Optional[str] = None
    whatsapp: Optional[str] = None
    maps_url: Optional[str] = None
    opening_hours: Optional[str] = None


class ContactUsUpdate(ContactUsCreate):
    pass


class ContactUsResponse(ContactUsCreate):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
