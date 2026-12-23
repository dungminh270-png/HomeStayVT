"""Repository for NGUOIDUNG, KHACHTHUE, CHUNHA, QUANTRIVIEN."""

from app.database import fetch_one, fetch_all, execute, get_db


def find_by_email(email: str) -> dict | None:
    return fetch_one("SELECT * FROM NGUOIDUNG WHERE email = ?", (email,))


def find_by_id(ma_nguoi_dung: str) -> dict | None:
    return fetch_one("SELECT * FROM NGUOIDUNG WHERE maNguoiDung = ?", (ma_nguoi_dung,))


def find_by_phone(phone: str) -> dict | None:
    return fetch_one("SELECT * FROM NGUOIDUNG WHERE soDienThoai = ?", (phone,))


def find_guest_by_cccd(so_cccd: str) -> dict | None:
    return fetch_one("SELECT * FROM KHACHTHUE WHERE soCCCD = ?", (so_cccd,))


def find_host_by_cccd(so_cccd: str) -> dict | None:
    return fetch_one("SELECT * FROM CHUNHA WHERE soCCCD = ?", (so_cccd,))


def get_users_filtered(vai_tro: str = "", trang_thai: str = "", q: str = "") -> list[dict]:
    sql = "SELECT * FROM NGUOIDUNG WHERE 1=1"
    params = []
    if vai_tro:
        sql += " AND vaiTro = ?"
        params.append(vai_tro)
    if trang_thai:
        sql += " AND trangThaiTK = ?"
        params.append(trang_thai)
    if q:
        sql += " AND (hoTen LIKE ? OR email LIKE ?)"
        params.extend([f"%{q}%", f"%{q}%"])
    sql += " ORDER BY ngayTao DESC"
    return fetch_all(sql, tuple(params))


def count_by_status() -> dict:
    rows = fetch_all(
        "SELECT trangThaiTK, COUNT(*) as cnt FROM NGUOIDUNG GROUP BY trangThaiTK"
    )
    result = {"all": 0}
    for r in rows:
        result[r["trangThaiTK"]] = r["cnt"]
        result["all"] += r["cnt"]
    return result


def create_user(ma, ho_ten, email, sdt, mat_khau_hash, vai_tro, trang_thai="Hoạt động"):
    execute(
        """INSERT INTO NGUOIDUNG
           (maNguoiDung, hoTen, email, soDienThoai, matKhau, vaiTro, trangThaiTK)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (ma, ho_ten, email, sdt, mat_khau_hash, vai_tro, trang_thai),
    )


def create_khach_thue(ma, so_cccd=None):
    execute("INSERT INTO KHACHTHUE (maNguoiDung, soCCCD) VALUES (?, ?)", (ma, so_cccd))


def create_chu_nha(ma, so_cccd, ngan_hang=None, so_tk=None):
    execute(
        """INSERT INTO CHUNHA (maNguoiDung, soCCCD, nganHang, soTaiKhoan, trangThaiXacMinh)
           VALUES (?, ?, ?, ?, N'Chờ xác minh')""",
        (ma, so_cccd, ngan_hang, so_tk),
    )


def create_guest_account(ma, ho_ten, email, sdt, mat_khau_hash, so_cccd=None):
    """Tạo NGUOIDUNG và KHACHTHUE trong cùng 1 transaction (rollback cả 2 nếu lỗi)."""
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            """INSERT INTO NGUOIDUNG
               (maNguoiDung, hoTen, email, soDienThoai, matKhau, vaiTro, trangThaiTK)
               VALUES (?, ?, ?, ?, ?, N'Khách thuê', N'Hoạt động')""",
            (ma, ho_ten, email, sdt, mat_khau_hash),
        )
        cur.execute(
            "INSERT INTO KHACHTHUE (maNguoiDung, soCCCD) VALUES (?, ?)",
            (ma, so_cccd),
        )


def create_host_account(ma, ho_ten, email, sdt, mat_khau_hash, so_cccd, ngan_hang=None, so_tk=None):
    """Tạo NGUOIDUNG và CHUNHA trong cùng 1 transaction (rollback cả 2 nếu lỗi)."""
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            """INSERT INTO NGUOIDUNG
               (maNguoiDung, hoTen, email, soDienThoai, matKhau, vaiTro, trangThaiTK)
               VALUES (?, ?, ?, ?, ?, N'Chủ nhà', N'Chờ xác minh')""",
            (ma, ho_ten, email, sdt, mat_khau_hash),
        )
        cur.execute(
            """INSERT INTO CHUNHA (maNguoiDung, soCCCD, nganHang, soTaiKhoan, trangThaiXacMinh)
               VALUES (?, ?, ?, ?, N'Chờ xác minh')""",
            (ma, so_cccd, ngan_hang, so_tk),
        )


def update_status(ma, trang_thai):
    execute("UPDATE NGUOIDUNG SET trangThaiTK = ? WHERE maNguoiDung = ?", (trang_thai, ma))


def update_host_verification(ma, trang_thai):
    execute("UPDATE CHUNHA SET trangThaiXacMinh = ? WHERE maNguoiDung = ?", (trang_thai, ma))


def next_id() -> str:
    row = fetch_one("SELECT TOP 1 maNguoiDung FROM NGUOIDUNG ORDER BY maNguoiDung DESC")
    if row:
        num = int(row["maNguoiDung"].replace("ND", "")) + 1
    else:
        num = 1
    return f"ND{num:03d}"