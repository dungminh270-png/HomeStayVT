"""Guest routes — home, detail, checkout, trips, review, dispute."""

from datetime import datetime
from urllib.parse import quote
from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile
from typing import Optional
from app.services import booking_service, review_service
from app.repositories import listing_repo, review_repo, booking_repo, refund_repo
from fastapi import APIRouter, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from app.deps import render, get_current_user, require_role, _LoginRequired, login_redirect
from app.repositories import listing_repo, review_repo, booking_repo
from app.services import booking_service

router = APIRouter()


@router.get("/", response_class=HTMLResponse)
def home_page(request: Request, khu_vuc: str = "", khach: int = 0,
              loai_phong: str = "", sap_xep: str = "pho_bien"):
    listings = listing_repo.get_approved(khu_vuc, khach, loai_phong)

    if sap_xep == "gia_tang":
        listings.sort(key=lambda x: float(x["giaPhongDem"]))
    elif sap_xep == "gia_giam":
        listings.sort(key=lambda x: float(x["giaPhongDem"]), reverse=True)
    elif sap_xep == "danh_gia":
        listings.sort(key=lambda x: float(x.get("diemDanhGiaTB", 0)), reverse=True)

    return render(
        request, "guest/home.html",
        title="Khám phá Homestay Vũng Tàu",
        active_nav="home", flush_main=True,
        listings=listings, khu_vuc=khu_vuc, khach=khach,
        loai_phong=loai_phong, sap_xep=sap_xep,
        khu_vuc_options=["Bãi Trước", "Bãi Sau", "Chí Linh", "Long Cung"],
    )


@router.get("/homestays/{ma_phong}", response_class=HTMLResponse)
def homestay_detail(request: Request, ma_phong: str):
    listing = listing_repo.get_by_id(ma_phong)
    if not listing or listing["trangThaiBaiDang"] != "Đã duyệt":
        raise HTTPException(status_code=404, detail="Không tìm thấy homestay")
    reviews = review_repo.get_by_listing(ma_phong)
    return render(request, "guest/detail.html", title=listing["tenHomestay"],
                  active_nav="home", listing=listing, reviews=reviews)


@router.get("/book/{ma_phong}", response_class=HTMLResponse)
def checkout_page(request: Request, ma_phong: str,
                  checkin: str = "2026-12-26", checkout: str = "2026-12-28", guests: int = 2):
    try:
        user = require_role(request, "Khách thuê")
    except _LoginRequired:
        return login_redirect()

    listing = listing_repo.get_by_id(ma_phong)
    if not listing:
        raise HTTPException(status_code=404, detail="Không tìm thấy homestay")

    try:
        d1 = datetime.strptime(checkin, "%Y-%m-%d")
        d2 = datetime.strptime(checkout, "%Y-%m-%d")
        nights = max((d2 - d1).days, 1)
    except ValueError:
        nights = 2

    total = float(listing["giaPhongDem"]) * nights
    return render(request, "guest/checkout.html",
                  title=f"Đặt phòng — {listing['tenHomestay']}",
                  active_nav="home", listing=listing,
                  checkin=checkin, checkout=checkout,
                  guests=min(max(guests, 1), listing["sucChuaToiDa"]),
                  nights=nights, total=total)


@router.post("/book/{ma_phong}")
def checkout_submit(request: Request, ma_phong: str,
                    checkin: str = Form(...), checkout: str = Form(...),
                    guests: int = Form(2), gio_nhan_phong: str = Form("14:00"),
                    yeu_cau: str = Form("")):
    try:
        user = require_role(request, "Khách thuê")
    except _LoginRequired:
        return login_redirect()

    try:
        booking = booking_service.create_booking(
            user["maNguoiDung"], ma_phong, checkin, checkout, guests, gio_nhan_phong, yeu_cau or None
        )
        return RedirectResponse(
            url=f"/trips/{booking['maDatPhong']}/payment",
            status_code=303,
        )
    except booking_service.BookingError as e:
        return RedirectResponse(url=f"/?msg={quote(str(e))}", status_code=303)

@router.get("/trips/{ma_dat_phong}/payment", response_class=HTMLResponse)
def payment_page(request: Request, ma_dat_phong: str):
    try:
        user = require_role(request, "Khách thuê")
    except _LoginRequired:
        return login_redirect()

    booking = booking_repo.get_by_id(ma_dat_phong)
    if not booking:
        raise HTTPException(status_code=404, detail="Không tìm thấy phiếu")
    if booking["maKhachThue"] != user["maNguoiDung"]:
        raise HTTPException(status_code=403, detail="Không có quyền")

    # Tính thời gian còn lại
    from datetime import datetime
    expired = False
    seconds_left = 0
    if booking["trangThaiPhieu"] == "Chờ thanh toán" and booking.get("hanThanhToan"):
        han = booking["hanThanhToan"]
        if isinstance(han, str):
            han = datetime.strptime(han[:19], "%Y-%m-%d %H:%M:%S")
        seconds_left = max(0, int((han - datetime.now()).total_seconds()))
        if seconds_left <= 0:
            expired = True

    if booking["trangThaiPhieu"] != "Chờ thanh toán":
        expired = True

    from app.services.payment_gateway import BANK_INFO, MOMO_INFO
    return render(request, "guest/payment.html",
                  title=f"Thanh toán — {booking['tenHomestay']}",
                  active_nav="trips",
                  booking=booking, expired=expired,
                  seconds_left=seconds_left,
                  bank_info=BANK_INFO, momo_info=MOMO_INFO)


@router.post("/trips/{ma_dat_phong}/payment")
def payment_submit(request: Request, ma_dat_phong: str,
                   phuong_thuc: str = Form(...),
                   card_number: str = Form(""),
                   card_name: str = Form(""),
                   card_expiry: str = Form(""),
                   card_cvv: str = Form("")):
    try:
        user = require_role(request, "Khách thuê")
    except _LoginRequired:
        return login_redirect()

    booking = booking_repo.get_by_id(ma_dat_phong)
    if not booking or booking["maKhachThue"] != user["maNguoiDung"]:
        raise HTTPException(status_code=403, detail="Không có quyền")
    if booking["trangThaiPhieu"] != "Chờ thanh toán":
        return RedirectResponse(
            url=f"/trips/{ma_dat_phong}/payment?msg={quote('Phiếu không còn chờ thanh toán')}",
            status_code=303)

    # Kiểm tra hạn
    from datetime import datetime
    if booking.get("hanThanhToan"):
        han = booking["hanThanhToan"]
        if isinstance(han, str):
            han = datetime.strptime(han[:19], "%Y-%m-%d %H:%M:%S")
        if datetime.now() > han:
            return RedirectResponse(
                url=f"/trips/{ma_dat_phong}/payment?msg={quote('Phiếu đã quá hạn thanh toán')}",
                status_code=303)

    # Gọi cổng thanh toán giả lập
    from app.services.payment_gateway import process_payment
    result = process_payment(
        ma_dat_phong, float(booking["tongTien"]), phuong_thuc,
        card_number=card_number, card_name=card_name,
        card_expiry=card_expiry, card_cvv=card_cvv,
    )

    if not result.success:
        return RedirectResponse(
            url=f"/trips/{ma_dat_phong}/payment?msg={quote(result.error)}&phuong_thuc={quote(phuong_thuc)}",
            status_code=303)

    # Thanh toán thành công
    try:
        pay_result = booking_service.pay_booking(
            ma_dat_phong, phuong_thuc,
            ma_giao_dich=result.ma_giao_dich,
            ma_xac_nhan=result.ma_xac_nhan,
        )
        return RedirectResponse(
            url=f"/trips/{ma_dat_phong}/payment/success?so_hd={pay_result['soHoaDon']}&ma_gd={result.ma_giao_dich}&ma_xn={result.ma_xac_nhan}&phuong_thuc={quote(phuong_thuc)}",
            status_code=303)
    except booking_service.BookingError as e:
        return RedirectResponse(
            url=f"/trips/{ma_dat_phong}/payment?msg={quote(str(e))}",
            status_code=303)


@router.get("/trips/{ma_dat_phong}/payment/success", response_class=HTMLResponse)
def payment_success(request: Request, ma_dat_phong: str,
                    so_hd: str = "", ma_gd: str = "", ma_xn: str = "",
                    phuong_thuc: str = ""):
    try:
        user = require_role(request, "Khách thuê")
    except _LoginRequired:
        return login_redirect()

    booking = booking_repo.get_by_id(ma_dat_phong)
    if not booking:
        raise HTTPException(status_code=404)

    return render(request, "guest/payment_success.html",
                  title="Thanh toán thành công",
                  active_nav="trips",
                  booking=booking, so_hd=so_hd, ma_gd=ma_gd,
                  ma_xn=ma_xn, phuong_thuc=phuong_thuc)

@router.get("/booking/success/{ma_dat_phong}", response_class=HTMLResponse)
def booking_success(request: Request, ma_dat_phong: str, method: str = "Chuyển khoản ngân hàng"):
    booking = booking_repo.get_by_id(ma_dat_phong)
    if not booking:
        raise HTTPException(status_code=404, detail="Không tìm thấy phiếu đặt phòng")
    return render(request, "guest/booking_success.html",
                  title="Đặt phòng thành công", active_nav="trips",
                  booking=booking, method=method)


@router.get("/trips", response_class=HTMLResponse)
def my_trips(request: Request, tab: str = "upcoming"):
    try:
        user = require_role(request, "Khách thuê")
    except _LoginRequired:
        return login_redirect()

    ma = user["maNguoiDung"]
    upcoming_statuses = ["Chờ thanh toán", "Chờ chủ nhà duyệt", "Đã xác nhận", "Đang lưu trú"]
    completed_statuses = ["Hoàn tất", "Tranh chấp"]
    cancelled_statuses = ["Đã hủy", "Bị từ chối"]

    upcoming = booking_repo.get_by_guest(ma, upcoming_statuses)
    completed = booking_repo.get_by_guest(ma, completed_statuses)
    cancelled = booking_repo.get_by_guest(ma, cancelled_statuses)

    current_list = {"upcoming": upcoming, "completed": completed, "cancelled": cancelled}.get(tab, upcoming)

    return render(request, "guest/trips.html", title="Chuyến đi của tôi", active_nav="trips",
                  tab=tab, bookings=current_list,
                  counts={"upcoming": len(upcoming), "completed": len(completed), "cancelled": len(cancelled)})


@router.post("/trips/cancel")
def cancel_trip(request: Request, ma_dat_phong: str = Form(...), ly_do: str = Form(...)):
    try:
        user = require_role(request, "Khách thuê")
    except _LoginRequired:
        return login_redirect()
    try:
        result = booking_service.cancel_booking(ma_dat_phong, user["maNguoiDung"], ly_do)

        if not result.get("hoantien_ok", True):
            msg = f"Đã hủy phiếu {ma_dat_phong}. Hoàn tiền đang chờ xử lý bởi QTV."
        elif result["tienHoan"] > 0:
            msg = f"Đã hủy phiếu {ma_dat_phong}. Hoàn {result['tienHoan']:,.0f}đ cho bạn."
        else:
            msg = f"Đã hủy phiếu {ma_dat_phong}."

        return RedirectResponse(url=f"/trips?tab=cancelled&msg={quote(msg)}", status_code=303)
    except booking_service.BookingError as e:
        return RedirectResponse(url=f"/trips?msg={quote(str(e))}", status_code=303)

@router.get("/api/cancel-preview/{ma_dat_phong}")
def cancel_preview(request: Request, ma_dat_phong: str):
    """API trả JSON thông tin hoàn tiền để hiển thị trong modal hủy."""
    try:
        user = require_role(request, "Khách thuê")
    except _LoginRequired:
        from fastapi.responses import JSONResponse
        return JSONResponse({"error": "Chưa đăng nhập"}, status_code=401)

    try:
        info = booking_service.calculate_refund(ma_dat_phong, user["maNguoiDung"])
        return info
    except booking_service.BookingError as e:
        from fastapi.responses import JSONResponse
        return JSONResponse({"error": str(e)}, status_code=400)

@router.get("/trips/{ma_dat_phong}/refund", response_class=HTMLResponse)
def view_refund(request: Request, ma_dat_phong: str):
    try:
        user = require_role(request, "Khách thuê")
    except _LoginRequired:
        return login_redirect()

    booking = booking_repo.get_by_id(ma_dat_phong)
    if not booking or booking["maKhachThue"] != user["maNguoiDung"]:
        raise HTTPException(status_code=403, detail="Không có quyền")

    from app.repositories import refund_repo
    bien_ban = refund_repo.get_by_booking(ma_dat_phong)
    if not bien_ban:
        raise HTTPException(status_code=404, detail="Chưa có biên bản hoàn tiền")

    return render(request, "guest/refund_detail.html",
                  title="Biên bản hoàn tiền",
                  active_nav="trips",
                  booking=booking, bien_ban=bien_ban)


@router.post("/trips/review")
async def submit_review(request: Request, ma_dat_phong: str = Form(...),
                        so_sao: int = Form(5), nhan_xet: str = Form(...),
                        hinh_anh: Optional[UploadFile] = File(default=None)):
    try:
        user = require_role(request, "Khách thuê")
    except _LoginRequired:
        return login_redirect()

    # Xử lý ảnh
    hinh_anh_path = None
    if hinh_anh and hinh_anh.filename and hinh_anh.size and hinh_anh.size > 0:
        try:
            content = await hinh_anh.read()
            review_service.validate_review_image(hinh_anh.filename, len(content))
            hinh_anh_path = review_service.save_review_image(ma_dat_phong, hinh_anh.filename, content)
        except review_service.ReviewError as e:
            return RedirectResponse(
                url=f"/trips?tab=completed&msg={quote(str(e))}&review_error=1&review_booking={ma_dat_phong}&review_stars={so_sao}&review_text={quote(nhan_xet)}",
                status_code=303)

    try:
        review_service.submit_review(ma_dat_phong, user["maNguoiDung"], so_sao, nhan_xet, hinh_anh_path)
        return RedirectResponse(
            url=f"/trips?tab=completed&msg={quote('Cảm ơn bạn đã gửi đánh giá!')}",
            status_code=303)
    except review_service.ReviewError as e:
        return RedirectResponse(
            url=f"/trips?tab=completed&msg={quote(str(e))}&review_error=1&review_booking={ma_dat_phong}&review_stars={so_sao}&review_text={quote(nhan_xet)}",
            status_code=303)


@router.post("/trips/dispute")
def submit_dispute(request: Request, ma_dat_phong: str = Form(...),
                   loai_khieu_nai: str = Form(...), noi_dung: str = Form(...)):
    try:
        user = require_role(request, "Khách thuê")
    except _LoginRequired:
        return login_redirect()
    try:
        booking_service.submit_dispute(ma_dat_phong, user["maNguoiDung"], loai_khieu_nai, noi_dung)
        return RedirectResponse(url=f"/trips?tab=completed&msg={quote('Đã gửi đơn khiếu nại')}", status_code=303)
    except booking_service.BookingError as e:
        return RedirectResponse(url=f"/trips?tab=completed&msg={quote(str(e))}", status_code=303)