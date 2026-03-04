# backend/scripts/alter_tables.py
# One-time SQLite ALTER TABLE migration — adds new columns to existing tables.
# Safe to run multiple times (skips columns that already exist).
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from sqlalchemy import text
from backend.database import engine

NEW_COLUMNS = [
    # (table, column, sql_type, default)
    ("app_users", "last_login",             "DATETIME",      None),
    ("app_users", "hashed_password",        "VARCHAR(255)",  None),
    ("app_users", "failed_login_attempts",  "INTEGER",       "0"),
    ("app_users", "locked_until",           "DATETIME",      None),
    ("app_users", "oauth_provider",         "VARCHAR(20)",   None),
    ("app_users", "oauth_sub",              "VARCHAR(100)",  None),
    ("audit_logs", "app_user_id",           "INTEGER",       None),
    ("audit_logs", "user_type",             "VARCHAR(20)",   "'admin'"),
    ("audit_logs", "event_type",            "VARCHAR(50)",   None),
    ("audit_logs", "is_suspicious",         "BOOLEAN",       "0"),
    ("audit_logs", "user_agent",            "VARCHAR(512)",  None),
]

CREATE_TOKEN_BLACKLIST = text("""
CREATE TABLE IF NOT EXISTS token_blacklist (
    id INTEGER NOT NULL PRIMARY KEY,
    jti VARCHAR(64) NOT NULL UNIQUE,
    user_type VARCHAR(20),
    expires_at DATETIME NOT NULL,
    revoked_at DATETIME DEFAULT (CURRENT_TIMESTAMP)
)
""")

def column_exists(conn, table, column):
    rows = conn.execute(text(f"PRAGMA table_info({table})")).fetchall()
    return any(r[1] == column for r in rows)

def run():
    with engine.connect() as conn:
        # Ensure token_blacklist table exists
        conn.execute(CREATE_TOKEN_BLACKLIST)
        conn.commit()
        print("[OK] token_blacklist table ensured.")

        for table, col, col_type, default in NEW_COLUMNS:
            if not column_exists(conn, table, col):
                if default is not None:
                    sql = text(f"ALTER TABLE {table} ADD COLUMN {col} {col_type} DEFAULT {default}")
                else:
                    sql = text(f"ALTER TABLE {table} ADD COLUMN {col} {col_type}")
                conn.execute(sql)
                conn.commit()
                print(f"[OK] Added {table}.{col}")
            else:
                print(f"[SKIP] {table}.{col} already exists.")

    print("[DONE] Schema migration complete.")

if __name__ == "__main__":
    run()

