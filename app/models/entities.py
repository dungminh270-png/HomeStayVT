"""Domain entity models aligned with BanHoanChinhVungTau.sql (14 tables)."""

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class NguoiDung:
    maNguoiDung: str
    hoTen: str
    email: str
    soDienThoai: str
    vaiTro: str  # 'Khách thuê' | 'Chủ nhà' | 'Quản trị viên'
    trangThaiTK: str  # 'Chờ kích hoạt' | 'Hoạt động' | 'Chờ xác minh' | 'Đã khóa'
    ngayTao: str
    matKhau: str = ""


@dataclass
class KhachThue(NguoiDung):
    soCCCD: Optional[str] = None
    ngayCapCCCD: Optional[str] = None
    noiCapCCCD: Optional[str] = None


@dataclass
class ChuNha(NguoiDung):
    soCCCD: str = ""
    ngayCapCCCD: Optional[str] = None
    noiCapCCCD: Optional[str] = None
    diaChiLienHe: Optional[str] = None
    hoSoPhapLy: Optional[str] = None
    nganHang: Optional[str] = None
    soTaiKhoan: Optional[str] = None
    trangThaiXacMinh: str = "Chờ xác minh"  # 'Chờ xác minh' | 'Đã xác minh' | 'Bị từ chối xác minh'


@dataclass
class QuanTriVien(NguoiDung):
    maNguoiDung: str
    maNVQuanTri: str = ""
    boPhan: Optional[str] = None


@dataclass
class TienIch:
    maTienIch: str
    tenTienIch: str


@dataclass
class HinhAnh:
    maHinhAnh: str
    maPhong: str
    duongDan: str
    thuTu: int = 1


@dataclass
class BaiDangPhong:
    maPhong: str
    maChuNha: str
    tenHomestay: str
    diaChi: str
    sucChuaToiDa: int
    giaPhongDem: float
    trangThaiBaiDang: str = "Nháp"
    loaiPhong: Optional[str] = "Nguyên căn"
    khuVuc: Optional[str] = None
    moTa: Optional[str] = None
    soPhongNgu: Optional[int] = None
    soGiuong: Optional[int] = None
    chinhSachHuy: Optional[str] = None
    diemDanhGiaTB: float = 0.0
    maNguoiDuyet: Optional[str] = None
    lyDoTuChoi: Optional[str] = None
    ngayDuyet: Optional[str] = None
    tienIch: List[str] = field(default_factory=list)
    hinhAnh: List[str] = field(default_factory=list)
    tenChuNha: str = ""
    xacMinhChuNha: bool = False


@dataclass
class LichPhong:
    maPhong: str
    ngay: str
    trangThaiLich: str = "Trống"
    giaTheoNgay: Optional[float] = None
    ghiChu: Optional[str] = None
    ngayCapNhat: Optional[str] = None


    

@dataclass
class PhieuDatPhong:
    maDatPhong: str
    maKhachThue: str
    maPhong: str
    ngayLap: str
    ngayNhanPhong: str
    ngayTraPhong: str
    soDemLuuTru: int
    soLuongKhach: int
    tongTien: float
    trangThaiPhieu: str
    gioNhanPhong: Optional[str] = None
    yeuCauDacBiet: Optional[str] = None
    hanThanhToan: Optional[str] = None
    hanDuyetPhieu: Optional[str] = None
    hoaHongNenTang: float = 0
    soTienThucNhan: float = 0
    lyDoTuChoiHuy: Optional[str] = None
    tenHomestay: str = ""
    khuVuc: str = ""
    tenKhachThue: str = ""
    sdtKhachThue: str = ""
    emailKhachThue: str = ""
    tenChuNha: str = ""
    daDanhGia: bool = False


@dataclass
class HoaDonThanhToan:
    soHoaDon: str
    maDatPhong: str
    ngayLap: str
    phuongThucTT: str  # 'Chuyển khoản ngân hàng' | 'Ví điện tử MoMo' | 'Thẻ tín dụng / ghi nợ'
    soTienThanhToan: float
    trangThaiThanhToan: str = "Đã thanh toán"
    maGiaoDich: Optional[str] = None


@dataclass
class DanhGia:
    maDanhGia: str
    maDatPhong: str
    soSao: int
    ngayDanhGia: str
    nhanXet: Optional[str] = None
    hinhAnhDinhKem: Optional[str] = None
    nhanXacThuc: bool = True
    # Joined
    tenKhachThue: str = ""
    maPhong: str = ""


@dataclass
class DonKhieuNai:
    maKhieuNai: str
    maDatPhong: str
    maNguoiGui: str
    benKhieuNai: str
    ngayGui: str
    loaiKhieuNai: str
    noiDung: str
    trangThaiXuLy: str = "Chờ xử lý"
    maNguoiXuLy: Optional[str] = None
    bangChungBenKhieuNai: Optional[str] = None
    giaiTrinhBenBiKhieuNai: Optional[str] = None
    bangChungBenBiKhieuNai: Optional[str] = None
    hanGiaiTrinh: Optional[str] = None
    ngayXuLy: Optional[str] = None
    # Joined display
    tenHomestay: str = ""
    tenKhachThue: str = ""
    tenChuNha: str = ""
    tongTienTamGiu: float = 0
    quyetDinh: Optional[str] = None
    soTienHoanKhach: float = 0
    soTienChuyenChuNha: float = 0
    lyDoQuyetDinh: Optional[str] = None
    soBienBan: Optional[str] = None





@dataclass
class BienBanHoanTien:
    soBienBan: str
    soHoaDon: str
    ngayLap: str
    loaiBienBan: str
    noiDungBienBan: str
    soTienHoanKhach: float = 0
    soTienChuyenChuNha: float = 0
    soTienBoiThuongBoSung: float = 0
    maKhieuNai: Optional[str] = None
    maNguoiLap: Optional[str] = None
    lyDoHoanTraDenBu: Optional[str] = None
    hinhThucHoanTra: Optional[str] = None
    thoiHanHoanTra: Optional[str] = None
