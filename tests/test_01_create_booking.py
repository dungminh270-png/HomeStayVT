"""Test 1: Lập phiếu đặt phòng."""

import pytest
from app.services.booking_service import create_booking, BookingError
from app.repositories import calendar_repo
from tests.helpers import *


class TestCreateSuccess:
    def test_status_cho_thanh_toan(self):
        b = create_booking(GUEST, ROOM, "2028-06-01", "2028-06-03", 2, "14:00")
        try:
            assert b["trangThaiPhieu"] == "Chờ thanh toán"
        finally:
            cleanup_booking(b["maDatPhong"])

    def test_tong_tien(self):
        b = create_booking(GUEST, ROOM, "2028-06-01", "2028-06-03", 2, "14:00")
        try:
            from decimal import Decimal
            assert Decimal(str(b["tongTien"])) == Decimal("4300000")
        finally:
            cleanup_booking(b["maDatPhong"])

    def test_hoa_hong_10_pct(self):
        b = create_booking(GUEST, ROOM, "2028-06-01", "2028-06-03", 2, "14:00")
        try:
            from decimal import Decimal
            assert Decimal(str(b["hoaHongNenTang"])) == Decimal("215000")
        finally:
            cleanup_booking(b["maDatPhong"])

    def test_lich_chuyen_cho(self):
        b = create_booking(GUEST, ROOM, "2028-06-01", "2028-06-03", 2, "14:00")
        try:
            for d in calendar_repo.get_range(ROOM, "2028-06-01", "2028-06-03"):
                assert d["trangThaiLich"] == "Chờ"
        finally:
            cleanup_booking(b["maDatPhong"])

    def test_han_thanh_toan(self):
        b = create_booking(GUEST, ROOM, "2028-06-01", "2028-06-03", 2, "14:00")
        try:
            assert b["hanThanhToan"] is not None
        finally:
            cleanup_booking(b["maDatPhong"])


class TestCreateValidation:
    def test_phong_chua_duyet(self):
        with pytest.raises(BookingError, match="chưa được duyệt"):
            create_booking(GUEST, ROOM_PENDING, "2028-06-01", "2028-06-03", 2, "14:00")

    def test_vuot_suc_chua(self):
        with pytest.raises(BookingError, match="Tối đa"):
            create_booking(GUEST, ROOM, "2028-06-01", "2028-06-03", 99, "14:00")

    def test_ngay_tra_truoc_ngay_nhan(self):
        with pytest.raises(BookingError, match="sau ngày nhận"):
            create_booking(GUEST, ROOM, "2028-06-05", "2028-06-03", 2, "14:00")

    def test_cung_ngay(self):
        with pytest.raises(BookingError, match="sau ngày nhận"):
            create_booking(GUEST, ROOM, "2028-06-05", "2028-06-05", 2, "14:00")

    def test_khong_khach(self):
        with pytest.raises(BookingError, match="tối thiểu"):
            create_booking(GUEST, ROOM, "2028-06-01", "2028-06-03", 0, "14:00")

    def test_chu_nha_tu_dat(self):
        with pytest.raises(BookingError, match="chính mình"):
            create_booking(HOST, ROOM, "2028-06-01", "2028-06-03", 2, "14:00")

    def test_phong_khong_ton_tai(self):
        with pytest.raises(BookingError, match="Không tìm thấy"):
            create_booking(GUEST, "P999", "2028-06-01", "2028-06-03", 2, "14:00")


class TestOverlapping:
    def test_trung_lich(self):
        b1 = create_booking(GUEST, ROOM, "2028-07-10", "2028-07-12", 2, "14:00")
        try:
            with pytest.raises(BookingError, match="không còn trống"):
                create_booking(GUEST2, ROOM, "2028-07-11", "2028-07-13", 2, "14:00")
        finally:
            cleanup_booking(b1["maDatPhong"], ROOM, "2028-07-10", "2028-07-12")

    def test_ngay_lien_ke_ok(self):
        b1 = create_booking(GUEST, ROOM, "2028-07-20", "2028-07-22", 2, "14:00")
        b2 = None
        try:
            b2 = create_booking(GUEST2, ROOM, "2028-07-22", "2028-07-24", 2, "14:00")
            assert b2["trangThaiPhieu"] == "Chờ thanh toán"
        finally:
            cleanup_booking(b1["maDatPhong"], ROOM, "2028-07-20", "2028-07-22")
            if b2:
                cleanup_booking(b2["maDatPhong"], ROOM, "2028-07-22", "2028-07-24")