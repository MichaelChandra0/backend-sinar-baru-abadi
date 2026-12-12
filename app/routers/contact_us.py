from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import auth, models, schemas
from app.database import get_db

router = APIRouter(prefix="/api/contact-us", tags=["Hubungi Kami"])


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
