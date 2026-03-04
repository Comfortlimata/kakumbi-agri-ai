# backend/routers/admin_auth.py
# Admin Authentication Endpoints

from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

from backend.database import get_db
from backend.models.admin import AdminUser, AdminRole
from backend.auth.security import (
    verify_password, get_password_hash, create_access_token, create_refresh_token,
    verify_token, get_current_admin, log_admin_action,
    handle_failed_login, handle_successful_login
)
from backend.auth.two_factor import verify_totp, generate_totp_secret, get_totp_uri, generate_qr_code_base64

router = APIRouter(prefix="/api/admin/auth", tags=["Admin Authentication"])

# ============================================
# PYDANTIC MODELS
# ============================================

class LoginRequest(BaseModel):
    username: str
    password: str
    totp_code: Optional[str] = None

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    admin: dict
    requires_2fa: bool = False

class RefreshTokenRequest(BaseModel):
    refresh_token: str

class Enable2FARequest(BaseModel):
    password: str

class Verify2FARequest(BaseModel):
    totp_code: str

class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str

class AdminProfileResponse(BaseModel):
    id: int
    username: str
    email: str
    full_name: Optional[str]
    role: Optional[str]
    is_2fa_enabled: bool
    last_login: Optional[datetime]

# ============================================
# AUTHENTICATION ENDPOINTS
# ============================================

@router.post("/login", response_model=TokenResponse)
async def login(
    request: Request,
    login_data: LoginRequest,
    db: Session = Depends(get_db)
):
    """Admin login endpoint with optional 2FA"""
    # Find admin by username or email
    admin = db.query(AdminUser).filter(
        (AdminUser.username == login_data.username) |
        (AdminUser.email == login_data.username)
    ).first()

    if not admin:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )

    # Check if account is locked
    if admin.locked_until and admin.locked_until > datetime.utcnow():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Account locked. Try again after {admin.locked_until.strftime('%H:%M:%S')}"
        )

    # Verify password
    if not verify_password(login_data.password, admin.hashed_password):
        handle_failed_login(db, admin)
        remaining = 5 - admin.failed_login_attempts
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid credentials. {remaining} attempts remaining."
        )

    # Check if 2FA is enabled
    if admin.is_2fa_enabled:
        if not login_data.totp_code:
            # Return that 2FA is required
            return TokenResponse(
                access_token="",
                refresh_token="",
                admin={"id": admin.id, "username": admin.username},
                requires_2fa=True
            )

        # Verify 2FA code
        if not verify_totp(admin.totp_secret, login_data.totp_code):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid 2FA code"
            )

    # Check if account is active
    if not admin.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is deactivated"
        )

    # Successful login
    handle_successful_login(db, admin)

    # Create tokens  (sub must be string for jose v3+ compliance)
    token_data = {"sub": str(admin.id), "username": admin.username}
    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)

    # Log the action
    log_admin_action(db, admin.id, "login", "admin", admin.id, "Successful login", request)

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        admin={
            "id": admin.id,
            "username": admin.username,
            "email": admin.email,
            "full_name": admin.full_name,
            "role": admin.role.name if admin.role else None,
            "permissions": [p.name for p in admin.role.permissions] if admin.role else []
        }
    )

@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    refresh_data: RefreshTokenRequest,
    db: Session = Depends(get_db)
):
    """Refresh access token"""
    payload = verify_token(refresh_data.refresh_token)

    if not payload or payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )

    # sub is stored as string (jose v3+ compliance) — cast to int for DB lookup
    try:
        admin_id = int(payload.get("sub"))
    except (TypeError, ValueError):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")

    admin = db.query(AdminUser).filter(AdminUser.id == admin_id).first()

    if not admin or not admin.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid admin account"
        )

    # Create new tokens (sub must be string for jose v3+ compliance)
    token_data = {"sub": str(admin.id), "username": admin.username}
    access_token = create_access_token(token_data)
    new_refresh_token = create_refresh_token(token_data)

    return TokenResponse(
        access_token=access_token,
        refresh_token=new_refresh_token,
        admin={
            "id": admin.id,
            "username": admin.username,
            "email": admin.email,
            "full_name": admin.full_name,
            "role": admin.role.name if admin.role else None
        }
    )

@router.get("/me", response_model=AdminProfileResponse)
async def get_current_admin_profile(
    admin: AdminUser = Depends(get_current_admin)
):
    """Get current admin profile"""
    return AdminProfileResponse(
        id=admin.id,
        username=admin.username,
        email=admin.email,
        full_name=admin.full_name,
        role=admin.role.name if admin.role else None,
        is_2fa_enabled=admin.is_2fa_enabled,
        last_login=admin.last_login
    )

@router.post("/change-password")
async def change_password(
    request: Request,
    password_data: ChangePasswordRequest,
    admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Change admin password"""
    if not verify_password(password_data.current_password, admin.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect"
        )

    if len(password_data.new_password) < 8:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="New password must be at least 8 characters"
        )

    admin.hashed_password = get_password_hash(password_data.new_password)
    db.commit()

    log_admin_action(db, admin.id, "password_changed", "admin", admin.id, None, request)

    return {"message": "Password changed successfully"}

# ============================================
# 2FA ENDPOINTS
# ============================================

@router.post("/2fa/enable")
async def enable_2fa(
    request: Request,
    enable_request: Enable2FARequest,
    admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Enable 2FA - Returns secret and QR code"""
    if not verify_password(enable_request.password, admin.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid password"
        )

    # Generate new secret
    secret = generate_totp_secret()
    admin.totp_secret = secret
    db.commit()

    # Generate QR code URI
    uri = get_totp_uri(secret, admin.email)
    qr_code = generate_qr_code_base64(uri)

    return {
        "secret": secret,
        "uri": uri,
        "qr_code": qr_code,
        "message": "Scan QR code with authenticator app, then verify with /2fa/verify"
    }

@router.post("/2fa/verify")
async def verify_2fa_setup(
    request: Request,
    verify_request: Verify2FARequest,
    admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Verify 2FA setup by testing the code"""
    if not admin.totp_secret:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="2FA not initialized. Call /2fa/enable first."
        )

    if not verify_totp(admin.totp_secret, verify_request.totp_code):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid verification code"
        )

    admin.is_2fa_enabled = True
    db.commit()

    log_admin_action(db, admin.id, "2fa_enabled", "admin", admin.id, None, request)

    return {"message": "2FA enabled successfully"}

@router.post("/2fa/disable")
async def disable_2fa(
    request: Request,
    disable_request: Verify2FARequest,
    admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Disable 2FA"""
    if not admin.is_2fa_enabled:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="2FA is not enabled"
        )

    if not verify_totp(admin.totp_secret, disable_request.totp_code):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid verification code"
        )

    admin.is_2fa_enabled = False
    admin.totp_secret = None
    db.commit()

    log_admin_action(db, admin.id, "2fa_disabled", "admin", admin.id, None, request)

    return {"message": "2FA disabled successfully"}

@router.post("/logout")
async def logout(
    request: Request,
    admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Logout - logs the action (client should discard tokens)"""
    log_admin_action(db, admin.id, "logout", "admin", admin.id, None, request)
    return {"message": "Logged out successfully"}

