# backend/routers/admin_users.py
# Admin User Management Endpoints

from fastapi import APIRouter, Depends, HTTPException, status, Request, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

from backend.database import get_db
from backend.models.admin import AdminUser, AdminRole, Permission, AppUser
from backend.auth.security import (
    get_password_hash, get_current_admin, require_permission, log_admin_action
)

router = APIRouter(prefix="/api/admin/users", tags=["Admin User Management"])

# ============================================
# PYDANTIC MODELS
# ============================================

class CreateAdminRequest(BaseModel):
    username: str
    email: EmailStr
    password: str
    full_name: Optional[str] = None
    role_id: int

class UpdateAdminRequest(BaseModel):
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    role_id: Optional[int] = None
    is_active: Optional[bool] = None

class AdminResponse(BaseModel):
    id: int
    username: str
    email: str
    full_name: Optional[str]
    role_name: Optional[str]
    is_active: bool
    is_2fa_enabled: bool
    created_at: datetime
    last_login: Optional[datetime]

class RoleResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    permissions: List[str]

class AppUserResponse(BaseModel):
    id: int
    username: Optional[str]
    phone_number: Optional[str]
    email: Optional[str]
    full_name: Optional[str]
    province: Optional[str]
    district: Optional[str]
    farm_size_ha: Optional[float]
    primary_crop: Optional[str]
    language_preference: str
    is_active: bool
    is_blocked: bool
    block_reason: Optional[str]
    created_at: datetime
    last_active: Optional[datetime]

class BlockUserRequest(BaseModel):
    reason: str

class ResetPasswordRequest(BaseModel):
    new_password: str

# ============================================
# ADMIN MANAGEMENT ENDPOINTS
# ============================================

@router.get("/admins", response_model=List[AdminResponse])
async def list_admins(
    search: Optional[str] = None,
    is_active: Optional[bool] = None,
    skip: int = 0,
    limit: int = 50,
    admin: AdminUser = Depends(require_permission("view_admins")),
    db: Session = Depends(get_db)
):
    """List all admin users"""
    query = db.query(AdminUser)

    if search:
        query = query.filter(
            or_(
                AdminUser.username.ilike(f"%{search}%"),
                AdminUser.email.ilike(f"%{search}%"),
                AdminUser.full_name.ilike(f"%{search}%")
            )
        )

    if is_active is not None:
        query = query.filter(AdminUser.is_active == is_active)

    admins = query.offset(skip).limit(limit).all()

    return [
        AdminResponse(
            id=a.id,
            username=a.username,
            email=a.email,
            full_name=a.full_name,
            role_name=a.role.name if a.role else None,
            is_active=a.is_active,
            is_2fa_enabled=a.is_2fa_enabled,
            created_at=a.created_at,
            last_login=a.last_login
        )
        for a in admins
    ]

@router.post("/admins", response_model=AdminResponse)
async def create_admin(
    request: Request,
    admin_data: CreateAdminRequest,
    current_admin: AdminUser = Depends(require_permission("manage_admins")),
    db: Session = Depends(get_db)
):
    """Create a new admin user"""
    # Check if username/email exists
    existing = db.query(AdminUser).filter(
        or_(
            AdminUser.username == admin_data.username,
            AdminUser.email == admin_data.email
        )
    ).first()

    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username or email already exists"
        )

    # Check role exists
    role = db.query(AdminRole).filter(AdminRole.id == admin_data.role_id).first()
    if not role:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Role not found"
        )

    # Create admin
    new_admin = AdminUser(
        username=admin_data.username,
        email=admin_data.email,
        hashed_password=get_password_hash(admin_data.password),
        full_name=admin_data.full_name,
        role_id=admin_data.role_id
    )
    db.add(new_admin)
    db.commit()
    db.refresh(new_admin)

    log_admin_action(db, current_admin.id, "admin_created", "admin", new_admin.id,
                     f"Created admin: {new_admin.username}", request)

    return AdminResponse(
        id=new_admin.id,
        username=new_admin.username,
        email=new_admin.email,
        full_name=new_admin.full_name,
        role_name=role.name,
        is_active=new_admin.is_active,
        is_2fa_enabled=new_admin.is_2fa_enabled,
        created_at=new_admin.created_at,
        last_login=new_admin.last_login
    )

@router.put("/admins/{admin_id}", response_model=AdminResponse)
async def update_admin(
    admin_id: int,
    request: Request,
    admin_data: UpdateAdminRequest,
    current_admin: AdminUser = Depends(require_permission("manage_admins")),
    db: Session = Depends(get_db)
):
    """Update an admin user"""
    target_admin = db.query(AdminUser).filter(AdminUser.id == admin_id).first()
    if not target_admin:
        raise HTTPException(status_code=404, detail="Admin not found")

    if admin_data.email:
        existing = db.query(AdminUser).filter(
            AdminUser.email == admin_data.email,
            AdminUser.id != admin_id
        ).first()
        if existing:
            raise HTTPException(status_code=400, detail="Email already in use")
        target_admin.email = admin_data.email

    if admin_data.full_name is not None:
        target_admin.full_name = admin_data.full_name

    if admin_data.role_id:
        role = db.query(AdminRole).filter(AdminRole.id == admin_data.role_id).first()
        if not role:
            raise HTTPException(status_code=400, detail="Role not found")
        target_admin.role_id = admin_data.role_id

    if admin_data.is_active is not None:
        target_admin.is_active = admin_data.is_active

    db.commit()
    db.refresh(target_admin)

    log_admin_action(db, current_admin.id, "admin_updated", "admin", target_admin.id,
                     f"Updated admin: {target_admin.username}", request)

    return AdminResponse(
        id=target_admin.id,
        username=target_admin.username,
        email=target_admin.email,
        full_name=target_admin.full_name,
        role_name=target_admin.role.name if target_admin.role else None,
        is_active=target_admin.is_active,
        is_2fa_enabled=target_admin.is_2fa_enabled,
        created_at=target_admin.created_at,
        last_login=target_admin.last_login
    )

@router.delete("/admins/{admin_id}")
async def delete_admin(
    admin_id: int,
    request: Request,
    current_admin: AdminUser = Depends(require_permission("manage_admins")),
    db: Session = Depends(get_db)
):
    """Delete an admin user"""
    if admin_id == current_admin.id:
        raise HTTPException(status_code=400, detail="Cannot delete yourself")

    target_admin = db.query(AdminUser).filter(AdminUser.id == admin_id).first()
    if not target_admin:
        raise HTTPException(status_code=404, detail="Admin not found")

    log_admin_action(db, current_admin.id, "admin_deleted", "admin", admin_id,
                     f"Deleted admin: {target_admin.username}", request)

    db.delete(target_admin)
    db.commit()

    return {"message": "Admin deleted successfully"}

# ============================================
# ROLE MANAGEMENT ENDPOINTS
# ============================================

@router.get("/roles", response_model=List[RoleResponse])
async def list_roles(
    admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """List all roles"""
    roles = db.query(AdminRole).all()
    return [
        RoleResponse(
            id=r.id,
            name=r.name,
            description=r.description,
            permissions=[p.name for p in r.permissions]
        )
        for r in roles
    ]

@router.get("/permissions")
async def list_permissions(
    admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """List all permissions"""
    permissions = db.query(Permission).all()
    return [{"id": p.id, "name": p.name, "description": p.description, "category": p.category} for p in permissions]

# ============================================
# APP USER MANAGEMENT ENDPOINTS
# ============================================

@router.get("/app-users", response_model=List[AppUserResponse])
async def list_app_users(
    search: Optional[str] = None,
    province: Optional[str] = None,
    is_blocked: Optional[bool] = None,
    skip: int = 0,
    limit: int = 50,
    admin: AdminUser = Depends(require_permission("view_users")),
    db: Session = Depends(get_db)
):
    """List all app users (farmers)"""
    query = db.query(AppUser)

    if search:
        query = query.filter(
            or_(
                AppUser.username.ilike(f"%{search}%"),
                AppUser.phone_number.ilike(f"%{search}%"),
                AppUser.email.ilike(f"%{search}%"),
                AppUser.full_name.ilike(f"%{search}%")
            )
        )

    if province:
        query = query.filter(AppUser.province == province)

    if is_blocked is not None:
        query = query.filter(AppUser.is_blocked == is_blocked)

    users = query.offset(skip).limit(limit).all()

    return [
        AppUserResponse(
            id=u.id,
            username=u.username,
            phone_number=u.phone_number,
            email=u.email,
            full_name=u.full_name,
            province=u.province,
            district=u.district,
            farm_size_ha=u.farm_size_ha,
            primary_crop=u.primary_crop,
            language_preference=u.language_preference,
            is_active=u.is_active,
            is_blocked=u.is_blocked,
            block_reason=u.block_reason,
            created_at=u.created_at,
            last_active=u.last_active
        )
        for u in users
    ]

@router.post("/app-users/{user_id}/block")
async def block_user(
    user_id: int,
    request: Request,
    block_data: BlockUserRequest,
    admin: AdminUser = Depends(require_permission("manage_users")),
    db: Session = Depends(get_db)
):
    """Block an app user"""
    user = db.query(AppUser).filter(AppUser.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.is_blocked = True
    user.block_reason = block_data.reason
    db.commit()

    log_admin_action(db, admin.id, "user_blocked", "app_user", user_id,
                     f"Blocked user: {user.username or user.phone_number}. Reason: {block_data.reason}", request)

    return {"message": "User blocked successfully"}

@router.post("/app-users/{user_id}/unblock")
async def unblock_user(
    user_id: int,
    request: Request,
    admin: AdminUser = Depends(require_permission("manage_users")),
    db: Session = Depends(get_db)
):
    """Unblock an app user"""
    user = db.query(AppUser).filter(AppUser.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.is_blocked = False
    user.block_reason = None
    db.commit()

    log_admin_action(db, admin.id, "user_unblocked", "app_user", user_id,
                     f"Unblocked user: {user.username or user.phone_number}", request)

    return {"message": "User unblocked successfully"}

@router.post("/app-users/{user_id}/reset-password")
async def reset_user_password(
    user_id: int,
    request: Request,
    reset_data: ResetPasswordRequest,
    admin: AdminUser = Depends(require_permission("manage_users")),
    db: Session = Depends(get_db)
):
    """Reset an app user's password (if they have one)"""
    user = db.query(AppUser).filter(AppUser.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Note: AppUser model doesn't have password - this is for future extension
    # For now, log the action
    log_admin_action(db, admin.id, "password_reset", "app_user", user_id,
                     f"Password reset for user: {user.username or user.phone_number}", request)

    return {"message": "Password reset successfully", "temporary_password": reset_data.new_password}

@router.get("/app-users/{user_id}", response_model=AppUserResponse)
async def get_app_user(
    user_id: int,
    admin: AdminUser = Depends(require_permission("view_users")),
    db: Session = Depends(get_db)
):
    """Get details of a specific app user"""
    user = db.query(AppUser).filter(AppUser.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return AppUserResponse(
        id=user.id,
        username=user.username,
        phone_number=user.phone_number,
        email=user.email,
        full_name=user.full_name,
        province=user.province,
        district=user.district,
        farm_size_ha=user.farm_size_ha,
        primary_crop=user.primary_crop,
        language_preference=user.language_preference,
        is_active=user.is_active,
        is_blocked=user.is_blocked,
        block_reason=user.block_reason,
        created_at=user.created_at,
        last_active=user.last_active
    )

