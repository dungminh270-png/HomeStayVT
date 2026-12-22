"""Shared template engine and context helpers."""

from pathlib import Path
from fastapi import Request
from fastapi.templating import Jinja2Templates

BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


def format_vnd(amount: int | float | None) -> str:
    if amount is None:
        return "0đ"
    return f"{int(amount):,}".replace(",", ".") + "đ"


templates.env.filters["vnd"] = format_vnd


def get_role(request: Request, default: str = "guest") -> str:
    return request.cookies.get("vt_role", default)


def base_ctx(
    request: Request,
    *,
    title: str,
    active_nav: str = "",
    force_role: str | None = None,
    flush_main: bool = False,
    **extra,
) -> dict:
    role = force_role if force_role is not None else get_role(request)
    ctx = {
        "request": request,
        "title": title,
        "active_nav": active_nav,
        "active_role": role,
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
