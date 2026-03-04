# backend/routers/admin_analytics.py
# Admin Analytics and Reporting Endpoints

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, and_
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, timedelta
import json
import csv
import io

from backend.database import get_db
from backend.models.admin import AdminUser, AppUser, UsageAnalytics, AuditLog
from backend.auth.security import get_current_admin, require_permission

router = APIRouter(prefix="/api/admin/analytics", tags=["Admin Analytics"])

# ============================================
# PYDANTIC MODELS
# ============================================

class DashboardStats(BaseModel):
    total_users: int
    active_users_24h: int
    active_users_7d: int
    total_queries: int
    queries_today: int
    blocked_users: int
    provinces_coverage: int

class FeatureUsageStats(BaseModel):
    feature: str
    total_usage: int
    unique_users: int
    last_used: Optional[datetime]

class ProvinceStats(BaseModel):
    province: str
    user_count: int
    query_count: int

class LanguageStats(BaseModel):
    language: str
    user_count: int
    query_count: int

class TimeSeriesData(BaseModel):
    date: str
    count: int

class AuditLogResponse(BaseModel):
    id: int
    admin_username: Optional[str]
    action: str
    target_type: Optional[str]
    target_id: Optional[int]
    details: Optional[str]
    ip_address: Optional[str]
    timestamp: datetime


class SecurityAuditLogResponse(BaseModel):
    id: int
    user_type: Optional[str]
    username_or_email: Optional[str]
    action: str
    event_type: Optional[str]
    ip_address: Optional[str]
    user_agent: Optional[str]
    is_suspicious: bool
    details: Optional[str]
    timestamp: datetime

# ============================================
# DASHBOARD OVERVIEW
# ============================================

@router.get("/dashboard", response_model=DashboardStats)
async def get_dashboard_stats(
    admin: AdminUser = Depends(require_permission("view_analytics")),
    db: Session = Depends(get_db)
):
    """Get main dashboard statistics"""
    now = datetime.utcnow()
    day_ago = now - timedelta(days=1)
    week_ago = now - timedelta(days=7)

    # User stats
    total_users = db.query(func.count(AppUser.id)).scalar() or 0

    active_24h = db.query(func.count(AppUser.id)).filter(
        AppUser.last_active >= day_ago
    ).scalar() or 0

    active_7d = db.query(func.count(AppUser.id)).filter(
        AppUser.last_active >= week_ago
    ).scalar() or 0

    blocked_users = db.query(func.count(AppUser.id)).filter(
        AppUser.is_blocked == True
    ).scalar() or 0

    # Query stats
    total_queries = db.query(func.count(UsageAnalytics.id)).scalar() or 0

    queries_today = db.query(func.count(UsageAnalytics.id)).filter(
        UsageAnalytics.timestamp >= day_ago
    ).scalar() or 0

    # Province coverage
    provinces = db.query(func.count(func.distinct(AppUser.province))).filter(
        AppUser.province.isnot(None)
    ).scalar() or 0

    return DashboardStats(
        total_users=total_users,
        active_users_24h=active_24h,
        active_users_7d=active_7d,
        total_queries=total_queries,
        queries_today=queries_today,
        blocked_users=blocked_users,
        provinces_coverage=provinces
    )

# ============================================
# FEATURE USAGE ANALYTICS
# ============================================

@router.get("/feature-usage", response_model=List[FeatureUsageStats])
async def get_feature_usage(
    days: int = Query(30, ge=1, le=365),
    admin: AdminUser = Depends(require_permission("view_analytics")),
    db: Session = Depends(get_db)
):
    """Get usage statistics by feature"""
    since = datetime.utcnow() - timedelta(days=days)

    results = db.query(
        UsageAnalytics.feature_used,
        func.count(UsageAnalytics.id).label('total'),
        func.count(func.distinct(UsageAnalytics.user_id)).label('unique_users'),
        func.max(UsageAnalytics.timestamp).label('last_used')
    ).filter(
        UsageAnalytics.timestamp >= since
    ).group_by(
        UsageAnalytics.feature_used
    ).order_by(desc('total')).all()

    return [
        FeatureUsageStats(
            feature=r.feature_used or "unknown",
            total_usage=r.total,
            unique_users=r.unique_users,
            last_used=r.last_used
        )
        for r in results
    ]

# ============================================
# GEOGRAPHIC ANALYTICS
# ============================================

@router.get("/by-province", response_model=List[ProvinceStats])
async def get_stats_by_province(
    days: int = Query(30, ge=1, le=365),
    admin: AdminUser = Depends(require_permission("view_analytics")),
    db: Session = Depends(get_db)
):
    """Get user and usage statistics by province"""
    since = datetime.utcnow() - timedelta(days=days)

    # User count by province
    user_counts = db.query(
        AppUser.province,
        func.count(AppUser.id).label('user_count')
    ).filter(
        AppUser.province.isnot(None)
    ).group_by(AppUser.province).all()

    # Query count by province
    query_counts = db.query(
        UsageAnalytics.province,
        func.count(UsageAnalytics.id).label('query_count')
    ).filter(
        UsageAnalytics.timestamp >= since,
        UsageAnalytics.province.isnot(None)
    ).group_by(UsageAnalytics.province).all()

    # Merge results
    province_data = {}
    for r in user_counts:
        province_data[r.province] = {"user_count": r.user_count, "query_count": 0}

    for r in query_counts:
        if r.province in province_data:
            province_data[r.province]["query_count"] = r.query_count
        else:
            province_data[r.province] = {"user_count": 0, "query_count": r.query_count}

    return [
        ProvinceStats(province=p, user_count=d["user_count"], query_count=d["query_count"])
        for p, d in sorted(province_data.items(), key=lambda x: x[1]["user_count"], reverse=True)
    ]

# ============================================
# LANGUAGE ANALYTICS
# ============================================

@router.get("/by-language", response_model=List[LanguageStats])
async def get_stats_by_language(
    days: int = Query(30, ge=1, le=365),
    admin: AdminUser = Depends(require_permission("view_analytics")),
    db: Session = Depends(get_db)
):
    """Get usage statistics by language"""
    since = datetime.utcnow() - timedelta(days=days)

    # User preferences
    user_langs = db.query(
        AppUser.language_preference,
        func.count(AppUser.id).label('user_count')
    ).group_by(AppUser.language_preference).all()

    # Query languages
    query_langs = db.query(
        UsageAnalytics.language,
        func.count(UsageAnalytics.id).label('query_count')
    ).filter(
        UsageAnalytics.timestamp >= since
    ).group_by(UsageAnalytics.language).all()

    # Merge results
    lang_data = {}
    for r in user_langs:
        lang = r.language_preference or 'en'
        lang_data[lang] = {"user_count": r.user_count, "query_count": 0}

    for r in query_langs:
        lang = r.language or 'en'
        if lang in lang_data:
            lang_data[lang]["query_count"] = r.query_count
        else:
            lang_data[lang] = {"user_count": 0, "query_count": r.query_count}

    return [
        LanguageStats(language=l, user_count=d["user_count"], query_count=d["query_count"])
        for l, d in sorted(lang_data.items(), key=lambda x: x[1]["query_count"], reverse=True)
    ]

# ============================================
# TIME SERIES DATA
# ============================================

@router.get("/usage-over-time", response_model=List[TimeSeriesData])
async def get_usage_over_time(
    days: int = Query(30, ge=1, le=365),
    feature: Optional[str] = None,
    admin: AdminUser = Depends(require_permission("view_analytics")),
    db: Session = Depends(get_db)
):
    """Get daily usage counts over time"""
    since = datetime.utcnow() - timedelta(days=days)

    query = db.query(
        func.date(UsageAnalytics.timestamp).label('date'),
        func.count(UsageAnalytics.id).label('count')
    ).filter(UsageAnalytics.timestamp >= since)

    if feature:
        query = query.filter(UsageAnalytics.feature_used == feature)

    results = query.group_by(func.date(UsageAnalytics.timestamp)).order_by('date').all()

    return [
        TimeSeriesData(date=str(r.date), count=r.count)
        for r in results
    ]

@router.get("/new-users-over-time", response_model=List[TimeSeriesData])
async def get_new_users_over_time(
    days: int = Query(30, ge=1, le=365),
    admin: AdminUser = Depends(require_permission("view_analytics")),
    db: Session = Depends(get_db)
):
    """Get new user registrations over time"""
    since = datetime.utcnow() - timedelta(days=days)

    results = db.query(
        func.date(AppUser.created_at).label('date'),
        func.count(AppUser.id).label('count')
    ).filter(
        AppUser.created_at >= since
    ).group_by(func.date(AppUser.created_at)).order_by('date').all()

    return [
        TimeSeriesData(date=str(r.date), count=r.count)
        for r in results
    ]

# ============================================
# AUDIT LOGS
# ============================================

@router.get("/audit-logs", response_model=List[AuditLogResponse])
async def get_audit_logs(
    admin_id: Optional[int] = None,
    action: Optional[str] = None,
    target_type: Optional[str] = None,
    days: int = Query(30, ge=1, le=365),
    skip: int = 0,
    limit: int = 100,
    current_admin: AdminUser = Depends(require_permission("view_audit_logs")),
    db: Session = Depends(get_db)
):
    """Get audit logs with filters"""
    since = datetime.utcnow() - timedelta(days=days)

    query = db.query(AuditLog).filter(AuditLog.timestamp >= since)

    if admin_id:
        query = query.filter(AuditLog.admin_id == admin_id)
    if action:
        query = query.filter(AuditLog.action.ilike(f"%{action}%"))
    if target_type:
        query = query.filter(AuditLog.target_type == target_type)

    logs = query.order_by(desc(AuditLog.timestamp)).offset(skip).limit(limit).all()

    return [
        AuditLogResponse(
            id=log.id,
            admin_username=log.admin.username if log.admin else None,
            action=log.action,
            target_type=log.target_type,
            target_id=log.target_id,
            details=log.details,
            ip_address=log.ip_address,
            timestamp=log.timestamp
        )
        for log in logs
    ]

# ============================================
# EXPORT ENDPOINTS
# ============================================

@router.get("/export/users")
async def export_users_csv(
    admin: AdminUser = Depends(require_permission("export_data")),
    db: Session = Depends(get_db)
):
    """Export all users to CSV"""
    users = db.query(AppUser).all()

    output = io.StringIO()
    writer = csv.writer(output)

    # Header
    writer.writerow([
        'ID', 'Username', 'Phone', 'Email', 'Full Name', 'Province',
        'District', 'Farm Size (ha)', 'Primary Crop', 'Language',
        'Active', 'Blocked', 'Created At', 'Last Active'
    ])

    # Data
    for u in users:
        writer.writerow([
            u.id, u.username, u.phone_number, u.email, u.full_name,
            u.province, u.district, u.farm_size_ha, u.primary_crop,
            u.language_preference, u.is_active, u.is_blocked,
            u.created_at, u.last_active
        ])

    output.seek(0)

    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=users_export_{datetime.now().strftime('%Y%m%d')}.csv"}
    )

@router.get("/export/analytics")
async def export_analytics_csv(
    days: int = Query(30, ge=1, le=365),
    admin: AdminUser = Depends(require_permission("export_data")),
    db: Session = Depends(get_db)
):
    """Export usage analytics to CSV"""
    since = datetime.utcnow() - timedelta(days=days)

    analytics = db.query(UsageAnalytics).filter(
        UsageAnalytics.timestamp >= since
    ).all()

    output = io.StringIO()
    writer = csv.writer(output)

    # Header
    writer.writerow([
        'ID', 'User ID', 'Session ID', 'Feature', 'Action',
        'Province', 'Language', 'Device Type', 'Timestamp'
    ])

    # Data
    for a in analytics:
        writer.writerow([
            a.id, a.user_id, a.session_id, a.feature_used, a.action,
            a.province, a.language, a.device_type, a.timestamp
        ])

    output.seek(0)

    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=analytics_export_{datetime.now().strftime('%Y%m%d')}.csv"}
    )

@router.get("/export/audit-logs")
async def export_audit_logs_csv(
    days: int = Query(30, ge=1, le=365),
    admin: AdminUser = Depends(require_permission("export_data")),
    db: Session = Depends(get_db)
):
    """Export audit logs to CSV"""
    since = datetime.utcnow() - timedelta(days=days)

    logs = db.query(AuditLog).filter(AuditLog.timestamp >= since).all()

    output = io.StringIO()
    writer = csv.writer(output)

    # Header
    writer.writerow([
        'ID', 'Admin ID', 'Admin Username', 'Action', 'Target Type',
        'Target ID', 'Details', 'IP Address', 'Timestamp'
    ])

    # Data
    for log in logs:
        writer.writerow([
            log.id, log.admin_id, log.admin.username if log.admin else None,
            log.action, log.target_type, log.target_id, log.details,
            log.ip_address, log.timestamp
        ])

    output.seek(0)

    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=audit_logs_export_{datetime.now().strftime('%Y%m%d')}.csv"}
    )


# ============================================
# SECURITY AUDIT — UNIFIED LOGIN/LOGOUT/SUSPICIOUS LOG
# ============================================

@router.get("/security-audit-logs", response_model=List[SecurityAuditLogResponse])
async def get_security_audit_logs(
    days: int = Query(30, ge=1, le=365),
    user_type: Optional[str] = None,       # "admin" | "frontend" | "guest"
    event_type: Optional[str] = None,      # "login" | "logout" | "register" | "oauth" | "suspicious"
    is_suspicious: Optional[bool] = None,
    ip_address: Optional[str] = None,
    skip: int = 0,
    limit: int = 200,
    current_admin: AdminUser = Depends(require_permission("view_audit_logs")),
    db: Session = Depends(get_db),
):
    """
    Return unified security audit logs covering admin logins, frontend user
    logins/logouts, registrations, Google OAuth events, and suspicious probes.
    """
    from backend.models.admin import AppUser as _AppUser

    since = datetime.utcnow() - timedelta(days=days)
    query = db.query(AuditLog).filter(AuditLog.timestamp >= since)

    if user_type:
        query = query.filter(AuditLog.user_type == user_type)
    if event_type:
        query = query.filter(AuditLog.event_type == event_type)
    if is_suspicious is not None:
        query = query.filter(AuditLog.is_suspicious == is_suspicious)
    if ip_address:
        query = query.filter(AuditLog.ip_address == ip_address)

    logs = query.order_by(desc(AuditLog.timestamp)).offset(skip).limit(limit).all()

    results = []
    for log in logs:
        # Resolve display name
        if log.admin_id and log.admin:
            display = log.admin.username
        elif log.app_user_id:
            app_user = db.query(_AppUser).filter(_AppUser.id == log.app_user_id).first()
            display  = app_user.email if app_user else f"user#{log.app_user_id}"
        else:
            display = "anonymous"

        results.append(SecurityAuditLogResponse(
            id=log.id,
            user_type=log.user_type,
            username_or_email=display,
            action=log.action,
            event_type=log.event_type,
            ip_address=log.ip_address,
            user_agent=log.user_agent,
            is_suspicious=bool(log.is_suspicious),
            details=log.details,
            timestamp=log.timestamp,
        ))

    return results


@router.get("/security-summary")
async def get_security_summary(
    days: int = Query(7, ge=1, le=90),
    current_admin: AdminUser = Depends(require_permission("view_audit_logs")),
    db: Session = Depends(get_db),
):
    """Quick security dashboard numbers."""
    since = datetime.utcnow() - timedelta(days=days)

    total_logins   = db.query(func.count(AuditLog.id)).filter(
        AuditLog.timestamp >= since, AuditLog.event_type == "login"
    ).scalar() or 0

    failed_logins  = db.query(func.count(AuditLog.id)).filter(
        AuditLog.timestamp >= since, AuditLog.action == "login_failed"
    ).scalar() or 0

    suspicious     = db.query(func.count(AuditLog.id)).filter(
        AuditLog.timestamp >= since, AuditLog.is_suspicious == True
    ).scalar() or 0

    registrations  = db.query(func.count(AuditLog.id)).filter(
        AuditLog.timestamp >= since, AuditLog.event_type == "register"
    ).scalar() or 0

    oauth_logins   = db.query(func.count(AuditLog.id)).filter(
        AuditLog.timestamp >= since, AuditLog.event_type == "oauth"
    ).scalar() or 0

    from backend.models.admin import AppUser as _AppUser
    locked_users   = db.query(func.count(_AppUser.id)).filter(
        _AppUser.locked_until > datetime.utcnow()
    ).scalar() or 0

    locked_admins  = db.query(func.count(AdminUser.id)).filter(
        AdminUser.locked_until > datetime.utcnow()
    ).scalar() or 0

    return {
        "period_days":       days,
        "total_logins":      total_logins,
        "failed_logins":     failed_logins,
        "suspicious_hits":   suspicious,
        "registrations":     registrations,
        "oauth_logins":      oauth_logins,
        "locked_users":      locked_users,
        "locked_admins":     locked_admins,
    }


@router.get("/export/security-audit-logs")
async def export_security_audit_logs_csv(
    days: int = Query(30, ge=1, le=365),
    is_suspicious: Optional[bool] = None,
    current_admin: AdminUser = Depends(require_permission("export_data")),
    db: Session = Depends(get_db),
):
    """Export unified security audit logs to CSV."""
    from backend.models.admin import AppUser as _AppUser

    since = datetime.utcnow() - timedelta(days=days)
    query = db.query(AuditLog).filter(AuditLog.timestamp >= since)
    if is_suspicious is not None:
        query = query.filter(AuditLog.is_suspicious == is_suspicious)

    logs = query.order_by(desc(AuditLog.timestamp)).all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "ID", "Timestamp", "User Type", "Username/Email", "Action",
        "Event Type", "IP Address", "User Agent", "Suspicious", "Details",
    ])

    for log in logs:
        if log.admin_id and log.admin:
            display = log.admin.username
        elif log.app_user_id:
            app_user = db.query(_AppUser).filter(_AppUser.id == log.app_user_id).first()
            display  = app_user.email if app_user else f"user#{log.app_user_id}"
        else:
            display = "anonymous"

        writer.writerow([
            log.id, log.timestamp, log.user_type, display, log.action,
            log.event_type, log.ip_address, log.user_agent,
            "YES" if log.is_suspicious else "no", log.details,
        ])

    output.seek(0)
    filename = f"security_audit_{datetime.now().strftime('%Y%m%d_%H%M')}.csv"
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


