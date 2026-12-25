"""Repository for DANHGIA."""

from app.database import fetch_one, fetch_all, execute


def get_by_listing(ma_phong) -> list[dict]:
    return fetch_all(
        """SELECT d.*, n.hoTen as tenKhachThue, p.maPhong
           FROM DANHGIA d
           JOIN PHIEUDATPHONG p ON d.maDatPhong = p.maDatPhong
           JOIN NGUOIDUNG n ON p.maKhachThue = n.maNguoiDung
           WHERE p.maPhong = ?
           ORDER BY d.ngayDanhGia DESC""",
        (ma_phong,),
    )


def get_by_booking(ma_dat_phong) -> dict | None:
    return fetch_one("SELECT * FROM DANHGIA WHERE maDatPhong = ?", (ma_dat_phong,))


def create(ma_dg, ma_dat_phong, so_sao, nhan_xet=None, hinh_anh=None):
    execute(
        """INSERT INTO DANHGIA (maDanhGia, maDatPhong, soSao, nhanXet, hinhAnhDinhKem, ngayDanhGia, nhanXacThuc)
           VALUES (?, ?, ?, ?, ?, CAST(GETDATE() AS DATE), 1)""",
        (ma_dg, ma_dat_phong, so_sao, nhan_xet, hinh_anh),
    )

def next_id() -> str:
    row = fetch_one("SELECT TOP 1 maDanhGia FROM DANHGIA ORDER BY maDanhGia DESC")
    num = int(row["maDanhGia"].replace("DG", "")) + 1 if row else 1
    return f"DG{num:03d}"