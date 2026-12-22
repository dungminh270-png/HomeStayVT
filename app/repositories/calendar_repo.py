"""Repository for LICHPHONG."""

from app.database import fetch_all, fetch_one, execute
from decimal import Decimal


def get_month(ma_phong, year, month) -> list[dict]:
    return fetch_all(
        """SELECT * FROM LICHPHONG
           WHERE maPhong = ? AND YEAR(ngay) = ? AND MONTH(ngay) = ?
           ORDER BY ngay""",
        (ma_phong, year, month),
    )


def get_range(ma_phong, date_from, date_to) -> list[dict]:
    return fetch_all(
        """SELECT * FROM LICHPHONG
           WHERE maPhong = ? AND ngay >= ? AND ngay < ?
           ORDER BY ngay""",
        (ma_phong, date_from, date_to),
    )


def check_all_available(ma_phong, date_from, date_to) -> bool:
    row = fetch_one(
        """SELECT COUNT(*) as cnt FROM LICHPHONG
           WHERE maPhong = ? AND ngay >= ? AND ngay < ?
             AND trangThaiLich <> N'Trống'""",
        (ma_phong, date_from, date_to),
    )
    return row["cnt"] == 0 if row else True


def update_range_status(ma_phong, date_from, date_to, status):
    execute(
        """UPDATE LICHPHONG SET trangThaiLich = ?, ngayCapNhat = CAST(GETDATE() AS DATE)
           WHERE maPhong = ? AND ngay >= ? AND ngay < ?""",
        (status, ma_phong, date_from, date_to),
    )


def update_day(ma_phong, ngay, status, gia=None):
    if gia is not None:
        execute(
            """UPDATE LICHPHONG
               SET trangThaiLich = ?, giaTheoNgay = ?, ngayCapNhat = CAST(GETDATE() AS DATE)
               WHERE maPhong = ? AND ngay = ?""",
            (status, gia, ma_phong, ngay),
        )
    else:
        execute(
            """UPDATE LICHPHONG
               SET trangThaiLich = ?, ngayCapNhat = CAST(GETDATE() AS DATE)
               WHERE maPhong = ? AND ngay = ?""",
            (status, ma_phong, ngay),
        )


def ensure_days_exist(ma_phong, date_from, date_to, default_price):
    """Create LICHPHONG rows for missing dates in [date_from, date_to)."""
    from datetime import datetime, timedelta
    d = datetime.strptime(str(date_from)[:10], "%Y-%m-%d").date()
    end = datetime.strptime(str(date_to)[:10], "%Y-%m-%d").date()
    while d < end:
        ds = d.strftime("%Y-%m-%d")
        existing = fetch_one(
            "SELECT 1 FROM LICHPHONG WHERE maPhong = ? AND ngay = ?", (ma_phong, ds)
        )
        if not existing:
            execute(
                """INSERT INTO LICHPHONG (maPhong, ngay, trangThaiLich, giaTheoNgay)
                   VALUES (?, ?, N'Trống', ?)""",
                (ma_phong, ds, default_price),
            )
        d += timedelta(days=1)