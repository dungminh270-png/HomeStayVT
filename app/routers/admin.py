"""Admin routes (M15, M11/M11b/M11c, M12, M06/M06b/M06c, M13)."""

from urllib.parse import quote
from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from app.deps import render
from app.repositories.store import store

router = APIRouter(prefix="/admin")


@router.get("", response_class=HTMLResponse)
def admin_dashboard(request: Request):
    pending_listings = [p for p in store.listings if p.trangThaiBaiDang == "Chờ duyệt"]
    pending_hosts = [u for u in store.users if u.trangThaiTK == "Chờ xác minh"]
    open_disputes = [d for d in store.disputes if d.trangThaiXuLy != "Đã xử lý"]

    return render(
        request,
        "admin/dashboard.html",
        title="Trang chủ Quản trị viên",
        active_nav="admin_home",
        force_role="admin",
        pending_listings=pending_listings,
        pending_hosts=pending_hosts,
        open_disputes=open_disputes,
        counts={
            "pending_listings": len(pending_listings),
            "pending_hosts": len(pending_hosts),
            "open_disputes": len(open_disputes),
            "total_users": len(store.users),
        },
    )


@router.get("/moderation", response_class=HTMLResponse)
def admin_moderation(request: Request, tab: str = "pending", selected: str = ""):
    groups = {
        "pending": [p for p in store.listings if p.trangThaiBaiDang == "Chờ duyệt"],
        "approved": [p for p in store.listings if p.trangThaiBaiDang == "Đã duyệt"],
        "rejected": [p for p in store.listings if p.trangThaiBaiDang == "Bị từ chối"],
    }
    current = groups.get(tab, groups["pending"])
    active = next((p for p in current if p.maPhong == selected), current[0] if current else None)

    return render(
        request,
        "admin/moderation.html",
        title="Kiểm duyệt bài đăng",
        active_nav="admin_moderation",
        force_role="admin",
        tab=tab,
        listings=current,
        active=active,
        counts={k: len(v) for k, v in groups.items()},
    )


@router.post("/moderation/{ma_phong}/decide")
def admin_moderation_decide(
    ma_phong: str,
    decision: str = Form(...),
    ly_do: str = Form(""),
):
    listing = store.get_listing(ma_phong)
    if listing:
        listing.maNguoiDuyet = "ND007"
        listing.ngayDuyet = "22/12/2026"
        if decision == "approve":
            listing.trangThaiBaiDang = "Đã duyệt"
            listing.lyDoTuChoi = None
            return RedirectResponse(
                url=f"/admin/moderation?tab=approved&selected={ma_phong}&msg={quote('Đã duyệt bài đăng ' + listing.tenHomestay)}",
                status_code=303,
            )
        else:
            listing.trangThaiBaiDang = "Bị từ chối"
            listing.lyDoTuChoi = ly_do or "Thông tin hoặc hình ảnh chưa đạt yêu cầu."
            return RedirectResponse(
                url=f"/admin/moderation?tab=rejected&selected={ma_phong}&msg={quote('Đã từ chối bài đăng ' + listing.tenHomestay)}",
                status_code=303,
            )
    return RedirectResponse(url="/admin/moderation", status_code=303)


@router.get("/accounts", response_class=HTMLResponse)
def admin_accounts(request: Request, filter: str = "all", q: str = ""):
    users = list(store.users)
    if filter == "guest":
        users = [u for u in users if u.vaiTro == "Khách thuê"]
    elif filter == "host":
        users = [u for u in users if u.vaiTro == "Chủ nhà"]
    elif filter == "pending":
        users = [u for u in users if u.trangThaiTK == "Chờ xác minh"]
    elif filter == "locked":
        users = [u for u in users if u.trangThaiTK == "Đã khóa"]

    if q:
        ql = q.lower()
        users = [u for u in users if ql in u.hoTen.lower() or ql in u.email.lower()]

    counts = {
        "all": len(store.users),
        "pending": sum(1 for u in store.users if u.trangThaiTK == "Chờ xác minh"),
        "locked": sum(1 for u in store.users if u.trangThaiTK == "Đã khóa"),
    }

    return render(
        request,
        "admin/accounts.html",
        title="Quản lý tài khoản",
        active_nav="admin_accounts",
        force_role="admin",
        users=users,
        current_filter=filter,
        q=q,
        counts=counts,
    )


@router.post("/accounts/{ma_nd}/action")
def admin_account_action(ma_nd: str, action: str = Form(...)):
    user = store.get_user(ma_nd)
    if user:
        if action == "verify":
            user.trangThaiTK = "Hoạt động"
            msg = f"Đã xác minh tài khoản Chủ nhà {user.hoTen}"
        elif action == "lock":
            user.trangThaiTK = "Đã khóa"
            msg = f"Đã khóa tài khoản {user.hoTen}"
        elif action == "unlock":
            user.trangThaiTK = "Hoạt động"
            msg = f"Đã mở khóa tài khoản {user.hoTen}"
        else:
            msg = "Đã cập nhật"
        return RedirectResponse(url=f"/admin/accounts?msg={quote(msg)}", status_code=303)
    return RedirectResponse(url="/admin/accounts", status_code=303)


@router.get("/disputes", response_class=HTMLResponse)
def admin_disputes(request: Request, tab: str = "pending", selected: str = ""):
    groups = {
        "pending": [d for d in store.disputes if d.trangThaiXuLy == "Chờ xử lý"],
        "waiting": [d for d in store.disputes if d.trangThaiXuLy == "Chờ giải trình"],
        "resolved": [d for d in store.disputes if d.trangThaiXuLy == "Đã xử lý"],
    }
    current = groups.get(tab, groups["pending"])
    active = next((d for d in current if d.maKhieuNai == selected), current[0] if current else None)

    return render(
        request,
        "admin/disputes.html",
        title="Xử lý tranh chấp",
        active_nav="admin_disputes",
        force_role="admin",
        tab=tab,
        disputes=current,
        active=active,
        counts={k: len(v) for k, v in groups.items()},
    )


@router.post("/disputes/{ma_kn}/request-explain")
def admin_dispute_request_explain(ma_kn: str):
    d = store.get_dispute(ma_kn)
    if d:
        d.trangThaiXuLy = "Chờ giải trình"
        d.hanGiaiTrinh = "29/12/2026"
    return RedirectResponse(
        url=f"/admin/disputes?tab=waiting&selected={ma_kn}&msg={quote('Đã gửi yêu cầu giải trình cho Chủ nhà')}",
        status_code=303,
    )


@router.post("/disputes/{ma_kn}/resolve")
def admin_dispute_resolve(
    ma_kn: str,
    quyet_dinh: str = Form("Hoàn toàn bộ"),
    so_tien_hoan: int = Form(0),
    ly_do: str = Form(""),
):
    d = store.get_dispute(ma_kn)
    if d:
        d.trangThaiXuLy = "Đã xử lý"
        d.quyetDinh = quyet_dinh
        d.soTienHoanKhach = min(max(so_tien_hoan, 0), d.tongTienTamGiu)
        d.soTienChuyenChuNha = max(d.tongTienTamGiu - d.soTienHoanKhach, 0)
        d.lyDoQuyetDinh = ly_do or "Quyết định theo bằng chứng hai bên cung cấp."
        d.ngayXuLy = "22/12/2026"
        d.soBienBan = f"BB{len(store.disputes) + 20:04d}"
    return RedirectResponse(
        url=f"/admin/disputes?tab=resolved&selected={ma_kn}&msg={quote('Đã lập biên bản xử lý tranh chấp ' + ma_kn)}",
        status_code=303,
    )


@router.get("/stats", response_class=HTMLResponse)
def admin_stats(request: Request):
    regions = [
        {"khuVuc": "Đà Lạt", "bookings": 96, "gross": 118500000, "commission": 11850000, "cancel_dispute": "6 / 2", "pct": 38},
        {"khuVuc": "Vũng Tàu", "bookings": 72, "gross": 104200000, "commission": 10420000, "cancel_dispute": "5 / 1", "pct": 33},
        {"khuVuc": "Hội An", "bookings": 51, "gross": 52300000, "commission": 5230000, "cancel_dispute": "4 / 1", "pct": 17},
        {"khuVuc": "Sa Pa", "bookings": 29, "gross": 37400000, "commission": 3740000, "cancel_dispute": "2 / 1", "pct": 12},
    ]
    return render(
        request,
        "admin/stats.html",
        title="Thống kê doanh thu và hoa hồng",
        active_nav="admin_stats",
        force_role="admin",
        regions=regions,
    )
