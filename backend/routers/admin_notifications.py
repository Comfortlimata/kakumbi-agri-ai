# backend/routers/admin_notifications.py
# Admin Notification Management Endpoints

from fastapi import APIRouter, Depends, HTTPException, status, Request, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc, and_
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

from backend.database import get_db
from backend.models.admin import AdminUser, Notification
from backend.auth.security import get_current_admin, require_permission, log_admin_action

router = APIRouter(prefix="/api/admin/notifications", tags=["Admin Notifications"])

# ============================================
# PYDANTIC MODELS
# ============================================

class NotificationCreate(BaseModel):
    title: str
    message: str
    message_bem: Optional[str] = None
    message_ny: Optional[str] = None
    message_to: Optional[str] = None
    message_lo: Optional[str] = None
    notification_type: str = "advice"  # alert, advice, market_update, weather
    target_provinces: Optional[List[str]] = None  # None = all provinces
    target_crops: Optional[List[str]] = None  # None = all crops
    priority: str = "normal"  # low, normal, high, urgent
    expires_at: Optional[datetime] = None

class NotificationUpdate(BaseModel):
    title: Optional[str] = None
    message: Optional[str] = None
    message_bem: Optional[str] = None
    message_ny: Optional[str] = None
    message_to: Optional[str] = None
    message_lo: Optional[str] = None
    notification_type: Optional[str] = None
    target_provinces: Optional[List[str]] = None
    target_crops: Optional[List[str]] = None
    priority: Optional[str] = None
    is_active: Optional[bool] = None
    expires_at: Optional[datetime] = None

class NotificationResponse(BaseModel):
    id: int
    title: str
    message: str
    message_bem: Optional[str]
    message_ny: Optional[str]
    message_to: Optional[str]
    message_lo: Optional[str]
    notification_type: str
    target_provinces: Optional[List[str]]
    target_crops: Optional[List[str]]
    priority: str
    is_active: bool
    expires_at: Optional[datetime]
    created_by: Optional[int]
    created_at: datetime

# ============================================
# NOTIFICATION ENDPOINTS
# ============================================

@router.get("/", response_model=List[NotificationResponse])
async def list_notifications(
    notification_type: Optional[str] = None,
    priority: Optional[str] = None,
    is_active: Optional[bool] = None,
    include_expired: bool = False,
    skip: int = 0,
    limit: int = 50,
    admin: AdminUser = Depends(require_permission("view_notifications")),
    db: Session = Depends(get_db)
):
    """List all notifications with filters"""
    query = db.query(Notification)

    if notification_type:
        query = query.filter(Notification.notification_type == notification_type)

    if priority:
        query = query.filter(Notification.priority == priority)

    if is_active is not None:
        query = query.filter(Notification.is_active == is_active)

    if not include_expired:
        query = query.filter(
            (Notification.expires_at.is_(None)) |
            (Notification.expires_at > datetime.utcnow())
        )

    notifications = query.order_by(desc(Notification.created_at)).offset(skip).limit(limit).all()

    return [_format_notification(n) for n in notifications]

@router.get("/active")
async def get_active_notifications(
    province: Optional[str] = None,
    crop: Optional[str] = None,
    language: str = "en",
    db: Session = Depends(get_db)
):
    """
    Get active notifications for end users (public endpoint).
    Can be filtered by province and crop.
    """
    now = datetime.utcnow()

    query = db.query(Notification).filter(
        Notification.is_active == True,
        (Notification.expires_at.is_(None)) | (Notification.expires_at > now)
    )

    notifications = query.order_by(
        desc(Notification.priority == 'urgent'),
        desc(Notification.priority == 'high'),
        desc(Notification.created_at)
    ).all()

    # Filter by province and crop (JSON array contains)
    results = []
    for n in notifications:
        # Check province targeting
        if n.target_provinces and province:
            if province not in n.target_provinces:
                continue

        # Check crop targeting
        if n.target_crops and crop:
            if crop not in n.target_crops:
                continue

        # Get message in requested language
        message = n.message  # Default English
        if language == "bem" and n.message_bem:
            message = n.message_bem
        elif language == "ny" and n.message_ny:
            message = n.message_ny
        elif language == "to" and n.message_to:
            message = n.message_to
        elif language == "lo" and n.message_lo:
            message = n.message_lo

        results.append({
            "id": n.id,
            "title": n.title,
            "message": message,
            "type": n.notification_type,
            "priority": n.priority,
            "created_at": n.created_at
        })

    return results

@router.get("/{notification_id}", response_model=NotificationResponse)
async def get_notification(
    notification_id: int,
    admin: AdminUser = Depends(require_permission("view_notifications")),
    db: Session = Depends(get_db)
):
    """Get a specific notification"""
    notification = db.query(Notification).filter(Notification.id == notification_id).first()
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")

    return _format_notification(notification)

@router.post("/", response_model=NotificationResponse)
async def create_notification(
    request: Request,
    notification_data: NotificationCreate,
    admin: AdminUser = Depends(require_permission("manage_notifications")),
    db: Session = Depends(get_db)
):
    """Create a new notification"""
    new_notification = Notification(
        title=notification_data.title,
        message=notification_data.message,
        message_bem=notification_data.message_bem,
        message_ny=notification_data.message_ny,
        message_to=notification_data.message_to,
        message_lo=notification_data.message_lo,
        notification_type=notification_data.notification_type,
        target_provinces=notification_data.target_provinces,
        target_crops=notification_data.target_crops,
        priority=notification_data.priority,
        expires_at=notification_data.expires_at,
        created_by=admin.id
    )

    db.add(new_notification)
    db.commit()
    db.refresh(new_notification)

    log_admin_action(db, admin.id, "notification_created", "notification", new_notification.id,
                     f"Created notification: {new_notification.title}", request)

    return _format_notification(new_notification)

@router.put("/{notification_id}", response_model=NotificationResponse)
async def update_notification(
    notification_id: int,
    request: Request,
    notification_data: NotificationUpdate,
    admin: AdminUser = Depends(require_permission("manage_notifications")),
    db: Session = Depends(get_db)
):
    """Update a notification"""
    notification = db.query(Notification).filter(Notification.id == notification_id).first()
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")

    update_fields = notification_data.dict(exclude_unset=True)
    for field, value in update_fields.items():
        setattr(notification, field, value)

    db.commit()
    db.refresh(notification)

    log_admin_action(db, admin.id, "notification_updated", "notification", notification_id,
                     f"Updated notification: {notification.title}", request)

    return _format_notification(notification)

@router.delete("/{notification_id}")
async def delete_notification(
    notification_id: int,
    request: Request,
    admin: AdminUser = Depends(require_permission("manage_notifications")),
    db: Session = Depends(get_db)
):
    """Delete a notification"""
    notification = db.query(Notification).filter(Notification.id == notification_id).first()
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")

    log_admin_action(db, admin.id, "notification_deleted", "notification", notification_id,
                     f"Deleted notification: {notification.title}", request)

    db.delete(notification)
    db.commit()

    return {"message": "Notification deleted successfully"}

@router.post("/{notification_id}/deactivate")
async def deactivate_notification(
    notification_id: int,
    request: Request,
    admin: AdminUser = Depends(require_permission("manage_notifications")),
    db: Session = Depends(get_db)
):
    """Deactivate a notification"""
    notification = db.query(Notification).filter(Notification.id == notification_id).first()
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")

    notification.is_active = False
    db.commit()

    log_admin_action(db, admin.id, "notification_deactivated", "notification", notification_id,
                     f"Deactivated notification: {notification.title}", request)

    return {"message": "Notification deactivated successfully"}

@router.post("/{notification_id}/activate")
async def activate_notification(
    notification_id: int,
    request: Request,
    admin: AdminUser = Depends(require_permission("manage_notifications")),
    db: Session = Depends(get_db)
):
    """Activate a notification"""
    notification = db.query(Notification).filter(Notification.id == notification_id).first()
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")

    notification.is_active = True
    db.commit()

    log_admin_action(db, admin.id, "notification_activated", "notification", notification_id,
                     f"Activated notification: {notification.title}", request)

    return {"message": "Notification activated successfully"}

# ============================================
# NOTIFICATION TEMPLATES
# ============================================

@router.get("/templates/types")
async def get_notification_types(
    admin: AdminUser = Depends(get_current_admin)
):
    """Get available notification types"""
    return [
        {"type": "alert", "description": "Urgent alerts (weather, pest outbreaks)"},
        {"type": "advice", "description": "Farming advice and tips"},
        {"type": "market_update", "description": "Market price updates"},
        {"type": "weather", "description": "Weather forecasts and warnings"},
        {"type": "program", "description": "Government program announcements"}
    ]

@router.get("/templates/priorities")
async def get_notification_priorities(
    admin: AdminUser = Depends(get_current_admin)
):
    """Get available notification priorities"""
    return [
        {"priority": "low", "description": "Low priority - informational"},
        {"priority": "normal", "description": "Normal priority - standard notifications"},
        {"priority": "high", "description": "High priority - important updates"},
        {"priority": "urgent", "description": "Urgent - immediate attention required"}
    ]

# ============================================
# STATISTICS
# ============================================

@router.get("/stats/overview")
async def get_notification_stats(
    admin: AdminUser = Depends(require_permission("view_notifications")),
    db: Session = Depends(get_db)
):
    """Get notification statistics"""
    from sqlalchemy import func

    total = db.query(func.count(Notification.id)).scalar() or 0
    active = db.query(func.count(Notification.id)).filter(
        Notification.is_active == True
    ).scalar() or 0

    by_type = db.query(
        Notification.notification_type,
        func.count(Notification.id)
    ).group_by(Notification.notification_type).all()

    by_priority = db.query(
        Notification.priority,
        func.count(Notification.id)
    ).group_by(Notification.priority).all()

    return {
        "total": total,
        "active": active,
        "inactive": total - active,
        "by_type": {t: c for t, c in by_type},
        "by_priority": {p: c for p, c in by_priority}
    }

# ============================================
# HELPER FUNCTIONS
# ============================================

def _format_notification(notification: Notification) -> NotificationResponse:
    """Format notification response"""
    return NotificationResponse(
        id=notification.id,
        title=notification.title,
        message=notification.message,
        message_bem=notification.message_bem,
        message_ny=notification.message_ny,
        message_to=notification.message_to,
        message_lo=notification.message_lo,
        notification_type=notification.notification_type,
        target_provinces=notification.target_provinces,
        target_crops=notification.target_crops,
        priority=notification.priority,
        is_active=notification.is_active,
        expires_at=notification.expires_at,
        created_by=notification.created_by,
        created_at=notification.created_at
    )

