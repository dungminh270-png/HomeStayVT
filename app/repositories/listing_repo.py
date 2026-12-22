"""Repository for BAIDANGPHONG, TIENICH, PHONGTIENICH, HINHANH."""

from app.database import fetch_one, fetch_all, execute


def get_approved(khu_vuc="", khach=0, loai_phong="") -> list[dict]:
    sql = """
        SELECT b.*, n.hoTen as tenChuNha,
               COALESCE(c.trangThaiXacMinh, N'Chờ xác minh') as xacMinhChuNha
        FROM BAIDANGPHONG b
        JOIN CHUNHA c ON b.maChuNha = c.maNguoiDung
        JOIN NGUOIDUNG n ON b.maChuNha = n.maNguoiDung
        WHERE b.trangThaiBaiDang = N'Đã duyệt'
    """
    params = []
    if khu_vuc:
        sql += " AND (b.khuVuc LIKE ? OR b.tenHomestay LIKE ?)"
        params.extend([f"%{khu_vuc}%", f"%{khu_vuc}%"])
    if khach > 0:
        sql += " AND b.sucChuaToiDa >= ?"
        params.append(khach)
    if loai_phong:
        sql += " AND b.loaiPhong = ?"
        params.append(loai_phong)
    sql += " ORDER BY b.diemDanhGiaTB DESC"
    listings = fetch_all(sql, tuple(params))
    for lst in listings:
        lst["tienIch"] = _get_tien_ich(lst["maPhong"])
        lst["hinhAnh"] = _get_hinh_anh(lst["maPhong"])
        full_imgs = _get_hinh_anh_full(lst["maPhong"])
        lst["hinhAnhIds"] = [img["maHinhAnh"] for img in full_imgs]
    return listings


def get_by_id(ma_phong) -> dict | None:
    row = fetch_one(
        """SELECT b.*, n.hoTen as tenChuNha,
                  COALESCE(c.trangThaiXacMinh, N'Chờ xác minh') as xacMinhChuNha
           FROM BAIDANGPHONG b
           JOIN CHUNHA c ON b.maChuNha = c.maNguoiDung
           JOIN NGUOIDUNG n ON b.maChuNha = n.maNguoiDung
           WHERE b.maPhong = ?""",
        (ma_phong,),
    )
    if row:
        row["tienIch"] = _get_tien_ich(ma_phong)
        row["hinhAnh"] = _get_hinh_anh(ma_phong)
        full_imgs = _get_hinh_anh_full(ma_phong)
        row["hinhAnhIds"] = [img["maHinhAnh"] for img in full_imgs]
    return row


def get_by_owner(ma_chu_nha, trang_thai="") -> list[dict]:
    sql = "SELECT * FROM BAIDANGPHONG WHERE maChuNha = ?"
    params = [ma_chu_nha]
    if trang_thai and trang_thai != "all":
        sql += " AND trangThaiBaiDang = ?"
        params.append(trang_thai)
    sql += " ORDER BY maPhong"
    listings = fetch_all(sql, tuple(params))
    for lst in listings:
        lst["tienIch"] = _get_tien_ich(lst["maPhong"])
        lst["hinhAnh"] = _get_hinh_anh(lst["maPhong"])
        full_imgs = _get_hinh_anh_full(lst["maPhong"])
        lst["hinhAnhIds"] = [img["maHinhAnh"] for img in full_imgs]
    return listings

def get_by_status(trang_thai) -> list[dict]:
    sql = """
        SELECT b.*, n.hoTen as tenChuNha,
               COALESCE(c.trangThaiXacMinh, N'Chờ xác minh') as xacMinhChuNha
        FROM BAIDANGPHONG b
        JOIN CHUNHA c ON b.maChuNha = c.maNguoiDung
        JOIN NGUOIDUNG n ON b.maChuNha = n.maNguoiDung
        WHERE b.trangThaiBaiDang = ?
        ORDER BY b.maPhong
    """
    listings = fetch_all(sql, (trang_thai,))
    for lst in listings:
        lst["tienIch"] = _get_tien_ich(lst["maPhong"])
        lst["hinhAnh"] = _get_hinh_anh(lst["maPhong"])
    return listings


def count_by_status() -> dict:
    rows = fetch_all(
        "SELECT trangThaiBaiDang, COUNT(*) as cnt FROM BAIDANGPHONG GROUP BY trangThaiBaiDang"
    )
    return {r["trangThaiBaiDang"]: r["cnt"] for r in rows}


def create(ma_phong, ma_chu_nha, ten, loai, khu_vuc, dia_chi, mo_ta,
           suc_chua, so_pn, so_giuong, gia, chinh_sach, trang_thai="Nháp"):
    execute(
        """INSERT INTO BAIDANGPHONG
           (maPhong, maChuNha, tenHomestay, loaiPhong, khuVuc, diaChi, moTa,
            sucChuaToiDa, soPhongNgu, soGiuong, giaPhongDem, chinhSachHuy, trangThaiBaiDang)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (ma_phong, ma_chu_nha, ten, loai, khu_vuc, dia_chi, mo_ta,
         suc_chua, so_pn, so_giuong, gia, chinh_sach, trang_thai),
    )


def update_status(ma_phong, trang_thai, nguoi_duyet=None, ly_do=None):
    if trang_thai == "Đã duyệt":
        execute(
            """UPDATE BAIDANGPHONG
               SET trangThaiBaiDang = ?, maNguoiDuyet = ?, ngayDuyet = CAST(GETDATE() AS DATE),
                   lyDoTuChoi = NULL
               WHERE maPhong = ?""",
            (trang_thai, nguoi_duyet, ma_phong),
        )
    elif trang_thai == "Bị từ chối":
        execute(
            """UPDATE BAIDANGPHONG
               SET trangThaiBaiDang = ?, maNguoiDuyet = ?, ngayDuyet = CAST(GETDATE() AS DATE),
                   lyDoTuChoi = ?
               WHERE maPhong = ?""",
            (trang_thai, nguoi_duyet, ly_do, ma_phong),
        )
    else:
        execute(
            "UPDATE BAIDANGPHONG SET trangThaiBaiDang = ? WHERE maPhong = ?",
            (trang_thai, ma_phong),
        )


def update_rating(ma_phong):
    execute(
        """UPDATE BAIDANGPHONG SET diemDanhGiaTB = COALESCE(
             (SELECT AVG(CAST(d.soSao AS DECIMAL(3,2)))
              FROM DANHGIA d JOIN PHIEUDATPHONG p ON d.maDatPhong = p.maDatPhong
              WHERE p.maPhong = ?), 0)
           WHERE maPhong = ?""",
        (ma_phong, ma_phong),
    )


def next_id() -> str:
    row = fetch_one("SELECT TOP 1 maPhong FROM BAIDANGPHONG ORDER BY maPhong DESC")
    num = int(row["maPhong"].replace("P", "")) + 1 if row else 1
    return f"P{num:03d}"


def _get_tien_ich(ma_phong) -> list[str]:
    rows = fetch_all(
        """SELECT t.tenTienIch FROM TIENICH t
           JOIN PHONGTIENICH pt ON t.maTienIch = pt.maTienIch
           WHERE pt.maPhong = ?""",
        (ma_phong,),
    )
    return [r["tenTienIch"] for r in rows]


def _get_hinh_anh(ma_phong) -> list[str]:
    rows = fetch_all(
        "SELECT duongDan FROM HINHANH WHERE maPhong = ? ORDER BY thuTu",
        (ma_phong,),
    )
    return [r["duongDan"] for r in rows]


def _get_hinh_anh_full(ma_phong) -> list[dict]:
    return fetch_all(
        "SELECT maHinhAnh, duongDan FROM HINHANH WHERE maPhong = ? ORDER BY thuTu",
        (ma_phong,),
    )


def get_all_tien_ich() -> list[dict]:
    return fetch_all("SELECT * FROM TIENICH ORDER BY maTienIch")

def add_image(ma_hinh_anh: str, ma_phong: str, duong_dan: str, thu_tu: int) -> None:
    execute(
        "INSERT INTO HINHANH (maHinhAnh, maPhong, duongDan, thuTu) VALUES (?, ?, ?, ?)",
        (ma_hinh_anh, ma_phong, duong_dan, thu_tu),
    )


def delete_image(ma_hinh_anh: str) -> dict | None:
    """Delete image record, return the record before deletion."""
    row = fetch_one("SELECT * FROM HINHANH WHERE maHinhAnh = ?", (ma_hinh_anh,))
    if row:
        execute("DELETE FROM HINHANH WHERE maHinhAnh = ?", (ma_hinh_anh,))
    return row


def get_image(ma_hinh_anh: str) -> dict | None:
    return fetch_one("SELECT * FROM HINHANH WHERE maHinhAnh = ?", (ma_hinh_anh,))


def get_max_image_order(ma_phong: str) -> int:
    row = fetch_one(
        "SELECT COALESCE(MAX(thuTu), 0) as max_order FROM HINHANH WHERE maPhong = ?",
        (ma_phong,),
    )
    return row["max_order"] if row else 0


def next_image_id() -> str:
    row = fetch_one("SELECT TOP 1 maHinhAnh FROM HINHANH ORDER BY maHinhAnh DESC")
    if row:
        num = int(row["maHinhAnh"].replace("HA", "")) + 1
    else:
        num = 1
    return f"HA{num:03d}"