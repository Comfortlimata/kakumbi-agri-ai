import os
import sqlite3
import json
from typing import Optional, Dict, Any

DB_PATH = os.path.join(os.path.dirname(__file__), "db.sqlite")

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS farmers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT,
    province TEXT NOT NULL,
    district TEXT NOT NULL,
    main_crop TEXT NOT NULL,
    irrigation INTEGER NOT NULL,
    farm_size REAL,
    metadata TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
"""


def _get_conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = _get_conn()
    with conn:
        conn.execute(CREATE_TABLE_SQL)
    conn.close()


def save_farmer(profile: Dict[str, Any]) -> int:
    """Save or update a farmer profile. Returns farmer id."""
    init_db()
    conn = _get_conn()
    with conn:
        cur = conn.execute(
            "INSERT INTO farmers (user_id, province, district, main_crop, irrigation, farm_size, metadata) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                profile.get("user_id"),
                profile["province"],
                profile["district"],
                profile["main_crop"],
                1 if profile.get("irrigation") else 0,
                profile.get("farm_size"),
                json.dumps(profile.get("metadata", {}), ensure_ascii=False),
            ),
        )
        farmer_id = cur.lastrowid
    conn.close()
    # write a small fallback JSON copy
    try:
        data_dir = os.path.join(os.path.dirname(__file__), "..", "data")
        os.makedirs(data_dir, exist_ok=True)
        file_path = os.path.join(data_dir, "farmers.json")
        if os.path.exists(file_path):
            with open(file_path, "r", encoding="utf-8") as f:
                arr = json.load(f)
        else:
            arr = []
        arr.append({**profile, "id": farmer_id})
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(arr, f, indent=2, ensure_ascii=False)
    except Exception:
        pass
    return farmer_id


def get_farmer(farmer_id: int) -> Optional[Dict[str, Any]]:
    init_db()
    conn = _get_conn()
    cur = conn.execute("SELECT * FROM farmers WHERE id = ?", (farmer_id,))
    row = cur.fetchone()
    conn.close()
    if not row:
        return None
    res = dict(row)
    if res.get("metadata"):
        try:
            res["metadata"] = json.loads(res["metadata"])
        except Exception:
            res["metadata"] = {}
    res["irrigation"] = bool(res["irrigation"])
    return res


def get_latest_farmer() -> Optional[Dict[str, Any]]:
    init_db()
    conn = _get_conn()
    cur = conn.execute("SELECT * FROM farmers ORDER BY id DESC LIMIT 1")
    row = cur.fetchone()
    conn.close()
    if not row:
        return None
    res = dict(row)
    if res.get("metadata"):
        try:
            res["metadata"] = json.loads(res["metadata"])
        except Exception:
            res["metadata"] = {}
    res["irrigation"] = bool(res["irrigation"])
    return res

