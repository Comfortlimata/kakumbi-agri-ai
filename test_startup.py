"""Quick startup test - run to check all imports work."""
import sys
import os
import warnings
import logging
import importlib.metadata as _meta

# Suppress passlib bcrypt version warning and "(trapped) error" traceback
warnings.filterwarnings("ignore", message=".*bcrypt.*")
warnings.filterwarnings("ignore", category=UserWarning)
logging.getLogger("passlib").setLevel(logging.CRITICAL)
logging.getLogger("passlib.handlers.bcrypt").setLevel(logging.CRITICAL)

os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("Testing imports...")

try:
    import bcrypt
    ver = _meta.version("bcrypt")
    print(f"  [OK] bcrypt {ver}")
except Exception as e:
    print(f"  [FAIL] bcrypt: {e}")

try:
    import passlib
    ver = _meta.version("passlib")
    print(f"  [OK] passlib {ver}")
except Exception as e:
    print(f"  [FAIL] passlib: {e}")

try:
    from passlib.context import CryptContext
    ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")
    h = ctx.hash("Admin@123")
    ok = ctx.verify("Admin@123", h)
    print(f"  [OK] passlib CryptContext works (verify={ok})")
except Exception as e:
    print(f"  [FAIL] passlib CryptContext: {e}")

try:
    from backend.database import engine, SessionLocal
    print(f"  [OK] database engine created")
except Exception as e:
    print(f"  [FAIL] database: {e}")

try:
    from backend.auth.security import verify_password, get_password_hash
    h2 = get_password_hash("Admin@123")
    ok2 = verify_password("Admin@123", h2)
    print(f"  [OK] security module (hash+verify={ok2})")
except Exception as e:
    print(f"  [FAIL] security: {e}")

try:
    from backend.main import app
    print(f"  [OK] FastAPI app loaded")
except Exception as e:
    print(f"  [FAIL] backend.main: {e}")

print("\nAll checks complete.")
