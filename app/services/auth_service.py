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
    email = email.strip()
    sdt = sdt.strip()
    so_cccd = so_cccd.strip() if so_cccd and so_cccd.strip() else None

    if user_repo.find_by_email(email):
        raise ValueError("Email đã được sử dụng.")
    if user_repo.find_by_phone(sdt):
        raise ValueError("Số điện thoại đã được sử dụng.")
    if so_cccd and user_repo.find_guest_by_cccd(so_cccd):
        raise ValueError("Số CCCD đã được sử dụng.")

    ma = user_repo.next_id()
    user_repo.create_guest_account(ma, ho_ten.strip(), email, sdt, hash_password(password), so_cccd)
    return ma


def register_host(ho_ten, email, sdt, password, so_cccd, ngan_hang=None, so_tk=None) -> str:
    email = email.strip()
    sdt = sdt.strip()
    so_cccd = so_cccd.strip()

    if user_repo.find_by_email(email):
        raise ValueError("Email đã được sử dụng.")
    if user_repo.find_by_phone(sdt):
        raise ValueError("Số điện thoại đã được sử dụng.")
    if user_repo.find_host_by_cccd(so_cccd):
        raise ValueError("Số CCCD đã được sử dụng.")

    ma = user_repo.next_id()
    user_repo.create_host_account(
        ma, ho_ten.strip(), email, sdt, hash_password(password), so_cccd, ngan_hang, so_tk
    )
    return ma