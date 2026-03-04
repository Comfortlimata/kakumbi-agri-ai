#!/usr/bin/env python3
"""Auth flow debug script - diagnoses admin redirect loop"""

import requests
import json
import sys

API_BASE = "http://127.0.0.1:8000"

def test_auth_flow():
    print("=" * 60)
    print("KAKUMBI AGRI AI - AUTH FLOW DEBUG")
    print("=" * 60)

    # 1. Backend reachability
    print("\n[1] Backend reachability...")
    try:
        r = requests.get(f"{API_BASE}/", timeout=5)
        print(f"    ✅ Backend is UP: {r.status_code} {r.text[:80]}")
    except Exception as e:
        print(f"    ❌ Backend is DOWN: {e}")
        print("    → Start it: python -m uvicorn backend.main:app --reload --port 8000")
        sys.exit(1)

    # 2. Login test
    print("\n[2] Login test (admin / Admin@123)...")
    login_data = {"username": "admin", "password": "Admin@123"}
    try:
        r2 = requests.post(f"{API_BASE}/api/admin/auth/login", json=login_data, timeout=10)
        print(f"    HTTP Status: {r2.status_code}")
        body = r2.json()
        print(f"    Response: {json.dumps(body, indent=4)}")
    except Exception as e:
        print(f"    ❌ Login request failed: {e}")
        sys.exit(1)

    if r2.status_code != 200:
        print(f"\n    ❌ Login failed with {r2.status_code}")
        print("    → Run: python -m backend.init_admin_db  to create admin user")
        sys.exit(1)

    access_token = body.get("access_token", "")
    if not access_token:
        print("    ❌ No access_token in response!")
        print(f"    requires_2fa: {body.get('requires_2fa')}")
        sys.exit(1)

    print(f"\n    ✅ Got token (first 50 chars): {access_token[:50]}...")

    # 3. /auth/me validation
    print("\n[3] /auth/me with Bearer token...")
    headers = {"Authorization": f"Bearer {access_token}"}
    try:
        r3 = requests.get(f"{API_BASE}/api/admin/auth/me", headers=headers, timeout=5)
        print(f"    HTTP Status: {r3.status_code}")
        print(f"    Response: {json.dumps(r3.json(), indent=4)}")
        if r3.status_code == 200:
            print("    ✅ Token validation OK")
        else:
            print("    ❌ Token validation FAILED - root cause of redirect loop")
    except Exception as e:
        print(f"    ❌ /auth/me request failed: {e}")

    # 4. Admin users endpoint
    print("\n[4] Protected endpoint /api/admin/users/admins...")
    try:
        r4 = requests.get(f"{API_BASE}/api/admin/users/admins", headers=headers, timeout=5)
        print(f"    HTTP Status: {r4.status_code}")
        if r4.status_code == 200:
            print(f"    ✅ Protected endpoint works. Found {len(r4.json())} admin(s)")
        else:
            print(f"    ❌ Protected endpoint returned {r4.status_code}: {r4.text[:200]}")
    except Exception as e:
        print(f"    ❌ Request failed: {e}")

    # 5. Token decode check
    print("\n[5] JWT token decode check...")
    try:
        from jose import jwt as jose_jwt
        SECRET_KEY = "kakumbi-agri-ai-super-secret-key-change-in-production-2024"
        payload = jose_jwt.decode(access_token, SECRET_KEY, algorithms=["HS256"])
        print(f"    Token payload: {json.dumps(payload, indent=4, default=str)}")
        sub = payload.get("sub")
        print(f"    sub (admin_id): {sub}  type={type(sub).__name__}")
        if isinstance(sub, str):
            print("    ⚠️  WARNING: sub is a STRING - get_current_admin expects INT")
            print("    → This IS the redirect loop root cause!")
        elif isinstance(sub, int):
            print("    ✅ sub is INT - type is correct")
    except Exception as e:
        print(f"    ❌ Token decode failed: {e}")

    print("\n" + "=" * 60)
    print("DEBUG COMPLETE")
    print("=" * 60)

if __name__ == "__main__":
    test_auth_flow()

