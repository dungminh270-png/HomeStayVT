"""In-memory mock repository for VT Homestay.

Swap this module with SQL Server queries (pyodbc/SQLAlchemy) against
BanHoanChinhVungTau.sql when connecting the real database.
"""

from datetime import date, timedelta
from typing import Dict, List, Optional

from app.models.entities import (
    BaiDangPhong,
    DanhGia,
    DonKhieuNai,
    LichPhong,
    NguoiDung,
    PhieuDatPhong,
)


class MockStore:
    def __init__(self) -> None:
        self.tien_ich_list: List[str] = [
            "Wi-Fi tốc độ cao",
            "Điều hòa",
            "Bếp đầy đủ",
            "Hồ bơi riêng",
            "Chỗ đậu xe miễn phí",
            "Ban công view biển / đồi",
            "BBQ sân vườn",
            "Cho phép thú cưng",
            "Máy giặt",
            "Smart TV",
        ]

        self.users: List[NguoiDung] = [
            NguoiDung("ND001", "Nguyễn Văn An", "an.nguyen@email.com", "0901234567", "Khách thuê", "Hoạt động", "12/08/2026"),
            NguoiDung("ND002", "Lan Anh", "lananh@email.com", "0912345678", "Chủ nhà", "Hoạt động", "03/08/2026"),
            NguoiDung("ND003", "Hoàng Nam", "hoangnam@email.com", "0923456789", "Chủ nhà", "Chờ xác minh", "10/12/2026"),
            NguoiDung("ND004", "Trần Thu Hà", "thuha@email.com", "0934567890", "Khách thuê", "Hoạt động", "21/10/2026"),
            NguoiDung("ND005", "Lê Minh Quân", "quan.le@email.com", "0945678901", "Khách thuê", "Đã khóa", "05/07/2026"),
            NguoiDung("ND006", "Thu Trang", "thutrang@email.com", "0956789012", "Chủ nhà", "Hoạt động", "15/09/2026"),
            NguoiDung("ND007", "Quản trị viên", "admin@vthomestay.vn", "0909000111", "Quản trị viên", "Hoạt động", "01/01/2026"),
        ]

        self.listings: List[BaiDangPhong] = [
            BaiDangPhong(
                maPhong="P001",
                maChuNha="ND002",
                tenHomestay="Biển Xanh Villa",
                loaiPhong="Nguyên căn",
                khuVuc="Vũng Tàu",
                diaChi="128 Hạ Long, Phường 2, TP. Vũng Tàu",
                moTa="Villa nguyên căn hướng biển Bãi Dứa, có hồ bơi riêng, sân BBQ rộng rãi, phù hợp gia đình và nhóm bạn cuối tuần.",
                sucChuaToiDa=6,
                soPhongNgu=3,
                soGiuong=4,
                giaPhongDem=2150000,
                chinhSachHuy="Hoàn 100% nếu hủy trước 5 ngày; hoàn 50% trước 48 giờ; không hoàn trong vòng 48 giờ.",
                diemDanhGiaTB=4.9,
                trangThaiBaiDang="Đã duyệt",
                maNguoiDuyet="ND007",
                ngayDuyet="05/09/2026",
                tienIch=["Wi-Fi tốc độ cao", "Điều hòa", "Bếp đầy đủ", "Hồ bơi riêng", "BBQ sân vườn", "Chỗ đậu xe miễn phí"],
                hinhAnh=["Ảnh mặt tiền Villa", "Hồ bơi view biển", "Phòng khách", "Phòng ngủ chính", "Sân BBQ"],
                tenChuNha="Lan Anh",
                xacMinhChuNha=True,
            ),
            BaiDangPhong(
                maPhong="P002",
                maChuNha="ND002",
                tenHomestay="Nhà Gỗ Sương Mai",
                loaiPhong="Nguyên căn",
                khuVuc="Đà Lạt",
                diaChi="Phường 3, TP. Đà Lạt, Lâm Đồng",
                moTa="Căn nhà gỗ giữa vườn thông, cách chợ Đà Lạt 10 phút đi xe, yên tĩnh, đầy đủ bếp và lò sưởi ấm cúng.",
                sucChuaToiDa=4,
                soPhongNgu=2,
                soGiuong=2,
                giaPhongDem=850000,
                chinhSachHuy="Hoàn 100% nếu hủy trước 3 ngày; hoàn 50% trước 24 giờ.",
                diemDanhGiaTB=4.8,
                trangThaiBaiDang="Đã duyệt",
                maNguoiDuyet="ND007",
                ngayDuyet="05/09/2026",
                tienIch=["Wi-Fi tốc độ cao", "Bếp đầy đủ", "Ban công view biển / đồi", "Chỗ đậu xe miễn phí", "Cho phép thú cưng"],
                hinhAnh=["Nhà gỗ vườn thông", "Ban công đón nắng", "Phòng ngủ gỗ", "Bếp ấm cúng", "Góc trà chiều"],
                tenChuNha="Lan Anh",
                xacMinhChuNha=True,
            ),
            BaiDangPhong(
                maPhong="P003",
                maChuNha="ND006",
                tenHomestay="Phố Cổ Loft",
                loaiPhong="Căn hộ",
                khuVuc="Hội An",
                diaChi="45 Trần Phú, Minh An, TP. Hội An",
                moTa="Căn hộ gác mái phong cách tối giản giữa lòng phố cổ, đi bộ 3 phút ra sông Hoài, ánh sáng tự nhiên ngập tràn.",
                sucChuaToiDa=2,
                soPhongNgu=1,
                soGiuong=1,
                giaPhongDem=720000,
                chinhSachHuy="Hoàn 100% trước 48 giờ nhận phòng.",
                diemDanhGiaTB=4.7,
                trangThaiBaiDang="Đã duyệt",
                maNguoiDuyet="ND007",
                ngayDuyet="12/09/2026",
                tienIch=["Wi-Fi tốc độ cao", "Điều hòa", "Smart TV", "Máy giặt"],
                hinhAnh=["Gác mái Phố Cổ", "Phòng ngủ tối giản", "Góc làm việc", "Ban công phố cổ", "Phòng tắm"],
                tenChuNha="Thu Trang",
                xacMinhChuNha=True,
            ),
            BaiDangPhong(
                maPhong="P004",
                maChuNha="ND006",
                tenHomestay="Mây Homestay",
                loaiPhong="Phòng riêng",
                khuVuc="Sa Pa",
                diaChi="Thôn Tả Van, Thị xã Sa Pa, Lào Cai",
                moTa="Bungalow gỗ nhìn thẳng thung lũng Mường Hoa và biển mây buổi sớm, lý tưởng để nghỉ dưỡng và săn mây.",
                sucChuaToiDa=3,
                soPhongNgu=1,
                soGiuong=2,
                giaPhongDem=980000,
                chinhSachHuy="Hoàn 100% trước 5 ngày; hoàn 50% trước 48 giờ.",
                diemDanhGiaTB=4.9,
                trangThaiBaiDang="Đã duyệt",
                maNguoiDuyet="ND007",
                ngayDuyet="18/09/2026",
                tienIch=["Wi-Fi tốc độ cao", "Ban công view biển / đồi", "Bếp đầy đủ"],
                hinhAnh=["View thung lũng mây", "Phòng ngủ kính", "Hiên gỗ uống trà", "Sân vườn", "Phòng tắm"],
                tenChuNha="Thu Trang",
                xacMinhChuNha=True,
            ),
            BaiDangPhong(
                maPhong="P005",
                maChuNha="ND002",
                tenHomestay="Bãi Sau Studio",
                loaiPhong="Căn hộ",
                khuVuc="Vũng Tàu",
                diaChi="88 Thùy Vân, Phường Thắng Tam, TP. Vũng Tàu",
                moTa="Studio hiện đại cách biển Bãi Sau 2 phút đi bộ, nội thất gỗ sáng, ban công thoáng mát, phù hợp cặp đôi.",
                sucChuaToiDa=2,
                soPhongNgu=1,
                soGiuong=1,
                giaPhongDem=680000,
                chinhSachHuy="Hoàn 100% trước 3 ngày nhận phòng.",
                diemDanhGiaTB=4.6,
                trangThaiBaiDang="Đã duyệt",
                maNguoiDuyet="ND007",
                ngayDuyet="22/09/2026",
                tienIch=["Wi-Fi tốc độ cao", "Điều hòa", "Smart TV", "Ban công view biển / đồi"],
                hinhAnh=["Không gian Studio", "Ban công Bãi Sau", "Khu bếp mini", "Phòng tắm", "Sảnh tòa nhà"],
                tenChuNha="Lan Anh",
                xacMinhChuNha=True,
            ),
            BaiDangPhong(
                maPhong="P006",
                maChuNha="ND002",
                tenHomestay="Căn hộ Rừng Thông",
                loaiPhong="Căn hộ",
                khuVuc="Đà Lạt",
                diaChi="Phường 10, TP. Đà Lạt, Lâm Đồng",
                moTa="Căn hộ yên tĩnh giữa rừng thông, đầy đủ bếp, cho phép thú cưng, cách Hồ Xuân Hương 7 phút chạy xe.",
                sucChuaToiDa=3,
                soPhongNgu=1,
                soGiuong=2,
                giaPhongDem=650000,
                chinhSachHuy="Hoàn 100% trước 3 ngày.",
                diemDanhGiaTB=0.0,
                trangThaiBaiDang="Chờ duyệt",
                tienIch=["Wi-Fi tốc độ cao", "Bếp đầy đủ", "Cho phép thú cưng"],
                hinhAnh=["Ảnh 1 - Ngoại thất", "Ảnh 2 - Phòng ngủ", "Ảnh 3 - Bếp & bàn ăn"],
                tenChuNha="Lan Anh",
                xacMinhChuNha=True,
            ),
            BaiDangPhong(
                maPhong="P007",
                maChuNha="ND003",
                tenHomestay="Biển Sao Villa",
                loaiPhong="Nguyên căn",
                khuVuc="Vũng Tàu",
                diaChi="22 Trần Phú, Phường 1, TP. Vũng Tàu",
                moTa="Villa 4 phòng ngủ sát bờ biển Trần Phú, có hồ bơi tràn bờ và phòng karaoke gia đình.",
                sucChuaToiDa=8,
                soPhongNgu=4,
                soGiuong=5,
                giaPhongDem=3200000,
                chinhSachHuy="Hoàn 100% trước 7 ngày.",
                diemDanhGiaTB=0.0,
                trangThaiBaiDang="Chờ duyệt",
                tienIch=["Wi-Fi tốc độ cao", "Điều hòa", "Hồ bơi riêng", "BBQ sân vườn", "Chỗ đậu xe miễn phí"],
                hinhAnh=["Ảnh 1 - Hồ bơi", "Ảnh 2 - Phòng khách", "Ảnh 3 - View biển"],
                tenChuNha="Hoàng Nam",
                xacMinhChuNha=False,
            ),
            BaiDangPhong(
                maPhong="P008",
                maChuNha="ND002",
                tenHomestay="Nhà Đồi Chè",
                loaiPhong="Nguyên căn",
                khuVuc="Bảo Lộc",
                diaChi="Xã Đambri, TP. Bảo Lộc, Lâm Đồng",
                moTa="Nhà vườn nhỏ giữa đồi chè, yên tĩnh, phù hợp cặp đôi nghỉ cuối tuần.",
                sucChuaToiDa=2,
                soPhongNgu=1,
                soGiuong=1,
                giaPhongDem=500000,
                chinhSachHuy="Hoàn 100% trước 3 ngày.",
                diemDanhGiaTB=0.0,
                trangThaiBaiDang="Bị từ chối",
                maNguoiDuyet="ND007",
                lyDoTuChoi="Ảnh chưa rõ, cần bổ sung thêm ảnh phòng tắm và mặt tiền.",
                ngayDuyet="12/12/2026",
                tienIch=["Wi-Fi tốc độ cao", "Ban công view biển / đồi"],
                hinhAnh=["Ảnh 1", "Ảnh 2", "Ảnh 3"],
                tenChuNha="Lan Anh",
                xacMinhChuNha=True,
            ),
        ]

        self.bookings: List[PhieuDatPhong] = [
            PhieuDatPhong(
                maDatPhong="DP0112",
                maKhachThue="ND001",
                maPhong="P001",
                ngayLap="20/12/2026 09:15",
                ngayNhanPhong="26/12/2026",
                gioNhanPhong="14:00",
                ngayTraPhong="28/12/2026",
                soDemLuuTru=2,
                soLuongKhach=4,
                tongTien=4300000,
                hoaHongNenTang=430000,
                soTienThucNhan=3870000,
                trangThaiPhieu="Chờ chủ nhà duyệt",
                yeuCauDacBiet="Gia đình có trẻ nhỏ, xin chuẩn bị thêm 1 bộ khăn tắm.",
                hanDuyetPhieu="21/12/2026 09:15",
                tenHomestay="Biển Xanh Villa",
                khuVuc="Vũng Tàu",
                tenKhachThue="Nguyễn Văn An",
                sdtKhachThue="0901234567",
                tenChuNha="Lan Anh",
            ),
            PhieuDatPhong(
                maDatPhong="DP0115",
                maKhachThue="ND004",
                maPhong="P002",
                ngayLap="21/12/2026 14:30",
                ngayNhanPhong="29/12/2026",
                gioNhanPhong="15:00",
                ngayTraPhong="31/12/2026",
                soDemLuuTru=2,
                soLuongKhach=3,
                tongTien=1700000,
                hoaHongNenTang=170000,
                soTienThucNhan=1530000,
                trangThaiPhieu="Chờ chủ nhà duyệt",
                yeuCauDacBiet="Check-in muộn khoảng 17h.",
                hanDuyetPhieu="22/12/2026 14:30",
                tenHomestay="Nhà Gỗ Sương Mai",
                khuVuc="Đà Lạt",
                tenKhachThue="Trần Thu Hà",
                sdtKhachThue="0934567890",
                tenChuNha="Lan Anh",
            ),
            PhieuDatPhong(
                maDatPhong="DP0108",
                maKhachThue="ND001",
                maPhong="P005",
                ngayLap="15/12/2026 10:00",
                ngayNhanPhong="24/12/2026",
                gioNhanPhong="14:00",
                ngayTraPhong="25/12/2026",
                soDemLuuTru=1,
                soLuongKhach=2,
                tongTien=680000,
                hoaHongNenTang=68000,
                soTienThucNhan=612000,
                trangThaiPhieu="Đã xác nhận",
                yeuCauDacBiet="Không có.",
                tenHomestay="Bãi Sau Studio",
                khuVuc="Vũng Tàu",
                tenKhachThue="Nguyễn Văn An",
                sdtKhachThue="0901234567",
                tenChuNha="Lan Anh",
            ),
            PhieuDatPhong(
                maDatPhong="DP0096",
                maKhachThue="ND001",
                maPhong="P001",
                ngayLap="01/11/2026 08:20",
                ngayNhanPhong="06/11/2026",
                gioNhanPhong="14:00",
                ngayTraPhong="08/11/2026",
                soDemLuuTru=2,
                soLuongKhach=5,
                tongTien=4300000,
                hoaHongNenTang=430000,
                soTienThucNhan=3870000,
                trangThaiPhieu="Hoàn tất",
                tenHomestay="Biển Xanh Villa",
                khuVuc="Vũng Tàu",
                tenKhachThue="Nguyễn Văn An",
                sdtKhachThue="0901234567",
                tenChuNha="Lan Anh",
                daDanhGia=False,
            ),
            PhieuDatPhong(
                maDatPhong="DP0089",
                maKhachThue="ND001",
                maPhong="P003",
                ngayLap="10/10/2026 16:40",
                ngayNhanPhong="18/10/2026",
                gioNhanPhong="14:00",
                ngayTraPhong="20/10/2026",
                soDemLuuTru=2,
                soLuongKhach=2,
                tongTien=1440000,
                hoaHongNenTang=144000,
                soTienThucNhan=1296000,
                trangThaiPhieu="Hoàn tất",
                tenHomestay="Phố Cổ Loft",
                khuVuc="Hội An",
                tenKhachThue="Nguyễn Văn An",
                sdtKhachThue="0901234567",
                tenChuNha="Thu Trang",
                daDanhGia=True,
            ),
            PhieuDatPhong(
                maDatPhong="DP0072",
                maKhachThue="ND001",
                maPhong="P002",
                ngayLap="02/09/2026 11:00",
                ngayNhanPhong="12/09/2026",
                gioNhanPhong="14:00",
                ngayTraPhong="14/09/2026",
                soDemLuuTru=2,
                soLuongKhach=3,
                tongTien=1700000,
                hoaHongNenTang=0,
                soTienThucNhan=0,
                trangThaiPhieu="Đã hủy",
                lyDoTuChoiHuy="Thay đổi lịch trình công tác (hủy trước 5 ngày — hoàn 100%).",
                tenHomestay="Nhà Gỗ Sương Mai",
                khuVuc="Đà Lạt",
                tenKhachThue="Nguyễn Văn An",
                sdtKhachThue="0901234567",
                tenChuNha="Lan Anh",
            ),
        ]

        self.reviews: List[DanhGia] = [
            DanhGia(
                maDanhGia="DG001",
                maDatPhong="DP0089",
                maPhong="P003",
                tenKhachThue="Nguyễn Văn An",
                soSao=5,
                nhanXet="Phòng rất sạch sẽ, đúng như hình, chủ nhà hỗ trợ nhận phòng sớm cực kỳ nhiệt tình!",
                ngayDanhGia="21/10/2026",
            ),
            DanhGia(
                maDanhGia="DG002",
                maDatPhong="DP0060",
                maPhong="P001",
                tenKhachThue="Trần Thu Hà",
                soSao=5,
                nhanXet="Villa rộng, hồ bơi sạch và view biển Bãi Dứa tuyệt đẹp. Gia đình mình rất hài lòng.",
                ngayDanhGia="15/10/2026",
            ),
            DanhGia(
                maDanhGia="DG003",
                maDatPhong="DP0054",
                maPhong="P001",
                tenKhachThue="Lê Minh Quân",
                soSao=4,
                nhanXet="Không gian thoáng mát, đầy đủ dụng cụ BBQ. Điểm trừ nhỏ là đường vào hơi dốc nhẹ.",
                ngayDanhGia="02/10/2026",
            ),
            DanhGia(
                maDanhGia="DG004",
                maDatPhong="DP0051",
                maPhong="P002",
                tenKhachThue="Trần Thu Hà",
                soSao=5,
                nhanXet="Nhà gỗ siêu chill giữa rừng thông, sáng dậy nghe chim hót cực thích.",
                ngayDanhGia="28/09/2026",
            ),
        ]

        self.disputes: List[DonKhieuNai] = [
            DonKhieuNai(
                maKhieuNai="KN0021",
                maDatPhong="DP0096",
                maNguoiGui="ND001",
                benKhieuNai="Khách thuê",
                ngayGui="08/11/2026",
                loaiKhieuNai="Phòng sai mô tả",
                noiDung="Phòng không có hồ bơi nước ấm như mô tả, điều hòa phòng ngủ tầng 2 hoạt động yếu.",
                trangThaiXuLy="Chờ xử lý",
                bangChungBenKhieuNai="Ảnh 1, Ảnh 2",
                giaiTrinhBenBiKhieuNai=None,
                tenHomestay="Biển Xanh Villa",
                tenKhachThue="Nguyễn Văn An",
                tenChuNha="Lan Anh",
                tongTienTamGiu=4300000,
            ),
            DonKhieuNai(
                maKhieuNai="KN0024",
                maDatPhong="DP0110",
                maNguoiGui="ND004",
                benKhieuNai="Khách thuê",
                ngayGui="17/12/2026",
                loaiKhieuNai="Phòng sai mô tả",
                noiDung="Phòng không có lò sưởi như mô tả, khách phải tự mua thêm chăn giữ ấm.",
                trangThaiXuLy="Chờ giải trình",
                bangChungBenKhieuNai="Ảnh 1, Ảnh 2",
                giaiTrinhBenBiKhieuNai=None,
                hanGiaiTrinh="24/12/2026",
                tenHomestay="Nhà Gỗ Sương Mai",
                tenKhachThue="Trần Thu Hà",
                tenChuNha="Lan Anh",
                tongTienTamGiu=1700000,
            ),
            DonKhieuNai(
                maKhieuNai="KN0016",
                maDatPhong="DP0075",
                maNguoiGui="ND005",
                benKhieuNai="Chủ nhà",
                ngayGui="02/12/2026",
                loaiKhieuNai="Hư hại tài sản",
                noiDung="Ghế sofa phòng khách bị rách sau khi khách trả phòng, khách cho rằng đồ hỏng từ trước.",
                trangThaiXuLy="Đã xử lý",
                maNguoiXuLy="ND007",
                bangChungBenKhieuNai="Ảnh 1, Ảnh 2",
                giaiTrinhBenBiKhieuNai="Hư hại xảy ra trong thời gian khách lưu trú, có ảnh kiểm phòng trước check-in.",
                ngayXuLy="05/12/2026",
                tenHomestay="Biển Sao Villa",
                tenKhachThue="Lê Minh Quân",
                tenChuNha="Hoàng Nam",
                tongTienTamGiu=3200000,
                quyetDinh="Hoàn một phần",
                soTienHoanKhach=2000000,
                soTienChuyenChuNha=1200000,
                lyDoQuyetDinh="Hư hại có thật nhưng chi phí sửa chữa thấp hơn mức đề nghị.",
                soBienBan="BB0016",
            ),
        ]

        # Calendar data for December 2026 (M09)
        self.calendar: Dict[str, List[LichPhong]] = {}
        self._init_calendar()

    def _init_calendar(self) -> None:
        base_prices = {"P001": 2150000, "P002": 850000, "P005": 680000}
        start = date(2026, 12, 1)
        for ma_phong, base_price in base_prices.items():
            days: List[LichPhong] = []
            for d in range(31):
                cur = start + timedelta(days=d)
                day_num = cur.day
                # Weekend surcharge
                price = int(base_price * 1.15) if cur.weekday() >= 5 else base_price
                if day_num in (5, 6, 12, 13, 24, 25):
                    status = "Kín"
                elif day_num in (26, 27, 29, 30):
                    status = "Chờ"
                elif day_num in (15, 16):
                    status = "Khóa"
                else:
                    status = "Trống"
                days.append(
                    LichPhong(
                        maPhong=ma_phong,
                        ngay=cur.strftime("%Y-%m-%d"),
                        trangThaiLich=status,
                        giaTheoNgay=price,
                    )
                )
            self.calendar[ma_phong] = days

    # ---- Query helpers ----
    def get_listing(self, ma_phong: str) -> Optional[BaiDangPhong]:
        return next((p for p in self.listings if p.maPhong == ma_phong), None)

    def get_booking(self, ma_dat_phong: str) -> Optional[PhieuDatPhong]:
        return next((b for b in self.bookings if b.maDatPhong == ma_dat_phong), None)

    def get_dispute(self, ma_khieu_nai: str) -> Optional[DonKhieuNai]:
        return next((d for d in self.disputes if d.maKhieuNai == ma_khieu_nai), None)

    def get_user(self, ma_nd: str) -> Optional[NguoiDung]:
        return next((u for u in self.users if u.maNguoiDung == ma_nd), None)

    def get_reviews_for_listing(self, ma_phong: str) -> List[DanhGia]:
        return [r for r in self.reviews if r.maPhong == ma_phong]


store = MockStore()
