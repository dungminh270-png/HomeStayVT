"""Host routes — dashboard, listings (with image upload), calendar, bookings, disputes, revenue."""

import uuid
from urllib.parse import quote
from datetime import datetime, timedelta
from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile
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
def host_calendar(request: Request, ma_phong: str = "",
                  thang: int = 0, nam: int = 0):
    try:
        user = _host(request)
    except _LoginRequired:
        return login_redirect()

    now = datetime.now()
    if nam <= 0:
        nam = now.year
    if thang <= 0 or thang > 12:
        thang = now.month

    my_listings = [l for l in listing_repo.get_by_owner(user["maNguoiDung"])
                   if l["trangThaiBaiDang"] == "Đã duyệt"]
    if not ma_phong and my_listings:
        ma_phong = my_listings[0]["maPhong"]

    selected = listing_repo.get_by_id(ma_phong) if ma_phong else None

    days = []
    first_dow = 0
    if ma_phong and selected:
        import calendar as cal_mod
        import datetime as dt_mod
        default_price = float(selected["giaPhongDem"])

        days_in_month = cal_mod.monthrange(nam, thang)[1]
        date_from = f"{nam:04d}-{thang:02d}-01"
        if thang == 12:
            ensure_end = f"{nam + 1:04d}-01-01"
        else:
            ensure_end = f"{nam:04d}-{thang + 1:02d}-01"

        calendar_repo.ensure_days_exist(ma_phong, date_from, ensure_end, default_price)
        days = calendar_repo.get_month(ma_phong, nam, thang)

        first_day = dt_mod.date(nam, thang, 1)
        first_dow = first_day.weekday()

    if thang == 1:
        prev_thang, prev_nam = 12, nam - 1
    else:
        prev_thang, prev_nam = thang - 1, nam

    if thang == 12:
        next_thang, next_nam = 1, nam + 1
    else:
        next_thang, next_nam = thang + 1, nam

    return render(request, "host/calendar.html",
                  title="Quản lý lịch phòng", active_nav="host_calendar",
                  listings=my_listings, selected_listing=selected, days=days,
                  thang=thang, nam=nam, first_dow=first_dow,
                  prev_thang=prev_thang, prev_nam=prev_nam,
                  next_thang=next_thang, next_nam=next_nam)


@router.post("/calendar/update")
def host_calendar_update(request: Request, ma_phong: str = Form(...),
                         ngay: str = Form(...), trang_thai: str = Form(...),
                         gia_theo_ngay: int = Form(...),
                         thang: int = Form(0), nam: int = Form(0)):
    try:
        _host(request)
    except _LoginRequired:
        return login_redirect()

    calendar_repo.update_day(ma_phong, ngay, trang_thai, gia_theo_ngay)

    params = f"ma_phong={ma_phong}&msg={quote('Đã cập nhật lịch ngày ' + ngay)}"
    if thang > 0 and nam > 0:
        params += f"&thang={thang}&nam={nam}"
    return RedirectResponse(url=f"/host/calendar?{params}", status_code=303)

def host_calendar_update_range(request: Request,
                                ma_phong: str = Form(...),
                                ngay_bat_dau: str = Form(...),
                                ngay_ket_thuc: str = Form(...),
                                hanh_dong: str = Form(...),
                                gia_theo_ngay: int = Form(0),
                                thang: int = Form(0), nam: int = Form(0)):
    try:
        _host(request)
    except _LoginRequired:
        return login_redirect()

    from datetime import datetime as dt, timedelta

    d = dt.strptime(ngay_bat_dau[:10], "%Y-%m-%d").date()
    end = dt.strptime(ngay_ket_thuc[:10], "%Y-%m-%d").date()

    if hanh_dong == "khoa":
        # Chặn ngày: chỉ chặn ngày Trống, không ghi đè Kín/Chờ
        while d <= end:
            ds = d.strftime("%Y-%m-%d")
            day_data = calendar_repo.get_day(ma_phong, ds)
            if day_data and day_data["trangThaiLich"] == "Trống":
                calendar_repo.update_day(ma_phong, ds, "Khóa", gia_theo_ngay if gia_theo_ngay > 0 else None)
            d += timedelta(days=1)
        msg = f"Đã chặn ngày {ngay_bat_dau} → {ngay_ket_thuc}"
    else:
        # Mở ngày: chỉ mở ngày Khóa, không ghi đè Kín/Chờ
        while d <= end:
            ds = d.strftime("%Y-%m-%d")
            day_data = calendar_repo.get_day(ma_phong, ds)
            if day_data and day_data["trangThaiLich"] == "Khóa":
                calendar_repo.update_day(ma_phong, ds, "Trống", gia_theo_ngay if gia_theo_ngay > 0 else None)
            d += timedelta(days=1)
        msg = f"Đã mở ngày {ngay_bat_dau} → {ngay_ket_thuc}"

    params = f"ma_phong={ma_phong}&msg={quote(msg)}"
    if thang > 0 and nam > 0:
        params += f"&thang={thang}&nam={nam}"
    return RedirectResponse(url=f"/host/calendar?{params}", status_code=303)

@router.post("/calendar/update-range")
def host_calendar_update_range(request: Request,
                                ma_phong: str = Form(...),
                                ngay_bat_dau: str = Form(...),
                                ngay_ket_thuc: str = Form(...),
                                hanh_dong: str = Form(...),
                                gia_theo_ngay: int = Form(0),
                                thang: int = Form(0), nam: int = Form(0)):
    try:
        _host(request)
    except _LoginRequired:
        return login_redirect()

    from datetime import datetime as dt, timedelta

    d = dt.strptime(ngay_bat_dau[:10], "%Y-%m-%d").date()
    end = dt.strptime(ngay_ket_thuc[:10], "%Y-%m-%d").date()

    if hanh_dong == "khoa":
        while d <= end:
            ds = d.strftime("%Y-%m-%d")
            day_data = calendar_repo.get_day(ma_phong, ds)
            if day_data and day_data["trangThaiLich"] == "Trống":
                calendar_repo.update_day(ma_phong, ds, "Khóa", gia_theo_ngay if gia_theo_ngay > 0 else None)
            d += timedelta(days=1)
        msg = f"Đã chặn ngày {ngay_bat_dau} → {ngay_ket_thuc}"
    else:
        while d <= end:
            ds = d.strftime("%Y-%m-%d")
            day_data = calendar_repo.get_day(ma_phong, ds)
            if day_data and day_data["trangThaiLich"] == "Khóa":
                calendar_repo.update_day(ma_phong, ds, "Trống", gia_theo_ngay if gia_theo_ngay > 0 else None)
            d += timedelta(days=1)
        msg = f"Đã mở ngày {ngay_bat_dau} → {ngay_ket_thuc}"

    params = f"ma_phong={ma_phong}&msg={quote(msg)}"
    if thang > 0 and nam > 0:
        params += f"&thang={thang}&nam={nam}"
    return RedirectResponse(url=f"/host/calendar?{params}", status_code=303)
# ---- Bookings ----

@router.get("/bookings", response_class=HTMLResponse)
def host_bookings(request: Request, tab: str = "pending", selected: str = ""):
    try:
        user = _host(request)
    except _LoginRequired:
        return login_redirect()

    ma = user["maNguoiDung"]
    groups = {
         "awaiting_payment": booking_repo.get_by_host_rooms(ma, ["Chờ thanh toán"]),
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


@router.get("/bookings/{ma_dat_phong}/refund", response_class=HTMLResponse)
def host_view_refund(request: Request, ma_dat_phong: str):
    try:
        user = _host(request)
    except _LoginRequired:
        return login_redirect()

    booking = booking_repo.get_by_id(ma_dat_phong)
    if not booking:
        raise HTTPException(status_code=404, detail="Không tìm thấy phiếu")

    # Kiểm tra phiếu thuộc homestay của chủ nhà
    listing = listing_repo.get_by_id(booking["maPhong"])
    if not listing or listing["maChuNha"] != user["maNguoiDung"]:
        raise HTTPException(status_code=403, detail="Không có quyền")

    from app.repositories import refund_repo
    bien_ban = refund_repo.get_by_booking(ma_dat_phong)
    if not bien_ban:
        raise HTTPException(status_code=404, detail="Chưa có biên bản hoàn tiền")

    return render(request, "guest/refund_detail.html",
                  title="Biên bản hoàn tiền",
                  active_nav="host_bookings",
                  booking=booking, bien_ban=bien_ban)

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