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


class AboutUsTextItem(BaseModel):
    title: str
    description: str


class AboutUsServiceItem(BaseModel):
    label: str
    description: str


class AboutUsHero(BaseModel):
    eyebrow: str
    title: str
    description: str


class AboutUsProfile(BaseModel):
    eyebrow: str
    title: str
    paragraphs: list[str]
    image_url: Optional[str] = None
    image_caption: str
    footnote: str


class AboutUsValues(BaseModel):
    eyebrow: str
    items: list[AboutUsTextItem]


class AboutUsQuality(BaseModel):
    eyebrow: str
    title: str
    description: str
    footnotes: list[str]
    items: list[AboutUsTextItem]


class AboutUsServices(BaseModel):
    eyebrow: str
    title: str
    subtext: list[str]
    items: list[AboutUsServiceItem]


class AboutUsPageContent(BaseModel):
    hero: AboutUsHero
    profile: AboutUsProfile
    values: AboutUsValues
    quality: AboutUsQuality
    services: AboutUsServices


class AboutUsPageContentResponse(BaseModel):
    content: AboutUsPageContent
    updated_at: Optional[datetime] = None


class ContactHoursItem(BaseModel):
    day: str
    time: str


class ContactLinkItem(BaseModel):
    label: str
    value: str
    href: str


class ContactPreparationItem(BaseModel):
    title: str
    description: str


class ContactWorkshopContent(BaseModel):
    eyebrow: str
    title: str
    map_embed_url: str
    address_label: str
    address: str
    map_note: str
    maps_link_label: str
    maps_url: str
    hours_eyebrow: str
    hours_title: str
    schedule: list[ContactHoursItem]
    visit_title: str
    visit_description: str


class ContactOfficialContent(BaseModel):
    eyebrow: str
    title: str
    description: str
    links: list[ContactLinkItem]


class ContactPreparationContent(BaseModel):
    eyebrow: str
    title: str
    description: str
    steps: list[ContactPreparationItem]


class ContactPageContent(BaseModel):
    workshop: ContactWorkshopContent
    official: ContactOfficialContent
    preparation: ContactPreparationContent


class ContactPageContentResponse(BaseModel):
    content: ContactPageContent
    updated_at: Optional[datetime] = None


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
