"""Test 3: Chấp nhận / Từ chối / Quá hạn duyệt."""

import pytest
from app.services.booking_service import create_booking, pay_booking, approve_booking, reject_booking, BookingError
from app.repositories import booking_repo, invoice_repo, calendar_repo
from app.database import execute, fetch_one
from tests.helpers import *


def _paid(ci, co):
    b = create_booking(GUEST, ROOM, ci, co, 2, "14:00")
    pay_booking(b["maDatPhong"], "Ví điện tử MoMo")
    return booking_repo.get_by_id(b["maDatPhong"])


class TestApprove:
    def test_da_xac_nhan(self):
        b = _paid("2028-10-01", "2028-10-03")
        try:
            assert approve_booking(b["maDatPhong"], HOST)["trangThaiPhieu"] == "Đã xác nhận"
        finally:
            cleanup_booking(b["maDatPhong"], ROOM, "2028-10-01", "2028-10-03")

    def test_lich_kin(self):
        b = _paid("2028-10-05", "2028-10-07")
        try:
            approve_booking(b["maDatPhong"], HOST)
            for d in calendar_repo.get_range(ROOM, "2028-10-05", "2028-10-07"):
                assert d["trangThaiLich"] == "Kín"
        finally:
            cleanup_booking(b["maDatPhong"], ROOM, "2028-10-05", "2028-10-07")

    def test_chu_nha_sai(self):
        b = _paid("2028-10-10", "2028-10-12")
        try:
            with pytest.raises(BookingError, match="không phải chủ nhà"):
                approve_booking(b["maDatPhong"], HOST2)
        finally:
            cleanup_booking(b["maDatPhong"], ROOM, "2028-10-10", "2028-10-12")


class TestReject:
    def test_hoan_100(self):
        b = _paid("2028-10-15", "2028-10-17")
        try:
            reject_booking(b["maDatPhong"], HOST, "Bảo trì")
            assert invoice_repo.get_by_booking(b["maDatPhong"])["trangThaiThanhToan"] == "Đã hoàn"
        finally:
            cleanup_booking(b["maDatPhong"], ROOM, "2028-10-15", "2028-10-17")

    def test_lich_trong(self):
        b = _paid("2028-10-20", "2028-10-22")
        try:
            reject_booking(b["maDatPhong"], HOST, "Test")
            for d in calendar_repo.get_range(ROOM, "2028-10-20", "2028-10-22"):
                assert d["trangThaiLich"] == "Trống"
        finally:
            cleanup_booking(b["maDatPhong"], ROOM, "2028-10-20", "2028-10-22")

    def test_bien_ban(self):
        b = _paid("2028-10-25", "2028-10-27")
        try:
            reject_booking(b["maDatPhong"], HOST, "Bảo trì")
            bb = fetch_one(
                "SELECT * FROM BIENBANHOANTIEN WHERE soHoaDon IN (SELECT soHoaDon FROM HOADONTHANHTOAN WHERE maDatPhong = ?)",
                (b["maDatPhong"],),
            )
            assert bb is not None
            from decimal import Decimal
            assert Decimal(str(bb["soTienHoanKhach"])) == Decimal(str(b["tongTien"]))
        finally:
            cleanup_booking(b["maDatPhong"], ROOM, "2028-10-25", "2028-10-27")

    def test_thieu_ly_do(self):
        b = _paid("2028-11-01", "2028-11-03")
        try:
            with pytest.raises(BookingError, match="lý do"):
                reject_booking(b["maDatPhong"], HOST, "")
        finally:
            cleanup_booking(b["maDatPhong"], ROOM, "2028-11-01", "2028-11-03")


class TestExpiredApproval:
    def test_qua_han_duyet(self):
        b = _paid("2028-11-10", "2028-11-12")
        try:
            execute("ALTER TABLE PHIEUDATPHONG NOCHECK CONSTRAINT CK_PHIEUDATPHONG_hanThanhToan", ())
            execute("ALTER TABLE PHIEUDATPHONG NOCHECK CONSTRAINT CK_PHIEUDATPHONG_hanDuyet", ())
            execute(
                """UPDATE PHIEUDATPHONG
                SET ngayLap = '2026-01-01 00:00:00',
                    hanThanhToan = '2026-01-01 00:01:00',
                    hanDuyetPhieu = '2026-01-01 00:00:01'
                WHERE maDatPhong = ?""",
                (b["maDatPhong"],),
            )
            execute("ALTER TABLE PHIEUDATPHONG WITH NOCHECK CHECK CONSTRAINT CK_PHIEUDATPHONG_hanThanhToan", ())
            execute("ALTER TABLE PHIEUDATPHONG WITH NOCHECK CHECK CONSTRAINT CK_PHIEUDATPHONG_hanDuyet", ())
            from app.services.booking_service import check_expired_bookings
            check_expired_bookings()
            assert booking_repo.get_by_id(b["maDatPhong"])["trangThaiPhieu"] == "Đã hủy"
            assert invoice_repo.get_by_booking(b["maDatPhong"])["trangThaiThanhToan"] == "Đã hoàn"
        finally:
            cleanup_booking(b["maDatPhong"], ROOM, "2028-11-10", "2028-11-12")