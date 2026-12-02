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
