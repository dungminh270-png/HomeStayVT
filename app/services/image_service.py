"""Image upload/delete service for homestay listings."""

import os
import uuid
import shutil
from pathlib import Path

UPLOAD_DIR = Path(__file__).resolve().parent.parent / "static" / "uploads"
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB
MAX_IMAGES_PER_LISTING = 10


class ImageError(Exception):
    pass


def _ensure_dir(ma_phong: str) -> Path:
    d = UPLOAD_DIR / ma_phong
    d.mkdir(parents=True, exist_ok=True)
    return d


def validate_image(filename: str, size: int) -> None:
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ImageError(f"Định dạng '{ext}' không hỗ trợ. Chỉ chấp nhận: JPG, PNG, WEBP.")
    if size > MAX_FILE_SIZE:
        raise ImageError(f"File '{filename}' vượt quá 5MB ({size // 1024 // 1024}MB).")


def save_image(ma_phong: str, filename: str, content: bytes) -> str:
    """Save image file, return URL path for database."""
    validate_image(filename, len(content))

    ext = Path(filename).suffix.lower()
    unique_name = f"{uuid.uuid4().hex}{ext}"
    folder = _ensure_dir(ma_phong)
    file_path = folder / unique_name
    file_path.write_bytes(content)

    return f"/static/uploads/{ma_phong}/{unique_name}"


def delete_image(url_path: str) -> None:
    """Delete image file from disk."""
    if not url_path or "/static/uploads/" not in url_path:
        return  # Don't delete seed images or placeholders

    relative = url_path.lstrip("/")
    file_path = Path(__file__).resolve().parent.parent / relative
    if file_path.exists():
        file_path.unlink()


def count_images(ma_phong: str) -> int:
    from app.repositories import listing_repo
    images = listing_repo._get_hinh_anh(ma_phong)
    return len(images)


def check_can_add(ma_phong: str, new_count: int) -> None:
    current = count_images(ma_phong)
    if current + new_count > MAX_IMAGES_PER_LISTING:
        raise ImageError(
            f"Tối đa {MAX_IMAGES_PER_LISTING} ảnh. Hiện có {current}, thêm {new_count} sẽ vượt quá."
        )