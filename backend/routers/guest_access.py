# backend/routers/guest_access.py
# Guest session management — free prompt tracking + user auth for the main app
# SECURITY: passwords bcrypt-hashed, real JWT tokens (jose), DB-backed, logout blacklist, lockout

import secrets
import json
import os
from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, Header, Request, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
import bcrypt

from backend.database import get_db
from backend.models.admin import AppUser, TokenBlacklist
from backend.auth.security import (
    create_app_user_token,
    verify_app_user_token,
    blacklist_token,
    log_security_event,
    is_suspicious_request,
    get_current_app_user,
    ACCESS_TOKEN_EXPIRE_MINUTES,
    SECRET_KEY,
    ALGORITHM,
)

router = APIRouter(prefix="/api/guest", tags=["guest-access"])

# ── File-based storage for guest sessions and config only ─────────────────────
_DATA_DIR  = os.path.join(os.path.dirname(__file__), "..", "data")
_CFG_FILE  = os.path.join(_DATA_DIR, "guest_config.json")
_SESS_FILE = os.path.join(_DATA_DIR, "guest_sessions.json")

os.makedirs(_DATA_DIR, exist_ok=True)

MAX_FAILED_ATTEMPTS   = 5
LOCKOUT_DURATION_MINS = 30


# ── Password helpers ──────────────────────────────────────────────────────────

def _hash_password(plain: str) -> str:
    return bcrypt.hashpw(plain.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def _verify_password(plain: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))
    except Exception:
        return False


# ── JSON helpers ──────────────────────────────────────────────────────────────

def _read_json(path: str, default):
    try:
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception:
        pass
    return default


def _write_json(path: str, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def _get_config() -> dict:
    return _read_json(_CFG_FILE, {"free_prompts": 2})


def _save_config(cfg: dict):
    _write_json(_CFG_FILE, cfg)


def _get_sessions() -> dict:
    return _read_json(_SESS_FILE, {})


def _save_sessions(sess: dict):
    _write_json(_SESS_FILE, sess)


def _get_limit() -> int:
    return int(_get_config().get("free_prompts", 2))


# ── Guest session endpoints ───────────────────────────────────────────────────

@router.post("/session")
def get_or_create_session(
    request: Request,
    x_session_token: Optional[str] = Header(None),
):
    """Return current guest session state; create one if token is new/missing."""
    token    = x_session_token or secrets.token_hex(32)
    sessions = _get_sessions()
    limit    = _get_limit()

    if token not in sessions:
        sessions[token] = {
            "token":        token,
            "prompt_count": 0,
            "converted":    False,
            "ip":           request.client.host,
            "created_at":   datetime.utcnow().isoformat(),
            "last_seen":    datetime.utcnow().isoformat(),
        }
        _save_sessions(sessions)

    sess = sessions[token]
    sess["last_seen"] = datetime.utcnow().isoformat()
    _save_sessions(sessions)

    used    = sess["prompt_count"]
    blocked = (not sess["converted"]) and used >= limit

    return {
        "token":        token,
        "prompt_count": used,
        "limit":        limit,
        "remaining":    max(0, limit - used),
        "blocked":      blocked,
        "converted":    sess["converted"],
    }


@router.post("/prompt")
def use_prompt(x_session_token: str = Header(...)):
    """Increment prompt counter. Returns blocked=True when limit exceeded."""
    sessions = _get_sessions()
    limit    = _get_limit()

    if x_session_token not in sessions:
        sessions[x_session_token] = {
            "token":        x_session_token,
            "prompt_count": 0,
            "converted":    False,
            "created_at":   datetime.utcnow().isoformat(),
            "last_seen":    datetime.utcnow().isoformat(),
        }

    sess = sessions[x_session_token]

    if sess.get("converted"):
        return {"used": sess["prompt_count"], "limit": limit, "blocked": False, "remaining": 999}

    sess["prompt_count"] += 1
    sess["last_seen"]     = datetime.utcnow().isoformat()
    _save_sessions(sessions)

    used    = sess["prompt_count"]
    blocked = used > limit
    return {
        "used":      used,
        "limit":     limit,
        "remaining": max(0, limit - used),
        "blocked":   blocked,
    }


@router.post("/convert")
def convert_session(x_session_token: str = Header(...)):
    """Mark a guest session as converted (user logged in)."""
    sessions = _get_sessions()
    if x_session_token in sessions:
        sessions[x_session_token]["converted"] = True
        sessions[x_session_token]["last_seen"] = datetime.utcnow().isoformat()
        _save_sessions(sessions)
    return {"status": "converted"}


@router.get("/config")
def get_guest_config():
    return {"free_prompts": _get_limit()}


# ── User Registration ─────────────────────────────────────────────────────────

class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str


@router.post("/register")
def register_user(
    body: RegisterRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    email      = body.email.lower().strip()
    suspicious = is_suspicious_request(request)

    if len(body.password) < 6:
        raise HTTPException(status_code=400, detail="Password must be at least 6 characters.")

    existing = db.query(AppUser).filter(AppUser.email == email).first()
    if existing:
        raise HTTPException(status_code=409, detail="Email already registered.")

    user = AppUser(
        email=email,
        full_name=body.name.strip(),
        hashed_password=_hash_password(body.password),
        is_active=True,
        last_login=datetime.utcnow(),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token, jti = create_app_user_token(
        {"sub": str(user.id), "email": user.email},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    )

    log_security_event(
        db=db,
        action="user_register",
        event_type="register",
        user_type="frontend",
        app_user_id=user.id,
        details=f"New user registered: {email}",
        request=request,
        is_suspicious=suspicious,
    )

    return {
        "access_token": token,
        "token_type":   "bearer",
        "user": {"id": user.id, "name": user.full_name, "email": email},
    }


# ── User Login ────────────────────────────────────────────────────────────────

class LoginRequest(BaseModel):
    email: str
    password: str


@router.post("/login")
def login_user(
    body: LoginRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    email      = body.email.lower().strip()
    suspicious = is_suspicious_request(request)

    user = db.query(AppUser).filter(AppUser.email == email).first()

    if not user or not user.hashed_password:
        log_security_event(
            db=db,
            action="login_failed",
            event_type="login",
            user_type="frontend",
            details=f"Login attempt for unknown email: {email}",
            request=request,
            is_suspicious=suspicious,
        )
        raise HTTPException(status_code=401, detail="Invalid email or password.")

    # Account lockout check
    if user.locked_until and user.locked_until > datetime.utcnow():
        raise HTTPException(
            status_code=403,
            detail=f"Account locked. Try again after {user.locked_until.strftime('%H:%M:%S')} UTC"
        )

    if not _verify_password(body.password, user.hashed_password):
        user.failed_login_attempts = (user.failed_login_attempts or 0) + 1
        if user.failed_login_attempts >= MAX_FAILED_ATTEMPTS:
            user.locked_until = datetime.utcnow() + timedelta(minutes=LOCKOUT_DURATION_MINS)
        db.commit()

        log_security_event(
            db=db,
            action="login_failed",
            event_type="login",
            user_type="frontend",
            app_user_id=user.id,
            details=f"Failed login attempt #{user.failed_login_attempts}",
            request=request,
            is_suspicious=suspicious,
        )
        remaining = MAX_FAILED_ATTEMPTS - (user.failed_login_attempts or 0)
        raise HTTPException(
            status_code=401,
            detail=f"Invalid email or password. {max(0, remaining)} attempts remaining."
        )

    # Successful login
    user.failed_login_attempts = 0
    user.locked_until           = None
    user.last_login             = datetime.utcnow()
    user.last_active            = datetime.utcnow()
    db.commit()

    token, jti = create_app_user_token(
        {"sub": str(user.id), "email": user.email},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    )

    log_security_event(
        db=db,
        action="login",
        event_type="login",
        user_type="frontend",
        app_user_id=user.id,
        details=f"Successful login: {email}",
        request=request,
        is_suspicious=suspicious,
    )

    return {
        "access_token": token,
        "token_type":   "bearer",
        "user": {"id": user.id, "name": user.full_name, "email": email},
    }


# ── User Logout ───────────────────────────────────────────────────────────────

@router.post("/logout")
def logout_user(
    request: Request,
    db: Session = Depends(get_db),
    current_user: AppUser = Depends(get_current_app_user),
):
    """Invalidate the current JWT by blacklisting its jti."""
    from jose import jwt as _jwt
    auth_header = request.headers.get("Authorization", "")
    raw_token   = auth_header.replace("Bearer ", "").replace("bearer ", "")

    try:
        payload    = _jwt.decode(raw_token, SECRET_KEY, algorithms=[ALGORITHM])
        jti        = payload.get("jti")
        exp_ts     = payload.get("exp")
        if jti and exp_ts:
            expires_at = datetime.utcfromtimestamp(exp_ts)
            blacklist_token(db, jti, expires_at, user_type="frontend")
    except Exception:
        pass  # Token will expire naturally if decode fails

    log_security_event(
        db=db,
        action="logout",
        event_type="logout",
        user_type="frontend",
        app_user_id=current_user.id,
        details=f"User logged out: {current_user.email}",
        request=request,
    )
    return {"message": "Logged out successfully"}


# ── Admin-only: read/update guest limit & stats ───────────────────────────────

class LimitUpdate(BaseModel):
    free_prompts: int


@router.get("/admin/config")
def admin_get_config():
    return _get_config()


@router.put("/admin/config")
def admin_update_config(body: LimitUpdate):
    if not (0 <= body.free_prompts <= 50):
        raise HTTPException(400, "Limit must be 0–50.")
    cfg = _get_config()
    cfg["free_prompts"] = body.free_prompts
    _save_config(cfg)
    return cfg


@router.get("/admin/stats")
def admin_stats(db: Session = Depends(get_db)):
    sessions         = _get_sessions()
    limit            = _get_limit()
    total            = len(sessions)
    converted        = sum(1 for s in sessions.values() if s.get("converted"))
    blocked          = sum(
        1 for s in sessions.values()
        if not s.get("converted") and s.get("prompt_count", 0) >= limit
    )
    avg_prompts      = (
        round(sum(s.get("prompt_count", 0) for s in sessions.values()) / total, 1)
        if total else 0
    )
    registered_users = db.query(AppUser).count()

    return {
        "total":              total,
        "converted":          converted,
        "blocked_today":      blocked,
        "avg_prompts":        avg_prompts,
        "registered_users":   registered_users,
        "free_prompts_limit": limit,
    }
