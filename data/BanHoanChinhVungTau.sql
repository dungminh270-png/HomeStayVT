SET QUOTED_IDENTIFIER ON;
SET ANSI_NULLS ON;
GO
USE master;
GO

IF EXISTS (SELECT name FROM sys.databases WHERE name = N'HomestayVT')
BEGIN
    ALTER DATABASE HomestayVT SET SINGLE_USER WITH ROLLBACK IMMEDIATE;
    DROP DATABASE HomestayVT;
END
GO

CREATE DATABASE HomestayVT;
GO

USE HomestayVT;
GO

-- ============================================================
-- BANG 1: NGUOIDUNG (Lop cha)
-- ============================================================
CREATE TABLE NGUOIDUNG
(
    maNguoiDung     VARCHAR(20)     NOT NULL,
    hoTen           NVARCHAR(100)   NOT NULL,
    email           VARCHAR(150)    NOT NULL,
    soDienThoai     VARCHAR(15)     NOT NULL,
    matKhau         VARCHAR(255)    NOT NULL,
    vaiTro          NVARCHAR(20)    NOT NULL,
    trangThaiTK     NVARCHAR(30)    NOT NULL DEFAULT N'Chờ kích hoạt',
    ngayTao         DATE            NOT NULL DEFAULT CAST(GETDATE() AS DATE),

    CONSTRAINT PK_NGUOIDUNG PRIMARY KEY (maNguoiDung),
    CONSTRAINT UQ_NGUOIDUNG_email UNIQUE (email),
    CONSTRAINT UQ_NGUOIDUNG_soDienThoai UNIQUE (soDienThoai),

    CONSTRAINT CK_NGUOIDUNG_vaiTro
        CHECK (vaiTro IN (N'Khách thuê', N'Chủ nhà', N'Quản trị viên')),

    CONSTRAINT CK_NGUOIDUNG_trangThaiTK
        CHECK (trangThaiTK IN (
            N'Chờ kích hoạt',
            N'Hoạt động',
            N'Chờ xác minh',
            N'Đã khóa'
        ))
);
GO

-- ============================================================
-- BANG 2: KHACHTHUE (Ke thua NguoiDung)
-- Cho phep NULL cac cot CCCD de khop form M01b (bo sung sau)
-- ============================================================
CREATE TABLE KHACHTHUE
(
    maNguoiDung     VARCHAR(20)     NOT NULL,
    soCCCD          VARCHAR(12)     NULL,
    ngayCapCCCD     DATE            NULL,
    noiCapCCCD      NVARCHAR(100)   NULL,

    CONSTRAINT PK_KHACHTHUE PRIMARY KEY (maNguoiDung),
    CONSTRAINT FK_KHACHTHUE_NGUOIDUNG
        FOREIGN KEY (maNguoiDung) REFERENCES NGUOIDUNG(maNguoiDung)
);
GO

CREATE UNIQUE NONCLUSTERED INDEX UX_KHACHTHUE_soCCCD
    ON KHACHTHUE(soCCCD)
    WHERE soCCCD IS NOT NULL;
GO

-- ============================================================
-- BANG 3: CHUNHA (Ke thua NguoiDung)
-- Khop 2.4.2, M01c, UC13 (bo soLanViPham, doi soTaiKhoanNH -> soTaiKhoan)
-- ============================================================
CREATE TABLE CHUNHA
(
    maNguoiDung         VARCHAR(20)     NOT NULL,
    soCCCD              VARCHAR(12)     NOT NULL,
    ngayCapCCCD         DATE            NULL,
    noiCapCCCD          NVARCHAR(100)   NULL,
    diaChiLienHe        NVARCHAR(255)   NULL,
    hoSoPhapLy          NVARCHAR(500)   NULL,
    nganHang            NVARCHAR(100)   NULL,
    soTaiKhoan          VARCHAR(30)     NULL,
    trangThaiXacMinh    NVARCHAR(30)    NOT NULL DEFAULT N'Chờ xác minh',

    CONSTRAINT PK_CHUNHA PRIMARY KEY (maNguoiDung),
    CONSTRAINT FK_CHUNHA_NGUOIDUNG
        FOREIGN KEY (maNguoiDung) REFERENCES NGUOIDUNG(maNguoiDung),
    CONSTRAINT UQ_CHUNHA_soCCCD UNIQUE (soCCCD),

    CONSTRAINT CK_CHUNHA_trangThaiXacMinh
        CHECK (trangThaiXacMinh IN (
            N'Chờ xác minh',
            N'Đã xác minh',
            N'Bị từ chối xác minh'
        ))
);
GO

-- ============================================================
-- BANG 4: QUANTRIVIEN (Ke thua NguoiDung)
-- ============================================================
CREATE TABLE QUANTRIVIEN
(
    maNguoiDung     VARCHAR(20)     NOT NULL,
    maNVQuanTri     VARCHAR(20)     NOT NULL,
    boPhan          NVARCHAR(100)   NULL,

    CONSTRAINT PK_QUANTRIVIEN PRIMARY KEY (maNguoiDung),
    CONSTRAINT FK_QUANTRIVIEN_NGUOIDUNG
        FOREIGN KEY (maNguoiDung) REFERENCES NGUOIDUNG(maNguoiDung),
    CONSTRAINT UQ_QUANTRIVIEN_maNVQuanTri UNIQUE (maNVQuanTri)
);
GO

-- ============================================================
-- BANG 5: BAIDANGPHONG
-- Bo tyLeCoc & phuPhi; giu khuVuc (UC15), soPhongNgu/soGiuong (M03),
-- lyDoTuChoi/ngayDuyet (UC12, M11b, M11c)
-- ============================================================
CREATE TABLE BAIDANGPHONG
(
    maPhong             VARCHAR(20)     NOT NULL,
    maChuNha            VARCHAR(20)     NOT NULL,
    maNguoiDuyet        VARCHAR(20)     NULL,
    tenHomestay         NVARCHAR(200)   NOT NULL,
    loaiPhong           NVARCHAR(50)    NULL DEFAULT N'Nguyên căn',
    khuVuc              NVARCHAR(100)   NULL,
    diaChi              NVARCHAR(300)   NOT NULL,
    moTa                NVARCHAR(MAX)   NULL,
    sucChuaToiDa        INT             NOT NULL,
    soPhongNgu          INT             NULL,
    soGiuong            INT             NULL,
    giaPhongDem         DECIMAL(18,2)   NOT NULL,
    chinhSachHuy        NVARCHAR(500)   NULL,
    diemDanhGiaTB       DECIMAL(3,2)    NOT NULL DEFAULT 0,
    trangThaiBaiDang    NVARCHAR(30)    NOT NULL DEFAULT N'Nháp',
    lyDoTuChoi          NVARCHAR(500)   NULL,
    ngayDuyet           DATE            NULL,

    CONSTRAINT PK_BAIDANGPHONG PRIMARY KEY (maPhong),
    CONSTRAINT FK_BAIDANGPHONG_CHUNHA
        FOREIGN KEY (maChuNha) REFERENCES CHUNHA(maNguoiDung),
    CONSTRAINT FK_BAIDANGPHONG_QUANTRIVIEN
        FOREIGN KEY (maNguoiDuyet) REFERENCES QUANTRIVIEN(maNguoiDung),

    CONSTRAINT CK_BAIDANGPHONG_sucChua CHECK (sucChuaToiDa >= 1),
    CONSTRAINT CK_BAIDANGPHONG_soPhongNgu CHECK (soPhongNgu IS NULL OR soPhongNgu >= 0),
    CONSTRAINT CK_BAIDANGPHONG_soGiuong CHECK (soGiuong IS NULL OR soGiuong >= 0),
    CONSTRAINT CK_BAIDANGPHONG_giaPhong CHECK (giaPhongDem > 0),
    CONSTRAINT CK_BAIDANGPHONG_diemDG CHECK (diemDanhGiaTB >= 0 AND diemDanhGiaTB <= 5),
    CONSTRAINT CK_BAIDANGPHONG_trangThai
        CHECK (trangThaiBaiDang IN (
            N'Nháp',
            N'Chờ duyệt',
            N'Đã duyệt',
            N'Bị từ chối',
            N'Đã ẩn'
        )),
    CONSTRAINT CK_BAIDANGPHONG_nguoiDuyet
        CHECK (trangThaiBaiDang <> N'Đã duyệt' OR maNguoiDuyet IS NOT NULL),
    CONSTRAINT CK_BAIDANGPHONG_lyDoTuChoi
        CHECK (trangThaiBaiDang <> N'Bị từ chối' OR (lyDoTuChoi IS NOT NULL AND LTRIM(RTRIM(lyDoTuChoi)) <> N''))
);
GO

-- ============================================================
-- BANG 6: TIENICH (Danh muc tien ich - chuan hoa 3NF)
-- ============================================================
CREATE TABLE TIENICH
(
    maTienIch       VARCHAR(20)     NOT NULL,
    tenTienIch      NVARCHAR(100)   NOT NULL,

    CONSTRAINT PK_TIENICH PRIMARY KEY (maTienIch),
    CONSTRAINT UQ_TIENICH_ten UNIQUE (tenTienIch)
);
GO

-- ============================================================
-- BANG 7: PHONGTIENICH (Trung gian N-N: BaiDangPhong - TienIch)
-- ============================================================
CREATE TABLE PHONGTIENICH
(
    maPhong         VARCHAR(20)     NOT NULL,
    maTienIch       VARCHAR(20)     NOT NULL,

    CONSTRAINT PK_PHONGTIENICH PRIMARY KEY (maPhong, maTienIch),
    CONSTRAINT FK_PHONGTIENICH_PHONG
        FOREIGN KEY (maPhong) REFERENCES BAIDANGPHONG(maPhong)
        ON DELETE CASCADE,
    CONSTRAINT FK_PHONGTIENICH_TIENICH
        FOREIGN KEY (maTienIch) REFERENCES TIENICH(maTienIch)
);
GO

-- ============================================================
-- BANG 8: HINHANH (Hinh anh bai dang - chuan hoa 3NF)
-- ============================================================
CREATE TABLE HINHANH
(
    maHinhAnh       VARCHAR(20)     NOT NULL,
    maPhong         VARCHAR(20)     NOT NULL,
    duongDan        NVARCHAR(500)   NOT NULL,
    thuTu           INT             NOT NULL DEFAULT 1,

    CONSTRAINT PK_HINHANH PRIMARY KEY (maHinhAnh),
    CONSTRAINT FK_HINHANH_PHONG
        FOREIGN KEY (maPhong) REFERENCES BAIDANGPHONG(maPhong)
        ON DELETE CASCADE,
    CONSTRAINT CK_HINHANH_thuTu CHECK (thuTu >= 1)
);
GO

-- ============================================================
-- BANG 9: LICHPHONG (Composite PK: maPhong + ngay)
-- Composition voi BAIDANGPHONG (ON DELETE CASCADE)
-- ============================================================
CREATE TABLE LICHPHONG
(
    maPhong         VARCHAR(20)     NOT NULL,
    ngay            DATE            NOT NULL,
    trangThaiLich   NVARCHAR(20)    NOT NULL DEFAULT N'Trống',
    giaTheoNgay     DECIMAL(18,2)   NULL,
    ghiChu          NVARCHAR(300)   NULL,
    ngayCapNhat     DATE            NULL,

    CONSTRAINT PK_LICHPHONG PRIMARY KEY (maPhong, ngay),
    CONSTRAINT FK_LICHPHONG_PHONG
        FOREIGN KEY (maPhong) REFERENCES BAIDANGPHONG(maPhong)
        ON DELETE CASCADE,

    CONSTRAINT CK_LICHPHONG_trangThai
        CHECK (trangThaiLich IN (N'Trống', N'Kín', N'Chờ', N'Khóa')),
    CONSTRAINT CK_LICHPHONG_gia
        CHECK (giaTheoNgay IS NULL OR giaTheoNgay > 0)
);
GO

-- ============================================================
-- BANG 10: PHIEUDATPHONG (Mo hinh thanh toan 100% - khop 2.3.2 & 2.4.2)
-- ============================================================
CREATE TABLE PHIEUDATPHONG
(
    maDatPhong          VARCHAR(20)     NOT NULL,
    maKhachThue         VARCHAR(20)     NOT NULL,
    maPhong             VARCHAR(20)     NOT NULL,
    ngayLap             DATETIME        NOT NULL DEFAULT GETDATE(),
    ngayNhanPhong       DATE            NOT NULL,
    gioNhanPhong        VARCHAR(10)     NULL,
    ngayTraPhong        DATE            NOT NULL,
    soDemLuuTru         INT             NOT NULL,
    soLuongKhach        INT             NOT NULL,
    yeuCauDacBiet       NVARCHAR(500)   NULL,
    tongTien            DECIMAL(18,2)   NOT NULL,
    hanThanhToan        DATETIME        NULL,
    hanDuyetPhieu       DATETIME        NULL,
    hoaHongNenTang      DECIMAL(18,2)   NOT NULL DEFAULT 0,
    soTienThucNhan      DECIMAL(18,2)   NOT NULL DEFAULT 0,
    trangThaiPhieu      NVARCHAR(30)    NOT NULL DEFAULT N'Chờ thanh toán',
    lyDoTuChoiHuy       NVARCHAR(500)   NULL,

    CONSTRAINT PK_PHIEUDATPHONG PRIMARY KEY (maDatPhong),
    CONSTRAINT FK_PHIEUDATPHONG_KHACHTHUE
        FOREIGN KEY (maKhachThue) REFERENCES KHACHTHUE(maNguoiDung),
    CONSTRAINT FK_PHIEUDATPHONG_PHONG
        FOREIGN KEY (maPhong) REFERENCES BAIDANGPHONG(maPhong),

    CONSTRAINT CK_PHIEUDATPHONG_ngay CHECK (ngayTraPhong > ngayNhanPhong),
    CONSTRAINT CK_PHIEUDATPHONG_soDem CHECK (soDemLuuTru = DATEDIFF(DAY, ngayNhanPhong, ngayTraPhong)),
    CONSTRAINT CK_PHIEUDATPHONG_soKhach CHECK (soLuongKhach >= 1),
    CONSTRAINT CK_PHIEUDATPHONG_tongTien CHECK (tongTien > 0),
    CONSTRAINT CK_PHIEUDATPHONG_hanThanhToan CHECK (hanThanhToan IS NULL OR hanThanhToan > ngayLap),
    CONSTRAINT CK_PHIEUDATPHONG_hanDuyet CHECK (hanDuyetPhieu IS NULL OR hanDuyetPhieu > ngayLap),
    CONSTRAINT CK_PHIEUDATPHONG_hoaHong CHECK (hoaHongNenTang >= 0),
    CONSTRAINT CK_PHIEUDATPHONG_thucNhan CHECK (soTienThucNhan >= 0 AND (hoaHongNenTang + soTienThucNhan) <= tongTien),
    CONSTRAINT CK_PHIEUDATPHONG_lyDoTuChoi
        CHECK (trangThaiPhieu <> N'Bị từ chối' OR (lyDoTuChoiHuy IS NOT NULL AND LTRIM(RTRIM(lyDoTuChoiHuy)) <> N'')),

    CONSTRAINT CK_PHIEUDATPHONG_trangThai
        CHECK (trangThaiPhieu IN (
            N'Chờ thanh toán',
            N'Chờ chủ nhà duyệt',
            N'Đã xác nhận',
            N'Đang lưu trú',
            N'Hoàn tất',
            N'Tranh chấp',
            N'Đã hủy',
            N'Bị từ chối'
        ))
);
GO

-- ============================================================
-- BANG 11: HOADONTHANHTOAN (Thanh toan 100% mot lan - khop 2.4.2)
-- ============================================================
CREATE TABLE HOADONTHANHTOAN
(
    soHoaDon            VARCHAR(20)     NOT NULL,
    maDatPhong          VARCHAR(20)     NOT NULL,
    maGiaoDich          VARCHAR(50)     NULL,
    ngayLap             DATETIME        NOT NULL DEFAULT GETDATE(),
    phuongThucTT        NVARCHAR(50)    NOT NULL,
    soTienThanhToan     DECIMAL(18,2)   NOT NULL,
    trangThaiThanhToan  NVARCHAR(30)    NOT NULL DEFAULT N'Đã thanh toán',

    CONSTRAINT PK_HOADONTHANHTOAN PRIMARY KEY (soHoaDon),
    CONSTRAINT FK_HOADONTHANHTOAN_PHIEU
        FOREIGN KEY (maDatPhong) REFERENCES PHIEUDATPHONG(maDatPhong),
    CONSTRAINT UQ_HOADONTHANHTOAN_maDatPhong UNIQUE (maDatPhong),

    CONSTRAINT CK_HOADONTHANHTOAN_phuongThuc
        CHECK (phuongThucTT IN (
            N'Chuyển khoản ngân hàng',
            N'Ví điện tử MoMo',
            N'Thẻ tín dụng / ghi nợ'
        )),

    CONSTRAINT CK_HOADONTHANHTOAN_soTien CHECK (soTienThanhToan > 0),

    CONSTRAINT CK_HOADONTHANHTOAN_trangThai
        CHECK (trangThaiThanhToan IN (
            N'Đã thanh toán',
            N'Tạm dừng chuyển tiền',
            N'Chờ hoàn tiền',
            N'Đã hoàn',
            N'Đã hoàn một phần',
            N'Đã chuyển cho chủ nhà'
        ))
);
GO

-- ============================================================
-- BANG 12: DANHGIA (Khop 100% toan bo bao cao)
-- ============================================================
CREATE TABLE DANHGIA
(
    maDanhGia           VARCHAR(20)     NOT NULL,
    maDatPhong          VARCHAR(20)     NOT NULL,
    soSao               INT             NOT NULL,
    nhanXet             NVARCHAR(MAX)   NULL,
    hinhAnhDinhKem      NVARCHAR(500)   NULL,
    ngayDanhGia         DATE            NOT NULL DEFAULT CAST(GETDATE() AS DATE),
    nhanXacThuc         BIT             NOT NULL DEFAULT 1,

    CONSTRAINT PK_DANHGIA PRIMARY KEY (maDanhGia),
    CONSTRAINT FK_DANHGIA_PHIEU
        FOREIGN KEY (maDatPhong) REFERENCES PHIEUDATPHONG(maDatPhong),
    CONSTRAINT UQ_DANHGIA_maDatPhong UNIQUE (maDatPhong),
    CONSTRAINT CK_DANHGIA_soSao CHECK (soSao >= 1 AND soSao <= 5)
);
GO

-- ============================================================
-- BANG 13: DONKHIEUNAI (Khop 1.2.2, UC07, UC14, M06, M18)
-- ============================================================
CREATE TABLE DONKHIEUNAI
(
    maKhieuNai              VARCHAR(20)     NOT NULL,
    maDatPhong              VARCHAR(20)     NOT NULL,
    maNguoiGui              VARCHAR(20)     NOT NULL,
    maNguoiXuLy             VARCHAR(20)     NULL,
    benKhieuNai             NVARCHAR(20)    NOT NULL,
    ngayGui                 DATETIME        NOT NULL DEFAULT GETDATE(),
    loaiKhieuNai            NVARCHAR(50)    NOT NULL,
    noiDung                 NVARCHAR(MAX)   NOT NULL,
    bangChungBenKhieuNai    NVARCHAR(500)   NULL,
    giaiTrinhBenBiKhieuNai  NVARCHAR(MAX)   NULL,
    bangChungBenBiKhieuNai  NVARCHAR(500)   NULL,
    hanGiaiTrinh            DATETIME        NULL,
    ngayXuLy                DATETIME        NULL,
    trangThaiXuLy           NVARCHAR(30)    NOT NULL DEFAULT N'Chờ xử lý',

    CONSTRAINT PK_DONKHIEUNAI PRIMARY KEY (maKhieuNai),
    CONSTRAINT FK_DONKHIEUNAI_PHIEU
        FOREIGN KEY (maDatPhong) REFERENCES PHIEUDATPHONG(maDatPhong),
    CONSTRAINT FK_DONKHIEUNAI_NGUOIGUI
        FOREIGN KEY (maNguoiGui) REFERENCES NGUOIDUNG(maNguoiDung),
    CONSTRAINT FK_DONKHIEUNAI_QUANTRIVIEN
        FOREIGN KEY (maNguoiXuLy) REFERENCES QUANTRIVIEN(maNguoiDung),

    CONSTRAINT CK_DONKHIEUNAI_benKhieuNai
        CHECK (benKhieuNai IN (N'Khách thuê', N'Chủ nhà')),
    CONSTRAINT CK_DONKHIEUNAI_hanGiaiTrinh
        CHECK (hanGiaiTrinh IS NULL OR hanGiaiTrinh > ngayGui),
    CONSTRAINT CK_DONKHIEUNAI_ngayXuLy
        CHECK (ngayXuLy IS NULL OR ngayXuLy >= ngayGui),

    CONSTRAINT CK_DONKHIEUNAI_trangThai
        CHECK (trangThaiXuLy IN (
            N'Chờ xử lý',
            N'Chờ giải trình',
            N'Chờ hoàn tiền',
            N'Đã xử lý'
        ))
);
GO

-- ============================================================
-- BANG 14: BIENBANHOANTIEN (Doi tu BIENBANXULYCOC -> khop 2.4.2)
-- maNguoiLap cho phep NULL khi he thong tu lap cho "Huy phong thuong" (UC05)
-- ============================================================
CREATE TABLE BIENBANHOANTIEN
(
    soBienBan               VARCHAR(20)     NOT NULL,
    maKhieuNai              VARCHAR(20)     NULL,
    soHoaDon                VARCHAR(20)     NOT NULL,
    maNguoiLap              VARCHAR(20)     NULL,
    ngayLap                 DATE            NOT NULL DEFAULT CAST(GETDATE() AS DATE),
    loaiBienBan             NVARCHAR(50)    NOT NULL,
    noiDungBienBan          NVARCHAR(MAX)   NOT NULL,
    lyDoHoanTraDenBu        NVARCHAR(500)   NULL,
    soTienHoanKhach         DECIMAL(18,2)   NOT NULL DEFAULT 0,
    soTienChuyenChuNha      DECIMAL(18,2)   NOT NULL DEFAULT 0,
    soTienBoiThuongBoSung   DECIMAL(18,2)   NOT NULL DEFAULT 0,
    hinhThucHoanTra         NVARCHAR(50)    NULL,
    thoiHanHoanTra          DATE            NULL,

    CONSTRAINT PK_BIENBANHOANTIEN PRIMARY KEY (soBienBan),
    CONSTRAINT FK_BIENBANHOANTIEN_KHIEUNAI
        FOREIGN KEY (maKhieuNai) REFERENCES DONKHIEUNAI(maKhieuNai),
    CONSTRAINT FK_BIENBANHOANTIEN_HOADON
        FOREIGN KEY (soHoaDon) REFERENCES HOADONTHANHTOAN(soHoaDon),
    CONSTRAINT FK_BIENBANHOANTIEN_NGUOILAP
        FOREIGN KEY (maNguoiLap) REFERENCES QUANTRIVIEN(maNguoiDung),
    CONSTRAINT UQ_BIENBANHOANTIEN_soHoaDon UNIQUE (soHoaDon),

    CONSTRAINT CK_BIENBANHOANTIEN_loai
        CHECK (loaiBienBan IN (
            N'Hủy phòng thường',
            N'Tranh chấp',
            N'Thương lượng'
        )),
    CONSTRAINT CK_BIENBANHOANTIEN_khieuNai_nguoiLap
        CHECK (
            (loaiBienBan = N'Hủy phòng thường' AND maKhieuNai IS NULL)
            OR
            (loaiBienBan IN (N'Tranh chấp', N'Thương lượng') AND maKhieuNai IS NOT NULL AND maNguoiLap IS NOT NULL)
        ),
    CONSTRAINT CK_BIENBANHOANTIEN_hoanKhach CHECK (soTienHoanKhach >= 0),
    CONSTRAINT CK_BIENBANHOANTIEN_chuyenChuNha CHECK (soTienChuyenChuNha >= 0),
    CONSTRAINT CK_BIENBANHOANTIEN_boiThuong CHECK (soTienBoiThuongBoSung >= 0),
    CONSTRAINT CK_BIENBANHOANTIEN_thoiHan CHECK (thoiHanHoanTra IS NULL OR thoiHanHoanTra >= ngayLap)
);
GO

CREATE UNIQUE NONCLUSTERED INDEX UX_BIENBANHOANTIEN_maKhieuNai
    ON BIENBANHOANTIEN(maKhieuNai)
    WHERE maKhieuNai IS NOT NULL;
GO