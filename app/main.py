import base64
from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from fastapi.middleware.cors import CORSMiddleware

from app.database import engine, Base
from app.routers import about_us, admin, contact_us, product, galeri
from app.storage import firestore_db

# Buat semua tabel di PostgreSQL secara otomatis saat pertama kali jalan
Base.metadata.create_all(bind=engine)

app = FastAPI(title="API Website Toko Sinar Baru Abadi Palembang", version="1.0.0")

# Izinkan akses dari Front-end React (localhost & domain produksi nanti)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://sinarbaruabadi-nine.vercel.app"
    ],  # Ganti dengan URL frontend saat sudah deploy
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Daftarkan semua router
app.include_router(admin.router)
app.include_router(product.router)
app.include_router(galeri.router)
app.include_router(about_us.router)
app.include_router(contact_us.router)


# Endpoint khusus untuk menyajikan gambar dari Firestore sebagai file WebP asli
@app.get("/api/images/{doc_id}", tags=["Images"])
def get_image(doc_id: str):
    doc = firestore_db.collection("images").document(doc_id).get()
    if not doc.exists:
        raise HTTPException(status_code=404, detail="Gambar tidak ditemukan.")

    data = doc.to_dict()
    image_bytes = base64.b64decode(data["data"])
    return Response(
        content=image_bytes,
        media_type=data.get("content_type", "image/webp"),
        headers={"Cache-Control": "public, max-age=86400"},
    )


@app.get("/")
def root():
    return {
        "status": "online",
        "message": "Backend Toko Sinar Baru Abadi Palembang siap digunakan.",
    }
