from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import auth, models, schemas
from app.database import get_db

router = APIRouter(prefix="/api/about-us", tags=["Tentang Kami"])


@router.get("/", response_model=List[schemas.AboutUsResponse])
def get_about_us_entries(db: Session = Depends(get_db)):
    return db.query(models.AboutUs).order_by(models.AboutUs.id.asc()).all()


@router.get("/{entry_id}", response_model=schemas.AboutUsResponse)
def get_about_us_entry(entry_id: int, db: Session = Depends(get_db)):
    entry = db.query(models.AboutUs).filter(models.AboutUs.id == entry_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Data Tentang Kami tidak ditemukan.")
    return entry


@router.post(
    "/", response_model=schemas.AboutUsResponse, status_code=status.HTTP_201_CREATED
)
def create_about_us_entry(
    entry_data: schemas.AboutUsCreate,
    db: Session = Depends(get_db),
    current_admin: models.Admin = Depends(auth.get_current_admin),
):
    entry = models.AboutUs(**entry_data.model_dump())
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


@router.put("/{entry_id}", response_model=schemas.AboutUsResponse)
def update_about_us_entry(
    entry_id: int,
    entry_data: schemas.AboutUsUpdate,
    db: Session = Depends(get_db),
    current_admin: models.Admin = Depends(auth.get_current_admin),
):
    entry = db.query(models.AboutUs).filter(models.AboutUs.id == entry_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Data Tentang Kami tidak ditemukan.")

    for field, value in entry_data.model_dump().items():
        setattr(entry, field, value)
    db.commit()
    db.refresh(entry)
    return entry


@router.delete("/{entry_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_about_us_entry(
    entry_id: int,
    db: Session = Depends(get_db),
    current_admin: models.Admin = Depends(auth.get_current_admin),
):
    entry = db.query(models.AboutUs).filter(models.AboutUs.id == entry_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Data Tentang Kami tidak ditemukan.")

    db.delete(entry)
    db.commit()
