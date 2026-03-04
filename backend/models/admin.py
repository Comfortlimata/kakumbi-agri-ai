# backend/models/admin.py
# Database models for Admin Section

from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Table, Text, Float, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.ext.declarative import declarative_base

# Create Base here to avoid circular imports
Base = declarative_base()

# ============================================
# ASSOCIATION TABLES
# ============================================

# Many-to-many: Roles <-> Permissions
role_permissions = Table(
    'role_permissions', Base.metadata,
    Column('role_id', Integer, ForeignKey('admin_roles.id', ondelete='CASCADE')),
    Column('permission_id', Integer, ForeignKey('permissions.id', ondelete='CASCADE'))
)

# ============================================
# PERMISSION MODEL
# ============================================
class Permission(Base):
    __tablename__ = "permissions"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)  # e.g., "manage_users"
    description = Column(String(255))
    category = Column(String(50))  # e.g., "users", "content", "analytics"

    def __repr__(self):
        return f"<Permission(name='{self.name}')>"

# ============================================
# ADMIN ROLE MODEL
# ============================================
class AdminRole(Base):
    __tablename__ = "admin_roles"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False)  # e.g., "super_admin", "moderator"
    description = Column(String(255))
    is_system_role = Column(Boolean, default=False)  # Prevent deletion of system roles
    created_at = Column(DateTime, server_default=func.now())

    permissions = relationship("Permission", secondary=role_permissions, backref="roles")
    admins = relationship("AdminUser", back_populates="role")

    def __repr__(self):
        return f"<AdminRole(name='{self.name}')>"

    def has_permission(self, permission_name: str) -> bool:
        return any(p.name == permission_name for p in self.permissions)

# ============================================
# ADMIN USER MODEL
# ============================================
class AdminUser(Base):
    __tablename__ = "admin_users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(100))
    role_id = Column(Integer, ForeignKey('admin_roles.id'))
    is_active = Column(Boolean, default=True)
    is_2fa_enabled = Column(Boolean, default=False)
    totp_secret = Column(String(32), nullable=True)  # For 2FA
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())
    last_login = Column(DateTime, nullable=True)
    failed_login_attempts = Column(Integer, default=0)
    locked_until = Column(DateTime, nullable=True)

    role = relationship("AdminRole", back_populates="admins")
    audit_logs = relationship("AuditLog", back_populates="admin")

    def __repr__(self):
        return f"<AdminUser(username='{self.username}', role='{self.role.name if self.role else None}')>"

    def has_permission(self, permission_name: str) -> bool:
        if self.role:
            return self.role.has_permission(permission_name)
        return False

# ============================================
# AUDIT LOG MODEL  (unified — admin + frontend users)
# ============================================
class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    # Who performed the action
    admin_id = Column(Integer, ForeignKey('admin_users.id'), nullable=True)
    app_user_id = Column(Integer, ForeignKey('app_users.id'), nullable=True)
    user_type = Column(String(20), default='admin')       # "admin" | "frontend" | "guest"
    # What happened
    action = Column(String(100), nullable=False)           # e.g., "login", "logout", "register"
    event_type = Column(String(50), nullable=True)         # "login"|"logout"|"register"|"oauth"|"suspicious"|"admin_action"
    target_type = Column(String(50))
    target_id = Column(Integer)
    details = Column(Text)
    # Where from
    ip_address = Column(String(45))                        # IPv6 compatible
    user_agent = Column(String(512))
    is_suspicious = Column(Boolean, default=False)         # Flagged as suspicious
    timestamp = Column(DateTime, server_default=func.now())

    admin = relationship("AdminUser", back_populates="audit_logs", foreign_keys=[admin_id])

    def __repr__(self):
        return f"<AuditLog(action='{self.action}', user_type='{self.user_type}')>"

# ============================================
# TOKEN BLACKLIST (logout invalidation)
# ============================================
class TokenBlacklist(Base):
    __tablename__ = "token_blacklist"

    id = Column(Integer, primary_key=True, index=True)
    jti = Column(String(64), unique=True, nullable=False, index=True)  # JWT ID
    user_type = Column(String(20))   # "admin" | "frontend"
    expires_at = Column(DateTime, nullable=False)
    revoked_at = Column(DateTime, server_default=func.now())

    def __repr__(self):
        return f"<TokenBlacklist(jti='{self.jti}')>"

# ============================================
# APP USER MODEL (Regular farmers/users)
# ============================================
class AppUser(Base):
    __tablename__ = "app_users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=True)
    phone_number = Column(String(20), unique=True, nullable=True)
    email = Column(String(100), unique=True, nullable=True)
    full_name = Column(String(100))
    province = Column(String(50))
    district = Column(String(50))
    farm_size_ha = Column(Float)
    primary_crop = Column(String(50))
    language_preference = Column(String(10), default='en')
    is_active = Column(Boolean, default=True)
    is_blocked = Column(Boolean, default=False)
    block_reason = Column(String(255))
    created_at = Column(DateTime, server_default=func.now())
    last_active = Column(DateTime)
    last_login = Column(DateTime, nullable=True)
    # Auth fields (added for proper JWT auth)
    hashed_password = Column(String(255), nullable=True)
    failed_login_attempts = Column(Integer, default=0)
    locked_until = Column(DateTime, nullable=True)
    # Google OAuth fields
    oauth_provider = Column(String(20), nullable=True)    # "google" | None
    oauth_sub = Column(String(100), nullable=True)        # Google user ID

    usage_analytics = relationship("UsageAnalytics", back_populates="user")

    def __repr__(self):
        return f"<AppUser(username='{self.username}', email='{self.email}')>"

# ============================================
# USAGE ANALYTICS MODEL
# ============================================
class UsageAnalytics(Base):
    __tablename__ = "usage_analytics"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('app_users.id'), nullable=True)
    session_id = Column(String(100))  # Anonymous session tracking
    feature_used = Column(String(50))  # e.g., "crop_analyzer", "market_intel", "chatbot"
    action = Column(String(100))  # e.g., "query_submitted", "advice_generated"
    details = Column(JSON)  # Store any additional data as JSON
    province = Column(String(50))
    language = Column(String(10))
    device_type = Column(String(20))  # "mobile", "desktop", "tablet"
    timestamp = Column(DateTime, server_default=func.now())

    user = relationship("AppUser", back_populates="usage_analytics")

    def __repr__(self):
        return f"<UsageAnalytics(feature='{self.feature_used}', action='{self.action}')>"

# ============================================
# TREATMENT PLAN MODEL (Advice Content)
# ============================================
class TreatmentPlan(Base):
    __tablename__ = "treatment_plans"

    id = Column(Integer, primary_key=True, index=True)
    crop = Column(String(50), nullable=False)
    disease_or_issue = Column(String(100), nullable=False)
    symptoms = Column(Text)
    treatment_en = Column(Text, nullable=False)  # English treatment
    treatment_bem = Column(Text)  # Bemba translation
    treatment_ny = Column(Text)  # Nyanja translation
    treatment_to = Column(Text)  # Tonga translation
    treatment_lo = Column(Text)  # Lozi translation
    prevention_tips = Column(Text)
    severity_level = Column(String(20))  # "low", "medium", "high", "critical"
    is_verified = Column(Boolean, default=False)
    created_by = Column(Integer, ForeignKey('admin_users.id'))
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())

    def __repr__(self):
        return f"<TreatmentPlan(crop='{self.crop}', issue='{self.disease_or_issue}')>"

# ============================================
# MARKET PRICE FEED MODEL
# ============================================
class MarketPriceFeed(Base):
    __tablename__ = "market_price_feeds"

    id = Column(Integer, primary_key=True, index=True)
    commodity = Column(String(50), nullable=False)
    market_name = Column(String(100), nullable=False)
    province = Column(String(50), nullable=False)
    price_per_kg = Column(Float)
    price_per_50kg = Column(Float)
    currency = Column(String(10), default='ZMW')
    price_date = Column(DateTime, nullable=False)
    source = Column(String(100))  # e.g., "FRA", "manual_entry", "api"
    is_verified = Column(Boolean, default=False)
    created_by = Column(Integer, ForeignKey('admin_users.id'))
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())

    def __repr__(self):
        return f"<MarketPriceFeed(commodity='{self.commodity}', market='{self.market_name}')>"

# ============================================
# NOTIFICATION MODEL
# ============================================
class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    message = Column(Text, nullable=False)
    message_bem = Column(Text)  # Bemba translation
    message_ny = Column(Text)  # Nyanja translation
    message_to = Column(Text)  # Tonga translation
    message_lo = Column(Text)  # Lozi translation
    notification_type = Column(String(50))  # "alert", "advice", "market_update", "weather"
    target_provinces = Column(JSON)  # List of provinces, or null for all
    target_crops = Column(JSON)  # List of crops, or null for all
    priority = Column(String(20), default='normal')  # "low", "normal", "high", "urgent"
    is_active = Column(Boolean, default=True)
    expires_at = Column(DateTime)
    created_by = Column(Integer, ForeignKey('admin_users.id'))
    created_at = Column(DateTime, server_default=func.now())

    def __repr__(self):
        return f"<Notification(title='{self.title}', type='{self.notification_type}')>"

