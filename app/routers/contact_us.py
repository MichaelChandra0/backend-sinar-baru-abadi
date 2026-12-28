from copy import deepcopy
import re
from typing import List
from urllib.parse import quote_plus

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import auth, models, schemas
from app.database import get_db
from app.defaults import DEFAULT_CONTACT_PAGE_CONTENT

router = APIRouter(prefix="/api/contact-us", tags=["Hubungi Kami"])


@router.get(
    "/content",
    response_model=schemas.ContactPageContentResponse,
    summary="Get Contact Page Content",
)
def get_contact_page_content(db: Session = Depends(get_db)):
    document = (
        db.query(models.ContactPageContent)
        .filter(models.ContactPageContent.key == "contact-us")
        .first()
    )
    if document:
        return {"content": document.content, "updated_at": document.updated_at}

    content = deepcopy(DEFAULT_CONTACT_PAGE_CONTENT)
    legacy_entry = (
        db.query(models.ContactUs).order_by(models.ContactUs.id.asc()).first()
    )
    if legacy_entry:
        encoded_address = quote_plus(legacy_entry.address)
        content["workshop"]["address"] = legacy_entry.address
        content["workshop"]["map_embed_url"] = (
            "https://maps.google.com/maps?"
            f"q={encoded_address}&z=16&output=embed"
        )
        if legacy_entry.maps_url:
            content["workshop"]["maps_url"] = legacy_entry.maps_url
        else:
            content["workshop"]["maps_url"] = (
                f"https://maps.google.com/?q={encoded_address}"
            )
        if legacy_entry.opening_hours:
            content["workshop"]["schedule"] = [
                {"day": "Jam operasional", "time": legacy_entry.opening_hours}
            ]

        contact_links = content["official"]["links"]
        if legacy_entry.whatsapp:
            whatsapp_number = re.sub(r"\D", "", legacy_entry.whatsapp)
            if whatsapp_number.startswith("0"):
                whatsapp_number = f"62{whatsapp_number[1:]}"
            if whatsapp_number:
                contact_links[0]["value"] = legacy_entry.whatsapp
                contact_links[0]["href"] = f"https://wa.me/{whatsapp_number}"
        if legacy_entry.phone:
            phone_number = re.sub(r"[^\d+]", "", legacy_entry.phone)
            if phone_number:
                contact_links[1]["value"] = legacy_entry.phone
                contact_links[1]["href"] = f"tel:{phone_number}"
        if legacy_entry.email:
            contact_links.append(
                {
                    "label": "Email",
                    "value": legacy_entry.email,
                    "href": f"mailto:{legacy_entry.email}",
                }
            )
    return {"content": content, "updated_at": None}


@router.put(
    "/content",
    response_model=schemas.ContactPageContentResponse,
    summary="Update Contact Page Content",
)
def update_contact_page_content(
    page_data: schemas.ContactPageContent,
    db: Session = Depends(get_db),
    current_admin: models.Admin = Depends(auth.get_current_admin),
):
    document = (
        db.query(models.ContactPageContent)
        .filter(models.ContactPageContent.key == "contact-us")
        .first()
    )
    content = page_data.model_dump()

    if document:
        document.content = content
    else:
        document = models.ContactPageContent(key="contact-us", content=content)
        db.add(document)

    db.commit()
    db.refresh(document)
    return {"content": document.content, "updated_at": document.updated_at}


@router.get("/", response_model=List[schemas.ContactUsResponse])
def get_contact_us_entries(db: Session = Depends(get_db)):
    return db.query(models.ContactUs).order_by(models.ContactUs.id.asc()).all()


@router.get("/{entry_id}", response_model=schemas.ContactUsResponse)
def get_contact_us_entry(entry_id: int, db: Session = Depends(get_db)):
    entry = db.query(models.ContactUs).filter(models.ContactUs.id == entry_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Data Hubungi Kami tidak ditemukan.")
    return entry


@router.post(
    "/", response_model=schemas.ContactUsResponse, status_code=status.HTTP_201_CREATED
)
def create_contact_us_entry(
    entry_data: schemas.ContactUsCreate,
    db: Session = Depends(get_db),
    current_admin: models.Admin = Depends(auth.get_current_admin),
):
    entry = models.ContactUs(**entry_data.model_dump())
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


@router.put("/{entry_id}", response_model=schemas.ContactUsResponse)
def update_contact_us_entry(
    entry_id: int,
    entry_data: schemas.ContactUsUpdate,
    db: Session = Depends(get_db),
    current_admin: models.Admin = Depends(auth.get_current_admin),
):
    entry = db.query(models.ContactUs).filter(models.ContactUs.id == entry_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Data Hubungi Kami tidak ditemukan.")

    for field, value in entry_data.model_dump().items():
        setattr(entry, field, value)
    db.commit()
    db.refresh(entry)
    return entry


@router.delete("/{entry_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_contact_us_entry(
    entry_id: int,
    db: Session = Depends(get_db),
    current_admin: models.Admin = Depends(auth.get_current_admin),
):
    entry = db.query(models.ContactUs).filter(models.ContactUs.id == entry_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Data Hubungi Kami tidak ditemukan.")

    db.delete(entry)
    db.commit()
