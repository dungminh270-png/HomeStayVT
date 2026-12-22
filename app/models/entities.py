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
    loaiPhong: str
    khuVuc: str
    diaChi: str
    moTa: str
    sucChuaToiDa: int
    soPhongNgu: int
    soGiuong: int
    giaPhongDem: int
    chinhSachHuy: str
    diemDanhGiaTB: float = 0.0
    trangThaiBaiDang: str = "Nháp"  # 'Nháp' | 'Chờ duyệt' | 'Đã duyệt' | 'Bị từ chối' | 'Đã ẩn'
    maNguoiDuyet: Optional[str] = None
    lyDoTuChoi: Optional[str] = None
    ngayDuyet: Optional[str] = None
    tienIch: List[str] = field(default_factory=list)
    hinhAnh: List[str] = field(default_factory=list)
    tenChuNha: str = ""
    xacMinhChuNha: bool = True


@dataclass
class LichPhong:
    maPhong: str
    ngay: str  # YYYY-MM-DD
    trangThaiLich: str  # 'Trống' | 'Kín' | 'Chờ' | 'Khóa'
    giaTheoNgay: Optional[int] = None
    ghiChu: Optional[str] = None


@dataclass
class PhieuDatPhong:
    maDatPhong: str
    maKhachThue: str
    maPhong: str
    ngayLap: str
    ngayNhanPhong: str
    gioNhanPhong: str
    ngayTraPhong: str
    soDemLuuTru: int
    soLuongKhach: int
    tongTien: int
    hoaHongNenTang: int
    soTienThucNhan: int
    trangThaiPhieu: str
    # 'Chờ thanh toán' | 'Chờ chủ nhà duyệt' | 'Đã xác nhận' | 'Đang lưu trú' | 'Hoàn tất' | 'Tranh chấp' | 'Đã hủy' | 'Bị từ chối'
    yeuCauDacBiet: Optional[str] = None
    hanThanhToan: Optional[str] = None
    hanDuyetPhieu: Optional[str] = None
    lyDoTuChoiHuy: Optional[str] = None
    # Convenience display fields for templates
    tenHomestay: str = ""
    khuVuc: str = ""
    tenKhachThue: str = ""
    sdtKhachThue: str = ""
    tenChuNha: str = ""
    daDanhGia: bool = False


@dataclass
class HoaDonThanhToan:
    soHoaDon: str
    maDatPhong: str
    maGiaoDich: str
    ngayLap: str
    phuongThucTT: str  # 'Chuyển khoản ngân hàng' | 'Ví điện tử MoMo' | 'Thẻ tín dụng / ghi nợ'
    soTienThanhToan: int
    trangThaiThanhToan: str


@dataclass
class DanhGia:
    maDanhGia: str
    maDatPhong: str
    maPhong: str
    tenKhachThue: str
    soSao: int
    nhanXet: str
    ngayDanhGia: str
    nhanXacThuc: bool = True


@dataclass
class DonKhieuNai:
    maKhieuNai: str
    maDatPhong: str
    maNguoiGui: str
    benKhieuNai: str  # 'Khách thuê' | 'Chủ nhà'
    ngayGui: str
    loaiKhieuNai: str
    noiDung: str
    trangThaiXuLy: str  # 'Chờ xử lý' | 'Chờ giải trình' | 'Chờ hoàn tiền' | 'Đã xử lý'
    maNguoiXuLy: Optional[str] = None
    bangChungBenKhieuNai: Optional[str] = None
    giaiTrinhBenBiKhieuNai: Optional[str] = None
    bangChungBenBiKhieuNai: Optional[str] = None
    hanGiaiTrinh: Optional[str] = None
    ngayXuLy: Optional[str] = None
    # Display fields
    tenHomestay: str = ""
    tenKhachThue: str = ""
    tenChuNha: str = ""
    tongTienTamGiu: int = 0
    quyetDinh: Optional[str] = None  # 'Hoàn toàn bộ' | 'Hoàn một phần' | 'Không hoàn'
    soTienHoanKhach: int = 0
    soTienChuyenChuNha: int = 0
    lyDoQuyetDinh: Optional[str] = None
    soBienBan: Optional[str] = None


@dataclass
class BienBanHoanTien:
    soBienBan: str
    soHoaDon: str
    ngayLap: str
    loaiBienBan: str  # 'Hủy phòng thường' | 'Tranh chấp' | 'Thương lượng'
    noiDungBienBan: str
    soTienHoanKhach: int = 0
    soTienChuyenChuNha: int = 0
    soTienBoiThuongBoSung: int = 0
    maKhieuNai: Optional[str] = None
    maNguoiLap: Optional[str] = None
    lyDoHoanTraDenBu: Optional[str] = None
    hinhThucHoanTra: Optional[str] = None
    thoiHanHoanTra: Optional[str] = None
