"""Business logic — booking, payment, approval, cancellation, review, dispute.

Thanh toán 100% tiền phòng. Không có khái niệm đặt cọc.
Mọi địa danh chỉ thuộc Vũng Tàu.
Tiền dùng Decimal.
"""

import re
from datetime import datetime, timedelta
from decimal import Decimal

from app.repositories import (
    booking_repo,
    calendar_repo,
    invoice_repo,
    listing_repo,
    refund_repo,
    review_repo,
    dispute_repo,
)


class BookingError(Exception):
    pass


def _to_decimal(val) -> Decimal:
    if val is None:
        return Decimal("0")
    return Decimal(str(val))


# ---------- 1. Lập phiếu ----------

def create_booking(ma_khach, ma_phong, checkin, checkout, guests, gio_nhan, yeu_cau=None):
    """UC03: Chỉ tạo phiếu Chờ thanh toán + đánh dấu lịch Chờ. Chưa tạo hóa đơn."""
    from datetime import datetime, timedelta

    listing = listing_repo.get_by_id(ma_phong)
    if not listing:
        raise BookingError("Không tìm thấy homestay.")
    if listing["trangThaiBaiDang"] != "Đã duyệt":
        raise BookingError("Homestay chưa được duyệt.")

    # Kiểm tra chủ nhà không tự đặt phòng chính mình
    if ma_khach == listing["maChuNha"]:
        raise BookingError("Chủ nhà không thể đặt phòng chính mình.")

    d1 = datetime.strptime(checkin, "%Y-%m-%d").date()
    d2 = datetime.strptime(checkout, "%Y-%m-%d").date()
    nights = (d2 - d1).days
    if nights < 1:
        raise BookingError("Ngày trả phòng phải sau ngày nhận phòng.")
    if guests < 1:
        raise BookingError("Số khách tối thiểu là 1.")
    if guests > listing["sucChuaToiDa"]:
        raise BookingError(f"Tối đa {listing['sucChuaToiDa']} khách.")

    if not calendar_repo.check_all_available(ma_phong, checkin, checkout):
        raise BookingError("Phòng không còn trống trong khoảng ngày này.")

    total = float(listing["giaPhongDem"]) * nights
    commission = round(total * 0.05)
    net = total - commission

    ma_dp = booking_repo.next_id()
    now = datetime.now()
    han_thanh_toan = now + timedelta(minutes=20)

    # Tạo phiếu Chờ thanh toán
    booking_repo.create({
        "maDatPhong": ma_dp,
        "maKhachThue": ma_khach,
        "maPhong": ma_phong,
        "ngayNhanPhong": checkin,
        "gioNhanPhong": gio_nhan or "14:00",
        "ngayTraPhong": checkout,
        "soDemLuuTru": nights,
        "soLuongKhach": guests,
        "yeuCauDacBiet": yeu_cau,
        "tongTien": total,
        "hanThanhToan": han_thanh_toan.strftime("%Y-%m-%d %H:%M:%S"),
        "hoaHongNenTang": commission,
        "soTienThucNhan": net,
        "trangThaiPhieu": "Chờ thanh toán",
    })

    # Đảm bảo lịch tồn tại rồi đánh dấu Chờ
    calendar_repo.ensure_days_exist(ma_phong, checkin, checkout, float(listing["giaPhongDem"]))
    calendar_repo.update_range_status(ma_phong, checkin, checkout, "Chờ")

    return booking_repo.get_by_id(ma_dp)


# ---------- 2. Thanh toán 100% ----------

def pay_booking(ma_dat_phong, phuong_thuc, ma_giao_dich=None, ma_xac_nhan=None):
    """UC04: Thanh toán — tạo hóa đơn, chuyển phiếu sang Chờ chủ nhà duyệt."""
    from datetime import datetime, timedelta

    booking = booking_repo.get_by_id(ma_dat_phong)
    if not booking:
        raise BookingError("Không tìm thấy phiếu đặt phòng.")
    if booking["trangThaiPhieu"] != "Chờ thanh toán":
        raise BookingError("Phiếu không ở trạng thái chờ thanh toán.")

    # Kiểm tra hạn thanh toán
    if booking.get("hanThanhToan"):
        han = booking["hanThanhToan"]
        if isinstance(han, str):
            han = datetime.strptime(han[:19], "%Y-%m-%d %H:%M:%S")
        if datetime.now() > han:
            raise BookingError("Phiếu đã quá hạn thanh toán.")

    # Kiểm tra phương thức thanh toán
    valid_methods = ["Chuyển khoản ngân hàng", "Ví điện tử MoMo", "Thẻ tín dụng / ghi nợ"]
    if phuong_thuc not in valid_methods:
        raise BookingError(f"Phương thức thanh toán không hợp lệ: {phuong_thuc}")
    
    so_hd = invoice_repo.next_id()
    now = datetime.now()
    han_duyet = now + timedelta(hours=24)

    if not ma_giao_dich:
        ma_giao_dich = f"GD{now.strftime('%Y%m%d%H%M%S')}"

    invoice_repo.create(so_hd, ma_dat_phong, ma_giao_dich, phuong_thuc, float(booking["tongTien"]))

    booking_repo.update_status(
        ma_dat_phong, "Chờ chủ nhà duyệt",
        han_duyet=han_duyet.strftime("%Y-%m-%d %H:%M:%S"),
    )

    return {
        "maDatPhong": ma_dat_phong,
        "soHoaDon": so_hd,
        "maGiaoDich": ma_giao_dich,
        "maXacNhan": ma_xac_nhan or f"XN{now.strftime('%H%M%S')}",
        "soTien": float(booking["tongTien"]),
        "phuongThuc": phuong_thuc,
        "hanDuyet": han_duyet.strftime("%Y-%m-%d %H:%M:%S"),
    }


# ---------- 3. Chủ nhà duyệt ----------

def approve_booking(ma_dat_phong, ma_chu_nha) -> dict:
    booking = booking_repo.get_by_id(ma_dat_phong)
    if not booking:
        raise BookingError("Phiếu không tồn tại.")
    if booking["maChuNha"] != ma_chu_nha:
        raise BookingError("Bạn không phải chủ nhà của phòng này.")
    if booking["trangThaiPhieu"] != "Chờ chủ nhà duyệt":
        raise BookingError(f"Phiếu không ở trạng thái Chờ chủ nhà duyệt.")

    booking_repo.update_status(ma_dat_phong, "Đã xác nhận")
    calendar_repo.update_range_status(
        booking["maPhong"], str(booking["ngayNhanPhong"]), str(booking["ngayTraPhong"]), "Kín"
    )
    return booking_repo.get_by_id(ma_dat_phong)


def reject_booking(ma_dat_phong, ma_chu_nha, ly_do) -> dict:
    booking = booking_repo.get_by_id(ma_dat_phong)
    if not booking:
        raise BookingError("Phiếu không tồn tại.")
    if booking["maChuNha"] != ma_chu_nha:
        raise BookingError("Bạn không phải chủ nhà của phòng này.")
    if booking["trangThaiPhieu"] != "Chờ chủ nhà duyệt":
        raise BookingError("Phiếu không ở trạng thái Chờ chủ nhà duyệt.")
    if not ly_do or not ly_do.strip():
        raise BookingError("Phải nhập lý do từ chối.")

    booking_repo.update_status(ma_dat_phong, "Bị từ chối", ly_do=ly_do)
    calendar_repo.update_range_status(
        booking["maPhong"], str(booking["ngayNhanPhong"]), str(booking["ngayTraPhong"]), "Trống"
    )

    invoice = invoice_repo.get_by_booking(ma_dat_phong)
    if invoice:
        refund_amount = _to_decimal(invoice["soTienThanhToan"])
        invoice_repo.update_status(invoice["soHoaDon"], "Đã hoàn")
        refund_repo.create({
            "soBienBan": refund_repo.next_id(),
            "soHoaDon": invoice["soHoaDon"],
            "loaiBienBan": "Hủy phòng thường",
            "noiDungBienBan": f"Chủ nhà từ chối phiếu {ma_dat_phong}. Hoàn 100% tiền phòng.",
            "lyDoHoanTraDenBu": ly_do,
            "soTienHoanKhach": refund_amount,
            "soTienChuyenChuNha": Decimal("0"),
        })
    return booking_repo.get_by_id(ma_dat_phong)


# ---------- 4. Hủy phòng (theo chính sách) ----------

def _parse_refund_percent(chinh_sach: str, days_before: int) -> int:
    """Phân tích chinhSachHuy, trả về % hoàn tiền dựa trên số ngày trước nhận phòng.

    Ví dụ: 'Hoàn 100% nếu hủy trước 5 ngày; hoàn 50% trước 48 giờ; không hoàn trong vòng 48 giờ.'
    """
    if not chinh_sach:
        return 100  # Mặc định hoàn 100%

    rules = []
    parts = re.split(r'[;.]', chinh_sach)
    for part in parts:
        part = part.strip().lower()
        pct_match = re.search(r'(\d+)\s*%', part)
        day_match = re.search(r'(\d+)\s*ngày', part)
        hour_match = re.search(r'(\d+)\s*giờ', part)

        if pct_match:
            pct = int(pct_match.group(1))
            if day_match:
                rules.append((int(day_match.group(1)), pct))
            elif hour_match:
                hours = int(hour_match.group(1))
                rules.append((hours / 24, pct))
        elif 'không hoàn' in part:
            if hour_match:
                rules.append((int(hour_match.group(1)) / 24, 0))
            elif day_match:
                rules.append((int(day_match.group(1)), 0))
            else:
                rules.append((0, 0))

    rules.sort(key=lambda x: x[0], reverse=True)

    for min_days, pct in rules:
        if days_before >= min_days:
            return pct

    return 0

def calculate_refund(ma_dat_phong: str, ma_khach: str = None) -> dict:
    """Tính số tiền hoàn khi hủy phiếu, trả về dict chi tiết."""
    from datetime import datetime

    booking = booking_repo.get_by_id(ma_dat_phong)
    if not booking:
        raise BookingError("Không tìm thấy phiếu đặt phòng.")

    if ma_khach and booking["maKhachThue"] != ma_khach:
        raise BookingError("Không có quyền hủy phiếu này.")

    trang_thai = booking["trangThaiPhieu"]

    # Không cho hủy các trạng thái này
    if trang_thai in ("Đang lưu trú", "Hoàn tất", "Tranh chấp", "Đã hủy", "Bị từ chối"):
        raise BookingError(f"Phiếu ở trạng thái '{trang_thai}' không thể hủy. Vui lòng gửi khiếu nại nếu cần.")

    tong_tien = float(booking["tongTien"])
    listing = listing_repo.get_by_id(booking["maPhong"])
    chinh_sach = listing.get("chinhSachHuy", "") if listing else ""

    # Tính thời gian còn lại trước ngày nhận phòng
    now = datetime.now()
    ngay_nhan = booking["ngayNhanPhong"]
    if isinstance(ngay_nhan, str):
        ngay_nhan = datetime.strptime(str(ngay_nhan)[:10], "%Y-%m-%d")
    else:
        ngay_nhan = datetime.combine(ngay_nhan, datetime.min.time())

    delta = ngay_nhan - now
    hours_left = max(0, delta.total_seconds() / 3600)
    days_left = hours_left / 24

    # Tính tỷ lệ hoàn
    if trang_thai == "Chờ thanh toán":
        # Chưa thanh toán → hoàn 0, không tạo biên bản hoàn tiền
        ty_le = 0
        tien_hoan = 0
        tien_chu_nha = 0
        ghi_chu = "Phiếu chưa thanh toán, không phát sinh hoàn tiền."
    elif trang_thai == "Chờ chủ nhà duyệt":
        # Chủ nhà chưa duyệt → hoàn 100%
        ty_le = 100
        tien_hoan = tong_tien
        tien_chu_nha = 0
        ghi_chu = "Chủ nhà chưa duyệt, hoàn 100% cho khách."
    elif trang_thai == "Đã xác nhận":
        # Áp dụng chính sách hủy
        ty_le, ghi_chu = _parse_cancellation_policy(chinh_sach, days_left, hours_left)
        tien_hoan = round(tong_tien * ty_le / 100)
        tien_chu_nha = tong_tien - tien_hoan
    else:
        ty_le = 0
        tien_hoan = 0
        tien_chu_nha = tong_tien
        ghi_chu = "Không áp dụng hoàn tiền."

    return {
        "maDatPhong": ma_dat_phong,
        "tenHomestay": booking.get("tenHomestay", ""),
        "ngayNhanPhong": str(booking["ngayNhanPhong"])[:10],
        "ngayTraPhong": str(booking["ngayTraPhong"])[:10],
        "soDemLuuTru": booking["soDemLuuTru"],
        "trangThaiPhieu": trang_thai,
        "chinhSachHuy": chinh_sach,
        "hoursLeft": round(hours_left, 1),
        "daysLeft": round(days_left, 1),
        "tyLeHoan": ty_le,
        "tongTien": tong_tien,
        "tienHoan": tien_hoan,
        "tienChuNha": tien_chu_nha,
        "ghiChu": ghi_chu,
        "canHoanTien": tien_hoan > 0 and trang_thai != "Chờ thanh toán",
    }


def _parse_cancellation_policy(chinh_sach: str, days_left: float, hours_left: float) -> tuple:
    """Parse chính sách hủy dạng text → (tỷ lệ hoàn %, ghi chú).

    Hỗ trợ format: "Hoàn X% nếu hủy trước N ngày; hoàn Y% trước M giờ; không hoàn trong vòng K giờ."
    """
    if not chinh_sach:
        return (0, "Không có chính sách hủy, không hoàn tiền.")

    import re
    rules = []
    # Tìm các rule dạng "Hoàn X% ... trước N ngày" hoặc "trước N giờ"
    parts = re.split(r'[;.]', chinh_sach)
    for part in parts:
        part = part.strip().lower()
        if not part:
            continue

        pct_match = re.search(r'hoàn\s+(\d+)%', part)
        day_match = re.search(r'trước\s+(\d+)\s*ngày', part)
        hour_match = re.search(r'trước\s+(\d+)\s*giờ', part)

        if pct_match:
            pct = int(pct_match.group(1))
            if day_match:
                threshold_hours = int(day_match.group(1)) * 24
                rules.append((threshold_hours, pct))
            elif hour_match:
                threshold_hours = int(hour_match.group(1))
                rules.append((threshold_hours, pct))

        if 'không hoàn' in part:
            hour_match2 = re.search(r'(\d+)\s*giờ', part)
            if hour_match2:
                rules.append((int(hour_match2.group(1)), 0))
            else:
                rules.append((0, 0))

    if not rules:
        return (0, f"Không parse được chính sách: {chinh_sach}")

    # Sort theo threshold giảm dần (rule nghiêm ngặt nhất trước)
    rules.sort(key=lambda x: x[0], reverse=True)

    for threshold_hours, pct in rules:
        if hours_left >= threshold_hours:
            if pct > 0:
                return (pct, f"Hủy trước {threshold_hours}h nhận phòng → hoàn {pct}%.")
            else:
                return (0, f"Trong vòng {threshold_hours}h nhận phòng → không hoàn tiền.")

    # Nếu không match rule nào → rule cuối (thường là không hoàn)
    return (0, f"Hủy trong vòng {int(hours_left)}h trước nhận phòng, không hoàn tiền theo chính sách.")

def cancel_booking(ma_dat_phong: str, ma_khach: str, ly_do: str) -> dict:
    """Hủy phiếu đặt phòng, tính hoàn tiền, lập biên bản."""
    from datetime import datetime

    if not ly_do or not ly_do.strip():
        raise BookingError("Vui lòng nhập lý do hủy.")

    # Tính tiền hoàn
    refund_info = calculate_refund(ma_dat_phong, ma_khach)
    booking = booking_repo.get_by_id(ma_dat_phong)
    trang_thai = refund_info["trangThaiPhieu"]

    # Hủy phiếu
    booking_repo.update_status(ma_dat_phong, "Đã hủy", ly_do=ly_do.strip())

    # Mở lịch phòng
    calendar_repo.update_range_status(
        booking["maPhong"],
        refund_info["ngayNhanPhong"],
        refund_info["ngayTraPhong"],
        "Trống",
    )

    result = {
        "maDatPhong": ma_dat_phong,
        "tienHoan": refund_info["tienHoan"],
        "tienChuNha": refund_info["tienChuNha"],
        "tyLeHoan": refund_info["tyLeHoan"],
        "ghiChu": refund_info["ghiChu"],
        "soBienBan": None,
        "maGiaoDichHoan": None,
        "maXacNhanHoan": None,
        "hoantien_ok": True,
    }

    # Phiếu chờ thanh toán: chưa có hóa đơn → không tạo biên bản
    if trang_thai == "Chờ thanh toán":
        return result

    # Có hóa đơn → xử lý hoàn tiền
    invoice = invoice_repo.get_by_booking(ma_dat_phong)
    if not invoice:
        return result

    tien_hoan = refund_info["tienHoan"]
    tien_chu_nha = refund_info["tienChuNha"]
    tong_tien = refund_info["tongTien"]

    # Mô phỏng hoàn tiền qua cổng thanh toán
    ma_gd_hoan = None
    ma_xn_hoan = None
    hoantien_ok = True

    if tien_hoan > 0:
        from app.services.payment_gateway import process_refund
        refund_result = process_refund(ma_dat_phong, tien_hoan)
        if refund_result.success:
            ma_gd_hoan = refund_result.ma_giao_dich
            ma_xn_hoan = refund_result.ma_xac_nhan
        else:
            # Thử lại 1 lần
            refund_result = process_refund(ma_dat_phong, tien_hoan)
            if refund_result.success:
                ma_gd_hoan = refund_result.ma_giao_dich
                ma_xn_hoan = refund_result.ma_xac_nhan
            else:
                hoantien_ok = False

    # Cập nhật trạng thái hóa đơn
    if not hoantien_ok:
        invoice_repo.update_status(invoice["soHoaDon"], "Chờ hoàn tiền")
    elif tien_hoan >= tong_tien:
        invoice_repo.update_status(invoice["soHoaDon"], "Đã hoàn")
    elif tien_hoan > 0:
        invoice_repo.update_status(invoice["soHoaDon"], "Đã hoàn một phần")
    else:
        invoice_repo.update_status(invoice["soHoaDon"], "Đã chuyển cho chủ nhà")

    # Lập biên bản hoàn tiền
    so_bb = refund_repo.next_id()
    noi_dung = (
        f"Khách hủy phiếu {ma_dat_phong}. "
        f"Lý do: {ly_do.strip()}. "
        f"Tỷ lệ hoàn: {refund_info['tyLeHoan']}%. "
        f"Hoàn khách: {tien_hoan:,.0f}đ, chuyển chủ nhà: {tien_chu_nha:,.0f}đ."
    )
    if not hoantien_ok:
        noi_dung += " Hoàn tiền qua cổng thất bại, chờ QTV xử lý thủ công."

    refund_repo.create({
        "soBienBan": so_bb,
        "maKhieuNai": None,
        "soHoaDon": invoice["soHoaDon"],
        "maNguoiLap": None,
        "loaiBienBan": "Hủy phòng thường",
        "noiDungBienBan": noi_dung,
        "lyDoHoanTraDenBu": ly_do.strip(),
        "soTienHoanKhach": tien_hoan,
        "soTienChuyenChuNha": tien_chu_nha,
        "soTienBoiThuongBoSung": 0,
        "hinhThucHoanTra": "Hoàn qua phương thức thanh toán gốc",
    })

    result["soBienBan"] = so_bb
    result["maGiaoDichHoan"] = ma_gd_hoan
    result["maXacNhanHoan"] = ma_xn_hoan
    result["hoantien_ok"] = hoantien_ok

    return result


# ---------- 5. Đánh giá ----------

def submit_review(ma_dat_phong, ma_khach, so_sao, nhan_xet):
    booking = booking_repo.get_by_id(ma_dat_phong)
    if not booking:
        raise BookingError("Phiếu không tồn tại.")
    if booking["maKhachThue"] != ma_khach:
        raise BookingError("Bạn không phải người đặt phòng này.")
    if booking["trangThaiPhieu"] != "Hoàn tất":
        raise BookingError("Chỉ được đánh giá phiếu đã Hoàn tất.")
    if review_repo.get_by_booking(ma_dat_phong):
        raise BookingError("Phiếu này đã được đánh giá.")
    if so_sao < 1 or so_sao > 5:
        raise BookingError("Số sao phải từ 1 đến 5.")

    review_repo.create(review_repo.next_id(), ma_dat_phong, so_sao, nhan_xet)
    listing_repo.update_rating(booking["maPhong"])


# ---------- 6. Khiếu nại ----------

def submit_dispute(ma_dat_phong, ma_nguoi_gui, loai, noi_dung) -> str:
    booking = booking_repo.get_by_id(ma_dat_phong)
    if not booking:
        raise BookingError("Phiếu không tồn tại.")
    if booking["trangThaiPhieu"] not in ["Đã xác nhận", "Đang lưu trú", "Hoàn tất"]:
        raise BookingError("Chỉ được khiếu nại phiếu đã xác nhận hoặc hoàn tất.")

    booking_repo.update_status(ma_dat_phong, "Tranh chấp")
    invoice_repo.update_status_by_booking(ma_dat_phong, "Tạm dừng chuyển tiền")

    ma_kn = dispute_repo.next_id()
    dispute_repo.create(ma_kn, ma_dat_phong, ma_nguoi_gui, "Khách thuê", loai, noi_dung)
    return ma_kn


# ---------- 7. Xử lý tranh chấp ----------

def resolve_dispute(ma_kn, ma_admin, quyet_dinh, so_tien_hoan, ly_do):
    dispute = dispute_repo.get_by_id(ma_kn)
    if not dispute:
        raise BookingError("Đơn khiếu nại không tồn tại.")
    if dispute["trangThaiXuLy"] == "Đã xử lý":
        raise BookingError("Đơn đã được xử lý.")

    tong_tien = _to_decimal(dispute["tongTienTamGiu"])
    so_tien_hoan = min(max(_to_decimal(so_tien_hoan), Decimal("0")), tong_tien)
    so_tien_chuyen = tong_tien - so_tien_hoan

    invoice = invoice_repo.get_by_booking(dispute["maDatPhong"])
    if not invoice:
        raise BookingError("Không tìm thấy hóa đơn thanh toán.")

    if so_tien_hoan == tong_tien:
        invoice_repo.update_status(invoice["soHoaDon"], "Đã hoàn")
    elif so_tien_hoan > 0:
        invoice_repo.update_status(invoice["soHoaDon"], "Đã hoàn một phần")
    else:
        invoice_repo.update_status(invoice["soHoaDon"], "Đã chuyển cho chủ nhà")

    refund_repo.create({
        "soBienBan": refund_repo.next_id(),
        "maKhieuNai": ma_kn,
        "soHoaDon": invoice["soHoaDon"],
        "maNguoiLap": ma_admin,
        "loaiBienBan": "Tranh chấp",
        "noiDungBienBan": f"Xử lý tranh chấp {ma_kn}: {quyet_dinh}.",
        "lyDoHoanTraDenBu": ly_do,
        "soTienHoanKhach": so_tien_hoan,
        "soTienChuyenChuNha": so_tien_chuyen,
    })
    dispute_repo.update_status(ma_kn, "Đã xử lý", nguoi_xu_ly=ma_admin)


# ---------- 8. Quá hạn tự động ----------

def check_expired_bookings():
    """Chạy mỗi request — hủy phiếu quá hạn thanh toán và quá hạn duyệt."""
    from datetime import datetime
    from app.database import fetch_all

    now = datetime.now()

    # Quá hạn thanh toán 20 phút
    expired_payment = fetch_all(
        """SELECT maDatPhong, maPhong, ngayNhanPhong, ngayTraPhong
           FROM PHIEUDATPHONG
           WHERE trangThaiPhieu = N'Chờ thanh toán'
             AND hanThanhToan IS NOT NULL AND hanThanhToan < ?""",
        (now.strftime("%Y-%m-%d %H:%M:%S"),),
    )
    for b in expired_payment:
        booking_repo.update_status(
            b["maDatPhong"], "Đã hủy",
            ly_do="Quá hạn thanh toán (20 phút)",
        )
        calendar_repo.update_range_status(
            b["maPhong"], str(b["ngayNhanPhong"])[:10], str(b["ngayTraPhong"])[:10], "Trống"
        )
        invoice = invoice_repo.get_by_booking(b["maDatPhong"])
        if invoice:
            invoice_repo.update_status(invoice["soHoaDon"], "Đã hoàn")

    # Quá hạn duyệt 24 giờ (giữ logic cũ nếu có)
    expired_approval = fetch_all(
        """SELECT maDatPhong, maPhong, ngayNhanPhong, ngayTraPhong
           FROM PHIEUDATPHONG
           WHERE trangThaiPhieu = N'Chờ chủ nhà duyệt'
             AND hanDuyetPhieu IS NOT NULL AND hanDuyetPhieu < ?""",
        (now.strftime("%Y-%m-%d %H:%M:%S"),),
    )
    for b in expired_approval:
        booking_repo.update_status(
            b["maDatPhong"], "Đã hủy",
            ly_do="Chủ nhà không phản hồi trong 24 giờ",
        )
        calendar_repo.update_range_status(
            b["maPhong"], str(b["ngayNhanPhong"])[:10], str(b["ngayTraPhong"])[:10], "Trống"
        )
        invoice = invoice_repo.get_by_booking(b["maDatPhong"])
        if invoice:
            invoice_repo.update_status(invoice["soHoaDon"], "Đã hoàn")
    
    


