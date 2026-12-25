"""Test 2: Thanh toán 100%."""

import pytest
from decimal import Decimal
from app.services.booking_service import create_booking, pay_booking, BookingError
from app.repositories import booking_repo, invoice_repo, calendar_repo
from app.database import execute
from tests.helpers import *


class TestPaySuccess:
    def test_tao_hoa_don(self):
        b = create_booking(GUEST, ROOM, "2028-08-01", "2028-08-03", 2, "14:00")
        try:
            pay_booking(b["maDatPhong"], "Chuyển khoản ngân hàng")
            inv = invoice_repo.get_by_booking(b["maDatPhong"])
            assert inv is not None
            assert Decimal(str(inv["soTienThanhToan"])) == Decimal(str(b["tongTien"]))
        finally:
            cleanup_booking(b["maDatPhong"], ROOM, "2028-08-01", "2028-08-03")

    def test_chuyen_trang_thai(self):
        b = create_booking(GUEST, ROOM, "2028-08-05", "2028-08-07", 2, "14:00")
        try:
            pay_booking(b["maDatPhong"], "Ví điện tử MoMo")
            updated = booking_repo.get_by_id(b["maDatPhong"])
            assert updated["trangThaiPhieu"] == "Chờ chủ nhà duyệt"
        finally:
            cleanup_booking(b["maDatPhong"], ROOM, "2028-08-05", "2028-08-07")

    def test_ba_phuong_thuc(self):
        for i, m in enumerate(["Chuyển khoản ngân hàng", "Ví điện tử MoMo", "Thẻ tín dụng / ghi nợ"]):
            ci, co = f"2028-08-{10+i*3:02d}", f"2028-08-{12+i*3:02d}"
            b = create_booking(GUEST, ROOM, ci, co, 2, "14:00")
            try:
                pay_booking(b["maDatPhong"], m)
                assert invoice_repo.get_by_booking(b["maDatPhong"])["phuongThucTT"] == m
            finally:
                cleanup_booking(b["maDatPhong"], ROOM, ci, co)


class TestPayValidation:
    def test_phuong_thuc_sai(self):
        b = create_booking(GUEST, ROOM, "2028-08-20", "2028-08-22", 2, "14:00")
        try:
            with pytest.raises(BookingError, match="không hợp lệ"):
                pay_booking(b["maDatPhong"], "Bitcoin")
        finally:
            cleanup_booking(b["maDatPhong"], ROOM, "2028-08-20", "2028-08-22")

    def test_thanh_toan_trung(self):
        b = create_booking(GUEST, ROOM, "2028-08-25", "2028-08-27", 2, "14:00")
        try:
            pay_booking(b["maDatPhong"], "Ví điện tử MoMo")
            with pytest.raises(BookingError, match="không ở trạng thái"):
                pay_booking(b["maDatPhong"], "Ví điện tử MoMo")
        finally:
            cleanup_booking(b["maDatPhong"], ROOM, "2028-08-25", "2028-08-27")


class TestPayExpired:
    def test_qua_han_thanh_toan(self):
        b = create_booking(GUEST, ROOM, "2028-09-01", "2028-09-03", 2, "14:00")
        try:
            execute(
                """UPDATE PHIEUDATPHONG
                   SET ngayLap = '2026-01-01 00:00:00', hanThanhToan = '2026-01-01 00:00:01'
                   WHERE maDatPhong = ?""",
                (b["maDatPhong"],),
            )
            with pytest.raises(BookingError, match="quá hạn"):
                pay_booking(b["maDatPhong"], "Chuyển khoản ngân hàng")
            from app.services.booking_service import check_expired_bookings
            check_expired_bookings()
            assert booking_repo.get_by_id(b["maDatPhong"])["trangThaiPhieu"] == "Đã hủy"
        finally:
            cleanup_booking(b["maDatPhong"], ROOM, "2028-09-01", "2028-09-03")