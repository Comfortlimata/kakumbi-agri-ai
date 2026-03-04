# test_admin_imports.py
# Test script to check all admin module imports

import sys
sys.path.insert(0, '.')

print("Testing admin module imports...")
print("-" * 40)

try:
    print("1. Testing database module...")
    from backend.database import engine, SessionLocal, get_db, init_db
    print("   ✓ database.py OK")
except Exception as e:
    print(f"   ✗ database.py FAILED: {e}")

try:
    print("2. Testing models...")
    from backend.models.admin import Base, AdminUser, AdminRole, Permission
    print("   ✓ models/admin.py OK")
except Exception as e:
    print(f"   ✗ models/admin.py FAILED: {e}")

try:
    print("3. Testing auth security...")
    from backend.auth.security import get_password_hash, verify_password, create_access_token
    print("   ✓ auth/security.py OK")
except Exception as e:
    print(f"   ✗ auth/security.py FAILED: {e}")

try:
    print("4. Testing auth two_factor...")
    from backend.auth.two_factor import generate_totp_secret, verify_totp
    print("   ✓ auth/two_factor.py OK")
except Exception as e:
    print(f"   ✗ auth/two_factor.py FAILED: {e}")

try:
    print("5. Testing routers...")
    from backend.routers.admin_auth import router as auth_router
    from backend.routers.admin_users import router as users_router
    from backend.routers.admin_analytics import router as analytics_router
    from backend.routers.admin_content import router as content_router
    from backend.routers.admin_market import router as market_router
    from backend.routers.admin_notifications import router as notif_router
    print("   ✓ All routers OK")
except Exception as e:
    print(f"   ✗ Routers FAILED: {e}")

try:
    print("6. Testing main app import...")
    from backend.main import app
    print("   ✓ main.py OK")
except Exception as e:
    print(f"   ✗ main.py FAILED: {e}")

print("-" * 40)
print("Import test complete!")

