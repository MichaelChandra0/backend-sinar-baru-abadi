from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas, auth

router = APIRouter(prefix="/api/admin", tags=["Admin Authentication"])


@router.post("/setup-first-admin", status_code=status.HTTP_201_CREATED)
def create_first_admin(admin_data: schemas.AdminCreate, db: Session = Depends(get_db)):
    # Mencegah pembuatan admin sembarangan jika sudah ada akun admin di database
    existing_admin = db.query(models.Admin).first()
    if existing_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Akun admin utama sudah terdaftar.",
        )

    hashed_pw = auth.get_password_hash(admin_data.password)
    new_admin = models.Admin(username=admin_data.username, hashed_password=hashed_pw)
    db.add(new_admin)
    db.commit()
    return {"message": f"Akun admin '{admin_data.username}' berhasil dibuat."}


@router.post("/login", response_model=schemas.Token)
def login_admin(
    form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)
):
    admin = (
        db.query(models.Admin)
        .filter(models.Admin.username == form_data.username)
        .first()
    )
    if not admin or not auth.verify_password(form_data.password, admin.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Username atau password salah",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = auth.create_access_token(data={"sub": admin.username})
    return {"access_token": access_token, "token_type": "bearer"}
