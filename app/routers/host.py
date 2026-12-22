"""Host routes (M14, M08, M09, M05, M18, M10)."""

from urllib.parse import quote
from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from app.deps import render
from app.models.entities import BaiDangPhong
from app.repositories.store import store

router = APIRouter(prefix="/host")

HOST_ID = "ND002"  # Lan Anh (Demo host)


@router.get("", response_class=HTMLResponse)
def host_dashboard(request: Request):
    my_listings = [p for p in store.listings if p.maChuNha == HOST_ID]
    my_ids = {p.maPhong for p in my_listings}
    my_bookings = [b for b in store.bookings if b.maPhong in my_ids]
    pending_bookings = [b for b in my_bookings if b.trangThaiPhieu == "Chờ chủ nhà duyệt"]
    my_disputes = [d for d in store.disputes if d.tenChuNha == "Lan Anh" and d.trangThaiXuLy != "Đã xử lý"]
    total_revenue = sum(b.soTienThucNhan for b in my_bookings if b.trangThaiPhieu in ("Đã xác nhận", "Hoàn tất"))

    return render(
        request,
        "host/dashboard.html",
        title="Trang chủ Chủ nhà",
        active_nav="host_home",
        force_role="host",
        listings=my_listings,
        pending_bookings=pending_bookings,
        my_disputes=my_disputes,
        kpi={
            "listings": len(my_listings),
            "pending": len(pending_bookings),
            "disputes": len(my_disputes),
            "revenue": total_revenue,
        },
    )


@router.get("/listings", response_class=HTMLResponse)
def host_listings(request: Request, status: str = "all"):
    my_listings = [p for p in store.listings if p.maChuNha == HOST_ID]
    if status != "all":
        filtered = [p for p in my_listings if p.trangThaiBaiDang == status]
    else:
        filtered = my_listings

    return render(
        request,
        "host/listings.html",
        title="Quản lý bài đăng",
        active_nav="host_listings",
        force_role="host",
        listings=filtered,
        all_count=len(my_listings),
        current_status=status,
        tien_ich_list=store.tien_ich_list,
    )


@router.post("/listings/create")
def host_listing_create(
    ten_homestay: str = Form(...),
    loai_phong: str = Form("Nguyên căn"),
    khu_vuc: str = Form("Vũng Tàu"),
    dia_chi: str = Form(...),
    suc_chua: int = Form(4),
    so_phong_ngu: int = Form(2),
    so_giuong: int = Form(2),
    gia_dem: int = Form(1000000),
    mo_ta: str = Form(""),
    chinh_sach_huy: str = Form("Hoàn 100% trước 3 ngày nhận phòng."),
    submit_action: str = Form("Chờ duyệt"),
):
    new_id = f"P{len(store.listings) + 1:03d}"
    store.listings.insert(
        0,
        BaiDangPhong(
            maPhong=new_id,
            maChuNha=HOST_ID,
            tenHomestay=ten_homestay,
            loaiPhong=loai_phong,
            khuVuc=khu_vuc,
            diaChi=dia_chi,
            moTa=mo_ta or "Homestay đầy đủ tiện nghi, sạch sẽ và thoáng mát.",
            sucChuaToiDa=suc_chua,
            soPhongNgu=so_phong_ngu,
            soGiuong=so_giuong,
            giaPhongDem=gia_dem,
            chinhSachHuy=chinh_sach_huy,
            trangThaiBaiDang=submit_action,
            tienIch=["Wi-Fi tốc độ cao", "Điều hòa", "Bếp đầy đủ"],
            hinhAnh=["Ảnh 1", "Ảnh 2", "Ảnh 3"],
            tenChuNha="Lan Anh",
            xacMinhChuNha=True,
        ),
    )
    msg = "Đã gửi bài đăng chờ Quản trị viên duyệt" if submit_action == "Chờ duyệt" else "Đã lưu bản nháp bài đăng"
    return RedirectResponse(url=f"/host/listings?msg={quote(msg)}", status_code=303)


@router.post("/listings/{ma_phong}/status")
def host_listing_status(ma_phong: str, new_status: str = Form(...)):
    listing = store.get_listing(ma_phong)
    if listing and listing.maChuNha == HOST_ID:
        listing.trangThaiBaiDang = new_status
        if new_status == "Chờ duyệt":
            listing.lyDoTuChoi = None
    return RedirectResponse(url=f"/host/listings?msg={quote('Đã cập nhật trạng thái bài đăng ' + ma_phong)}", status_code=303)


@router.get("/calendar", response_class=HTMLResponse)
def host_calendar(request: Request, ma_phong: str = "P001"):
    my_listings = [p for p in store.listings if p.maChuNha == HOST_ID and p.trangThaiBaiDang == "Đã duyệt"]
    if ma_phong not in store.calendar:
        ma_phong = "P001"
    days = store.calendar[ma_phong]
    selected_listing = store.get_listing(ma_phong)
    return render(
        request,
        "host/calendar.html",
        title="Quản lý lịch phòng",
        active_nav="host_calendar",
        force_role="host",
        listings=my_listings,
        selected_listing=selected_listing,
        days=days,
    )


@router.post("/calendar/update")
def host_calendar_update(
    ma_phong: str = Form(...),
    ngay: str = Form(...),
    trang_thai: str = Form(...),
    gia_theo_ngay: int = Form(...),
):
    days = store.calendar.get(ma_phong, [])
    for d in days:
        if d.ngay == ngay:
            d.trangThaiLich = trang_thai
            d.giaTheoNgay = gia_theo_ngay
            break
    return RedirectResponse(
        url=f"/host/calendar?ma_phong={ma_phong}&msg={quote('Đã cập nhật lịch ngày ' + ngay)}",
        status_code=303,
    )


@router.get("/bookings", response_class=HTMLResponse)
def host_bookings(request: Request, tab: str = "pending", selected: str = ""):
    my_ids = {p.maPhong for p in store.listings if p.maChuNha == HOST_ID}
    my_bookings = [b for b in store.bookings if b.maPhong in my_ids]

    groups = {
        "pending": [b for b in my_bookings if b.trangThaiPhieu == "Chờ chủ nhà duyệt"],
        "approved": [b for b in my_bookings if b.trangThaiPhieu in ("Đã xác nhận", "Đang lưu trú", "Hoàn tất")],
        "rejected": [b for b in my_bookings if b.trangThaiPhieu in ("Bị từ chối", "Đã hủy")],
    }
    current = groups.get(tab, groups["pending"])
    active_booking = next((b for b in current if b.maDatPhong == selected), current[0] if current else None)

    return render(
        request,
        "host/bookings.html",
        title="Duyệt yêu cầu đặt phòng",
        active_nav="host_bookings",
        force_role="host",
        tab=tab,
        bookings=current,
        active_booking=active_booking,
        counts={k: len(v) for k, v in groups.items()},
    )


@router.post("/bookings/{ma_dat_phong}/action")
def host_booking_action(
    ma_dat_phong: str,
    decision: str = Form(...),
    ly_do: str = Form(""),
):
    booking = store.get_booking(ma_dat_phong)
    if booking:
        if decision == "approve":
            booking.trangThaiPhieu = "Đã xác nhận"
            msg = f"Đã xác nhận phiếu {ma_dat_phong}"
            return RedirectResponse(url=f"/host/bookings?tab=approved&msg={quote(msg)}", status_code=303)
        else:
            booking.trangThaiPhieu = "Bị từ chối"
            booking.lyDoTuChoiHuy = ly_do or "Phòng bảo trì đột xuất."
            msg = f"Đã từ chối phiếu {ma_dat_phong} (hoàn 100% cho khách)"
            return RedirectResponse(url=f"/host/bookings?tab=rejected&msg={quote(msg)}", status_code=303)
    return RedirectResponse(url="/host/bookings", status_code=303)


@router.get("/disputes", response_class=HTMLResponse)
def host_disputes(request: Request, selected: str = ""):
    my_disputes = [d for d in store.disputes if d.tenChuNha == "Lan Anh"]
    active = next((d for d in my_disputes if d.maKhieuNai == selected), my_disputes[0] if my_disputes else None)
    return render(
        request,
        "host/disputes.html",
        title="Khiếu nại & Giải trình",
        active_nav="host_disputes",
        force_role="host",
        disputes=my_disputes,
        active=active,
    )


@router.post("/disputes/{ma_kn}/explain")
def host_dispute_explain(ma_kn: str, giai_trinh: str = Form(...)):
    dispute = store.get_dispute(ma_kn)
    if dispute:
        dispute.giaiTrinhBenBiKhieuNai = giai_trinh
        dispute.trangThaiXuLy = "Chờ xử lý"
    return RedirectResponse(
        url=f"/host/disputes?selected={ma_kn}&msg={quote('Đã gửi giải trình lên Quản trị viên')}",
        status_code=303,
    )


@router.get("/revenue", response_class=HTMLResponse)
def host_revenue(request: Request):
    monthly = [
        {"month": "T7", "revenue": 14200000, "pct": 52},
        {"month": "T8", "revenue": 19800000, "pct": 72},
        {"month": "T9", "revenue": 16500000, "pct": 60},
        {"month": "T10", "revenue": 22400000, "pct": 82},
        {"month": "T11", "revenue": 27300000, "pct": 100},
        {"month": "T12", "revenue": 24100000, "pct": 88},
    ]
    by_property = [
        {"name": "Biển Xanh Villa", "khuVuc": "Vũng Tàu", "bookings": 18, "gross": 77400000, "fee": 7740000, "net": 69660000},
        {"name": "Nhà Gỗ Sương Mai", "khuVuc": "Đà Lạt", "bookings": 24, "gross": 40800000, "fee": 4080000, "net": 36720000},
        {"name": "Bãi Sau Studio", "khuVuc": "Vũng Tàu", "bookings": 15, "gross": 20400000, "fee": 2040000, "net": 18360000},
    ]
    return render(
        request,
        "host/revenue.html",
        title="Báo cáo doanh thu",
        active_nav="host_revenue",
        force_role="host",
        monthly=monthly,
        by_property=by_property,
    )
