# VT Homestay (HomeStayVT)
Đồ án cuối kỳ PTTKHDT — Ứng dụng Web đặt phòng Homestay bằng Python (**FastAPI + Jinja2**).

## Kiến trúc 3 tầng (khớp Mục 3.4.1 trong báo cáo)
- `app/templates/` & `app/static/`: **Tầng giao diện (View)** — đầy đủ các màn hình M01–M18 theo thiết kế Figma (`#01585A`, font `Be Vietnam Pro`, khung 1200px).
- `app/models/entities.py` & `app/routers/`: **Tầng nghiệp vụ (Domain & Routes)** — tên lớp và thuộc tính khớp bảng trong `BanHoanChinhVungTau.sql` (mô hình thanh toán 100%).
- `app/repositories/store.py`: **Tầng truy cập dữ liệu (Repository — Mock Data)** — dữ liệu mẫu chạy ngay không cần DB; khi kết nối SQL Server chỉ cần thay thế tầng này.

## Cách chạy ứng dụng
```powershell
pip install -r requirements.txt
python run.py
```
Mở trình duyệt tại: `http://127.0.0.1:8000`

> **Mẹo xem nhanh tất cả vai trò:** Dùng nút **Chuyển vai trò demo** ở góc trên bên phải Header để chuyển ngay giữa **Khách vãng lai**, **Khách thuê**, **Chủ nhà (Lan Anh)** và **Quản trị viên**.
