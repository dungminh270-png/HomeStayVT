"""Auth routes — login, register, logout. Session-based, no demo role switching."""

from urllib.parse import quote
from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from app.deps import render, get_current_user
from app.services import auth_service

router = APIRouter()


@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    if get_current_user(request):
        return RedirectResponse(url="/", status_code=303)
    return render(request, "auth/login.html", title="Đăng nhập")


@router.post("/login")
def login_submit(request: Request, email: str = Form(...), password: str = Form(...)):
    user = auth_service.authenticate(email, password)
    if not user:
        return render(request, "auth/login.html", title="Đăng nhập",
                      error="Email hoặc mật khẩu không đúng.")

    request.session["user_id"] = user["maNguoiDung"]

    target = {
        "Khách thuê": "/",
        "Chủ nhà": "/host",
        "Quản trị viên": "/admin",
    }.get(user["vaiTro"], "/")

    return RedirectResponse(
        url=f"{target}?msg={quote('Đăng nhập thành công')}",
        status_code=303,
    )


@router.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse(url="/login?msg=" + quote("Đã đăng xuất"), status_code=303)


@router.get("/register", response_class=HTMLResponse)
def register_guest_page(request: Request):
    return render(request, "auth/register_guest.html", title="Đăng ký tài khoản Khách thuê")


@router.post("/register")
def register_guest_submit(
    request: Request,
    ho_ten: str = Form(...),
    email: str = Form(...),
    so_dien_thoai: str = Form(...),
    mat_khau: str = Form(...),
    so_cccd: str = Form(""),
):
    try:
        auth_service.register_guest(ho_ten, email, so_dien_thoai, mat_khau, so_cccd or None)
    except ValueError as e:
        return render(request, "auth/register_guest.html",
                      title="Đăng ký tài khoản Khách thuê", error=str(e))
    return RedirectResponse(
        url=f"/register/success?role=guest&name={quote(ho_ten)}", status_code=303
    )


@router.get("/register/host", response_class=HTMLResponse)
def register_host_page(request: Request):
    return render(request, "auth/register_host.html",
                  title="Đăng ký trở thành Chủ nhà", active_nav="become_host")


@router.post("/register/host")
def register_host_submit(
    request: Request,
    ho_ten: str = Form(...),
    email: str = Form(...),
    so_dien_thoai: str = Form(...),
    mat_khau: str = Form(...),
    so_cccd: str = Form(...),
    ngan_hang: str = Form(""),
    so_tai_khoan: str = Form(""),
):
    try:
        auth_service.register_host(
            ho_ten, email, so_dien_thoai, mat_khau, so_cccd,
            ngan_hang or None, so_tai_khoan or None,
        )
    except ValueError as e:
        return render(request, "auth/register_host.html",
                      title="Đăng ký trở thành Chủ nhà", error=str(e))
    return RedirectResponse(
        url=f"/register/success?role=host&name={quote(ho_ten)}", status_code=303
    )


@router.get("/register/success", response_class=HTMLResponse)
def register_success_page(request: Request, role: str = "guest", name: str = "Bạn"):
    return render(request, "auth/register_success.html",
                  title="Đăng ký thành công", role_type=role, name=name)