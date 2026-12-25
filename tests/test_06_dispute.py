"""Test 6: Khiếu nại và xử lý tranh chấp."""

import pytest
from decimal import Decimal
from app.services.booking_service import (
    create_booking, pay_booking, approve_booking,
    submit_dispute, resolve_dispute, BookingError,
)
from app.repositories import booking_repo, invoice_repo, dispute_repo
from app.database import fetch_one
from tests.helpers import *


def _confirmed(ci, co):
    b = create_booking(GUEST, ROOM, ci, co, 2, "14:00")
    pay_booking(b["maDatPhong"], "Chuyển khoản ngân hàng")
    approve_booking(b["maDatPhong"], HOST)
    return b


class TestSubmitDispute:
    def test_phieu_tranh_chap(self):
        b = _confirmed("2029-02-01", "2029-02-03")
        ma_kn = None
        try:
            ma_kn = submit_dispute(b["maDatPhong"], GUEST, "Phòng sai mô tả", "Test")
            assert booking_repo.get_by_id(b["maDatPhong"])["trangThaiPhieu"] == "Tranh chấp"
        finally:
            if ma_kn: cleanup_dispute(ma_kn)
            cleanup_booking(b["maDatPhong"], ROOM, "2029-02-01", "2029-02-03")

    def test_hoa_don_tam_dung(self):
        b = _confirmed("2029-02-05", "2029-02-07")
        ma_kn = None
        try:
            ma_kn = submit_dispute(b["maDatPhong"], GUEST, "Vệ sinh kém", "Test")
            assert invoice_repo.get_by_booking(b["maDatPhong"])["trangThaiThanhToan"] == "Tạm dừng chuyển tiền"
        finally:
            if ma_kn: cleanup_dispute(ma_kn)
            cleanup_booking(b["maDatPhong"], ROOM, "2029-02-05", "2029-02-07")

    def test_chua_xac_nhan(self):
        b = create_booking(GUEST, ROOM, "2029-02-10", "2029-02-12", 2, "14:00")
        try:
            with pytest.raises(BookingError, match="đã xác nhận"):
                submit_dispute(b["maDatPhong"], GUEST, "Test", "Test")
        finally:
            cleanup_booking(b["maDatPhong"], ROOM, "2029-02-10", "2029-02-12")


class TestResolveDispute:
    def _setup(self, ci, co):
        b = _confirmed(ci, co)
        ma_kn = submit_dispute(b["maDatPhong"], GUEST, "Phòng sai mô tả", "Test")
        return b, ma_kn

    def test_hoan_toan_bo(self):
        b, ma_kn = self._setup("2029-03-01", "2029-03-03")
        try:
            tong = Decimal(str(b["tongTien"]))
            resolve_dispute(ma_kn, ADMIN, "Hoàn toàn bộ", tong, "Sai mô tả nghiêm trọng")
            assert dispute_repo.get_by_id(ma_kn)["trangThaiXuLy"] == "Đã xử lý"
            assert invoice_repo.get_by_booking(b["maDatPhong"])["trangThaiThanhToan"] == "Đã hoàn"
        finally:
            cleanup_dispute(ma_kn)
            cleanup_booking(b["maDatPhong"], ROOM, "2029-03-01", "2029-03-03")

    def test_hoan_mot_phan(self):
        b, ma_kn = self._setup("2029-03-05", "2029-03-07")
        try:
            resolve_dispute(ma_kn, ADMIN, "Hoàn một phần", Decimal("1000000"), "Lỗi nhẹ")
            assert invoice_repo.get_by_booking(b["maDatPhong"])["trangThaiThanhToan"] == "Đã hoàn một phần"
        finally:
            cleanup_dispute(ma_kn)
            cleanup_booking(b["maDatPhong"], ROOM, "2029-03-05", "2029-03-07")

    def test_khong_hoan(self):
        b, ma_kn = self._setup("2029-03-10", "2029-03-12")
        try:
            resolve_dispute(ma_kn, ADMIN, "Không hoàn", Decimal("0"), "Không đủ bằng chứng")
            assert invoice_repo.get_by_booking(b["maDatPhong"])["trangThaiThanhToan"] == "Đã chuyển cho chủ nhà"
        finally:
            cleanup_dispute(ma_kn)
            cleanup_booking(b["maDatPhong"], ROOM, "2029-03-10", "2029-03-12")

    def test_can_doi_tai_chinh(self):
        b, ma_kn = self._setup("2029-03-15", "2029-03-17")
        try:
            tong = Decimal(str(b["tongTien"]))
            resolve_dispute(ma_kn, ADMIN, "Hoàn một phần", Decimal("1000000"), "Test")
            bb = fetch_one("SELECT * FROM BIENBANHOANTIEN WHERE maKhieuNai = ?", (ma_kn,))
            assert Decimal(str(bb["soTienHoanKhach"])) + Decimal(str(bb["soTienChuyenChuNha"])) == tong
        finally:
            cleanup_dispute(ma_kn)
            cleanup_booking(b["maDatPhong"], ROOM, "2029-03-15", "2029-03-17")

    def test_xu_ly_trung(self):
        b, ma_kn = self._setup("2029-03-20", "2029-03-22")
        try:
            resolve_dispute(ma_kn, ADMIN, "Không hoàn", Decimal("0"), "Test")
            with pytest.raises(BookingError, match="đã được xử lý"):
                resolve_dispute(ma_kn, ADMIN, "Hoàn toàn bộ", Decimal(str(b["tongTien"])), "Lần 2")
        finally:
            cleanup_dispute(ma_kn)
            cleanup_booking(b["maDatPhong"], ROOM, "2029-03-20", "2029-03-22")