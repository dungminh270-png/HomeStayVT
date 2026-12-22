"""Repository for HOADONTHANHTOAN."""

from app.database import fetch_one, execute


def get_by_booking(ma_dat_phong) -> dict | None:
    return fetch_one("SELECT * FROM HOADONTHANHTOAN WHERE maDatPhong = ?", (ma_dat_phong,))


def create(so_hd, ma_dat_phong, ma_gd, phuong_thuc, so_tien):
    execute(
        """INSERT INTO HOADONTHANHTOAN
           (soHoaDon, maDatPhong, maGiaoDich, ngayLap, phuongThucTT,
            soTienThanhToan, trangThaiThanhToan)
           VALUES (?, ?, ?, GETDATE(), ?, ?, N'Đã thanh toán')""",
        (so_hd, ma_dat_phong, ma_gd, phuong_thuc, so_tien),
    )


def update_status(so_hd, trang_thai):
    execute(
        "UPDATE HOADONTHANHTOAN SET trangThaiThanhToan = ? WHERE soHoaDon = ?",
        (trang_thai, so_hd),
    )


def update_status_by_booking(ma_dat_phong, trang_thai):
    execute(
        "UPDATE HOADONTHANHTOAN SET trangThaiThanhToan = ? WHERE maDatPhong = ?",
        (trang_thai, ma_dat_phong),
    )


def next_id() -> str:
    row = fetch_one("SELECT TOP 1 soHoaDon FROM HOADONTHANHTOAN ORDER BY soHoaDon DESC")
    num = int(row["soHoaDon"].replace("HD", "")) + 1 if row else 1
    return f"HD{num:04d}"