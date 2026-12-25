"""Test 4: Hủy phòng + chính sách hoàn tiền."""

import pytest
from decimal import Decimal
from app.services.booking_service import (
    create_booking, pay_booking, approve_booking, cancel_booking,
    _parse_cancellation_policy, BookingError,
)
from app.repositories import booking_repo, invoice_repo
from app.database import fetch_one
from tests.helpers import *


class TestParsePolicy:
    def test_hoan_100_truoc_5_ngay(self):
        policy = "Hoàn 100% nếu hủy trước 5 ngày; hoàn 50% trước 48 giờ; không hoàn trong vòng 48 giờ."
        assert _parse_cancellation_policy(policy, 10, 10*24)[0] == 100
        assert _parse_cancellation_policy(policy, 5, 5*24)[0] == 100

    def test_hoan_50_truoc_48h(self):
        policy = "Hoàn 100% nếu hủy trước 5 ngày; hoàn 50% trước 48 giờ; không hoàn trong vòng 48 giờ."
        assert _parse_cancellation_policy(policy, 3, 3*24)[0] == 50
        assert _parse_cancellation_policy(policy, 2, 2*24)[0] == 50

    def test_khong_hoan_trong_48h(self):
        policy = "Hoàn 100% nếu hủy trước 5 ngày; hoàn 50% trước 48 giờ; không hoàn trong vòng 48 giờ."
        assert _parse_cancellation_policy(policy, 1, 1*24)[0] == 0
        assert _parse_cancellation_policy(policy, 0, 0)[0] == 0

    def test_policy_don_gian(self):
        assert _parse_cancellation_policy("Hoàn 100% trước 3 ngày.", 5, 5*24)[0] == 100
        assert _parse_cancellation_policy("Hoàn 100% trước 3 ngày.", 2, 2*24)[0] == 0

    def test_policy_rong(self):
        assert _parse_cancellation_policy("", 5, 5*24)[0] == 0
        assert _parse_cancellation_policy(None, 0, 0)[0] == 0


class TestCancelBeforePay:
    def test_huy_chua_thanh_toan(self):
        b = create_booking(GUEST, ROOM, "2028-12-01", "2028-12-03", 2, "14:00")
        try:
            result = cancel_booking(b["maDatPhong"], GUEST, "Đổi kế hoạch")
            updated = booking_repo.get_by_id(b["maDatPhong"])
            assert updated["trangThaiPhieu"] == "Đã hủy"
            assert invoice_repo.get_by_booking(b["maDatPhong"]) is None
        finally:
            cleanup_booking(b["maDatPhong"], ROOM, "2028-12-01", "2028-12-03")


class TestCancelAfterPay:
    def test_huy_cho_duyet_hoan_100(self):
        b = create_booking(GUEST, ROOM, "2028-12-10", "2028-12-12", 2, "14:00")
        pay_booking(b["maDatPhong"], "Thẻ tín dụng / ghi nợ")
        try:
            cancel_booking(b["maDatPhong"], GUEST, "Thay đổi")
            assert invoice_repo.get_by_booking(b["maDatPhong"])["trangThaiThanhToan"] == "Đã hoàn"
        finally:
            cleanup_booking(b["maDatPhong"], ROOM, "2028-12-10", "2028-12-12")

    def test_huy_da_xac_nhan_theo_chinh_sach(self):
        """Hủy phiếu Đã xác nhận — hoàn theo chính sách."""
        b = create_booking(GUEST, ROOM, "2028-12-20", "2028-12-22", 2, "14:00")
        pay_booking(b["maDatPhong"], "Chuyển khoản ngân hàng")
        approve_booking(b["maDatPhong"], HOST)
        try:
            cancel_booking(b["maDatPhong"], GUEST, "Đổi kế hoạch")
            updated = booking_repo.get_by_id(b["maDatPhong"])
            assert updated["trangThaiPhieu"] == "Đã hủy"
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
        b = create_booking(GUEST, ROOM, "2028-12-25", "2028-12-27", 2, "14:00")
        try:
            with pytest.raises(BookingError, match="Không có quyền"):
                cancel_booking(b["maDatPhong"], GUEST2, "Test")
        finally:
            cleanup_booking(b["maDatPhong"], ROOM, "2028-12-25", "2028-12-27")

    def test_khong_huy_hoan_tat(self):
        with pytest.raises(BookingError, match="không thể hủy"):
            cancel_booking("DP0096", GUEST, "Test")