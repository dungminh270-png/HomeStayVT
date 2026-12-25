USE HomestayVT;
GO

-- ============================================================
-- NGUOIDUNG + vai trò con
-- ============================================================
DECLARE @hash VARCHAR(255) = '$2b$12$JoG3Zxb2ql8GhJJCQp.7Nuhiwn7dByRLDiRRvEDZZzdgoTxiXkv1C';

INSERT INTO NGUOIDUNG (maNguoiDung, hoTen, email, soDienThoai, matKhau, vaiTro, trangThaiTK, ngayTao) VALUES
('ND001', N'Mỹ Thuận',    'thuannguyen@email.com',   '0901234567', @hash, N'Khách thuê',      N'Hoạt động',     '2026-08-12'),
('ND002', N'Nguyễn Thị Kim Thoa','kimthoa@email.com',      '0912345678', @hash, N'Chủ nhà',         N'Hoạt động',     '2026-08-03'),
('ND003', N'Thạch Minh Dũng',        'dungminh270@email.com',    '0923456789', @hash, N'Chủ nhà',         N'Chờ xác minh',  '2026-12-10'),
('ND004', N'Trần Thu Hà',      'thuha@email.com',       '0934567890', @hash, N'Khách thuê',      N'Hoạt động',     '2026-10-21'),
('ND005', N'Lê Minh Quân',     'quan.le@email.com',     '0945678901', @hash, N'Khách thuê',      N'Hoạt động',     '2026-07-05'),
('ND006', N'Minh Khôi',   'minhkhoi@email.com',    '0956789012', @hash, N'Chủ nhà',         N'Hoạt động',     '2026-09-15'),
('ND007', N'Quản trị viên',    'admin@vungtauhomestay.vn', '0909000111', @hash, N'Quản trị viên', N'Hoạt động',     '2026-01-01');
GO

INSERT INTO KHACHTHUE (maNguoiDung, soCCCD) VALUES
('ND001', '079200001111'),
('ND004', '079200004444'),
('ND005', '079200005555');
GO

INSERT INTO CHUNHA (maNguoiDung, soCCCD, nganHang, soTaiKhoan, trangThaiXacMinh) VALUES
('ND002', '079200002222', N'Vietcombank', '1234567890', N'Đã xác minh'),
('ND003', '079200003333', N'Techcombank', '9876543210', N'Chờ xác minh'),
('ND006', '079200006666', N'MB Bank',     '5555666677', N'Đã xác minh');
GO

INSERT INTO QUANTRIVIEN (maNguoiDung, maNVQuanTri, boPhan) VALUES
('ND007', 'QTV001', N'Vận hành');
GO

-- ============================================================
-- TIENICH
-- ============================================================
INSERT INTO TIENICH (maTienIch, tenTienIch) VALUES
('TI01', N'Wi-Fi tốc độ cao'),
('TI02', N'Điều hòa'),
('TI03', N'Bếp đầy đủ'),
('TI04', N'Hồ bơi riêng'),
('TI05', N'Chỗ đậu xe miễn phí'),
('TI06', N'Ban công view biển'),
('TI07', N'BBQ sân vườn'),
('TI08', N'Cho phép thú cưng'),
('TI09', N'Máy giặt'),
('TI10', N'Smart TV');
GO

-- ============================================================
-- BAIDANGPHONG
-- ============================================================
INSERT INTO BAIDANGPHONG (
    maPhong, maChuNha, maNguoiDuyet, tenHomestay, loaiPhong, khuVuc, diaChi, moTa,
    sucChuaToiDa, soPhongNgu, soGiuong, giaPhongDem, chinhSachHuy, diemDanhGiaTB,
    trangThaiBaiDang, lyDoTuChoi, ngayDuyet
) VALUES
('P001', 'ND002', 'ND007', N'Biển Xanh Villa',
 N'Nguyên căn', N'Bãi Trước', N'128 Hạ Long, Phường 2, TP. Vũng Tàu',
 N'Villa nguyên căn hướng biển Bãi Trước, có hồ bơi riêng, sân BBQ rộng rãi, phù hợp gia đình và nhóm bạn.',
 6, 3, 4, 2150000,
 N'Hoàn 100% nếu hủy trước 5 ngày; hoàn 50% trước 48 giờ; không hoàn trong vòng 48 giờ.',
 4.9, N'Đã duyệt', NULL, '2026-09-05'),

('P002', 'ND002', 'ND007', N'Sea La Vie Homestay',
 N'Nguyên căn', N'Bãi Sau', N'45 Thùy Vân, Phường Thắng Tam, TP. Vũng Tàu',
 N'Nhà nghỉ phong cách biển cách Bãi Sau 2 phút đi bộ, không gian mở, bếp đầy đủ, lý tưởng cho nhóm bạn trẻ.',
 4, 2, 2, 850000,
 N'Hoàn 100% nếu hủy trước 3 ngày; hoàn 50% trước 24 giờ.',
 4.8, N'Đã duyệt', NULL, '2026-09-05'),

('P003', 'ND006', 'ND007', N'Căn hộ Gió Biển',
 N'Căn hộ', N'Bãi Sau', N'88 Thùy Vân, Phường Thắng Tam, TP. Vũng Tàu',
 N'Căn hộ cao cấp tầng 12 view biển Bãi Sau, nội thất hiện đại, ban công rộng ngắm hoàng hôn.',
 2, 1, 1, 720000,
 N'Hoàn 100% trước 48 giờ nhận phòng.',
 4.7, N'Đã duyệt', NULL, '2026-09-12'),

('P004', 'ND006', 'ND007', N'Chí Linh Garden Homestay',
 N'Phòng riêng', N'Chí Linh', N'Khu du lịch Chí Linh, TP. Vũng Tàu',
 N'Bungalow giữa vườn nhiệt đới khu Chí Linh, yên tĩnh, có hồ bơi chung và sân vườn BBQ.',
 3, 1, 2, 980000,
 N'Hoàn 100% trước 5 ngày; hoàn 50% trước 48 giờ.',
 4.9, N'Đã duyệt', NULL, '2026-09-18'),

('P005', 'ND002', 'ND007', N'Long Cung Studio',
 N'Căn hộ', N'Long Cung', N'Khu du lịch Long Cung, Phường 12, TP. Vũng Tàu',
 N'Studio hiện đại trong khu nghỉ dưỡng Long Cung, có bãi biển riêng, phù hợp cặp đôi.',
 2, 1, 1, 680000,
 N'Hoàn 100% trước 3 ngày nhận phòng.',
 4.6, N'Đã duyệt', NULL, '2026-09-22'),

('P006', 'ND002', NULL, N'Bãi Trước Penthouse',
 N'Căn hộ', N'Bãi Trước', N'15 Quang Trung, Phường 1, TP. Vũng Tàu',
 N'Penthouse tầng thượng view toàn cảnh Bãi Trước, 360 độ biển và núi, nội thất sang trọng.',
 3, 1, 2, 1200000,
 N'Hoàn 100% trước 3 ngày.',
 0, N'Chờ duyệt', NULL, NULL),

('P007', 'ND003', NULL, N'Núi Nhỏ Retreat',
 N'Nguyên căn', N'Bãi Trước', N'22 Trần Phú, Phường 1, TP. Vũng Tàu',
 N'Villa 4 phòng ngủ chân Núi Nhỏ, có hồ bơi tràn bờ và phòng karaoke gia đình.',
 8, 4, 5, 3200000,
 N'Hoàn 100% trước 7 ngày.',
 0, N'Chờ duyệt', NULL, NULL),

('P008', 'ND002', 'ND007', N'Thùy Vân Beach House',
 N'Nguyên căn', N'Bãi Sau', N'200 Thùy Vân, Phường Thắng Tam, TP. Vũng Tàu',
 N'Nhà biển nhỏ xinh ngay mặt tiền Thùy Vân, sân trước ngắm biển, phù hợp cặp đôi nghỉ cuối tuần.',
 2, 1, 1, 500000,
 N'Hoàn 100% trước 3 ngày.',
 0, N'Bị từ chối', N'Ảnh chưa rõ, cần bổ sung thêm ảnh phòng tắm và mặt tiền.', '2026-12-12');
GO

-- ============================================================
-- PHONGTIENICH
-- ============================================================
INSERT INTO PHONGTIENICH (maPhong, maTienIch) VALUES
('P001','TI01'),('P001','TI02'),('P001','TI03'),('P001','TI04'),('P001','TI07'),('P001','TI05'),
('P002','TI01'),('P002','TI03'),('P002','TI06'),('P002','TI05'),('P002','TI08'),
('P003','TI01'),('P003','TI02'),('P003','TI10'),('P003','TI09'),
('P004','TI01'),('P004','TI06'),('P004','TI03'),
('P005','TI01'),('P005','TI02'),('P005','TI10'),('P005','TI06'),
('P006','TI01'),('P006','TI02'),('P006','TI06'),
('P007','TI01'),('P007','TI02'),('P007','TI04'),('P007','TI07'),('P007','TI05'),
('P008','TI01'),('P008','TI06');
GO

-- ============================================================
-- HINHANH
-- ============================================================
INSERT INTO HINHANH (maHinhAnh, maPhong, duongDan, thuTu) VALUES
('HA001','P001','/static/img/seed/p001_1.jpg',1),
('HA002','P001','/static/img/seed/p001_2.jpg',2),
('HA003','P001','/static/img/seed/p001_3.jpg',3),
('HA004','P002','/static/img/seed/p002_1.jpg',1),
('HA005','P002','/static/img/seed/p002_2.jpg',2),
('HA006','P002','/static/img/seed/p002_3.jpg',3),
('HA007','P003','/static/img/seed/p003_1.jpg',1),
('HA008','P003','/static/img/seed/p003_2.jpg',2),
('HA009','P004','/static/img/seed/p004_1.jpg',1),
('HA010','P004','/static/img/seed/p004_2.jpg',2),
('HA011','P005','/static/img/seed/p005_1.jpg',1),
('HA012','P005','/static/img/seed/p005_2.jpg',2),
('HA013','P006','/static/img/seed/p006_1.jpg',1),
('HA014','P007','/static/img/seed/p007_1.jpg',1),
('HA015','P008','/static/img/seed/p008_1.jpg',1);
GO

-- ============================================================
-- LICHPHONG — Tháng 12/2026 cho P001, P002, P005
-- ============================================================
DECLARE @d DATE = '2026-12-01';
WHILE @d <= '2026-12-31'
BEGIN
  DECLARE @dow INT = DATEPART(WEEKDAY, @d);
  DECLARE @day INT = DAY(@d);

  -- P001: DP0112 checkin 26, checkout 28 → đêm 26,27 Kín
  DECLARE @p1 DECIMAL(18,2) = CASE WHEN @dow IN (1,7) THEN 2472500 ELSE 2150000 END;
  DECLARE @s1 NVARCHAR(20) = CASE
    WHEN @day IN (5,6,12,13,24,25) THEN N'Kín'
    WHEN @day IN (26,27) THEN N'Chờ'
    WHEN @day IN (15,16) THEN N'Khóa'
    ELSE N'Trống' END;
  INSERT INTO LICHPHONG (maPhong, ngay, trangThaiLich, giaTheoNgay) VALUES ('P001', @d, @s1, @p1);

  -- P002: DP0115 checkin 29, checkout 31 → đêm 29,30 Kín
  DECLARE @p2 DECIMAL(18,2) = CASE WHEN @dow IN (1,7) THEN 977500 ELSE 850000 END;
  DECLARE @s2 NVARCHAR(20) = CASE
    WHEN @day IN (5,6,12,13,24,25) THEN N'Kín'
    WHEN @day IN (29,30) THEN N'Chờ'
    WHEN @day IN (15,16) THEN N'Khóa'
    ELSE N'Trống' END;
  INSERT INTO LICHPHONG (maPhong, ngay, trangThaiLich, giaTheoNgay) VALUES ('P002', @d, @s2, @p2);

  -- P005: DP0108 checkin 24, checkout 25 → đêm 24 Kín
  DECLARE @p5 DECIMAL(18,2) = CASE WHEN @dow IN (1,7) THEN 782000 ELSE 680000 END;
  DECLARE @s5 NVARCHAR(20) = CASE
    WHEN @day IN (5,6,12,13) THEN N'Kín'
    WHEN @day = 24 THEN N'Kín'
    WHEN @day IN (15,16) THEN N'Khóa'
    ELSE N'Trống' END;
  INSERT INTO LICHPHONG (maPhong, ngay, trangThaiLich, giaTheoNgay) VALUES ('P005', @d, @s5, @p5);

  SET @d = DATEADD(DAY, 1, @d);
END
GO

-- LICHPHONG cho DP0118 (P003, 15-16/01/2027 = Chờ thanh toán)
INSERT INTO LICHPHONG (maPhong, ngay, trangThaiLich, giaTheoNgay) VALUES
('P003', '2027-01-15', N'Chờ', 720000),
('P003', '2027-01-16', N'Chờ', 720000);
GO

-- ============================================================
-- PHIEUDATPHONG
-- ============================================================

-- Phiếu đã thanh toán, chờ chủ nhà duyệt (hanDuyetPhieu năm 2027 để không bị expired)
INSERT INTO PHIEUDATPHONG (maDatPhong, maKhachThue, maPhong, ngayLap, ngayNhanPhong, gioNhanPhong, ngayTraPhong, soDemLuuTru, soLuongKhach, tongTien, hoaHongNenTang, soTienThucNhan, trangThaiPhieu, yeuCauDacBiet, hanThanhToan, hanDuyetPhieu) VALUES
('DP0112','ND001','P001','2026-12-20T09:15:00','2026-12-26','14:00','2026-12-28',2,4,4300000,215000,4085000,
 N'Chờ chủ nhà duyệt', N'Gia đình có trẻ nhỏ, xin chuẩn bị thêm 1 bộ khăn tắm.',
 NULL, '2027-12-21T09:16:00'),

('DP0115','ND004','P002','2026-12-21T14:30:00','2026-12-29','15:00','2026-12-31',2,3,1700000,85000,1615000,
 N'Chờ chủ nhà duyệt', N'Check-in muộn khoảng 17h.',
 NULL, '2027-12-22T14:31:00');
GO

-- Phiếu đã xác nhận
INSERT INTO PHIEUDATPHONG (maDatPhong, maKhachThue, maPhong, ngayLap, ngayNhanPhong, gioNhanPhong, ngayTraPhong, soDemLuuTru, soLuongKhach, tongTien, hoaHongNenTang, soTienThucNhan, trangThaiPhieu) VALUES
('DP0108','ND001','P005','2026-12-15T10:00:00','2026-12-24','14:00','2026-12-25',1,2,680000,34000,646000,
 N'Đã xác nhận');
GO

-- Phiếu hoàn tất
INSERT INTO PHIEUDATPHONG (maDatPhong, maKhachThue, maPhong, ngayLap, ngayNhanPhong, gioNhanPhong, ngayTraPhong, soDemLuuTru, soLuongKhach, tongTien, hoaHongNenTang, soTienThucNhan, trangThaiPhieu) VALUES
('DP0096','ND001','P001','2026-11-01T08:20:00','2026-11-06','14:00','2026-11-08',2,5,4300000,215000,4085000, N'Hoàn tất'),
('DP0089','ND001','P003','2026-10-10T16:40:00','2026-10-18','14:00','2026-10-20',2,2,1440000,72000,1368000, N'Hoàn tất')
GO

-- Phiếu đã hủy (cần cho biên bản BB0072 và hóa đơn HD0072)
INSERT INTO PHIEUDATPHONG (maDatPhong, maKhachThue, maPhong, ngayLap, ngayNhanPhong, gioNhanPhong, ngayTraPhong, soDemLuuTru, soLuongKhach, tongTien, hoaHongNenTang, soTienThucNhan, trangThaiPhieu, lyDoTuChoiHuy) VALUES
('DP0072','ND001','P002','2026-09-02T11:00:00','2026-09-12','14:00','2026-09-14',2,3,1700000,0,0,
 N'Đã hủy', N'Thay đổi lịch trình công tác (hủy trước 5 ngày — hoàn 100%).');
GO

INSERT INTO PHIEUDATPHONG (maDatPhong, maKhachThue, maPhong, ngayLap, ngayNhanPhong, gioNhanPhong, ngayTraPhong, soDemLuuTru, soLuongKhach, tongTien, hoaHongNenTang, soTienThucNhan, trangThaiPhieu) VALUES
('DP0085','ND001','P004','2026-09-20T09:00:00','2026-09-25','14:00','2026-09-27',2,3,1960000,98000,1862000, N'Hoàn tất');
GO

-- Phiếu chờ thanh toán (demo luồng mới, hanThanhToan xa để không bị auto-hủy)
INSERT INTO PHIEUDATPHONG (maDatPhong, maKhachThue, maPhong, ngayLap, ngayNhanPhong, gioNhanPhong, ngayTraPhong, soDemLuuTru, soLuongKhach, tongTien, hoaHongNenTang, soTienThucNhan, trangThaiPhieu, hanThanhToan) VALUES
('DP0118','ND005','P003','2027-01-05T10:00:00','2027-01-15','14:00','2027-01-17',2,2,1440000,72000,1368000,
 N'Chờ thanh toán', '2027-12-31T23:59:00');
GO

-- ============================================================
-- HOADONTHANHTOAN
-- ============================================================
INSERT INTO HOADONTHANHTOAN (soHoaDon, maDatPhong, maGiaoDich, ngayLap, phuongThucTT, soTienThanhToan, trangThaiThanhToan) VALUES
('HD0112','DP0112','GD20261220091501','2026-12-20T09:16:00', N'Chuyển khoản ngân hàng', 4300000, N'Đã thanh toán'),
('HD0115','DP0115','GD20261221143001','2026-12-21T14:31:00', N'Ví điện tử MoMo',        1700000, N'Đã thanh toán'),
('HD0108','DP0108','GD20261215100001','2026-12-15T10:01:00', N'Thẻ tín dụng / ghi nợ',   680000, N'Đã thanh toán'),
('HD0096','DP0096','GD20261101082001','2026-11-01T08:21:00', N'Chuyển khoản ngân hàng', 4300000, N'Đã chuyển cho chủ nhà'),
('HD0089','DP0089','GD20261010164001','2026-10-10T16:41:00', N'Ví điện tử MoMo',        1440000, N'Đã chuyển cho chủ nhà'),
('HD0072','DP0072','GD20260902110001','2026-09-02T11:01:00', N'Chuyển khoản ngân hàng', 1700000, N'Đã hoàn'),
('HD0085','DP0085','GD20260920090001','2026-09-20T09:01:00', N'Ví điện tử MoMo',        1960000, N'Đã chuyển cho chủ nhà');
GO
-- ============================================================
-- DANHGIA
-- ============================================================
INSERT INTO DANHGIA (maDanhGia, maDatPhong, soSao, nhanXet, ngayDanhGia) VALUES
('DG001','DP0089', 5, N'Căn hộ sạch sẽ, view biển Bãi Sau tuyệt đẹp, chủ nhà hỗ trợ nhận phòng sớm rất nhiệt tình!', '2026-10-21'),
('DG002','DP0096', 4, N'Villa rộng, hồ bơi sạch và view Bãi Trước tuyệt đẹp. Gia đình rất hài lòng. Đường vào hơi dốc nhẹ.', '2026-11-09');
GO

-- ============================================================
-- DONKHIEUNAI
-- ============================================================
INSERT INTO DONKHIEUNAI (maKhieuNai, maDatPhong, maNguoiGui, benKhieuNai, ngayGui, loaiKhieuNai, noiDung, trangThaiXuLy, bangChungBenKhieuNai) VALUES
('KN0021','DP0096','ND001', N'Khách thuê', '2026-11-08T10:00:00',
 N'Phòng sai mô tả',
 N'Hồ bơi không có nước ấm như mô tả, điều hòa phòng ngủ tầng 2 hoạt động yếu.',
 N'Chờ xử lý',
 N'/static/img/placeholder.svg');
GO

-- ============================================================
-- BIENBANHOANTIEN — cho phiếu hủy DP0072
-- ============================================================
INSERT INTO BIENBANHOANTIEN (soBienBan, maKhieuNai, soHoaDon, maNguoiLap, ngayLap, loaiBienBan, noiDungBienBan, lyDoHoanTraDenBu, soTienHoanKhach, soTienChuyenChuNha, hinhThucHoanTra) VALUES
('BB0072', NULL, 'HD0072', NULL, '2026-09-02',
 N'Hủy phòng thường',
 N'Khách hủy trước 5 ngày, hoàn 100% theo chính sách.',
 N'Hủy trước 5 ngày nhận phòng.',
 1700000, 0,
 N'Hoàn qua phương thức thanh toán gốc');
GO

PRINT N'=== SEED HOÀN TẤT — HomeStay VT ===';
GO