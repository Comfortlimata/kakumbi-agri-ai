"""
backend/scripts/migrate_users_to_db.py
One-time script: migrates users from backend/data/app_users.json → SQLite AppUser rows.
Run ONCE after the DB schema is updated.
"""
import os
import sys
import json
import shutil
from datetime import datetime

# Ensure project root is on the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from backend.database import init_db, SessionLocal
from backend.models.admin import AppUser

_DATA_DIR   = os.path.join(os.path.dirname(__file__), "..", "data")
_USERS_FILE = os.path.join(_DATA_DIR, "app_users.json")
_BAK_FILE   = _USERS_FILE + ".bak"


def run():
    print("[*] Initialising DB tables ...")
    init_db()
    db = SessionLocal()

    if not os.path.exists(_USERS_FILE):
        print("[i] No app_users.json found -- nothing to migrate.")
        db.close()
        return

    with open(_USERS_FILE, "r", encoding="utf-8") as f:
        users_json = json.load(f)

    migrated = 0
    skipped  = 0
    for email, u in users_json.items():
        existing = db.query(AppUser).filter(AppUser.email == email).first()
        if existing:
            # Update password hash if missing
            if not existing.hashed_password and u.get("password_hash"):
                existing.hashed_password = u["password_hash"]
                db.commit()
            skipped += 1
            continue

        last_login_val = None
        raw_ll = u.get("last_login")
        if raw_ll:
            try:
                last_login_val = datetime.fromisoformat(raw_ll)
            except Exception:
                pass

        created_at_val = None
        raw_ca = u.get("created_at")
        if raw_ca:
            try:
                created_at_val = datetime.fromisoformat(raw_ca)
            except Exception:
                pass

        app_user = AppUser(
            email=email,
            full_name=u.get("name", ""),
            hashed_password=u.get("password_hash"),
            is_active=True,
            last_login=last_login_val,
            created_at=created_at_val or datetime.utcnow(),
        )
        db.add(app_user)
        migrated += 1

    db.commit()
    db.close()

    # Back up the JSON file
    shutil.copy2(_USERS_FILE, _BAK_FILE)
    print(f"[OK] Migration complete: {migrated} users migrated, {skipped} already existed.")
    print(f"[BAK] Original file backed up to: {_BAK_FILE}")


if __name__ == "__main__":
    run()

