"""Template engine, session helpers, context — gọi check_expired khi truy cập."""

from pathlib import Path
from decimal import Decimal
from fastapi import Request
from fastapi.templating import Jinja2Templates
from starlette.responses import RedirectResponse

from app.repositories import user_repo

BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


def format_vnd(amount) -> str:
    if amount is None:
        return "0đ"
    if isinstance(amount, Decimal):
        return f"{int(amount):,}".replace(",", ".") + "đ"
    return f"{int(float(amount)):,}".replace(",", ".") + "đ"


templates.env.filters["vnd"] = format_vnd


def get_current_user(request: Request) -> dict | None:
    ma = request.session.get("user_id")
    if not ma:
        return None
    return user_repo.find_by_id(ma)


def require_login(request: Request) -> dict:
    user = get_current_user(request)
    if not user:
        raise _LoginRequired()
    return user


def require_role(request: Request, role: str) -> dict:
    user = require_login(request)
    if user["vaiTro"] != role:
        raise _LoginRequired()
    return user


class _LoginRequired(Exception):
    pass


def login_redirect():
    return RedirectResponse(url="/login", status_code=303)


def _run_expired_check():
    """Chạy check quá hạn — gọi mỗi khi render trang liên quan."""
    try:
        from app.services.booking_service import check_expired_bookings
        check_expired_bookings()
    except Exception:
        pass  # Không block request nếu check lỗi


def base_ctx(request: Request, *, title: str, active_nav: str = "",
             flush_main: bool = False, **extra) -> dict:
    _run_expired_check()

    user = get_current_user(request)
    role = "visitor"
    if user:
        role_map = {"Khách thuê": "guest", "Chủ nhà": "host", "Quản trị viên": "admin"}
        role = role_map.get(user["vaiTro"], "guest")

    ctx = {
        "request": request,
        "title": title,
        "active_nav": active_nav,
        "active_role": role,
        "current_user": user,
        "flush_main": flush_main,
    }
    ctx.update(extra)
    return ctx


def render(request: Request, template_name: str, **kwargs):
    return templates.TemplateResponse(
        request=request,
        name=template_name,
        context=base_ctx(request, **kwargs),
    )

def format_date_vn(value) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        try:
            from datetime import datetime
            value = datetime.strptime(value[:10], "%Y-%m-%d")
        except ValueError:
            return value
    return value.strftime("%d/%m/%Y")


templates.env.filters["vnd"] = format_vnd
templates.env.filters["ngay"] = format_date_vn