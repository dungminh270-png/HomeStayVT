"""Repository for BIENBANHOANTIEN."""

from app.database import fetch_one, execute


def create(data: dict):
    execute(
        """INSERT INTO BIENBANHOANTIEN
           (soBienBan, maKhieuNai, soHoaDon, maNguoiLap, ngayLap, loaiBienBan,
            noiDungBienBan, lyDoHoanTraDenBu, soTienHoanKhach, soTienChuyenChuNha,
            soTienBoiThuongBoSung, hinhThucHoanTra)
           VALUES (?, ?, ?, ?, CAST(GETDATE() AS DATE), ?, ?, ?, ?, ?, ?, ?)""",
        (
            data["soBienBan"], data.get("maKhieuNai"), data["soHoaDon"],
            data.get("maNguoiLap"), data["loaiBienBan"],
            data["noiDungBienBan"], data.get("lyDoHoanTraDenBu"),
            data.get("soTienHoanKhach", 0), data.get("soTienChuyenChuNha", 0),
            data.get("soTienBoiThuongBoSung", 0),
            data.get("hinhThucHoanTra", "Hoàn qua phương thức thanh toán gốc"),
        ),
    )


def next_id() -> str:
    row = fetch_one("SELECT TOP 1 soBienBan FROM BIENBANHOANTIEN ORDER BY soBienBan DESC")
    num = int(row["soBienBan"].replace("BB", "")) + 1 if row else 1
    return f"BB{num:04d}"

def get_by_booking(ma_dat_phong: str) -> dict | None:
    """Tìm biên bản hoàn tiền qua maDatPhong (thông qua hóa đơn)."""
    return fetch_one(
        """SELECT bb.*, hd.maDatPhong
           FROM BIENBANHOANTIEN bb
           JOIN HOADONTHANHTOAN hd ON bb.soHoaDon = hd.soHoaDon
           WHERE hd.maDatPhong = ?""",
        (ma_dat_phong,),
    )


def get_by_id(so_bien_ban: str) -> dict | None:
    return fetch_one(
        """SELECT bb.*, hd.maDatPhong, hd.soTienThanhToan, hd.phuongThucTT,
                  hd.trangThaiThanhToan
           FROM BIENBANHOANTIEN bb
           JOIN HOADONTHANHTOAN hd ON bb.soHoaDon = hd.soHoaDon
           WHERE bb.soBienBan = ?""",
        (so_bien_ban,),
    )