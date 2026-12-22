"""Vũng Tàu Homestay — FastAPI Application Entry Point."""

from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from app.config import settings
from app.routers import admin, auth, guest, host

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(
    title="Vũng Tàu Homestay",
    description="Nền tảng đặt phòng homestay Vũng Tàu — kết nối SQL Server.",
    version="1.0.0",
)

app.add_middleware(SessionMiddleware, secret_key=settings.secret_key)
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")

app.include_router(auth.router)
app.include_router(guest.router)
app.include_router(host.router)
app.include_router(admin.router)