# VŨNG TÀU HOMESTAY

Nền tảng đặt phòng homestay tại Vũng Tàu — kết nối chủ nhà và khách thuê, thanh toán 100% tiền phòng, tiền được tạm giữ an toàn.

## Yêu cầu

| Phần mềm | Phiên bản |
|-----------|-----------|
| Python | 3.10+ |
| SQL Server | 2019+ (Express) |
| ODBC Driver 17 for SQL Server | 17+ |

## Cài đặt

### 1. Clone và cài thư viện

```bash
git clone <URL_REPO>
cd HomeStayVT
pip install -r requirements.txt
```

### 2. Cấu hình

Copy file `.env.example` thành `.env` và sửa tên server:

```bash
cp .env.example .env
```

```env
DB_SERVER=TEN_SQL_SERVER_CUA_BAN
DB_NAME=HomestayVT
DB_USER=
DB_PASSWORD=
DB_DRIVER=ODBC Driver 17 for SQL Server
SECRET_KEY=doi-thanh-chuoi-ngau-nhien
```

> Windows Authentication: để trống `DB_USER` và `DB_PASSWORD`.
> SQL Server Authentication: điền `DB_USER=sa` và `DB_PASSWORD=...`.

### 3. Tạo database

```powershell
sqlcmd -S TEN_SERVER -I -i data/BanHoanChinhVungTau.sql
```

### 4. Tạo hash mật khẩu và nạp dữ liệu demo

```powershell
python -c "import bcrypt; print(bcrypt.hashpw(b'Demo@123', bcrypt.gensalt()).decode())"
```

Copy kết quả, mở `data/seed.sql`, thay dòng `DECLARE @hash` bằng hash vừa tạo.

Lưu file với encoding **UTF-8 with BOM**, rồi chạy:

```powershell
sqlcmd -S TEN_SERVER -I -i data/seed.sql
```

### 5. Chạy server

```powershell
python -m uvicorn app.main:app --reload --port 8000
```

Mở trình duyệt: **http://localhost:8000**

## Tài khoản demo

| Email | Mật khẩu | Vai trò |
|-------|----------|---------|
| `thuannguyen@email.com` | `Demo@123` | Khách thuê |
| `kimthoa@email.com` | `Demo@123` | Chủ nhà |
| `minhkhoi@email.com` | `Demo@123` | Chủ nhà |
| `admin@vungtauhomestay.vn` | `Demo@123` | Quản trị viên |

## Chạy test

```powershell
# Reset database trước khi test
sqlcmd -S TEN_SERVER -I -i data/BanHoanChinhVungTau.sql
sqlcmd -S TEN_SERVER -I -i data/seed.sql

# Chạy toàn bộ
python -m pytest tests/ -v

# Chạy từng file
python -m pytest tests/test_01_create_booking.py -v
python -m pytest tests/test_02_payment.py -v
python -m pytest tests/test_03_approve_reject.py -v
python -m pytest tests/test_04_cancel.py -v
python -m pytest tests/test_05_review.py -v
python -m pytest tests/test_06_dispute.py -v
```

## Kiến trúc

```
HomeStayVT/
├── app/
│   ├── config.py              # Cấu hình từ .env
│   ├── database.py            # Kết nối SQL Server (pyodbc)
│   ├── deps.py                # Template engine, session
│   ├── main.py                # FastAPI entry point
│   ├── models/entities.py     # Dataclass khớp 14 bảng
│   ├── repositories/          # SQL queries (đọc/ghi database)
│   │   ├── user_repo.py
│   │   ├── listing_repo.py
│   │   ├── calendar_repo.py
│   │   ├── booking_repo.py
│   │   ├── invoice_repo.py
│   │   ├── review_repo.py
│   │   ├── dispute_repo.py
│   │   └── refund_repo.py
│   ├── services/              # Nghiệp vụ
│   │   ├── auth_service.py    # Đăng ký, đăng nhập (bcrypt)
│   │   └── booking_service.py # Đặt phòng, thanh toán, duyệt, hủy, tranh chấp
│   ├── routers/               # Routes
│   │   ├── auth.py
│   │   ├── guest.py
│   │   ├── host.py
│   │   └── admin.py
│   ├── templates/             # Jinja2 HTML
│   └── static/                # CSS, JS, ảnh
├── data/
│   ├── BanHoanChinhVungTau.sql  # Schema 14 bảng
│   └── seed.sql                 # Dữ liệu demo (chỉ Vũng Tàu)
├── tests/                       # Pytest
├── .env.example
├── requirements.txt
└── README.md
```

## Nghiệp vụ chính

- **Thanh toán 100%** tiền phòng (không có đặt cọc)
- **Lịch phòng** tự động khóa khi đặt, mở khi hủy/từ chối
- **Hạn thanh toán** 20 phút, hạn duyệt 24 giờ — tự hủy khi quá hạn
- **Hủy phòng** hoàn tiền theo chính sách của từng phòng
- **Đánh giá** chỉ cho phiếu đã hoàn tất, mỗi phiếu 1 lần
- **Khiếu nại** tạm giữ tiền, admin xử lý lập biên bản hoàn tiền
- **Khu vực**: Bãi Trước, Bãi Sau, Chí Linh, Long Cung (chỉ Vũng Tàu)

## Lỗi thường gặp

| Lỗi | Cách sửa |
|-----|----------|
| `Login failed for user 'sa'` | Kiểm tra `.env`, dùng Windows Auth thì để trống DB_USER/DB_PASSWORD |
| `QUOTED_IDENTIFIER` | Thêm flag `-I` vào lệnh sqlcmd |
| `CHECK constraint` khi seed | Lưu file SQL với UTF-8 with BOM |
| `Duplicate key` khi seed lần 2 | Chạy lại `BanHoanChinhVungTau.sql` trước |
| `ModuleNotFoundError` | Chạy `pip install -r requirements.txt` |
| Đăng nhập sai mật khẩu | Tạo lại hash (bước 4), cập nhật seed, chạy lại |