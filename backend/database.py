# backend/database.py
# Database configuration using SQLite for simplicity (can be upgraded to PostgreSQL)

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import os

# Database file location
DATABASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_URL = f"sqlite:///{DATABASE_DIR}/data/kakumbi_admin.db"

# Create engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},  # Required for SQLite
    echo=False  # Set to True for SQL debugging
)

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    """Dependency for FastAPI endpoints to get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """Initialize database tables"""
    from backend.models.admin import (
        Base, AdminUser, AdminRole, Permission, AuditLog, AppUser,
        UsageAnalytics, TreatmentPlan, MarketPriceFeed, Notification,
        TokenBlacklist
    )
    Base.metadata.create_all(bind=engine)

