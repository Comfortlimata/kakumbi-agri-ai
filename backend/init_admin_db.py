# backend/init_admin_db.py
# Initialize admin database with default roles, permissions, and admin user

from backend.database import engine, SessionLocal
from backend.models.admin import (
    Base, AdminUser, AdminRole, Permission, AuditLog,
    AppUser, UsageAnalytics, TreatmentPlan, MarketPriceFeed, Notification
)
from backend.auth.security import get_password_hash
import sys

def init_database():
    """Create all tables"""
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("✓ Tables created successfully")

def create_default_permissions(db):
    """Create default permissions"""
    permissions = [
        # User Management
        ("view_users", "View app users", "users"),
        ("manage_users", "Block/unblock users, reset passwords", "users"),
        ("view_admins", "View admin users", "admins"),
        ("manage_admins", "Create/edit/delete admin users", "admins"),

        # Content Management
        ("view_content", "View treatment plans and advice content", "content"),
        ("manage_content", "Create/edit/delete content", "content"),
        ("verify_content", "Mark content as verified", "content"),

        # Market Management
        ("view_market", "View market prices", "market"),
        ("manage_market", "Add/edit/delete market prices", "market"),
        ("verify_market", "Mark market prices as verified", "market"),

        # Notifications
        ("view_notifications", "View notifications", "notifications"),
        ("manage_notifications", "Create/edit/delete notifications", "notifications"),

        # Analytics
        ("view_analytics", "View usage analytics and reports", "analytics"),
        ("view_audit_logs", "View security audit logs", "analytics"),
        ("export_data", "Export data to CSV/Excel", "analytics"),

        # System
        ("system_settings", "Modify system settings", "system"),
    ]

    created_count = 0
    for name, description, category in permissions:
        existing = db.query(Permission).filter(Permission.name == name).first()
        if not existing:
            perm = Permission(name=name, description=description, category=category)
            db.add(perm)
            created_count += 1

    db.commit()
    print(f"✓ Created {created_count} permissions")
    return db.query(Permission).all()

def create_default_roles(db, permissions):
    """Create default roles with permissions"""
    # Super Admin - all permissions
    super_admin = db.query(AdminRole).filter(AdminRole.name == "super_admin").first()
    if not super_admin:
        super_admin = AdminRole(
            name="super_admin",
            description="Full system access",
            is_system_role=True
        )
        super_admin.permissions = permissions
        db.add(super_admin)
        print("✓ Created super_admin role")

    # Content Manager - content and market management
    content_manager = db.query(AdminRole).filter(AdminRole.name == "content_manager").first()
    if not content_manager:
        content_perms = [p for p in permissions if p.category in ["content", "market"]]
        content_manager = AdminRole(
            name="content_manager",
            description="Manage content and market prices",
            is_system_role=True
        )
        content_manager.permissions = content_perms
        db.add(content_manager)
        print("✓ Created content_manager role")

    # Moderator - user management and notifications
    moderator = db.query(AdminRole).filter(AdminRole.name == "moderator").first()
    if not moderator:
        mod_perms = [p for p in permissions if p.category in ["users", "notifications"] or p.name == "view_analytics"]
        moderator = AdminRole(
            name="moderator",
            description="Moderate users and send notifications",
            is_system_role=True
        )
        moderator.permissions = mod_perms
        db.add(moderator)
        print("✓ Created moderator role")

    # Viewer - read-only access
    viewer = db.query(AdminRole).filter(AdminRole.name == "viewer").first()
    if not viewer:
        view_perms = [p for p in permissions if p.name.startswith("view_")]
        viewer = AdminRole(
            name="viewer",
            description="Read-only access to dashboard",
            is_system_role=True
        )
        viewer.permissions = view_perms
        db.add(viewer)
        print("✓ Created viewer role")

    db.commit()
    return db.query(AdminRole).filter(AdminRole.name == "super_admin").first()

def create_default_admin(db, super_admin_role):
    """Create default super admin user"""
    existing = db.query(AdminUser).filter(AdminUser.username == "admin").first()
    if existing:
        print("ℹ Default admin already exists")
        return existing

    admin = AdminUser(
        username="admin",
        email="admin@kakumbi-agri.ai",
        hashed_password=get_password_hash("Admin@123"),  # Change this in production!
        full_name="System Administrator",
        role_id=super_admin_role.id,
        is_active=True
    )
    db.add(admin)
    db.commit()
    print("✓ Created default admin user")
    print("  Username: admin")
    print("  Password: Admin@123")
    print("  ⚠️  CHANGE THIS PASSWORD IMMEDIATELY!")
    return admin

def create_sample_data(db):
    """Create some sample data for testing"""
    # Sample Treatment Plans
    existing_plans = db.query(TreatmentPlan).count()
    if existing_plans == 0:
        sample_plans = [
            TreatmentPlan(
                crop="Maize",
                disease_or_issue="Fall Armyworm",
                symptoms="Irregular holes in leaves, sawdust-like frass, caterpillars in whorl",
                treatment_en="1. Scout fields early morning or late evening. 2. Apply neem-based pesticide or recommended insecticide. 3. Practice crop rotation.",
                treatment_ny="1. Yangʼanani minda mmawa kapena madzulo. 2. Ikani mankhwala a neem kapena mankhwala otsutsa tizilombo. 3. Sinthani mbewu.",
                severity_level="high",
                is_verified=True
            ),
            TreatmentPlan(
                crop="Maize",
                disease_or_issue="Maize Streak Virus",
                symptoms="Yellow streaks on leaves parallel to veins, stunted growth",
                treatment_en="1. Remove and destroy infected plants. 2. Control leafhopper vectors. 3. Plant resistant varieties.",
                severity_level="medium",
                is_verified=True
            ),
            TreatmentPlan(
                crop="Cassava",
                disease_or_issue="Cassava Mosaic Disease",
                symptoms="Leaf distortion, yellow/white mosaic pattern, stunted plants",
                treatment_en="1. Use disease-free planting material. 2. Remove infected plants. 3. Control whitefly vectors.",
                severity_level="high",
                is_verified=True
            ),
        ]
        for plan in sample_plans:
            db.add(plan)
        db.commit()
        print(f"✓ Created {len(sample_plans)} sample treatment plans")

    # Sample Notifications
    existing_notifications = db.query(Notification).count()
    if existing_notifications == 0:
        sample_notifications = [
            Notification(
                title="Welcome to Kakumbi Agri AI",
                message="Get personalized farming advice, market prices, and weather updates for your region.",
                notification_type="advice",
                priority="normal",
                is_active=True
            ),
            Notification(
                title="Planting Season Advisory",
                message="The 2024/25 planting season has begun. Ensure you have quality seeds and fertilizer ready.",
                message_ny="Nyengo yodzala ya 2024/25 yayamba. Onetsetsani muli ndi mbewu zabwino ndi feteleza.",
                notification_type="advice",
                priority="high",
                target_provinces=["Central", "Eastern", "Lusaka"],
                is_active=True
            ),
        ]
        for notif in sample_notifications:
            db.add(notif)
        db.commit()
        print(f"✓ Created {len(sample_notifications)} sample notifications")

def main():
    """Main initialization function"""
    print("\n" + "="*50)
    print("  KAKUMBI AGRI AI - Admin Database Setup")
    print("="*50 + "\n")

    # Create tables
    init_database()

    # Create session
    db = SessionLocal()

    try:
        # Create permissions
        permissions = create_default_permissions(db)

        # Create roles
        super_admin_role = create_default_roles(db, permissions)

        # Create default admin
        create_default_admin(db, super_admin_role)

        # Create sample data
        create_sample_data(db)

        print("\n" + "="*50)
        print("  ✓ Database initialization complete!")
        print("="*50)
        print("\nYou can now:")
        print("1. Start the backend: python -m uvicorn backend.main:app --reload")
        print("2. Start the admin UI: streamlit run admin_app.py")
        print("3. Login with: admin / Admin@123")
        print("\n⚠️  Remember to change the default password!\n")

    except Exception as e:
        print(f"\n❌ Error during initialization: {e}")
        db.rollback()
        sys.exit(1)
    finally:
        db.close()

if __name__ == "__main__":
    main()

