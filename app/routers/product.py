from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app import models, schemas, auth, storage

router = APIRouter(prefix="/api/products", tags=["Katalog Produk"])


# PUBLIC: Ambil semua produk (bisa difilter berdasarkan kategori)
@router.get("/", response_model=List[schemas.ProductResponse])
def get_products(category: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(models.Product)
    if category:
        query = query.filter(models.Product.category == category)
    return query.order_by(models.Product.created_at.desc()).all()


# ADMIN ONLY: Tambah produk baru
@router.post(
    "/", response_model=schemas.ProductResponse, status_code=status.HTTP_201_CREATED
)
def create_product(
    name: str = Form(...),
    category: str = Form(...),
    estimated_price: str = Form(...),
    description: Optional[str] = Form(None),
    image: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_admin: models.Admin = Depends(auth.get_current_admin),
):
    image_url = storage.compress_and_upload_to_firestore(image, folder="products")
    new_product = models.Product(
        name=name,
        category=category,
        estimated_price=estimated_price,
        description=description,
        image_url=image_url,
    )
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    return new_product


# ADMIN ONLY: Edit produk
@router.put("/{product_id}", response_model=schemas.ProductResponse)
def update_product(
    product_id: int,
    name: str = Form(...),
    category: str = Form(...),
    estimated_price: str = Form(...),
    description: Optional[str] = Form(None),
    image: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    current_admin: models.Admin = Depends(auth.get_current_admin),
):
    product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Produk tidak ditemukan.")

    product.name = name
    product.category = category
    product.estimated_price = estimated_price
    product.description = description

    if image and image.filename:
        storage.delete_image_from_firestore(product.image_url)
        product.image_url = storage.compress_and_upload_to_firestore(
            image, folder="products"
        )

    db.commit()
    db.refresh(product)
    return product


# ADMIN ONLY: Hapus produk
@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_admin: models.Admin = Depends(auth.get_current_admin),
):
    product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Produk tidak ditemukan.")

    storage.delete_image_from_firestore(product.image_url)
    db.delete(product)
    db.commit()
    return None
