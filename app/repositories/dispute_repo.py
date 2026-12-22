"""Repository for DONKHIEUNAI."""

from app.database import fetch_one, fetch_all, execute


def _base_query(where="1=1") -> str:
    return f"""
        SELECT dk.*,
               b.tenHomestay,
               nk.hoTen as tenKhachThue,
               nc.hoTen as tenChuNha,
               COALESCE(hd.soTienThanhToan, 0) as tongTienTamGiu,
               bb.soBienBan,
               bb.soTienHoanKhach,
               bb.soTienChuyenChuNha,
               bb.lyDoHoanTraDenBu as lyDoQuyetDinh
        FROM DONKHIEUNAI dk
        JOIN PHIEUDATPHONG p ON dk.maDatPhong = p.maDatPhong
        JOIN BAIDANGPHONG b ON p.maPhong = b.maPhong
        JOIN NGUOIDUNG nk ON p.maKhachThue = nk.maNguoiDung
        JOIN NGUOIDUNG nc ON b.maChuNha = nc.maNguoiDung
        LEFT JOIN HOADONTHANHTOAN hd ON p.maDatPhong = hd.maDatPhong
        LEFT JOIN BIENBANHOANTIEN bb ON dk.maKhieuNai = bb.maKhieuNai
        WHERE {where}
        ORDER BY dk.ngayGui DESC
    """


def get_by_status(trang_thai) -> list[dict]:
    return fetch_all(_base_query("dk.trangThaiXuLy = ?"), (trang_thai,))


def get_by_id(ma_kn) -> dict | None:
    return fetch_one(_base_query("dk.maKhieuNai = ?"), (ma_kn,))


def get_by_host_id(ma_chu_nha) -> list[dict]:
    return fetch_all(_base_query("b.maChuNha = ?"), (ma_chu_nha,))


def count_by_status() -> dict:
    rows = fetch_all(
        "SELECT trangThaiXuLy, COUNT(*) as cnt FROM DONKHIEUNAI GROUP BY trangThaiXuLy"
    )
    return {r["trangThaiXuLy"]: r["cnt"] for r in rows}


def create(ma_kn, ma_dat_phong, ma_nguoi_gui, ben, loai, noi_dung, bang_chung=None):
    execute(
        """INSERT INTO DONKHIEUNAI
           (maKhieuNai, maDatPhong, maNguoiGui, benKhieuNai, ngayGui,
            loaiKhieuNai, noiDung, bangChungBenKhieuNai, trangThaiXuLy)
           VALUES (?, ?, ?, ?, GETDATE(), ?, ?, ?, N'Chờ xử lý')""",
        (ma_kn, ma_dat_phong, ma_nguoi_gui, ben, loai, noi_dung, bang_chung),
    )


def update_status(ma_kn, trang_thai, nguoi_xu_ly=None, han_giai_trinh=None):
    if trang_thai == "Chờ giải trình" and han_giai_trinh:
        execute(
            "UPDATE DONKHIEUNAI SET trangThaiXuLy = ?, hanGiaiTrinh = ? WHERE maKhieuNai = ?",
            (trang_thai, han_giai_trinh, ma_kn),
        )
    elif trang_thai == "Đã xử lý":
        execute(
            "UPDATE DONKHIEUNAI SET trangThaiXuLy = ?, maNguoiXuLy = ?, ngayXuLy = GETDATE() WHERE maKhieuNai = ?",
            (trang_thai, nguoi_xu_ly, ma_kn),
        )
    else:
        execute("UPDATE DONKHIEUNAI SET trangThaiXuLy = ? WHERE maKhieuNai = ?", (trang_thai, ma_kn))


def update_explanation(ma_kn, giai_trinh):
    execute(
        """UPDATE DONKHIEUNAI
           SET giaiTrinhBenBiKhieuNai = ?, trangThaiXuLy = N'Chờ xử lý'
           WHERE maKhieuNai = ? AND giaiTrinhBenBiKhieuNai IS NULL""",
        (giai_trinh, ma_kn),
    )


def next_id() -> str:
    row = fetch_one("SELECT TOP 1 maKhieuNai FROM DONKHIEUNAI ORDER BY maKhieuNai DESC")
    num = int(row["maKhieuNai"].replace("KN", "")) + 1 if row else 1
    return f"KN{num:04d}"
