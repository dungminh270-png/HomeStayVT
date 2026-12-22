"""Guest routes — home, detail, checkout, trips, review, dispute."""

from datetime import datetime
from urllib.parse import quote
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
                    yeu_cau: str = Form(""), phuong_thuc: str = Form("Chuyển khoản ngân hàng")):
    try:
        user = require_role(request, "Khách thuê")
    except _LoginRequired:
        return login_redirect()

    try:
        booking = booking_service.create_booking(
            user["maNguoiDung"], ma_phong, checkin, checkout, guests, gio_nhan_phong, yeu_cau or None
        )
        paid = booking_service.pay_booking(booking["maDatPhong"], phuong_thuc)
        return RedirectResponse(
            url=f"/booking/success/{paid['maDatPhong']}?method={quote(phuong_thuc)}",
            status_code=303,
        )
    except booking_service.BookingError as e:
        return RedirectResponse(url=f"/?msg={quote(str(e))}", status_code=303)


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
        booking_service.cancel_booking(ma_dat_phong, user["maNguoiDung"], ly_do)
        return RedirectResponse(url=f"/trips?tab=cancelled&msg={quote('Đã hủy phiếu ' + ma_dat_phong)}", status_code=303)
    except booking_service.BookingError as e:
        return RedirectResponse(url=f"/trips?msg={quote(str(e))}", status_code=303)


@router.post("/trips/review")
def submit_review(request: Request, ma_dat_phong: str = Form(...),
                  so_sao: int = Form(5), nhan_xet: str = Form(...)):
    try:
        user = require_role(request, "Khách thuê")
    except _LoginRequired:
        return login_redirect()
    try:
        booking_service.submit_review(ma_dat_phong, user["maNguoiDung"], so_sao, nhan_xet)
        return RedirectResponse(url=f"/trips?tab=completed&msg={quote('Cảm ơn bạn đã gửi đánh giá!')}", status_code=303)
    except booking_service.BookingError as e:
        return RedirectResponse(url=f"/trips?tab=completed&msg={quote(str(e))}", status_code=303)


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