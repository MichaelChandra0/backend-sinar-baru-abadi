import io
import base64
from PIL import Image
from fastapi import UploadFile, HTTPException
import firebase_admin
from firebase_admin import credentials, firestore
from app.config import settings

# Inisialisasi Firebase Admin SDK (sekali saat aplikasi mulai)
if not firebase_admin._apps:
    cred = credentials.Certificate(settings.FIREBASE_CREDENTIALS_PATH)
    firebase_admin.initialize_app(cred)

firestore_db = firestore.client()


def compress_and_upload_to_firestore(file: UploadFile, folder: str) -> str:
    """
    Mengompresi gambar ke format WebP ringan (< 150KB),
    mengubahnya ke Base64, menyimpannya ke Firestore,
    dan mengembalikan URL endpoint gambar (/api/images/{doc_id}).
    """
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=400, detail="File harus berupa gambar (JPG, PNG, atau WebP)."
        )

    try:
        # 1. Baca gambar menggunakan Pillow
        image = Image.open(file.file)
        if image.mode in ("RGBA", "P"):
            image = image.convert("RGB")

        # 2. Perkecil dimensi maksimal lebar 800px dengan rasio tetap
        max_width = 800
        if image.width > max_width:
            ratio = max_width / float(image.width)
            new_height = int(float(image.height) * ratio)
            image = image.resize((max_width, new_height), Image.Resampling.LANCZOS)

        # 3. Simpan ke buffer dalam format WebP kualitas 75%
        buffer = io.BytesIO()
        image.save(buffer, format="WEBP", quality=75, optimize=True)
        compressed_bytes = buffer.getvalue()

        # Pastikan ukuran di bawah batas aman 900KB untuk Firestore
        if len(compressed_bytes) > 900_000:
            raise HTTPException(
                status_code=400,
                detail="Ukuran gambar terlalu besar bahkan setelah kompresi.",
            )

        # 4. Encode ke Base64 dan simpan ke koleksi 'images' di Firestore
        base64_str = base64.b64encode(compressed_bytes).decode("utf-8")
        doc_ref = firestore_db.collection("images").document()
        doc_ref.set(
            {"folder": folder, "content_type": "image/webp", "data": base64_str}
        )

        # Kembalikan path URL relatif yang bisa langsung dipasang di tag <img src="..." />
        return f"/api/images/{doc_ref.id}"

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Gagal memproses gambar: {str(e)}")


def delete_image_from_firestore(image_url: str):
    """Menghapus dokumen gambar di Firestore saat produk/testimoni dihapus atau diganti fotonya."""
    if image_url and image_url.startswith("/api/images/"):
        doc_id = image_url.split("/api/images/")[-1]
        firestore_db.collection("images").document(doc_id).delete()
