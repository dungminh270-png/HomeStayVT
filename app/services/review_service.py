"""Service xử lý đánh giá sau lưu trú (UC06)."""

import re
from app.repositories import booking_repo, review_repo, listing_repo


class ReviewError(Exception):
    pass


# Danh sách từ ngữ vi phạm (mở rộng tùy ý)
BANNED_WORDS = [
    "đm", "vcl", "vl", "clm", "đéo", "địt", "lồn", "cặc", "buồi",
    "ngu", "khốn", "chó", "mẹ mày", "bố mày", "fuck", "shit", "damn",
]


def validate_review(ma_dat_phong: str, ma_khach: str) -> dict:
    """Kiểm tra điều kiện đánh giá, trả về booking nếu hợp lệ."""
    booking = booking_repo.get_by_id(ma_dat_phong)
    if not booking:
        raise ReviewError("Không tìm thấy phiếu đặt phòng.")

    if booking["maKhachThue"] != ma_khach:
        raise ReviewError("Bạn không phải chủ phiếu này.")

    if booking["trangThaiPhieu"] != "Hoàn tất":
        raise ReviewError(f"Phiếu ở trạng thái '{booking['trangThaiPhieu']}', chỉ phiếu 'Hoàn tất' mới được đánh giá.")

    existing = review_repo.get_by_booking(ma_dat_phong)
    if existing:
        raise ReviewError("Phiếu này đã được đánh giá rồi.")

    return booking


def check_banned_words(text: str) -> str | None:
    """Kiểm tra từ ngữ vi phạm, trả về từ vi phạm đầu tiên hoặc None."""
    if not text:
        return None
    lower = text.lower()
    for word in BANNED_WORDS:
        if re.search(r'\b' + re.escape(word) + r'\b', lower):
            return word
        if word in lower:
            return word
    return None


def validate_review_image(filename: str, size: int) -> None:
    """Kiểm tra ảnh đánh giá: định dạng và dung lượng."""
    if not filename:
        return

    ALLOWED_EXT = {".jpg", ".jpeg", ".png", ".webp"}
    MAX_SIZE = 5 * 1024 * 1024  # 5MB

    import os
    ext = os.path.splitext(filename)[1].lower()
    if ext not in ALLOWED_EXT:
        raise ReviewError(f"Chỉ chấp nhận ảnh JPG, JPEG, PNG, WEBP. File '{filename}' không hợp lệ.")

    if size > MAX_SIZE:
        raise ReviewError(f"Ảnh '{filename}' vượt quá 5MB ({size // 1024 // 1024}MB).")


def save_review_image(ma_dat_phong: str, filename: str, content: bytes) -> str:
    """Lưu ảnh đánh giá vào thư mục uploads/reviews/."""
    import os
    import uuid
    from pathlib import Path

    upload_dir = Path(__file__).resolve().parent.parent / "static" / "uploads" / "reviews"
    upload_dir.mkdir(parents=True, exist_ok=True)

    ext = os.path.splitext(filename)[1].lower()
    safe_name = f"{ma_dat_phong}_{uuid.uuid4().hex[:8]}{ext}"
    file_path = upload_dir / safe_name

    with open(file_path, "wb") as f:
        f.write(content)

    return f"/static/uploads/reviews/{safe_name}"


def submit_review(ma_dat_phong: str, ma_khach: str, so_sao: int,
                  nhan_xet: str, hinh_anh_path: str = None) -> dict:
    """Tạo đánh giá và cập nhật điểm trung bình."""
    # Validate điều kiện
    booking = validate_review(ma_dat_phong, ma_khach)

    # Validate số sao
    if so_sao < 1 or so_sao > 5:
        raise ReviewError("Số sao phải từ 1 đến 5.")

    # Validate nhận xét
    if not nhan_xet or not nhan_xet.strip():
        raise ReviewError("Vui lòng nhập nhận xét.")

    # Kiểm tra từ ngữ vi phạm
    banned = check_banned_words(nhan_xet)
    if banned:
        raise ReviewError(f"Nhận xét chứa từ ngữ không phù hợp ('{banned}'). Vui lòng chỉnh sửa.")

    # Tạo đánh giá
    ma_dg = review_repo.next_id()
    review_repo.create(ma_dg, ma_dat_phong, so_sao, nhan_xet.strip(), hinh_anh_path)

    # Cập nhật điểm trung bình
    listing_repo.update_rating(booking["maPhong"])

    return {
        "maDanhGia": ma_dg,
        "maDatPhong": ma_dat_phong,
        "soSao": so_sao,
    }