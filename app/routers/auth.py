"""Auth & Demo Role Switching routes (M01, M01b, M01c, M01d)."""

from urllib.parse import quote
from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from app.deps import render
from app.models.entities import NguoiDung
from app.repositories.store import store

router = APIRouter()


@router.get("/switch-role/{role}")
def switch_role(role: str):
    target_map = {
        "guest": "/",
        "host": "/host",
        "admin": "/admin",
        "visitor": "/",
    }
    target = target_map.get(role, "/")
    resp = RedirectResponse(url=target, status_code=303)
    resp.set_cookie("vt_role", role if role in target_map else "guest")
    return resp


@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return render(request, "auth/login.html", title="Đăng nhập", force_role="visitor")


@router.post("/login")
def login_submit(
    email: str = Form(...),
    password: str = Form(...),
    demo_role: str = Form("guest"),
):
    role = demo_role
    if "admin" in email.lower():
        role = "admin"
    elif "lananh" in email.lower() or "host" in email.lower():
        role = "host"

    target = {"guest": "/", "host": "/host", "admin": "/admin"}.get(role, "/")
    resp = RedirectResponse(url=f"{target}?msg={quote('Đăng nhập thành công')}", status_code=303)
    resp.set_cookie("vt_role", role)
    return resp


@router.get("/register", response_class=HTMLResponse)
def register_guest_page(request: Request):
    return render(request, "auth/register_guest.html", title="Đăng ký tài khoản Khách thuê", force_role="visitor")


@router.post("/register")
def register_guest_submit(
    ho_ten: str = Form(...),
    email: str = Form(...),
    so_dien_thoai: str = Form(...),
    so_cccd: str = Form(""),
):
    new_id = f"ND{len(store.users) + 1:03d}"
    store.users.append(
        NguoiDung(
            maNguoiDung=new_id,
            hoTen=ho_ten,
            email=email,
            soDienThoai=so_dien_thoai,
            vaiTro="Khách thuê",
            trangThaiTK="Hoạt động",
            ngayTao="22/12/2026",
        )
    )
    return RedirectResponse(url=f"/register/success?role=guest&name={quote(ho_ten)}", status_code=303)


@router.get("/register/host", response_class=HTMLResponse)
def register_host_page(request: Request):
    return render(
        request,
        "auth/register_host.html",
        title="Đăng ký trở thành Chủ nhà",
        active_nav="become_host",
        force_role="visitor",
    )


@router.post("/register/host")
def register_host_submit(
    ho_ten: str = Form(...),
    email: str = Form(...),
    so_dien_thoai: str = Form(...),
    so_cccd: str = Form(...),
    ngan_hang: str = Form(""),
    so_tai_khoan: str = Form(""),
):
    new_id = f"ND{len(store.users) + 1:03d}"
    store.users.append(
        NguoiDung(
            maNguoiDung=new_id,
            hoTen=ho_ten,
            email=email,
            soDienThoai=so_dien_thoai,
            vaiTro="Chủ nhà",
            trangThaiTK="Chờ xác minh",
            ngayTao="22/12/2026",
        )
    )
    return RedirectResponse(url=f"/register/success?role=host&name={quote(ho_ten)}", status_code=303)


@router.get("/register/success", response_class=HTMLResponse)
def register_success_page(request: Request, role: str = "guest", name: str = "Bạn"):
    return render(
        request,
        "auth/register_success.html",
        title="Đăng ký thành công",
        role_type=role,
        name=name,
        force_role="visitor",
    )
