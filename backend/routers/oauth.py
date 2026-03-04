# backend/routers/oauth.py
# Google OAuth2 login for both frontend users and admins

import os
from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, Request, HTTPException, Depends
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from authlib.integrations.starlette_client import OAuth
from starlette.config import Config

from backend.database import get_db
from backend.models.admin import AppUser, AdminUser
from backend.auth.security import (
    create_app_user_token,
    create_access_token,
    create_refresh_token,
    log_security_event,
    ACCESS_TOKEN_EXPIRE_MINUTES,
)

router = APIRouter(prefix="/api/auth", tags=["OAuth"])

# ── Load config from environment ──────────────────────────────────────────────
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

GOOGLE_CLIENT_ID     = os.getenv("GOOGLE_CLIENT_ID", "")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET", "")
FRONTEND_REDIRECT    = os.getenv("FRONTEND_OAUTH_REDIRECT", "http://localhost:8501")
ADMIN_REDIRECT       = os.getenv("ADMIN_OAUTH_REDIRECT", "http://localhost:8503")

# Build Authlib OAuth client
_starlette_config = Config(environ={
    "GOOGLE_CLIENT_ID":     GOOGLE_CLIENT_ID,
    "GOOGLE_CLIENT_SECRET": GOOGLE_CLIENT_SECRET,
})
oauth = OAuth(_starlette_config)
oauth.register(
    name="google",
    server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
    client_kwargs={"scope": "openid email profile"},
)


# ── Helper: build redirect URL with token params ───────────────────────────────

def _redirect_with_token(base_url: str, access_token: str, name: str, email: str) -> str:
    import urllib.parse
    params = urllib.parse.urlencode({
        "access_token": access_token,
        "name": name,
        "email": email,
    })
    return f"{base_url}?{params}"


# ╔══════════════════════════════════════════════════════════════════════════════
# ║  FRONTEND USER  — Google OAuth
# ╚══════════════════════════════════════════════════════════════════════════════

@router.get("/google/login")
async def google_login_user(request: Request):
    """Redirect frontend user to Google consent screen."""
    if not GOOGLE_CLIENT_ID:
        raise HTTPException(
            status_code=503,
            detail="Google OAuth is not configured. Set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET in .env"
        )
    redirect_uri = request.url_for("google_callback_user")
    return await oauth.google.authorize_redirect(request, redirect_uri)


@router.get("/google/callback", name="google_callback_user")
async def google_callback_user(request: Request, db: Session = Depends(get_db)):
    """Handle Google OAuth callback for frontend users."""
    try:
        token = await oauth.google.authorize_access_token(request)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"OAuth error: {exc}")

    user_info = token.get("userinfo") or {}
    email     = (user_info.get("email") or "").lower().strip()
    name      = user_info.get("name") or email
    google_id = user_info.get("sub") or ""

    if not email:
        raise HTTPException(status_code=400, detail="Google did not return an email address.")

    # Upsert AppUser
    user = db.query(AppUser).filter(AppUser.email == email).first()
    if user:
        # Update Google info if missing
        if not user.oauth_sub:
            user.oauth_provider = "google"
            user.oauth_sub      = google_id
        user.last_login  = datetime.utcnow()
        user.last_active = datetime.utcnow()
        db.commit()
        action = "google_login"
    else:
        user = AppUser(
            email=email,
            full_name=name,
            is_active=True,
            oauth_provider="google",
            oauth_sub=google_id,
            last_login=datetime.utcnow(),
            last_active=datetime.utcnow(),
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        action = "google_register"

    jwt_token, _ = create_app_user_token(
        {"sub": str(user.id), "email": user.email},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    )

    log_security_event(
        db=db,
        action=action,
        event_type="oauth",
        user_type="frontend",
        app_user_id=user.id,
        details=f"Google OAuth: {email}",
        request=request,
    )

    return RedirectResponse(_redirect_with_token(FRONTEND_REDIRECT, jwt_token, name, email))


# ╔══════════════════════════════════════════════════════════════════════════════
# ║  ADMIN USER  — Google OAuth
# ╚══════════════════════════════════════════════════════════════════════════════

@router.get("/admin/google/login")
async def google_login_admin(request: Request):
    """Redirect admin to Google consent screen."""
    if not GOOGLE_CLIENT_ID:
        raise HTTPException(
            status_code=503,
            detail="Google OAuth is not configured. Set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET in .env"
        )
    redirect_uri = request.url_for("google_callback_admin")
    return await oauth.google.authorize_redirect(request, redirect_uri)


@router.get("/admin/google/callback", name="google_callback_admin")
async def google_callback_admin(request: Request, db: Session = Depends(get_db)):
    """Handle Google OAuth callback for admin users.
    The admin's Google email MUST already exist in AdminUser.email — no auto-provisioning."""
    try:
        token = await oauth.google.authorize_access_token(request)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"OAuth error: {exc}")

    user_info = token.get("userinfo") or {}
    email     = (user_info.get("email") or "").lower().strip()
    google_id = user_info.get("sub") or ""

    if not email:
        raise HTTPException(status_code=400, detail="Google did not return an email address.")

    # Admin MUST already exist — no auto-create for admins
    admin = db.query(AdminUser).filter(AdminUser.email == email).first()
    if not admin:
        raise HTTPException(
            status_code=403,
            detail="No admin account found for this Google email. Contact super admin."
        )
    if not admin.is_active:
        raise HTTPException(status_code=403, detail="Admin account is deactivated.")

    admin.last_login = datetime.utcnow()
    db.commit()

    token_data   = {"sub": str(admin.id), "username": admin.username}
    access_token  = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)

    log_security_event(
        db=db,
        action="admin_google_login",
        event_type="oauth",
        user_type="admin",
        admin_id=admin.id,
        details=f"Admin Google OAuth: {email}",
        request=request,
    )

    # Redirect to admin dashboard with tokens in query params
    import urllib.parse
    params = urllib.parse.urlencode({
        "access_token":  access_token,
        "refresh_token": refresh_token,
        "username":      admin.username,
        "email":         email,
    })
    return RedirectResponse(f"{ADMIN_REDIRECT}?{params}")

