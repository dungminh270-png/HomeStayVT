"""Test helpers — cleanup dữ liệu test."""

from app.database import execute

GUEST = "ND001"
GUEST2 = "ND004"
HOST = "ND002"
HOST2 = "ND006"
ADMIN = "ND007"
ROOM = "P001"          # Biển Xanh Villa, Đã duyệt, thuộc ND002
ROOM_PENDING = "P006"  # Bãi Trước Penthouse, Chờ duyệt


def cleanup_booking(ma_dp, ma_phong=ROOM, ci="2028-06-01", co="2028-06-03"):
    execute("DELETE FROM BIENBANHOANTIEN WHERE soHoaDon IN (SELECT soHoaDon FROM HOADONTHANHTOAN WHERE maDatPhong = ?)", (ma_dp,))
    execute("DELETE FROM DONKHIEUNAI WHERE maDatPhong = ?", (ma_dp,))
    execute("DELETE FROM DANHGIA WHERE maDatPhong = ?", (ma_dp,))
    execute("DELETE FROM HOADONTHANHTOAN WHERE maDatPhong = ?", (ma_dp,))
    execute("DELETE FROM PHIEUDATPHONG WHERE maDatPhong = ?", (ma_dp,))
    execute("UPDATE LICHPHONG SET trangThaiLich = N'Trống' WHERE maPhong = ? AND ngay >= ? AND ngay < ?", (ma_phong, ci, co))


def cleanup_dispute(ma_kn):
    execute("DELETE FROM BIENBANHOANTIEN WHERE maKhieuNai = ?", (ma_kn,))
    execute("DELETE FROM DONKHIEUNAI WHERE maKhieuNai = ?", (ma_kn,))