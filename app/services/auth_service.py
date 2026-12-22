"""Authentication — bcrypt hashing, session management."""

import bcrypt
from app.repositories import user_repo


def hash_password(plain: str) -> str:
    return bcrypt.hashpw(plain.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))
    except Exception:
        return False


def authenticate(email: str, password: str) -> dict | None:
    user = user_repo.find_by_email(email)
    if not user:
        return None
    if user["trangThaiTK"] == "Đã khóa":
        return None
    if verify_password(password, user["matKhau"]):
        return user
    return None


def register_guest(ho_ten, email, sdt, password, so_cccd=None) -> str:
    if user_repo.find_by_email(email):
        raise ValueError("Email đã được sử dụng.")
    if user_repo.find_by_phone(sdt):
        raise ValueError("Số điện thoại đã được sử dụng.")
    ma = user_repo.next_id()
    user_repo.create_user(ma, ho_ten, email, sdt, hash_password(password), "Khách thuê", "Hoạt động")
    user_repo.create_khach_thue(ma, so_cccd)
    return ma


def register_host(ho_ten, email, sdt, password, so_cccd, ngan_hang=None, so_tk=None) -> str:
    if user_repo.find_by_email(email):
        raise ValueError("Email đã được sử dụng.")
    if user_repo.find_by_phone(sdt):
        raise ValueError("Số điện thoại đã được sử dụng.")
    ma = user_repo.next_id()
    user_repo.create_user(ma, ho_ten, email, sdt, hash_password(password), "Chủ nhà", "Chờ xác minh")
    user_repo.create_chu_nha(ma, so_cccd, ngan_hang, so_tk)
    return ma