"""Guest routes (M02, M03, M04, M16, M07/M07b/M07c, M17a/M17b/M17c)."""

from datetime import datetime
from urllib.parse import quote
from fastapi import APIRouter, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from app.deps import render
from app.models.entities import DanhGia, DonKhieuNai, PhieuDatPhong
from app.repositories.store import store

router = APIRouter()


@router.get("/", response_class=HTMLResponse)
def home_page(
    request: Request,
    khu_vuc: str = "",
    khach: int = 0,
    loai_phong: str = "",
    sap_xep: str = "pho_bien",
):
    approved = [p for p in store.listings if p.trangThaiBaiDang == "Đã duyệt"]
    if khu_vuc:
        approved = [p for p in approved if khu_vuc.lower() in p.khuVuc.lower() or khu_vuc.lower() in p.tenHomestay.lower()]
    if khach > 0:
        approved = [p for p in approved if p.sucChuaToiDa >= khach]
    if loai_phong:
        approved = [p for p in approved if p.loaiPhong == loai_phong]

    if sap_xep == "gia_tang":
        approved.sort(key=lambda x: x.giaPhongDem)
    elif sap_xep == "gia_giam":
        approved.sort(key=lambda x: x.giaPhongDem, reverse=True)
    elif sap_xep == "danh_gia":
        approved.sort(key=lambda x: x.diemDanhGiaTB, reverse=True)

    return render(
        request,
        "guest/home.html",
        title="Khám phá Homestay",
        active_nav="home",
        flush_main=True,
        listings=approved,
        khu_vuc=khu_vuc,
        khach=khach,
        loai_phong=loai_phong,
        sap_xep=sap_xep,
        khu_vuc_options=["Vũng Tàu", "Đà Lạt", "Hội An", "Sa Pa"],
    )


@router.get("/homestays/{ma_phong}", response_class=HTMLResponse)
def homestay_detail(request: Request, ma_phong: str):
    listing = store.get_listing(ma_phong)
    if not listing:
        raise HTTPException(status_code=404, detail="Không tìm thấy homestay")
    reviews = store.get_reviews_for_listing(ma_phong)
    return render(
        request,
        "guest/detail.html",
        title=listing.tenHomestay,
        active_nav="home",
        listing=listing,
        reviews=reviews,
    )


@router.get("/book/{ma_phong}", response_class=HTMLResponse)
def checkout_page(
    request: Request,
    ma_phong: str,
    checkin: str = "2026-12-26",
    checkout: str = "2026-12-28",
    guests: int = 2,
):
    listing = store.get_listing(ma_phong)
    if not listing:
        raise HTTPException(status_code=404, detail="Không tìm thấy homestay")

    try:
        d1 = datetime.strptime(checkin, "%Y-%m-%d")
        d2 = datetime.strptime(checkout, "%Y-%m-%d")
        nights = max((d2 - d1).days, 1)
    except ValueError:
        nights = 2

    total = listing.giaPhongDem * nights
    return render(
        request,
        "guest/checkout.html",
        title=f"Đặt phòng — {listing.tenHomestay}",
        active_nav="home",
        listing=listing,
        checkin=checkin,
        checkout=checkout,
        guests=min(max(guests, 1), listing.sucChuaToiDa),
        nights=nights,
        total=total,
    )


@router.post("/book/{ma_phong}")
def checkout_submit(
    ma_phong: str,
    checkin: str = Form(...),
    checkout: str = Form(...),
    guests: int = Form(2),
    gio_nhan_phong: str = Form("14:00"),
    yeu_cau: str = Form(""),
    phuong_thuc: str = Form("Chuyển khoản ngân hàng"),
):
    listing = store.get_listing(ma_phong)
    if not listing:
        raise HTTPException(status_code=404, detail="Không tìm thấy homestay")

    try:
        d1 = datetime.strptime(checkin, "%Y-%m-%d")
        d2 = datetime.strptime(checkout, "%Y-%m-%d")
        nights = max((d2 - d1).days, 1)
        checkin_fmt = d1.strftime("%d/%m/%Y")
        checkout_fmt = d2.strftime("%d/%m/%Y")
    except ValueError:
        nights = 2
        checkin_fmt = checkin
        checkout_fmt = checkout

    total = listing.giaPhongDem * nights
    commission = int(total * 0.10)
    host_net = total - commission
    ma_dp = f"DP{len(store.bookings) + 116:04d}"

    booking = PhieuDatPhong(
        maDatPhong=ma_dp,
        maKhachThue="ND001",
        maPhong=listing.maPhong,
        ngayLap=datetime.now().strftime("%d/%m/%Y %H:%M"),
        ngayNhanPhong=checkin_fmt,
        gioNhanPhong=gio_nhan_phong,
        ngayTraPhong=checkout_fmt,
        soDemLuuTru=nights,
        soLuongKhach=guests,
        tongTien=total,
        hoaHongNenTang=commission,
        soTienThucNhan=host_net,
        trangThaiPhieu="Chờ chủ nhà duyệt",
        yeuCauDacBiet=yeu_cau or "Không có.",
        tenHomestay=listing.tenHomestay,
        khuVuc=listing.khuVuc,
        tenKhachThue="Nguyễn Văn An",
        sdtKhachThue="0901234567",
        tenChuNha=listing.tenChuNha,
    )
    store.bookings.insert(0, booking)
    return RedirectResponse(url=f"/booking/success/{ma_dp}?method={quote(phuong_thuc)}", status_code=303)


@router.get("/booking/success/{ma_dat_phong}", response_class=HTMLResponse)
def booking_success(request: Request, ma_dat_phong: str, method: str = "Chuyển khoản ngân hàng"):
    booking = store.get_booking(ma_dat_phong)
    if not booking:
        raise HTTPException(status_code=404, detail="Không tìm thấy phiếu đặt phòng")
    return render(
        request,
        "guest/booking_success.html",
        title="Đặt phòng thành công",
        active_nav="trips",
        booking=booking,
        method=method,
    )


@router.get("/trips", response_class=HTMLResponse)
def my_trips(request: Request, tab: str = "upcoming"):
    guest_bookings = [b for b in store.bookings if b.maKhachThue == "ND001"]
    upcoming = [b for b in guest_bookings if b.trangThaiPhieu in ("Chờ thanh toán", "Chờ chủ nhà duyệt", "Đã xác nhận", "Đang lưu trú")]
    completed = [b for b in guest_bookings if b.trangThaiPhieu in ("Hoàn tất", "Tranh chấp")]
    cancelled = [b for b in guest_bookings if b.trangThaiPhieu in ("Đã hủy", "Bị từ chối")]

    current_list = {"upcoming": upcoming, "completed": completed, "cancelled": cancelled}.get(tab, upcoming)

    return render(
        request,
        "guest/trips.html",
        title="Chuyến đi của tôi",
        active_nav="trips",
        tab=tab,
        bookings=current_list,
        counts={"upcoming": len(upcoming), "completed": len(completed), "cancelled": len(cancelled)},
    )


@router.post("/trips/cancel")
def cancel_trip(ma_dat_phong: str = Form(...), ly_do: str = Form(...)):
    booking = store.get_booking(ma_dat_phong)
    if booking:
        booking.trangThaiPhieu = "Đã hủy"
        booking.lyDoTuChoiHuy = ly_do
    return RedirectResponse(url=f"/trips?tab=cancelled&msg={quote('Đã hủy phiếu ' + ma_dat_phong)}", status_code=303)


@router.post("/trips/review")
def submit_review(ma_dat_phong: str = Form(...), so_sao: int = Form(5), nhan_xet: str = Form(...)):
    booking = store.get_booking(ma_dat_phong)
    if booking:
        booking.daDanhGia = True
        store.reviews.insert(
            0,
            DanhGia(
                maDanhGia=f"DG{len(store.reviews) + 1:03d}",
                maDatPhong=ma_dat_phong,
                maPhong=booking.maPhong,
                tenKhachThue=booking.tenKhachThue,
                soSao=so_sao,
                nhanXet=nhan_xet,
                ngayDanhGia="22/12/2026",
            ),
        )
    return RedirectResponse(url=f"/trips?tab=completed&msg={quote('Cảm ơn bạn đã gửi đánh giá!')}", status_code=303)


@router.post("/trips/dispute")
def submit_dispute(
    ma_dat_phong: str = Form(...),
    loai_khieu_nai: str = Form(...),
    noi_dung: str = Form(...),
):
    booking = store.get_booking(ma_dat_phong)
    if booking:
        booking.trangThaiPhieu = "Tranh chấp"
        new_id = f"KN{len(store.disputes) + 25:04d}"
        store.disputes.insert(
            0,
            DonKhieuNai(
                maKhieuNai=new_id,
                maDatPhong=ma_dat_phong,
                maNguoiGui=booking.maKhachThue,
                benKhieuNai="Khách thuê",
                ngayGui="22/12/2026",
                loaiKhieuNai=loai_khieu_nai,
                noiDung=noi_dung,
                trangThaiXuLy="Chờ xử lý",
                bangChungBenKhieuNai="Ảnh đính kèm 1, Ảnh đính kèm 2",
                tenHomestay=booking.tenHomestay,
                tenKhachThue=booking.tenKhachThue,
                tenChuNha=booking.tenChuNha,
                tongTienTamGiu=booking.tongTien,
            ),
        )
    return RedirectResponse(url=f"/trips?tab=completed&msg={quote('Đã gửi đơn khiếu nại lên Quản trị viên')}", status_code=303)
