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