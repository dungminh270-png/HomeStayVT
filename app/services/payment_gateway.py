"""Simulated payment gateway — KHÔNG xử lý tiền thật."""

from datetime import datetime
import random


class PaymentResult:
    def __init__(self, success: bool, ma_giao_dich: str, ma_xac_nhan: str = "",
                 error: str = ""):
        self.success = success
        self.ma_giao_dich = ma_giao_dich
        self.ma_xac_nhan = ma_xac_nhan
        self.error = error


def process_payment(ma_dat_phong: str, so_tien: float, phuong_thuc: str,
                    card_number: str = "", card_name: str = "",
                    card_expiry: str = "", card_cvv: str = "") -> PaymentResult:
    """Mô phỏng gửi sang cổng thanh toán.

    KHÔNG lưu số thẻ/CVV vào database hoặc log.
    """
    now = datetime.now()
    ma_gd = f"GD{now.strftime('%Y%m%d%H%M%S')}{random.randint(10,99)}"
    ma_xn = f"XN{random.randint(100000, 999999)}"

    # Giả lập: thẻ bắt đầu bằng "0000" sẽ bị từ chối (để test)
    if phuong_thuc == "Thẻ tín dụng / ghi nợ" and card_number.startswith("0000"):
        return PaymentResult(
            success=False,
            ma_giao_dich=ma_gd,
            error="Giao dịch bị từ chối bởi ngân hàng phát hành thẻ.",
        )

    # Mô phỏng thành công
    return PaymentResult(
        success=True,
        ma_giao_dich=ma_gd,
        ma_xac_nhan=ma_xn,
    )


# Thông tin QR giả lập
BANK_INFO = {
    "ten_ngan_hang": "Vietcombank",
    "so_tai_khoan": "1234567890123",
    "chu_tai_khoan": "HOMESTAY VT",
    "chi_nhanh": "TP. Vũng Tàu",
}

MOMO_INFO = {
    "so_dien_thoai": "0909 000 111",
    "ten_tai_khoan": "HOMESTAY VT",
}

def process_refund(ma_dat_phong: str, so_tien: float) -> PaymentResult:
    """Mô phỏng hoàn tiền qua cổng thanh toán."""
    now = datetime.now()
    ma_gd = f"RF{now.strftime('%Y%m%d%H%M%S')}{random.randint(10,99)}"
    ma_xn = f"RX{random.randint(100000, 999999)}"

    # Giả lập: luôn thành công (tỷ lệ thất bại 0% để demo)
    return PaymentResult(
        success=True,
        ma_giao_dich=ma_gd,
        ma_xac_nhan=ma_xn,
    )