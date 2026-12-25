"""Admin routes — dashboard, moderation, accounts, disputes, stats."""

from urllib.parse import quote
from datetime import datetime, timedelta
from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from app.deps import render, require_role, _LoginRequired, login_redirect
from app.repositories import listing_repo, user_repo, dispute_repo, booking_repo
from app.services import booking_service

router = APIRouter(prefix="/admin")


def _admin(request: Request) -> dict:
    try:
        return require_role(request, "Quản trị viên")
    except _LoginRequired:
        raise


# ---- M15: Dashboard ----

@router.get("", response_class=HTMLResponse)
def admin_dashboard(request: Request):
    try:
        user = _admin(request)
    except _LoginRequired:
        return login_redirect()

    pending_listings = listing_repo.get_by_status("Chờ duyệt")
    pending_hosts = user_repo.get_users_filtered(trang_thai="Chờ xác minh")
    open_disputes = [d for d in (dispute_repo.get_by_status("Chờ xử lý") +
                                  dispute_repo.get_by_status("Chờ giải trình"))]

    return render(
        request,
        "admin/dashboard.html",
        title="Trang chủ Quản trị viên",
        active_nav="admin_home",
        pending_listings=pending_listings,
        pending_hosts=pending_hosts,
        open_disputes=open_disputes,
        counts={
            "pending_listings": len(pending_listings),
            "pending_hosts": len(pending_hosts),
            "open_disputes": len(open_disputes),
        },
    )


# ---- M11/M11b/M11c: Moderation ----

@router.get("/moderation", response_class=HTMLResponse)
def admin_moderation(request: Request, tab: str = "pending", selected: str = ""):
    try:
        _admin(request)
    except _LoginRequired:
        return login_redirect()

    tab_map = {"pending": "Chờ duyệt", "approved": "Đã duyệt", "rejected": "Bị từ chối"}
    status = tab_map.get(tab, "Chờ duyệt")

    all_counts = listing_repo.count_by_status()
    current = listing_repo.get_by_status(status)
    active = next((p for p in current if p["maPhong"] == selected),
                  current[0] if current else None)

    return render(
        request,
        "admin/moderation.html",
        title="Kiểm duyệt bài đăng",
        active_nav="admin_moderation",
        tab=tab,
        listings=current,
        active=active,
        counts={
            "pending": all_counts.get("Chờ duyệt", 0),
            "approved": all_counts.get("Đã duyệt", 0),
            "rejected": all_counts.get("Bị từ chối", 0),
        },
    )


@router.post("/moderation/{ma_phong}/decide")
def admin_moderation_decide(request: Request, ma_phong: str,
                            decision: str = Form(...), ly_do: str = Form("")):
    try:
        user = _admin(request)
    except _LoginRequired:
        return login_redirect()

    if decision == "approve":
        listing_repo.update_status(ma_phong, "Đã duyệt", nguoi_duyet=user["maNguoiDung"])
        return RedirectResponse(
            url=f"/admin/moderation?tab=approved&selected={ma_phong}&msg={quote('Đã duyệt bài đăng')}",
            status_code=303,
        )
    else:
        listing_repo.update_status(
            ma_phong, "Bị từ chối",
            nguoi_duyet=user["maNguoiDung"],
            ly_do=ly_do or "Thông tin hoặc hình ảnh chưa đạt yêu cầu.",
        )
        return RedirectResponse(
            url=f"/admin/moderation?tab=rejected&selected={ma_phong}&msg={quote('Đã từ chối bài đăng')}",
            status_code=303,
        )


# ---- M12: Accounts ----

@router.get("/accounts", response_class=HTMLResponse)
def admin_accounts(request: Request, filter: str = "all", q: str = ""):
    try:
        _admin(request)
    except _LoginRequired:
        return login_redirect()

    vai_tro = ""
    trang_thai = ""
    if filter == "guest":
        vai_tro = "Khách thuê"
    elif filter == "host":
        vai_tro = "Chủ nhà"
    elif filter == "pending":
        trang_thai = "Chờ xác minh"
    elif filter == "locked":
        trang_thai = "Đã khóa"

    users = user_repo.get_users_filtered(vai_tro=vai_tro, trang_thai=trang_thai, q=q)
    status_counts = user_repo.count_by_status()

    return render(
        request,
        "admin/accounts.html",
        title="Quản lý tài khoản",
        active_nav="admin_accounts",
        users=users,
        current_filter=filter,
        q=q,
        counts={
            "all": status_counts.get("all", 0),
            "pending": status_counts.get("Chờ xác minh", 0),
            "locked": status_counts.get("Đã khóa", 0),
        },
    )


@router.post("/accounts/{ma_nd}/action")
def admin_account_action(request: Request, ma_nd: str,
                         action: str = Form(...), ly_do: str = Form("")):
    try:
        _admin(request)
    except _LoginRequired:
        return login_redirect()

    user = user_repo.find_by_id(ma_nd)
    if not user:
        return RedirectResponse(url="/admin/accounts", status_code=303)

    from app.services.email_service import send_host_approved_email, send_host_rejected_email

    if action == "verify":
        # Kiểm tra đã xử lý chưa
        from app.database import fetch_one
        host_info = fetch_one("SELECT trangThaiXacMinh FROM CHUNHA WHERE maNguoiDung = ?", (ma_nd,))
        if host_info and host_info["trangThaiXacMinh"] == "Đã xác minh":
            return RedirectResponse(
                url=f"/admin/accounts?msg={quote('Hồ sơ này đã được duyệt trước đó')}", status_code=303
            )

        user_repo.update_status(ma_nd, "Hoạt động")
        user_repo.update_host_verification(ma_nd, "Đã xác minh")

        email_result = send_host_approved_email(user["hoTen"], user["email"])
        if email_result.is_simulated:
            msg = f"Đã duyệt hồ sơ Chủ nhà {user['hoTen']}. Email giả lập đã ghi vào outbox."
        elif email_result.success:
            msg = f"Đã duyệt hồ sơ Chủ nhà {user['hoTen']} và gửi email thông báo."
        else:
            msg = f"Đã duyệt hồ sơ Chủ nhà {user['hoTen']}. ⚠️ Email chưa gửi được: {email_result.message}"

    elif action == "reject_host":
        if not ly_do or not ly_do.strip():
            return RedirectResponse(
                url=f"/admin/accounts?filter=pending&msg={quote('Vui lòng nhập lý do không duyệt')}", status_code=303
            )

        # Kiểm tra đã xử lý chưa
        from app.database import fetch_one
        host_info = fetch_one("SELECT trangThaiXacMinh FROM CHUNHA WHERE maNguoiDung = ?", (ma_nd,))
        if host_info and host_info["trangThaiXacMinh"] == "Bị từ chối xác minh":
            return RedirectResponse(
                url=f"/admin/accounts?msg={quote('Hồ sơ này đã bị từ chối trước đó')}", status_code=303
            )

        user_repo.update_status(ma_nd, "Đã khóa")
        user_repo.update_host_verification(ma_nd, "Bị từ chối xác minh")

        email_result = send_host_rejected_email(user["hoTen"], user["email"], ly_do.strip())
        if email_result.is_simulated:
            msg = f"Đã không duyệt hồ sơ {user['hoTen']}. Email giả lập đã ghi vào outbox."
        elif email_result.success:
            msg = f"Đã không duyệt hồ sơ {user['hoTen']} và gửi email thông báo."
        else:
            msg = f"Đã không duyệt hồ sơ {user['hoTen']}. ⚠️ Email chưa gửi được: {email_result.message}"

    elif action == "lock":
        user_repo.update_status(ma_nd, "Đã khóa")
        msg = f"Đã khóa tài khoản {user['hoTen']}"
    elif action == "unlock":
        user_repo.update_status(ma_nd, "Hoạt động")
        msg = f"Đã mở khóa tài khoản {user['hoTen']}"
    else:
        msg = "Đã cập nhật"

    return RedirectResponse(url=f"/admin/accounts?msg={quote(msg)}", status_code=303)


# ---- M06/M06b/M06c: Disputes ----

@router.get("/disputes", response_class=HTMLResponse)
def admin_disputes(request: Request, tab: str = "pending", selected: str = ""):
    try:
        _admin(request)
    except _LoginRequired:
        return login_redirect()

    tab_map = {"pending": "Chờ xử lý", "waiting": "Chờ giải trình", "resolved": "Đã xử lý"}
    status = tab_map.get(tab, "Chờ xử lý")

    all_counts = dispute_repo.count_by_status()
    current = dispute_repo.get_by_status(status)
    active = next((d for d in current if d["maKhieuNai"] == selected),
                  current[0] if current else None)

    return render(
        request,
        "admin/disputes.html",
        title="Xử lý tranh chấp",
        active_nav="admin_disputes",
        tab=tab,
        disputes=current,
        active=active,
        counts={
            "pending": all_counts.get("Chờ xử lý", 0),
            "waiting": all_counts.get("Chờ giải trình", 0),
            "resolved": all_counts.get("Đã xử lý", 0),
        },
    )


@router.post("/disputes/{ma_kn}/request-explain")
def admin_dispute_request_explain(request: Request, ma_kn: str):
    try:
        _admin(request)
    except _LoginRequired:
        return login_redirect()

    han = (datetime.now() + timedelta(hours=48)).strftime("%Y-%m-%d %H:%M:%S")
    dispute_repo.update_status(ma_kn, "Chờ giải trình", han_giai_trinh=han)

    return RedirectResponse(
        url=f"/admin/disputes?tab=waiting&selected={ma_kn}&msg={quote('Đã gửi yêu cầu giải trình cho Chủ nhà')}",
        status_code=303,
    )


@router.post("/disputes/{ma_kn}/resolve")
def admin_dispute_resolve(request: Request, ma_kn: str,
                          quyet_dinh: str = Form("Hoàn toàn bộ"),
                          so_tien_hoan: int = Form(0),
                          ly_do: str = Form("")):
    try:
        user = _admin(request)
    except _LoginRequired:
        return login_redirect()

    try:
        booking_service.resolve_dispute(
            ma_kn, user["maNguoiDung"], quyet_dinh,
            float(so_tien_hoan), ly_do or "Quyết định theo bằng chứng hai bên cung cấp.",
        )
        return RedirectResponse(
            url=f"/admin/disputes?tab=resolved&selected={ma_kn}&msg={quote('Đã lập biên bản xử lý tranh chấp ' + ma_kn)}",
            status_code=303,
        )
    except booking_service.BookingError as e:
        return RedirectResponse(
            url=f"/admin/disputes?tab=pending&msg={quote(str(e))}",
            status_code=303,
        )


# ---- M13: Stats ----

@router.get("/stats", response_class=HTMLResponse)
def admin_stats(request: Request):
    try:
        _admin(request)
    except _LoginRequired:
        return login_redirect()

    from app.database import fetch_all

    regions = fetch_all(
        """SELECT
             b.khuVuc,
             COUNT(p.maDatPhong) as bookings,
             COALESCE(SUM(p.tongTien), 0) as gross,
             COALESCE(SUM(p.hoaHongNenTang), 0) as commission,
             SUM(CASE WHEN p.trangThaiPhieu = N'Đã hủy' THEN 1 ELSE 0 END) as cancels,
             (SELECT COUNT(*) FROM DONKHIEUNAI dk
              JOIN PHIEUDATPHONG pp ON dk.maDatPhong = pp.maDatPhong
              JOIN BAIDANGPHONG bb ON pp.maPhong = bb.maPhong
              WHERE bb.khuVuc = b.khuVuc) as disputes
           FROM BAIDANGPHONG b
           LEFT JOIN PHIEUDATPHONG p ON b.maPhong = p.maPhong
           WHERE b.trangThaiBaiDang = N'Đã duyệt'
           GROUP BY b.khuVuc
           ORDER BY commission DESC"""
    )

    total_bookings = sum(int(r.get("bookings", 0)) for r in regions)
    total_gross = sum(float(r.get("gross", 0)) for r in regions)
    total_commission = sum(float(r.get("commission", 0)) for r in regions)
    total_cancels = sum(int(r.get("cancels", 0)) for r in regions)
    total_disputes = sum(int(r.get("disputes", 0)) for r in regions)

    max_comm = max((float(r.get("commission", 0)) for r in regions), default=1)
    for r in regions:
        r["pct"] = int(float(r.get("commission", 0)) / max_comm * 100) if max_comm > 0 else 0
        r["cancel_dispute"] = f"{r.get('cancels', 0)} / {r.get('disputes', 0)}"

    return render(
        request,
        "admin/stats.html",
        title="Thống kê doanh thu và hoa hồng",
        active_nav="admin_stats",
        regions=regions,
        totals={
            "bookings": total_bookings,
            "gross": total_gross,
            "commission": total_commission,
            "cancels": total_cancels,
            "disputes": total_disputes,
        },
    )