# backend/auth/security.py
# JWT Authentication and Password Hashing

from datetime import datetime, timedelta
from typing import Optional
import uuid
import re
from jose import JWTError, jwt
import bcrypt as _bcrypt
from fastapi import Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
import os
import warnings
import logging

# Suppress passlib bcrypt version warnings and the "(trapped) error" stderr message
warnings.filterwarnings("ignore", message=".*bcrypt.*")
warnings.filterwarnings("ignore", category=UserWarning)
# Silence passlib's internal logger that prints the bcrypt __about__ traceback
logging.getLogger("passlib").setLevel(logging.CRITICAL)
logging.getLogger("passlib.handlers.bcrypt").setLevel(logging.CRITICAL)

from backend.database import get_db
from backend.models.admin import AdminUser, AuditLog, AppUser, TokenBlacklist

# ============================================
# SECURITY CONFIGURATION
# ============================================

# Secret key for JWT - MUST be set via ADMIN_SECRET_KEY environment variable in production
_fallback = "-".join(["kakumbi", "agri", "ai", "dev", "only", "change", "in", "prod", "2024"])
SECRET_KEY = os.getenv("ADMIN_SECRET_KEY", _fallback)
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60  # 1 hour
REFRESH_TOKEN_EXPIRE_DAYS = 7

# HTTP Bearer token scheme
security = HTTPBearer(auto_error=False)

# ============================================
# PASSWORD FUNCTIONS (direct bcrypt - no passlib)
# ============================================

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    try:
        plain_bytes = plain_password.encode("utf-8") if isinstance(plain_password, str) else plain_password
        hashed_bytes = hashed_password.encode("utf-8") if isinstance(hashed_password, str) else hashed_password
        return _bcrypt.checkpw(plain_bytes, hashed_bytes)
    except Exception:
        return False

def get_password_hash(password: str) -> str:
    """Hash a password"""
    password_bytes = password.encode("utf-8") if isinstance(password, str) else password
    salt = _bcrypt.gensalt(rounds=12)
    return _bcrypt.hashpw(password_bytes, salt).decode("utf-8")

# ============================================
# JWT TOKEN FUNCTIONS
# ============================================

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create a JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({
        "exp": expire,
        "iat": datetime.utcnow(),
        "type": "access"
    })
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def create_refresh_token(data: dict) -> str:
    """Create a JWT refresh token"""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({
        "exp": expire,
        "iat": datetime.utcnow(),
        "type": "refresh"
    })
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(token: str) -> Optional[dict]:
    """Verify and decode a JWT token"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None
    except Exception:
        return None

# ============================================
# AUTHENTICATION DEPENDENCIES
# ============================================

async def get_current_admin(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> AdminUser:
    """Get the current authenticated admin user"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if not credentials:
        raise credentials_exception

    token = credentials.credentials
    payload = verify_token(token)

    if payload is None:
        raise credentials_exception

    if payload.get("type") != "access":
        raise credentials_exception

    raw_sub = payload.get("sub")
    if raw_sub is None:
        raise credentials_exception

    # jose v3+ encodes sub as string; cast back to int safely
    try:
        admin_id = int(raw_sub)
    except (TypeError, ValueError):
        raise credentials_exception

    admin = db.query(AdminUser).filter(AdminUser.id == admin_id).first()
    if admin is None:
        raise credentials_exception

    if not admin.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin account is deactivated"
        )

    # Check if account is locked
    if admin.locked_until and admin.locked_until > datetime.utcnow():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Account locked until {admin.locked_until}"
        )

    return admin

def require_permission(permission_name: str):
    """Decorator to require a specific permission"""
    async def permission_checker(
        admin: AdminUser = Depends(get_current_admin)
    ) -> AdminUser:
        if not admin.has_permission(permission_name):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission '{permission_name}' required"
            )
        return admin
    return permission_checker

# ============================================
# AUDIT LOGGING  (legacy wrapper — kept for backward compatibility)
# ============================================

def log_admin_action(
    db: Session,
    admin_id: int,
    action: str,
    target_type: str = None,
    target_id: int = None,
    details: str = None,
    request: Request = None
):
    """Log an admin action for security audit (backward-compatible wrapper)."""
    return log_security_event(
        db=db,
        action=action,
        event_type="admin_action",
        user_type="admin",
        admin_id=admin_id,
        target_type=target_type,
        target_id=target_id,
        details=details,
        request=request,
    )

# ============================================
# ACCOUNT LOCKOUT
# ============================================

MAX_FAILED_ATTEMPTS = 5
LOCKOUT_DURATION_MINUTES = 30

def handle_failed_login(db: Session, admin: AdminUser):
    """Handle failed login attempt - increment counter and possibly lock account"""
    admin.failed_login_attempts += 1

    if admin.failed_login_attempts >= MAX_FAILED_ATTEMPTS:
        admin.locked_until = datetime.utcnow() + timedelta(minutes=LOCKOUT_DURATION_MINUTES)

    db.commit()

def handle_successful_login(db: Session, admin: AdminUser):
    """Reset failed login counter on successful login"""
    admin.failed_login_attempts = 0
    admin.locked_until = None
    admin.last_login = datetime.utcnow()
    db.commit()


# ============================================
# FRONTEND APP-USER JWT
# ============================================

def create_app_user_token(data: dict, expires_delta: Optional[timedelta] = None) -> tuple[str, str]:
    """Create a JWT access token for a regular (frontend) user.
    Returns (token, jti) so the jti can be blacklisted on logout."""
    to_encode = data.copy()
    jti = str(uuid.uuid4())
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({
        "exp":  expire,
        "iat":  datetime.utcnow(),
        "type": "user_access",
        "jti":  jti,
    })
    token = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return token, jti


def verify_app_user_token(token: str, db: Session) -> Optional[dict]:
    """Verify a frontend user JWT and ensure it has not been blacklisted."""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError:
        return None

    if payload.get("type") != "user_access":
        return None

    jti = payload.get("jti")
    if jti:
        revoked = db.query(TokenBlacklist).filter(TokenBlacklist.jti == jti).first()
        if revoked:
            return None

    return payload


def blacklist_token(db: Session, jti: str, expires_at: datetime, user_type: str = "frontend"):
    """Add a JWT jti to the blacklist (logout invalidation)."""
    entry = TokenBlacklist(jti=jti, expires_at=expires_at, user_type=user_type)
    db.add(entry)
    db.commit()


def cleanup_expired_blacklist(db: Session):
    """Remove expired blacklist entries (call periodically on startup)."""
    db.query(TokenBlacklist).filter(TokenBlacklist.expires_at < datetime.utcnow()).delete()
    db.commit()


# ============================================
# APP USER AUTH DEPENDENCY
# ============================================

async def get_current_app_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> AppUser:
    """Dependency: get the currently authenticated frontend user."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate user credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if not credentials:
        raise credentials_exception

    payload = verify_app_user_token(credentials.credentials, db)
    if payload is None:
        raise credentials_exception

    try:
        user_id = int(payload.get("sub"))
    except (TypeError, ValueError):
        raise credentials_exception

    user = db.query(AppUser).filter(AppUser.id == user_id).first()
    if user is None or not user.is_active:
        raise credentials_exception

    if user.locked_until and user.locked_until > datetime.utcnow():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Account locked until {user.locked_until}"
        )
    return user


# ============================================
# UNIFIED SECURITY EVENT LOGGER
# ============================================

SUSPICIOUS_UA_PATTERNS = [
    r"curl/", r"python-requests", r"PostmanRuntime", r"insomnia",
    r"wget/", r"httpie/", r"Go-http-client", r"okhttp",
]


def is_suspicious_request(request: Request) -> bool:
    """Return True if the request looks like an automated/dev-tool probe."""
    ua = request.headers.get("user-agent", "")
    return any(re.search(p, ua, re.IGNORECASE) for p in SUSPICIOUS_UA_PATTERNS)


def log_security_event(
    db: Session,
    action: str,
    event_type: str = "admin_action",
    user_type: str = "admin",
    admin_id: Optional[int] = None,
    app_user_id: Optional[int] = None,
    target_type: Optional[str] = None,
    target_id: Optional[int] = None,
    details: Optional[str] = None,
    request: Optional[Request] = None,
    is_suspicious: bool = False,
):
    """Write a unified audit log entry for any user type or event."""
    ip_address = None
    user_agent = None

    if request:
        # Respect X-Forwarded-For in case of reverse proxy
        forwarded = request.headers.get("x-forwarded-for")
        ip_address = forwarded.split(",")[0].strip() if forwarded else (
            request.client.host if request.client else None
        )
        user_agent = request.headers.get("user-agent", "")[:512]
        if not is_suspicious:
            is_suspicious = is_suspicious_request(request)

    log_entry = AuditLog(
        admin_id=admin_id,
        app_user_id=app_user_id,
        user_type=user_type,
        action=action,
        event_type=event_type,
        target_type=target_type,
        target_id=target_id,
        details=details,
        ip_address=ip_address,
        user_agent=user_agent,
        is_suspicious=is_suspicious,
    )
    db.add(log_entry)
    try:
        db.commit()
    except Exception:
        db.rollback()
    return log_entry


