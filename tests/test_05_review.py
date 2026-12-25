"""Test 5: Đánh giá sau lưu trú."""

import pytest
from app.services.booking_service import create_booking, pay_booking, approve_booking, BookingError
from app.services.review_service import submit_review, ReviewError
from app.repositories import review_repo
from app.database import execute
from tests.helpers import *


class TestReview:
    def test_chua_hoan_tat(self):
        b = create_booking(GUEST, ROOM, "2029-01-01", "2029-01-03", 2, "14:00")
        try:
            with pytest.raises(ReviewError, match="Hoàn tất"):
                submit_review(b["maDatPhong"], GUEST, 5, "Test")
        finally:
            cleanup_booking(b["maDatPhong"], ROOM, "2029-01-01", "2029-01-03")

    def test_khach_sai(self):
        with pytest.raises(ReviewError, match="không phải chủ phiếu"):
            submit_review("DP0096", GUEST2, 5, "Test")

    def test_danh_gia_trung(self):
        with pytest.raises(ReviewError, match="đã được đánh giá"):
            submit_review("DP0089", GUEST, 5, "Lần 2")

    def test_sao_sai(self):
        b = create_booking(GUEST, ROOM, "2029-01-10", "2029-01-12", 2, "14:00")
        try:
            execute("UPDATE PHIEUDATPHONG SET trangThaiPhieu = N'Hoàn tất' WHERE maDatPhong = ?", (b["maDatPhong"],))
            with pytest.raises(ReviewError, match="1 đến 5"):
                submit_review(b["maDatPhong"], GUEST, 0, "Test")
        finally:
            cleanup_booking(b["maDatPhong"], ROOM, "2029-01-10", "2029-01-12")

    def test_thanh_cong(self):
        b = create_booking(GUEST, ROOM, "2029-01-15", "2029-01-17", 2, "14:00")
        try:
            pay_booking(b["maDatPhong"], "Chuyển khoản ngân hàng")
            approve_booking(b["maDatPhong"], HOST)
            execute("UPDATE PHIEUDATPHONG SET trangThaiPhieu = N'Hoàn tất' WHERE maDatPhong = ?", (b["maDatPhong"],))
            submit_review(b["maDatPhong"], GUEST, 4, "Phòng sạch, view đẹp!")
            assert review_repo.get_by_booking(b["maDatPhong"])["soSao"] == 4
        finally:
            cleanup_booking(b["maDatPhong"], ROOM, "2029-01-15", "2029-01-17")