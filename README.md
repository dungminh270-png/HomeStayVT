# VŨNG TÀU HOMESTAY (HomeStayVT)

Nền tảng đặt phòng homestay trực tuyến tại **TP. Vũng Tàu** — kết nối trực tiếp Chủ nhà và Khách thuê, thanh toán 100% tiền phòng qua cơ chế tạm giữ an toàn, tự động đồng bộ lịch phòng và hỗ trợ xử lý tranh chấp minh bạch.

---

## Tính năng chính

### 1. Xác thực & Phân quyền
- Đăng ký tài khoản **Khách thuê** (`Hoạt động` ngay) và đăng ký trở thành **Chủ nhà** (`Chờ xác minh` hồ sơ CCCD & tài khoản ngân hàng).
- Kiểm tra tính duy nhất của **Email, Số điện thoại, Số CCCD** trong giao dịch nguyên tử (rollback đồng bộ `NGUOIDUNG` và bảng vai trò con nếu có lỗi).
- Mã hóa mật khẩu một chiều bằng **bcrypt**; quản lý phiên làm việc bằng **SessionMiddleware**; phân quyền theo 3 vai trò (`Khách thuê`, `Chủ nhà`, `Quản trị viên`) và chặn đăng nhập với tài khoản bị khóa.

### 2. Phân hệ Khách thuê
- Tìm kiếm, lọc homestay theo 4 khu vực tại TP. Vũng Tàu (**Bãi Trước, Bãi Sau, Chí Linh, Long Cung**), số khách, loại phòng và sắp xếp theo giá / điểm đánh giá.
- Xem chi tiết homestay (bộ ảnh, tiện ích, chính sách hủy, đánh giá đã xác thực).
- Đặt phòng & **thanh toán 100% tiền phòng** qua cổng thanh toán giả lập (Chuyển khoản ngân hàng QR, Ví điện tử MoMo, Thẻ tín dụng / ghi nợ), tự động chống đặt trùng lịch (overbooking) và khóa lịch trạng thái `Chờ` (hạn thanh toán **20 phút**).
- Quản lý **Chuyến đi của tôi** theo 3 nhóm (`Sắp tới`, `Hoàn tất / Tranh chấp`, `Đã hủy / Bị từ chối`).
- Hủy phòng theo chính sách hoàn tiền của từng homestay và xem chi tiết biên bản hoàn tiền.
- Gửi **đánh giá 1–5 sao** kèm hình ảnh (chỉ cho phiếu `Hoàn tất`, mỗi phiếu 1 lần; tự động lọc từ ngữ vi phạm và cập nhật điểm trung bình phòng).
- Gửi **đơn khiếu nại** (tự động tạm dừng chuyển tiền cho chủ nhà để Quản trị viên xử lý).

### 3. Phân hệ Chủ nhà
- Dashboard tổng quan KPI (bài đăng hiển thị, yêu cầu chờ duyệt, khiếu nại mở, doanh thu thực nhận).
- Quản lý bài đăng (tạo mới, lưu nháp, gửi kiểm duyệt, ẩn/mở lại); tải lên và xóa hình ảnh bài đăng (**JPG, JPEG, PNG, WEBP**, ≤ 5MB/ảnh, tối đa 10 ảnh/bài đăng).
- Quản lý **Lịch phòng** theo tháng: khóa/mở ngày trống và điều chỉnh giá theo từng ngày (cuối tuần / Lễ Tết).
- **Duyệt / Từ chối** yêu cầu đặt phòng (tự động cập nhật lịch `Kín` / `Trống`, hoàn 100% khi từ chối hoặc quá hạn duyệt **24 giờ**).
- Gửi **giải trình khiếu nại** lên Quản trị viên và xem **Báo cáo doanh thu** theo khoảng thời gian.

### 4. Phân hệ Quản trị viên
- Dashboard tổng hợp bài đăng chờ duyệt, Chủ nhà chờ xác minh và tranh chấp đang mở.
- **Kiểm duyệt bài đăng** (Duyệt công khai hoặc Từ chối kèm lý do).
- **Quản lý tài khoản** (lọc, tìm kiếm, duyệt / từ chối hồ sơ Chủ nhà — tự động gửi email thông báo qua SMTP hoặc lưu giả lập vào `app/outbox/`, khóa / mở khóa tài khoản).
- **Xử lý tranh chấp** (yêu cầu Chủ nhà giải trình trong 48 giờ; lập biên bản hoàn toàn bộ / hoàn một phần / chuyển cho chủ nhà).
- **Thống kê doanh thu, hoa hồng, tỷ lệ hủy & tranh chấp** theo từng khu vực tại Vũng Tàu.

---

## Công nghệ sử dụng

| Thành phần | Công nghệ / Thư viện |
|------------|----------------------|
| Ngôn ngữ & Web Framework | Python 3.10+, FastAPI, Starlette, Uvicorn |
| Giao diện (SSR) | Jinja2, HTML5, CSS3, Vanilla JavaScript |
| Cơ sở dữ liệu | Microsoft SQL Server 2019+ (Express), `pyodbc`, ODBC Driver 17 |
| Bảo mật & Cấu hình | `bcrypt`, `itsdangerous`, `python-dotenv` |
| Email & Thanh toán | `smtplib` (SMTP / outbox giả lập), cổng thanh toán giả lập |
| Kiểm thử tự động | `pytest` |

---

## Yêu cầu môi trường

| Phần mềm | Phiên bản tối thiểu |
|----------|---------------------|
| Python | 3.10+ |
| Microsoft SQL Server | 2019+ (Express / Developer) |
| ODBC Driver for SQL Server | 17+ |
| `sqlcmd` | Đi kèm SQL Server / ODBC Command Line Utilities |

---

## Hướng dẫn cài đặt và chạy dự án

### Bước 1: Clone dự án và cài đặt thư viện

```powershell
git clone <URL_REPO>
cd HomeStayVT
pip install -r requirements.txt
```

### Bước 2: Cấu hình biến môi trường (`.env`)

Sao chép `.env.example` thành `.env` và chỉnh `DB_SERVER` theo tên SQL Server trên máy của bạn (ví dụ `.\SQLEXPRESS` hoặc `localhost`):

```powershell
copy .env.example .env
```

```env
DB_SERVER=.\SQLEXPRESS
DB_NAME=HomestayVT
DB_USER=
DB_PASSWORD=
DB_DRIVER=ODBC Driver 17 for SQL Server
SECRET_KEY=doi-thanh-chuoi-ngau-nhien

# Cấu hình SMTP gửi email (tùy chọn — để trống sẽ dùng chế độ giả lập lưu vào app/outbox/)
SMTP_HOST=
SMTP_PORT=587
SMTP_USERNAME=
SMTP_PASSWORD=
SMTP_FROM=noreply@vungtauhomestay.vn
SMTP_USE_TLS=true
```

> - **Windows Authentication:** để trống `DB_USER` và `DB_PASSWORD`.
> - **SQL Server Authentication:** điền `DB_USER=sa` và `DB_PASSWORD=<mat_khau>`.
> - **Email thông báo:** nếu để trống `SMTP_HOST`, hệ thống tự động xuất email dưới dạng file `.html` vào thư mục `app/outbox/` để kiểm tra mà không cần máy chủ SMTP thật.

### Bước 3: Khởi tạo cơ sở dữ liệu và nạp dữ liệu mẫu

```powershell
# Tạo CSDL HomestayVT (14 bảng, khóa ngoại, CHECK và Filtered Unique Index)
sqlcmd -S .\SQLEXPRESS -I -i data/BanHoanChinhVungTau.sql

# Nạp dữ liệu thực nghiệm mẫu (đã bao gồm hash mật khẩu Demo@123 và ảnh phòng mẫu)
sqlcmd -S .\SQLEXPRESS -I -i data/seed.sql
```

*(Nếu muốn tự tạo lại hash mật khẩu bcrypt mới: `python -c "import bcrypt; print(bcrypt.hashpw(b'Demo@123', bcrypt.gensalt()).decode())"`, sau đó cập nhật dòng `DECLARE @hash` trong `data/seed.sql` và lưu file ở định dạng **UTF-8 with BOM**.)*

### Bước 4: Khởi chạy máy chủ

```powershell
python run.py
```

Hoặc chạy trực tiếp bằng Uvicorn:

```powershell
python -m uvicorn app.main:app --reload --port 8000
```

Mở trình duyệt và truy cập: **http://localhost:8000**

---

## Tài khoản thực nghiệm (Demo)

Mật khẩu chung cho tất cả tài khoản mẫu: **`Demo@123`**

| Email | Họ tên | Vai trò | Trạng thái |
|-------|--------|---------|------------|
| `thuannguyen@email.com` | Mỹ Thuận | Khách thuê | Hoạt động |
| `thuha@email.com` | Trần Thu Hà | Khách thuê | Hoạt động |
| `quan.le@email.com` | Lê Minh Quân | Khách thuê | Hoạt động |
| `kimthoa@email.com` | Nguyễn Thị Kim Thoa | Chủ nhà | Hoạt động (Đã xác minh) |
| `minhkhoi@email.com` | Minh Khôi | Chủ nhà | Hoạt động (Đã xác minh) |
| `dungminh270@email.com` | Thạch Minh Dũng | Chủ nhà | Chờ xác minh |
| `admin@vungtauhomestay.vn` | Quản trị viên | Quản trị viên | Hoạt động |

> **Mẹo kiểm thử thanh toán thẻ:** Cổng thanh toán là chế độ giả lập (không xử lý tiền thật). Khi chọn phương thức **Thẻ tín dụng / ghi nợ**, nhập số thẻ bắt đầu bằng `0000` để mô phỏng trường hợp giao dịch bị ngân hàng từ chối.

---

## Chạy kiểm thử tự động (`pytest`)

Reset CSDL về trạng thái sạch trước khi chạy toàn bộ **63 ca kiểm thử**:

```powershell
sqlcmd -S .\SQLEXPRESS -I -i data/BanHoanChinhVungTau.sql
sqlcmd -S .\SQLEXPRESS -I -i data/seed.sql

# Chạy toàn bộ 7 tệp test
python -m pytest tests/ -v
```

Hoặc chạy riêng từng nhóm nghiệp vụ:

```powershell
python -m pytest tests/test_01_create_booking.py -v   # Lập phiếu, chống trùng lịch
python -m pytest tests/test_02_payment.py -v          # Thanh toán 100%, quá hạn 20 phút
python -m pytest tests/test_03_approve_reject.py -v   # Duyệt, từ chối, quá hạn duyệt 24 giờ
python -m pytest tests/test_04_cancel.py -v           # Hủy phòng theo chính sách hoàn tiền
python -m pytest tests/test_05_review.py -v           # Đánh giá sau lưu trú
python -m pytest tests/test_06_dispute.py -v          # Khiếu nại & lập biên bản tranh chấp
python -m pytest tests/test_07_images.py -v           # Kiểm tra, lưu và xóa ảnh bài đăng
```

---

## Cấu trúc thư mục dự án

```text
HomeStayVT/
├── app/
│   ├── config.py                # Đọc cấu hình SQL Server & SECRET_KEY từ .env
│   ├── database.py              # Kết nối pyodbc & context manager get_db() (commit/rollback)
│   ├── deps.py                  # Jinja2 engine, phân quyền require_role(), kiểm tra quá hạn
│   ├── main.py                  # FastAPI entry point, static files & 4 routers
│   ├── models/
│   │   └── entities.py          # Dataclass tương ứng 14 bảng CSDL
│   ├── repositories/            # Tầng truy cập dữ liệu (SQL queries)
│   │   ├── user_repo.py
│   │   ├── listing_repo.py
│   │   ├── calendar_repo.py
│   │   ├── booking_repo.py
│   │   ├── invoice_repo.py
│   │   ├── review_repo.py
│   │   ├── dispute_repo.py
│   │   └── refund_repo.py
│   ├── services/                # Tầng xử lý nghiệp vụ
│   │   ├── auth_service.py      # Đăng ký, đăng nhập (bcrypt)
│   │   ├── booking_service.py   # Đặt phòng, thanh toán, duyệt, hủy, tranh chấp, quá hạn
│   │   ├── review_service.py    # Đánh giá sau lưu trú, lọc từ vi phạm, ảnh đánh giá
│   │   ├── image_service.py     # Kiểm tra định dạng/dung lượng, lưu và xóa ảnh bài đăng
│   │   ├── payment_gateway.py   # Cổng thanh toán & hoàn tiền giả lập
│   │   └── email_service.py     # Gửi email SMTP / xuất file HTML giả lập vào app/outbox/
│   ├── routers/                 # Định tuyến HTTP theo phân hệ
│   │   ├── auth.py
│   │   ├── guest.py
│   │   ├── host.py
│   │   └── admin.py
│   ├── templates/               # Giao diện Jinja2 (auth/, guest/, host/, admin/)
│   ├── static/                  # CSS, JS, ảnh mẫu (img/seed/) và ảnh tải lên (uploads/)
│   └── outbox/                  # Thư mục lưu email giả lập (.html) khi chưa cấu hình SMTP
├── data/
│   ├── BanHoanChinhVungTau.sql  # Kịch bản tạo CSDL HomestayVT (14 bảng & ràng buộc)
│   └── seed.sql                 # Dữ liệu mẫu TP. Vũng Tàu
├── tests/                       # 7 tệp kiểm thử tự động pytest (63 ca)
├── .env.example
├── requirements.txt
├── run.py
└── README.md
```

---

## Lỗi thường gặp & cách xử lý

| Lỗi | Nguyên nhân & Cách khắc phục |
|-----|------------------------------|
| `Login failed for user 'sa'` | Kiểm tra `.env`; nếu dùng Windows Authentication thì để trống `DB_USER` và `DB_PASSWORD` |
| Lỗi `QUOTED_IDENTIFIER` khi chạy `sqlcmd` | Bắt buộc thêm cờ `-I` vào lệnh `sqlcmd` để tạo Filtered Unique Index |
| Lỗi `CHECK constraint` / font chữ khi seed | Lưu tệp SQL với mã hóa **UTF-8 with BOM** trước khi chạy `sqlcmd` |
| `Duplicate key` khi chạy `seed.sql` lần 2 | Chạy lại `BanHoanChinhVungTau.sql` trước khi nạp lại `seed.sql` |
| `ModuleNotFoundError` | Chạy `pip install -r requirements.txt` đúng môi trường Python đang dùng |
| Không kết nối được SQL Server | Kiểm tra dịch vụ `SQL Server (SQLEXPRESS)` đang `Running` và `DB_SERVER` trong `.env` |
