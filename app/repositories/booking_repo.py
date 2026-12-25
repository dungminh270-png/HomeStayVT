"""Repository for PHIEUDATPHONG."""

from app.database import fetch_one, fetch_all, execute


def get_by_id(ma_dat_phong: str) -> dict | None:
    return fetch_one(
        """SELECT p.*, b.tenHomestay, b.khuVuc, b.maChuNha,
                  nk.hoTen as tenKhachThue, nk.soDienThoai as sdtKhachThue,
                  nk.email as emailKhachThue,
                  nc.hoTen as tenChuNha,
                  CASE WHEN EXISTS (SELECT 1 FROM DANHGIA WHERE maDatPhong = p.maDatPhong)
                       THEN 1 ELSE 0 END as daDanhGia
                       ,CASE WHEN EXISTS (
                        SELECT 1 FROM BIENBANHOANTIEN bb
                        JOIN HOADONTHANHTOAN hd ON bb.soHoaDon = hd.soHoaDon
                        WHERE hd.maDatPhong = p.maDatPhong
                    ) THEN 1 ELSE 0 END as co_bien_ban
           FROM PHIEUDATPHONG p
           JOIN BAIDANGPHONG b ON p.maPhong = b.maPhong
           JOIN NGUOIDUNG nk ON p.maKhachThue = nk.maNguoiDung
           JOIN NGUOIDUNG nc ON b.maChuNha = nc.maNguoiDung
           WHERE p.maDatPhong = ?""",
        (ma_dat_phong,),
    )


def get_by_guest(ma_khach: str, statuses: list[str] = None) -> list[dict]:
    sql = """
        SELECT p.*, b.tenHomestay, b.khuVuc, b.maChuNha,
               nk.hoTen as tenKhachThue, nk.soDienThoai as sdtKhachThue,
               nc.hoTen as tenChuNha,
               CASE WHEN EXISTS (SELECT 1 FROM DANHGIA WHERE maDatPhong = p.maDatPhong)
                    THEN 1 ELSE 0 END as daDanhGia
                    ,CASE WHEN EXISTS (
                    SELECT 1 FROM BIENBANHOANTIEN bb
                    JOIN HOADONTHANHTOAN hd ON bb.soHoaDon = hd.soHoaDon
                    WHERE hd.maDatPhong = p.maDatPhong
                ) THEN 1 ELSE 0 END as co_bien_ban
        FROM PHIEUDATPHONG p
        JOIN BAIDANGPHONG b ON p.maPhong = b.maPhong
        JOIN NGUOIDUNG nk ON p.maKhachThue = nk.maNguoiDung
        JOIN NGUOIDUNG nc ON b.maChuNha = nc.maNguoiDung
        WHERE p.maKhachThue = ?
    """
    params: list = [ma_khach]
    if statuses:
        placeholders = ",".join(["?"] * len(statuses))
        sql += f" AND p.trangThaiPhieu IN ({placeholders})"
        params.extend(statuses)
    sql += " ORDER BY p.ngayLap DESC"
    return fetch_all(sql, tuple(params))


def get_by_host_rooms(ma_chu_nha: str, statuses: list[str] = None) -> list[dict]:
    sql = """
        SELECT p.*, b.tenHomestay, b.khuVuc,
               nk.hoTen as tenKhachThue, nk.soDienThoai as sdtKhachThue,
               nk.email as emailKhachThue,
               nc.hoTen as tenChuNha,
               CASE WHEN EXISTS (SELECT 1 FROM DANHGIA WHERE maDatPhong = p.maDatPhong)
                    THEN 1 ELSE 0 END as daDanhGia
                    ,CASE WHEN EXISTS (
                    SELECT 1 FROM BIENBANHOANTIEN bb
                    JOIN HOADONTHANHTOAN hd ON bb.soHoaDon = hd.soHoaDon
                    WHERE hd.maDatPhong = p.maDatPhong
                ) THEN 1 ELSE 0 END as co_bien_ban
        FROM PHIEUDATPHONG p
        JOIN BAIDANGPHONG b ON p.maPhong = b.maPhong
        JOIN NGUOIDUNG nk ON p.maKhachThue = nk.maNguoiDung
        JOIN NGUOIDUNG nc ON b.maChuNha = nc.maNguoiDung
        WHERE b.maChuNha = ?
    """
    params: list = [ma_chu_nha]
    if statuses:
        placeholders = ",".join(["?"] * len(statuses))
        sql += f" AND p.trangThaiPhieu IN ({placeholders})"
        params.extend(statuses)
    sql += " ORDER BY p.ngayLap DESC"
    return fetch_all(sql, tuple(params))


def create(data: dict) -> None:
    execute(
        """INSERT INTO PHIEUDATPHONG
           (maDatPhong, maKhachThue, maPhong, ngayLap, ngayNhanPhong, gioNhanPhong,
            ngayTraPhong, soDemLuuTru, soLuongKhach, yeuCauDacBiet, tongTien,
            hanThanhToan, hoaHongNenTang, soTienThucNhan, trangThaiPhieu)
           VALUES (?,?,?,GETDATE(),?,?,?,?,?,?,?,?,?,?,?)""",
        (
            data["maDatPhong"], data["maKhachThue"], data["maPhong"],
            data["ngayNhanPhong"], data["gioNhanPhong"],
            data["ngayTraPhong"], data["soDemLuuTru"], data["soLuongKhach"],
            data.get("yeuCauDacBiet"), data["tongTien"],
            data.get("hanThanhToan"),
            data["hoaHongNenTang"], data["soTienThucNhan"],
            data["trangThaiPhieu"],
        ),
    )


def update_status(ma_dat_phong: str, trang_thai: str, ly_do: str = None,
                  han_duyet: str = None) -> None:
    if ly_do:
        execute(
            "UPDATE PHIEUDATPHONG SET trangThaiPhieu = ?, lyDoTuChoiHuy = ? WHERE maDatPhong = ?",
            (trang_thai, ly_do, ma_dat_phong),
        )
    elif han_duyet:
        execute(
            "UPDATE PHIEUDATPHONG SET trangThaiPhieu = ?, hanDuyetPhieu = ? WHERE maDatPhong = ?",
            (trang_thai, han_duyet, ma_dat_phong),
        )
    else:
        execute(
            "UPDATE PHIEUDATPHONG SET trangThaiPhieu = ? WHERE maDatPhong = ?",
            (trang_thai, ma_dat_phong),
        )


def next_id() -> str:
    row = fetch_one(
        "SELECT TOP 1 maDatPhong FROM PHIEUDATPHONG ORDER BY maDatPhong DESC"
    )
    if row:
        num = int(row["maDatPhong"].replace("DP", "")) + 1
    else:
        num = 1
    return f"DP{num:04d}"