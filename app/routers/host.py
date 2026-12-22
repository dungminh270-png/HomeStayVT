"""Host routes — dashboard, listings (with image upload), calendar, bookings, disputes, revenue."""

import uuid
from urllib.parse import quote
from fastapi import APIRouter, File, Form, Request, UploadFile
from fastapi.responses import HTMLResponse, RedirectResponse
from typing import List

from app.deps import render, require_role, _LoginRequired, login_redirect
from app.repositories import listing_repo, booking_repo, calendar_repo, dispute_repo
from app.services import booking_service, image_service

router = APIRouter(prefix="/host")


def _host(request: Request) -> dict:
    try:
        return require_role(request, "Chủ nhà")
    except _LoginRequired:
        raise


# ---- Dashboard ----

@router.get("", response_class=HTMLResponse)
def host_dashboard(request: Request):
    try:
        user = _host(request)
    except _LoginRequired:
        return login_redirect()

    ma = user["maNguoiDung"]
    my_listings = listing_repo.get_by_owner(ma)
    pending_bookings = booking_repo.get_by_host_rooms(ma, ["Chờ chủ nhà duyệt"])
    my_disputes = dispute_repo.get_by_host_id(ma)
    open_disputes = [d for d in my_disputes if d["trangThaiXuLy"] != "Đã xử lý"]
    completed = booking_repo.get_by_host_rooms(ma, ["Đã xác nhận", "Hoàn tất"])
    total_revenue = sum(float(b.get("soTienThucNhan", 0)) for b in completed)

    return render(request, "host/dashboard.html",
                  title="Trang chủ Chủ nhà", active_nav="host_home",
                  listings=my_listings, pending_bookings=pending_bookings,
                  my_disputes=open_disputes,
                  kpi={
                      "listings": len([l for l in my_listings if l["trangThaiBaiDang"] == "Đã duyệt"]),
                      "pending": len(pending_bookings),
                      "disputes": len(open_disputes),
                      "revenue": total_revenue,
                  })


# ---- Listings with image upload ----

@router.get("/listings", response_class=HTMLResponse)
def host_listings(request: Request, status: str = "all"):
    try:
        user = _host(request)
    except _LoginRequired:
        return login_redirect()

    my_listings = listing_repo.get_by_owner(user["maNguoiDung"], status)
    all_listings = listing_repo.get_by_owner(user["maNguoiDung"])
    tien_ich = listing_repo.get_all_tien_ich()

    return render(request, "host/listings.html",
                  title="Quản lý bài đăng", active_nav="host_listings",
                  listings=my_listings, all_count=len(all_listings),
                  current_status=status, tien_ich_list=[t["tenTienIch"] for t in tien_ich])


@router.post("/listings/create")
async def host_listing_create(
    request: Request,
    ten_homestay: str = Form(...),
    loai_phong: str = Form("Nguyên căn"),
    khu_vuc: str = Form("Bãi Sau"),
    dia_chi: str = Form(...),
    suc_chua: int = Form(4),
    so_phong_ngu: int = Form(2),
    so_giuong: int = Form(2),
    gia_dem: int = Form(1000000),
    mo_ta: str = Form(""),
    chinh_sach_huy: str = Form(""),
    submit_action: str = Form("Chờ duyệt"),
    images: List[UploadFile] = File(default=[]),
):
    try:
        user = _host(request)
    except _LoginRequired:
        return login_redirect()

    new_id = listing_repo.next_id()

    # Validate images before creating listing
    valid_images = []
    for img in images:
        if img.filename and img.size and img.size > 0:
            try:
                content = await img.read()
                image_service.validate_image(img.filename, len(content))
                valid_images.append((img.filename, content))
            except image_service.ImageError as e:
                return RedirectResponse(
                    url=f"/host/listings?msg={quote(str(e))}", status_code=303
                )

    if len(valid_images) > image_service.MAX_IMAGES_PER_LISTING:
        return RedirectResponse(
            url=f"/host/listings?msg={quote(f'Tối đa {image_service.MAX_IMAGES_PER_LISTING} ảnh.')}", status_code=303
        )

    listing_repo.create(
        new_id, user["maNguoiDung"], ten_homestay, loai_phong, khu_vuc, dia_chi,
        mo_ta or "Homestay tại Vũng Tàu, đầy đủ tiện nghi.",
        suc_chua, so_phong_ngu, so_giuong, gia_dem, chinh_sach_huy, submit_action,
    )

    # Save images
    for i, (filename, content) in enumerate(valid_images):
        url_path = image_service.save_image(new_id, filename, content)
        img_id = listing_repo.next_image_id()
        listing_repo.add_image(img_id, new_id, url_path, i + 1)

    msg = "Đã gửi bài đăng chờ kiểm duyệt" if submit_action == "Chờ duyệt" else "Đã lưu bản nháp"
    return RedirectResponse(url=f"/host/listings?msg={quote(msg)}", status_code=303)


@router.post("/listings/{ma_phong}/upload-images")
async def host_upload_images(
    request: Request,
    ma_phong: str,
    images: List[UploadFile] = File(...),
):
    try:
        user = _host(request)
    except _LoginRequired:
        return login_redirect()

    listing = listing_repo.get_by_id(ma_phong)
    if not listing or listing["maChuNha"] != user["maNguoiDung"]:
        return RedirectResponse(url="/host/listings?msg=" + quote("Không có quyền"), status_code=303)

    valid_images = []
    for img in images:
        if img.filename and img.size and img.size > 0:
            try:
                content = await img.read()
                image_service.validate_image(img.filename, len(content))
                valid_images.append((img.filename, content))
            except image_service.ImageError as e:
                return RedirectResponse(
                    url=f"/host/listings?msg={quote(str(e))}", status_code=303
                )

    try:
        image_service.check_can_add(ma_phong, len(valid_images))
    except image_service.ImageError as e:
        return RedirectResponse(
            url=f"/host/listings?msg={quote(str(e))}", status_code=303
        )

    current_max = listing_repo.get_max_image_order(ma_phong)
    for i, (filename, content) in enumerate(valid_images):
        url_path = image_service.save_image(ma_phong, filename, content)
        img_id = listing_repo.next_image_id()
        listing_repo.add_image(img_id, ma_phong, url_path, current_max + i + 1)

    return RedirectResponse(
        url=f"/host/listings?msg={quote(f'Đã thêm {len(valid_images)} ảnh')}", status_code=303
    )


@router.post("/listings/{ma_phong}/delete-image/{ma_hinh_anh}")
def host_delete_image(request: Request, ma_phong: str, ma_hinh_anh: str):
    try:
        user = _host(request)
    except _LoginRequired:
        return login_redirect()

    listing = listing_repo.get_by_id(ma_phong)
    if not listing or listing["maChuNha"] != user["maNguoiDung"]:
        return RedirectResponse(url="/host/listings?msg=" + quote("Không có quyền"), status_code=303)

    img = listing_repo.get_image(ma_hinh_anh)
    if not img or img["maPhong"] != ma_phong:
        return RedirectResponse(url="/host/listings?msg=" + quote("Ảnh không tồn tại"), status_code=303)

    # Delete file from disk
    image_service.delete_image(img["duongDan"])
    # Delete record from DB
    listing_repo.delete_image(ma_hinh_anh)

    return RedirectResponse(
        url=f"/host/listings?msg={quote('Đã xóa ảnh')}", status_code=303
    )


@router.post("/listings/{ma_phong}/status")
def host_listing_status(request: Request, ma_phong: str, new_status: str = Form(...)):
    try:
        user = _host(request)
    except _LoginRequired:
        return login_redirect()

    listing = listing_repo.get_by_id(ma_phong)
    if listing and listing["maChuNha"] == user["maNguoiDung"]:
        listing_repo.update_status(ma_phong, new_status)
    return RedirectResponse(url=f"/host/listings?msg={quote('Đã cập nhật trạng thái')}", status_code=303)


# ---- Calendar ----

@router.get("/calendar", response_class=HTMLResponse)
def host_calendar(request: Request, ma_phong: str = ""):
    try:
        user = _host(request)
    except _LoginRequired:
        return login_redirect()

    my_listings = [l for l in listing_repo.get_by_owner(user["maNguoiDung"])
                   if l["trangThaiBaiDang"] == "Đã duyệt"]
    if not ma_phong and my_listings:
        ma_phong = my_listings[0]["maPhong"]

    days = calendar_repo.get_month(ma_phong, 2026, 12) if ma_phong else []
    selected = listing_repo.get_by_id(ma_phong) if ma_phong else None

    return render(request, "host/calendar.html",
                  title="Quản lý lịch phòng", active_nav="host_calendar",
                  listings=my_listings, selected_listing=selected, days=days)


@router.post("/calendar/update")
def host_calendar_update(request: Request, ma_phong: str = Form(...),
                         ngay: str = Form(...), trang_thai: str = Form(...),
                         gia_theo_ngay: int = Form(...)):
    try:
        _host(request)
    except _LoginRequired:
        return login_redirect()

    calendar_repo.update_day(ma_phong, ngay, trang_thai, gia_theo_ngay)
    return RedirectResponse(
        url=f"/host/calendar?ma_phong={ma_phong}&msg={quote('Đã cập nhật lịch ngày ' + ngay)}",
        status_code=303)


# ---- Bookings ----

@router.get("/bookings", response_class=HTMLResponse)
def host_bookings(request: Request, tab: str = "pending", selected: str = ""):
    try:
        user = _host(request)
    except _LoginRequired:
        return login_redirect()

    ma = user["maNguoiDung"]
    groups = {
        "pending": booking_repo.get_by_host_rooms(ma, ["Chờ chủ nhà duyệt"]),
        "approved": booking_repo.get_by_host_rooms(ma, ["Đã xác nhận", "Đang lưu trú", "Hoàn tất"]),
        "rejected": booking_repo.get_by_host_rooms(ma, ["Bị từ chối", "Đã hủy"]),
    }
    current = groups.get(tab, groups["pending"])
    active_booking = next((b for b in current if b["maDatPhong"] == selected),
                          current[0] if current else None)

    return render(request, "host/bookings.html",
                  title="Duyệt yêu cầu đặt phòng", active_nav="host_bookings",
                  tab=tab, bookings=current, active_booking=active_booking,
                  counts={k: len(v) for k, v in groups.items()})


@router.post("/bookings/{ma_dat_phong}/action")
def host_booking_action(request: Request, ma_dat_phong: str,
                        decision: str = Form(...), ly_do: str = Form("")):
    try:
        user = _host(request)
    except _LoginRequired:
        return login_redirect()

    try:
        if decision == "approve":
            booking_service.approve_booking(ma_dat_phong, user["maNguoiDung"])
            return RedirectResponse(
                url=f"/host/bookings?tab=approved&msg={quote('Đã xác nhận phiếu ' + ma_dat_phong)}",
                status_code=303)
        else:
            booking_service.reject_booking(ma_dat_phong, user["maNguoiDung"], ly_do or "Phòng bảo trì đột xuất.")
            return RedirectResponse(
                url=f"/host/bookings?tab=rejected&msg={quote('Đã từ chối phiếu ' + ma_dat_phong)}",
                status_code=303)
    except booking_service.BookingError as e:
        return RedirectResponse(url=f"/host/bookings?msg={quote(str(e))}", status_code=303)


# ---- Disputes ----

@router.get("/disputes", response_class=HTMLResponse)
def host_disputes(request: Request, selected: str = ""):
    try:
        user = _host(request)
    except _LoginRequired:
        return login_redirect()

    my_disputes = dispute_repo.get_by_host_id(user["maNguoiDung"])
    active = next((d for d in my_disputes if d["maKhieuNai"] == selected),
                  my_disputes[0] if my_disputes else None)

    return render(request, "host/disputes.html",
                  title="Khiếu nại & Giải trình", active_nav="host_disputes",
                  disputes=my_disputes, active=active)


@router.post("/disputes/{ma_kn}/explain")
def host_dispute_explain(request: Request, ma_kn: str, giai_trinh: str = Form(...)):
    try:
        _host(request)
    except _LoginRequired:
        return login_redirect()

    dispute_repo.update_explanation(ma_kn, giai_trinh)
    return RedirectResponse(
        url=f"/host/disputes?msg={quote('Đã gửi giải trình cho đơn ' + ma_kn + ' lên Quản trị viên')}",
        status_code=303,
    )


# ---- Revenue ----

@router.get("/revenue", response_class=HTMLResponse)
def host_revenue(request: Request, tu_ngay: str = "", den_ngay: str = ""):
    try:
        user = _host(request)
    except _LoginRequired:
        return login_redirect()

    from app.database import fetch_all
    from datetime import datetime, timedelta

    ma = user["maNguoiDung"]

    # Mặc định 6 tháng gần nhất
    if not den_ngay:
        den_ngay = datetime.now().strftime("%Y-%m-%d")
    if not tu_ngay:
        tu_ngay = (datetime.now() - timedelta(days=180)).strftime("%Y-%m-%d")

    by_property = fetch_all(
        """SELECT b.tenHomestay, b.khuVuc,
                  COUNT(p.maDatPhong) as bookings,
                  COALESCE(SUM(p.tongTien), 0) as gross,
                  COALESCE(SUM(p.hoaHongNenTang), 0) as fee,
                  COALESCE(SUM(p.soTienThucNhan), 0) as net
           FROM BAIDANGPHONG b
           LEFT JOIN PHIEUDATPHONG p ON b.maPhong = p.maPhong
                AND p.trangThaiPhieu IN (N'Đã xác nhận', N'Hoàn tất', N'Đang lưu trú')
                AND p.ngayNhanPhong >= ? AND p.ngayNhanPhong <= ?
           WHERE b.maChuNha = ?
           GROUP BY b.tenHomestay, b.khuVuc
           ORDER BY net DESC""",
        (tu_ngay, den_ngay, ma),
    )

    monthly = fetch_all(
        """SELECT FORMAT(p.ngayNhanPhong, 'yyyy-MM') as thang,
                  COALESCE(SUM(p.soTienThucNhan), 0) as revenue
           FROM PHIEUDATPHONG p
           JOIN BAIDANGPHONG b ON p.maPhong = b.maPhong
           WHERE b.maChuNha = ?
             AND p.trangThaiPhieu IN (N'Đã xác nhận', N'Hoàn tất', N'Đang lưu trú')
             AND p.ngayNhanPhong >= ? AND p.ngayNhanPhong <= ?
           GROUP BY FORMAT(p.ngayNhanPhong, 'yyyy-MM')
           ORDER BY thang""",
        (ma, tu_ngay, den_ngay),
    )

    max_rev = max((float(m["revenue"]) for m in monthly), default=1)
    for m in monthly:
        m["pct"] = int(float(m["revenue"]) / max_rev * 100) if max_rev > 0 else 0
        try:
            m["month"] = "T" + str(int(m["thang"].split("-")[1]))
        except (ValueError, IndexError):
            m["month"] = m["thang"]

    totals = {
        "bookings": sum(int(r.get("bookings", 0)) for r in by_property),
        "gross": sum(float(r.get("gross", 0)) for r in by_property),
        "fee": sum(float(r.get("fee", 0)) for r in by_property),
        "net": sum(float(r.get("net", 0)) for r in by_property),
    }

    return render(request, "host/revenue.html",
                  title="Báo cáo doanh thu", active_nav="host_revenue",
                  monthly=monthly, by_property=by_property, totals=totals,
                  tu_ngay=tu_ngay, den_ngay=den_ngay)