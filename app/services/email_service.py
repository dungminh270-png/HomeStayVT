"""Email service — gửi email qua SMTP hoặc ghi log khi chưa cấu hình."""

import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from pathlib import Path


def _get_smtp_config() -> dict:
    return {
        "host": os.getenv("SMTP_HOST", ""),
        "port": int(os.getenv("SMTP_PORT", "587")),
        "username": os.getenv("SMTP_USERNAME", ""),
        "password": os.getenv("SMTP_PASSWORD", ""),
        "from_addr": os.getenv("SMTP_FROM", "noreply@vungtauhomestay.vn"),
        "use_tls": os.getenv("SMTP_USE_TLS", "true").lower() == "true",
    }


def _is_smtp_configured() -> bool:
    cfg = _get_smtp_config()
    return bool(cfg["host"] and cfg["username"] and cfg["password"])


def _save_to_outbox(to_email: str, subject: str, body_html: str) -> str:
    """Ghi email vào thư mục outbox khi chưa cấu hình SMTP."""
    outbox_dir = Path(__file__).resolve().parent.parent / "outbox"
    outbox_dir.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_email = to_email.replace("@", "_at_").replace(".", "_")
    filename = f"{timestamp}_{safe_email}.html"
    filepath = outbox_dir / filename

    content = f"""<!--
To: {to_email}
Subject: {subject}
Date: {datetime.now().isoformat()}
Mode: EMAIL GIẢ LẬP (chưa cấu hình SMTP)
-->
{body_html}
"""
    filepath.write_text(content, encoding="utf-8")
    return str(filepath)


class EmailResult:
    def __init__(self, success: bool, message: str, is_simulated: bool = False):
        self.success = success
        self.message = message
        self.is_simulated = is_simulated


def send_email(to_email: str, subject: str, body_html: str) -> EmailResult:
    """Gửi email qua SMTP hoặc ghi log nếu chưa cấu hình."""
    cfg = _get_smtp_config()
    print(f"[EMAIL DEBUG] host='{cfg['host']}' user='{cfg['username']}' configured={_is_smtp_configured()}")

    if not _is_smtp_configured():
        filepath = _save_to_outbox(to_email, subject, body_html)
        return EmailResult(
            success=True,
            message=f"Email giả lập đã ghi vào {filepath}",
            is_simulated=True,
        )

    cfg = _get_smtp_config()
    try:
        msg = MIMEMultipart("alternative")
        msg["From"] = cfg["from_addr"]
        msg["To"] = to_email
        msg["Subject"] = subject
        msg.attach(MIMEText(body_html, "html", "utf-8"))

        if cfg["use_tls"]:
            server = smtplib.SMTP(cfg["host"], cfg["port"])
            server.starttls()
        else:
            server = smtplib.SMTP(cfg["host"], cfg["port"])

        server.login(cfg["username"], cfg["password"])
        server.sendmail(cfg["from_addr"], to_email, msg.as_string())
        server.quit()

        return EmailResult(success=True, message="Đã gửi email thành công.")
    except Exception as e:
        # Ghi log fallback
        _save_to_outbox(to_email, subject, body_html)
        return EmailResult(
            success=False,
            message=f"Gửi email thất bại: {str(e)}. Đã ghi vào outbox.",
            is_simulated=True,
        )


# ============================================================
# Email templates cho duyệt hồ sơ Chủ nhà
# ============================================================

def send_host_approved_email(ho_ten: str, email: str) -> EmailResult:
    subject = "Hồ sơ đăng ký Chủ nhà đã được duyệt"
    body = f"""
    <div style="font-family:'Be Vietnam Pro',Arial,sans-serif; max-width:600px; margin:0 auto; padding:24px;">
        <div style="text-align:center; margin-bottom:24px;">
            <h1 style="color:#0F766E; font-size:20px; margin:0;">HomeStay VT</h1>
        </div>
        <h2 style="color:#1E293B; font-size:18px;">Xin chào {ho_ten},</h2>
        <p style="color:#334155; line-height:1.6;">
            Chúng tôi vui mừng thông báo <strong>hồ sơ đăng ký Chủ nhà</strong> của bạn
            trên nền tảng <strong>HomeStay VT</strong> đã được <strong style="color:#0F766E;">duyệt thành công</strong>.
        </p>
        <p style="color:#334155; line-height:1.6;">
            Tài khoản Chủ nhà của bạn đã được kích hoạt. Bạn có thể đăng nhập ngay để:
        </p>
        <ul style="color:#334155; line-height:1.8;">
            <li>Đăng bài cho thuê homestay</li>
            <li>Quản lý lịch phòng và giá</li>
            <li>Nhận yêu cầu đặt phòng từ khách</li>
            <li>Theo dõi doanh thu</li>
        </ul>
        <div style="text-align:center; margin:24px 0;">
            <a href="http://localhost:8000/login"
               style="background:#0F766E; color:#fff; padding:12px 32px; border-radius:8px;
                      text-decoration:none; font-weight:600; display:inline-block;">
                Đăng nhập ngay
            </a>
        </div>
        <p style="color:#94A3B8; font-size:13px; margin-top:24px;">
            Nếu bạn có thắc mắc, vui lòng liên hệ hotro@vungtauhomestay.vn
        </p>
        <hr style="border:none; border-top:1px solid #E2E8F0; margin:24px 0;">
        <p style="color:#94A3B8; font-size:12px; text-align:center;">
            © HomeStay VT — Nền tảng đặt homestay trực tiếp từ chủ nhà đã xác minh.
        </p>
    </div>
    """
    return send_email(email, subject, body)


def send_host_rejected_email(ho_ten: str, email: str, ly_do: str) -> EmailResult:
    subject = "Hồ sơ đăng ký Chủ nhà chưa được duyệt"
    body = f"""
    <div style="font-family:'Be Vietnam Pro',Arial,sans-serif; max-width:600px; margin:0 auto; padding:24px;">
        <div style="text-align:center; margin-bottom:24px;">
            <h1 style="color:#0F766E; font-size:20px; margin:0;">HomeStay VT</h1>
        </div>
        <h2 style="color:#1E293B; font-size:18px;">Xin chào {ho_ten},</h2>
        <p style="color:#334155; line-height:1.6;">
            Cảm ơn bạn đã đăng ký trở thành Chủ nhà trên <strong>HomeStay VT</strong>.
            Sau khi xem xét, hồ sơ của bạn <strong style="color:#DC2626;">chưa được duyệt</strong> vì lý do sau:
        </p>
        <div style="background:#FEF2F2; border:1px solid #FECACA; border-radius:8px; padding:16px; margin:16px 0;">
            <p style="color:#991B1B; margin:0; font-weight:600;">Lý do:</p>
            <p style="color:#991B1B; margin:8px 0 0;">{ly_do}</p>
        </div>
        <p style="color:#334155; line-height:1.6;">
            Bạn có thể bổ sung hồ sơ và đăng ký lại tại:
        </p>
        <div style="text-align:center; margin:24px 0;">
            <a href="http://localhost:8000/register/host"
               style="background:#0F766E; color:#fff; padding:12px 32px; border-radius:8px;
                      text-decoration:none; font-weight:600; display:inline-block;">
                Đăng ký lại
            </a>
        </div>
        <p style="color:#94A3B8; font-size:13px; margin-top:24px;">
            Nếu bạn cần hỗ trợ, vui lòng liên hệ hotro@vungtauhomestay.vn
        </p>
        <hr style="border:none; border-top:1px solid #E2E8F0; margin:24px 0;">
        <p style="color:#94A3B8; font-size:12px; text-align:center;">
            © HomeStay VT — Nền tảng đặt homestay trực tiếp từ chủ nhà đã xác minh.
        </p>
    </div>
    """
    return send_email(email, subject, body)