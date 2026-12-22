"""Test 4: Hủy phòng + chính sách hoàn tiền."""

import pytest
from decimal import Decimal
from app.services.booking_service import (
    create_booking, pay_booking, approve_booking, cancel_booking,
    _parse_refund_percent, BookingError,
)
from app.repositories import booking_repo, invoice_repo
from app.database import fetch_one
from tests.helpers import *


class TestParsePolicy:
    """Test _parse_refund_percent riêng."""

    def test_hoan_100_truoc_5_ngay(self):
        policy = "Hoàn 100% nếu hủy trước 5 ngày; hoàn 50% trước 48 giờ; không hoàn trong vòng 48 giờ."
        assert _parse_refund_percent(policy, 10) == 100
        assert _parse_refund_percent(policy, 5) == 100

    def test_hoan_50_truoc_48h(self):
        policy = "Hoàn 100% nếu hủy trước 5 ngày; hoàn 50% trước 48 giờ; không hoàn trong vòng 48 giờ."
        assert _parse_refund_percent(policy, 3) == 50
        assert _parse_refund_percent(policy, 2) == 50

    def test_khong_hoan_trong_48h(self):
        policy = "Hoàn 100% nếu hủy trước 5 ngày; hoàn 50% trước 48 giờ; không hoàn trong vòng 48 giờ."
        assert _parse_refund_percent(policy, 1) == 0
        assert _parse_refund_percent(policy, 0) == 0

    def test_policy_don_gian(self):
        assert _parse_refund_percent("Hoàn 100% trước 3 ngày.", 5) == 100
        assert _parse_refund_percent("Hoàn 100% trước 3 ngày.", 2) == 0

    def test_policy_rong(self):
        assert _parse_refund_percent("", 5) == 100
        assert _parse_refund_percent(None, 0) == 100


class TestCancelBeforePay:
    def test_huy_chua_thanh_toan(self):
        b = create_booking(GUEST, ROOM, "2028-12-01", "2028-12-03", 2)
        try:
            result = cancel_booking(b["maDatPhong"], GUEST, "Đổi kế hoạch")
            assert result["trangThaiPhieu"] == "Đã hủy"
            assert invoice_repo.get_by_booking(b["maDatPhong"]) is None
        finally:
            cleanup_booking(b["maDatPhong"], ROOM, "2028-12-01", "2028-12-03")


class TestCancelAfterPay:
    def test_huy_cho_duyet_hoan_100(self):
        b = create_booking(GUEST, ROOM, "2028-12-10", "2028-12-12", 2)
        pay_booking(b["maDatPhong"], "Thẻ tín dụng / ghi nợ")
        try:
            cancel_booking(b["maDatPhong"], GUEST, "Thay đổi")
            assert invoice_repo.get_by_booking(b["maDatPhong"])["trangThaiThanhToan"] == "Đã hoàn"
        finally:
            cleanup_booking(b["maDatPhong"], ROOM, "2028-12-10", "2028-12-12")

    def test_huy_da_xac_nhan_theo_chinh_sach(self):
        """Hủy phiếu Đã xác nhận — hoàn theo chính sách."""
        b = create_booking(GUEST, ROOM, "2028-12-20", "2028-12-22", 2)
        pay_booking(b["maDatPhong"], "Chuyển khoản ngân hàng")
        approve_booking(b["maDatPhong"], HOST)
        try:
            result = cancel_booking(b["maDatPhong"], GUEST, "Đổi kế hoạch")
            assert result["trangThaiPhieu"] == "Đã hủy"
            bb = fetch_one(
                "SELECT * FROM BIENBANHOANTIEN WHERE soHoaDon IN (SELECT soHoaDon FROM HOADONTHANHTOAN WHERE maDatPhong = ?)",
                (b["maDatPhong"],),
            )
            assert bb is not None
            # Biên bản phải có soTienHoanKhach + soTienChuyenChuNha = tongTien
            assert Decimal(str(bb["soTienHoanKhach"])) + Decimal(str(bb["soTienChuyenChuNha"])) == Decimal(str(b["tongTien"]))
        finally:
            cleanup_booking(b["maDatPhong"], ROOM, "2028-12-20", "2028-12-22")


class TestCancelValidation:
    def test_khach_sai(self):
        b = create_booking(GUEST, ROOM, "2028-12-25", "2028-12-27", 2)
        try:
            with pytest.raises(BookingError, match="không phải người đặt"):
                cancel_booking(b["maDatPhong"], GUEST2, "Test")
        finally:
            cleanup_booking(b["maDatPhong"], ROOM, "2028-12-25", "2028-12-27")

    def test_khong_huy_hoan_tat(self):
        with pytest.raises(BookingError, match="Không thể hủy"):
            cancel_booking("DP0096", GUEST, "Test")