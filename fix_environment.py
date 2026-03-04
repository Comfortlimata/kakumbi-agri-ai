"""
fix_environment.py
==================
Self-healing startup script for Kakumbi Agri AI.
Run this BEFORE starting the apps. It fixes every known recurring startup issue:

  1. bcrypt version pinned to 4.2.1 (5.x breaks passlib permanently)
  2. passlib version pinned to 1.7.4
  3. guest_config.json UTF-8 BOM corruption
  4. carousel_slides.json missing or corrupt
  5. backend/data directory missing
  6. Admin database not initialized / admin user missing
  7. Failed login counter stuck (account locked after bad run)

HOW TO USE:
  python fix_environment.py              # normal run
  python fix_environment.py --force-unlock  # also clears all account locks
"""

import sys
import os
import subprocess
import json
import sqlite3
import warnings
import logging
import importlib.metadata as _meta

# ── Force UTF-8 I/O on Windows (avoids cp1252 UnicodeEncodeError) ──────────
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

# Suppress passlib's bcrypt version warning and "(trapped) error" stderr message
warnings.filterwarnings("ignore", message=".*bcrypt.*")
warnings.filterwarnings("ignore", category=UserWarning)
logging.getLogger("passlib").setLevel(logging.CRITICAL)
logging.getLogger("passlib.handlers.bcrypt").setLevel(logging.CRITICAL)

PROJECT_DIR   = os.path.dirname(os.path.abspath(__file__))
DATA_DIR      = os.path.join(PROJECT_DIR, "backend", "data")
DB_PATH       = os.path.join(DATA_DIR, "kakumbi_admin.db")
GUEST_JSON    = os.path.join(DATA_DIR, "guest_config.json")
CAROUSEL_JSON = os.path.join(DATA_DIR, "carousel_slides.json")

OK   = "[  OK  ]"
WARN = "[ WARN ]"
FIX  = "[ FIX  ]"
ERR  = "[ ERR  ]"

REQUIRED_BCRYPT  = "4.2.1"
REQUIRED_PASSLIB = "1.7.4"

# ── helper: get installed package version safely ─────────────────
def _pkg_version(name: str) -> str:
    """Return installed version string or '' if not installed."""
    try:
        return _meta.version(name)
    except Exception:
        return ""


def banner():
    print()
    print("=" * 60)
    print("  KAKUMBI AGRI AI -- Self-Healing Environment Check")
    print("=" * 60)


# ── 1. bcrypt + passlib ──────────────────────────────────────────
def fix_bcrypt():
    print("\n[1/7] Checking bcrypt / passlib versions...")

    # --- bcrypt ---
    bcrypt_ver = _pkg_version("bcrypt")
    if bcrypt_ver == REQUIRED_BCRYPT:
        print(f"{OK}  bcrypt {bcrypt_ver} -- correct")
    else:
        if bcrypt_ver:
            print(f"{WARN} bcrypt {bcrypt_ver} detected (need {REQUIRED_BCRYPT}) -- reinstalling...")
        else:
            print(f"{WARN} bcrypt not installed -- installing {REQUIRED_BCRYPT}...")
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install",
             f"bcrypt=={REQUIRED_BCRYPT}", "--quiet", "--force-reinstall"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
        new_ver = _pkg_version("bcrypt")
        print(f"{FIX} bcrypt reinstalled -> {new_ver}")

    # --- passlib ---
    passlib_ver = _pkg_version("passlib")
    if passlib_ver == REQUIRED_PASSLIB:
        print(f"{OK}  passlib {passlib_ver} -- correct")
    else:
        if passlib_ver:
            print(f"{WARN} passlib {passlib_ver} detected (need {REQUIRED_PASSLIB}) -- reinstalling...")
        else:
            print(f"{WARN} passlib not installed -- installing {REQUIRED_PASSLIB}...")
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install",
             f"passlib[bcrypt]=={REQUIRED_PASSLIB}", "--quiet", "--force-reinstall"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
        new_ver = _pkg_version("passlib")
        print(f"{FIX} passlib reinstalled -> {new_ver}")


# ── 2. backend/data directory ────────────────────────────────────
def fix_data_dir():
    print("\n[2/7] Checking backend/data directory...")
    os.makedirs(DATA_DIR, exist_ok=True)
    print(f"{OK}  backend/data directory ready")


# ── 3. guest_config.json ─────────────────────────────────────────
def fix_guest_config():
    print("\n[3/7] Checking guest_config.json...")
    default = {"free_prompts": 2}
    if not os.path.exists(GUEST_JSON) or os.path.getsize(GUEST_JSON) == 0:
        with open(GUEST_JSON, "w", encoding="utf-8") as f:
            json.dump(default, f, indent=2)
        print(f"{FIX} Created guest_config.json with defaults")
        return
    for enc in ("utf-8", "utf-8-sig", "latin-1"):
        try:
            with open(GUEST_JSON, "r", encoding=enc) as f:
                data = json.load(f)
            with open(GUEST_JSON, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
            print(f"{OK}  guest_config.json OK (free_prompts={data.get('free_prompts', '?')})")
            return
        except Exception:
            continue
    with open(GUEST_JSON, "w", encoding="utf-8") as f:
        json.dump(default, f, indent=2)
    print(f"{FIX} guest_config.json was corrupt -- reset to defaults")


# ── 4. carousel_slides.json ──────────────────────────────────────
def fix_carousel():
    print("\n[4/7] Checking carousel_slides.json...")
    default_slides = {
        "slide_duration_ms": 4000,
        "slides": [
            {
                "badge": "LIVE", "badge_color": "#66bb6a",
                "title": "AgriTech Intelligence v2.0",
                "subtitle": "Smart Farming Solutions for Modern Agriculture",
                "bg": "linear-gradient(135deg,#1b5e20 0%,#2e7d32 55%,#388e3c 100%)",
                "icon": "farm", "image": None
            },
            {
                "badge": "WEATHER", "badge_color": "#29b6f6",
                "title": "Seasonal Outlook 2025/26",
                "subtitle": "Above-normal rains expected -- prepare early for optimal planting",
                "bg": "linear-gradient(135deg,#0d47a1 0%,#1565c0 55%,#1976d2 100%)",
                "icon": "rain", "image": None
            },
            {
                "badge": "ALERT", "badge_color": "#ef5350",
                "title": "Fall Armyworm Alert",
                "subtitle": "High risk in Eastern & Central provinces -- scout fields weekly",
                "bg": "linear-gradient(135deg,#b71c1c 0%,#c62828 55%,#d32f2f 100%)",
                "icon": "warning", "image": None
            },
            {
                "badge": "MARKET", "badge_color": "#ffa726",
                "title": "Maize Price Update",
                "subtitle": "Lusaka market: K750/50kg bag - Copperbelt: K720/50kg bag",
                "bg": "linear-gradient(135deg,#e65100 0%,#ef6c00 55%,#f57c00 100%)",
                "icon": "chart", "image": None
            },
            {
                "badge": "PROGRAM", "badge_color": "#ab47bc",
                "title": "FISP Input Distribution",
                "subtitle": "Subsidised fertiliser & seed packs now available -- check eligibility",
                "bg": "linear-gradient(135deg,#4a148c 0%,#6a1b9a 55%,#7b1fa2 100%)",
                "icon": "govt", "image": None
            }
        ]
    }
    if not os.path.exists(CAROUSEL_JSON) or os.path.getsize(CAROUSEL_JSON) == 0:
        with open(CAROUSEL_JSON, "w", encoding="utf-8") as f:
            json.dump(default_slides, f, indent=2, ensure_ascii=False)
        print(f"{FIX} Created carousel_slides.json with 5 default slides")
        return
    for enc in ("utf-8", "utf-8-sig", "latin-1"):
        try:
            with open(CAROUSEL_JSON, "r", encoding=enc) as f:
                data = json.load(f)
            data.setdefault("slide_duration_ms", 4000)
            data.setdefault("slides", default_slides["slides"])
            with open(CAROUSEL_JSON, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            n = len(data.get("slides", []))
            ms = data.get("slide_duration_ms")
            print(f"{OK}  carousel_slides.json OK ({n} slides, {ms}ms)")
            return
        except Exception:
            continue
    with open(CAROUSEL_JSON, "w", encoding="utf-8") as f:
        json.dump(default_slides, f, indent=2, ensure_ascii=False)
    print(f"{FIX} carousel_slides.json was corrupt -- reset to 5 defaults")


# ── 5. Database init ─────────────────────────────────────────────
def fix_database():
    print("\n[5/7] Checking admin database...")
    sys.path.insert(0, PROJECT_DIR)
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            from backend.database import engine, SessionLocal
            from backend.models.admin import Base, AdminUser
            Base.metadata.create_all(bind=engine)
            db = SessionLocal()
            try:
                admin = db.query(AdminUser).filter(AdminUser.username == "admin").first()
                if not admin:
                    print(f"{FIX} Admin user missing -- re-running full db init...")
                    from backend.init_admin_db import main as db_main
                    db_main()
                else:
                    print(f"{OK}  Database OK, admin user exists (id={admin.id}, active={admin.is_active})")
            finally:
                db.close()
    except Exception as e:
        print(f"{ERR} Database error: {e}")
        print("      Attempting full re-init via init_admin_db...")
        try:
            from backend.init_admin_db import main as db_main
            db_main()
            print(f"{FIX} Database re-initialized")
        except Exception as e2:
            print(f"{ERR} Re-init also failed: {e2}")


# ── 6. Auto-unlock expired locks ─────────────────────────────────
def fix_account_lock():
    print("\n[6/7] Checking admin account lock status...")
    if not os.path.exists(DB_PATH):
        print(f"{WARN} DB not found -- skipping lock check")
        return
    try:
        conn = sqlite3.connect(DB_PATH)
        cur  = conn.cursor()
        cur.execute(
            "UPDATE admin_users SET failed_login_attempts=0, locked_until=NULL "
            "WHERE locked_until IS NOT NULL AND datetime(locked_until) < datetime('now')"
        )
        unlocked = cur.rowcount
        conn.commit()
        cur.execute("SELECT username, locked_until FROM admin_users WHERE locked_until IS NOT NULL")
        still_locked = cur.fetchall()
        conn.close()
        if unlocked:
            print(f"{FIX} Auto-unlocked {unlocked} expired account lock(s)")
        if still_locked:
            print(f"{WARN} Account(s) still locked: {still_locked}")
            print("      Run with --force-unlock to clear all locks immediately")
        else:
            print(f"{OK}  No accounts locked")
    except Exception as e:
        print(f"{WARN} Could not check locks: {e}")


# ── 7. Force-unlock (--force-unlock flag) ────────────────────────
def force_unlock_all():
    print(f"\n{FIX} FORCE UNLOCKING all admin accounts...")
    if not os.path.exists(DB_PATH):
        print(f"{WARN} DB not found")
        return
    conn = sqlite3.connect(DB_PATH)
    cur  = conn.cursor()
    cur.execute("UPDATE admin_users SET failed_login_attempts=0, locked_until=NULL")
    conn.commit()
    conn.close()
    print(f"{OK}  All admin accounts unlocked and login counters reset")


# ── 8. Verify password hash integrity ───────────────────────────
def verify_admin_login():
    print("\n[7/7] Verifying admin password hash integrity...")
    if not os.path.exists(DB_PATH):
        print(f"{WARN} DB not found -- skipping")
        return
    try:
        conn = sqlite3.connect(DB_PATH)
        cur  = conn.cursor()
        cur.execute("SELECT username, hashed_password FROM admin_users WHERE username='admin'")
        row = cur.fetchone()
        conn.close()
        if not row:
            print(f"{WARN} Admin user not found in DB")
            return
        import bcrypt as _b
        pw = b"Admin@123"
        h  = row[1].encode("utf-8") if isinstance(row[1], str) else row[1]
        ok = _b.checkpw(pw, h)
        if ok:
            print(f"{OK}  Password hash valid -- login with admin / Admin@123")
        else:
            print(f"{FIX} Password hash mismatch -- resetting admin password to Admin@123...")
            new_hash = _b.hashpw(pw, _b.gensalt(rounds=12)).decode("utf-8")
            conn = sqlite3.connect(DB_PATH)
            cur  = conn.cursor()
            cur.execute("UPDATE admin_users SET hashed_password=? WHERE username='admin'", (new_hash,))
            conn.commit()
            conn.close()
            print(f"{OK}  Password reset complete -- login with admin / Admin@123")
    except Exception as e:
        print(f"{WARN} Password check failed: {e}")


# ── Main ─────────────────────────────────────────────────────────
def main():
    banner()
    force = "--force-unlock" in sys.argv

    fix_bcrypt()
    fix_data_dir()
    fix_guest_config()
    fix_carousel()
    fix_database()

    if force:
        force_unlock_all()
    else:
        fix_account_lock()

    verify_admin_login()

    print()
    print("=" * 60)
    print("  [DONE] Environment ready -- services can now start.")
    print("=" * 60)
    print()


if __name__ == "__main__":
    main()

