from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app import models, schemas, auth, storage

router = APIRouter(prefix="/api/testimonials", tags=["Galeri Testimoni"])


# PUBLIC: Ambil semua testimoni
@router.get("/", response_model=List[schemas.TestimonialResponse])
def get_testimonials(
    project_category: Optional[str] = None, db: Session = Depends(get_db)
):
    query = db.query(models.Testimonial)
    if project_category:
        query = query.filter(models.Testimonial.project_category == project_category)
    return query.order_by(models.Testimonial.created_at.desc()).all()


# ADMIN ONLY: Tambah testimoni baru
@router.post(
    "/", response_model=schemas.TestimonialResponse, status_code=status.HTTP_201_CREATED
)
def create_testimonial(
    client_name: str = Form(...),
    project_category: str = Form(...),
    review_text: str = Form(...),
    location: Optional[str] = Form(None),
    image: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_admin: models.Admin = Depends(auth.get_current_admin),
):
    image_url = storage.compress_and_upload_to_firestore(image, folder="testimonials")
    new_item = models.Testimonial(
        client_name=client_name,
        project_category=project_category,
        location=location,
        review_text=review_text,
        image_url=image_url,
    )
    db.add(new_item)
    db.commit()
    db.refresh(new_item)
    return new_item


# ADMIN ONLY: Edit testimoni
@router.put("/{testimonial_id}", response_model=schemas.TestimonialResponse)
def update_testimonial(
    testimonial_id: int,
    client_name: str = Form(...),
    project_category: str = Form(...),
    review_text: str = Form(...),
    location: Optional[str] = Form(None),
    image: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    current_admin: models.Admin = Depends(auth.get_current_admin),
):
    item = (
        db.query(models.Testimonial)
        .filter(models.Testimonial.id == testimonial_id)
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="Testimoni tidak ditemukan.")

    old_image_url = item.image_url
    item.client_name = client_name
    item.project_category = project_category
    item.review_text = review_text
    item.location = location

    if image and image.filename:
        item.image_url = storage.compress_and_upload_to_firestore(
            image, folder="testimonials"
        )

    db.commit()
    db.refresh(item)

    if item.image_url != old_image_url:
        storage.delete_image_from_firestore(old_image_url)
    return item


# ADMIN ONLY: Hapus testimoni
@router.delete("/{testimonial_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_testimonial(
    testimonial_id: int,
    db: Session = Depends(get_db),
    current_admin: models.Admin = Depends(auth.get_current_admin),
):
    item = (
        db.query(models.Testimonial)
        .filter(models.Testimonial.id == testimonial_id)
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="Testimoni tidak ditemukan.")

    storage.delete_image_from_firestore(item.image_url)
    db.delete(item)
    db.commit()
    return None
