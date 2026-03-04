#!/usr/bin/env python3
"""
Auth fix verification script v2
Usage: python test_auth_debug_v2.py [port]
"""
import requests
import json
import sys

PORT = sys.argv[1] if len(sys.argv) > 1 else "8000"
API_BASE = f"http://127.0.0.1:{PORT}"

PASS = "✅"
FAIL = "❌"
WARN = "⚠️"

def section(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print('='*60)

def run_tests():
    section("1. BACKEND REACHABILITY")
    try:
        r = requests.get(f"{API_BASE}/", timeout=5)
        print(f"{PASS} Backend UP on port {PORT}: HTTP {r.status_code}")
    except Exception as e:
        print(f"{FAIL} Backend DOWN: {e}")
        print(f"   → Run: python -m uvicorn backend.main:app --port {PORT}")
        sys.exit(1)

    section("2. LOGIN (admin / Admin@123)")
    r2 = requests.post(
        f"{API_BASE}/api/admin/auth/login",
        json={"username": "admin", "password": "Admin@123"},
        timeout=10
    )
    print(f"   HTTP Status : {r2.status_code}")
    body = r2.json()
    print(f"   Response    : {json.dumps(body, indent=6)}")

    if r2.status_code != 200:
        print(f"{FAIL} Login failed. Run: python -m backend.init_admin_db")
        sys.exit(1)

    token = body.get("access_token", "")
    if not token:
        print(f"{FAIL} No access_token returned! requires_2fa={body.get('requires_2fa')}")
        sys.exit(1)
    print(f"{PASS} Got token: {token[:40]}...")

    section("3. JWT TOKEN DECODE CHECK")
    from jose import jwt as jose_jwt
    SECRET = "kakumbi-agri-ai-super-secret-key-change-in-production-2024"
    try:
        payload = jose_jwt.decode(token, SECRET, algorithms=["HS256"])
        sub = payload.get("sub")
        print(f"   Payload: {json.dumps(payload, default=str, indent=6)}")
        print(f"   sub = {repr(sub)}  (type: {type(sub).__name__})")
        if isinstance(sub, str):
            print(f"{PASS} sub is STRING — correct for jose v3+")
        else:
            print(f"{FAIL} sub is {type(sub).__name__} — should be string. Fix not applied!")
    except Exception as e:
        print(f"{FAIL} Decode error: {e}")

    headers = {"Authorization": f"Bearer {token}"}

    section("4. /auth/me — TOKEN VALIDATION")
    r3 = requests.get(f"{API_BASE}/api/admin/auth/me", headers=headers, timeout=5)
    print(f"   HTTP Status : {r3.status_code}")
    print(f"   Response    : {json.dumps(r3.json(), indent=6)}")
    if r3.status_code == 200:
        print(f"{PASS} /auth/me works — redirect loop FIXED!")
    else:
        print(f"{FAIL} /auth/me returned {r3.status_code} — redirect loop still present")

    section("5. PROTECTED ENDPOINT /api/admin/users/admins")
    r4 = requests.get(f"{API_BASE}/api/admin/users/admins", headers=headers, timeout=5)
    print(f"   HTTP Status : {r4.status_code}")
    if r4.status_code == 200:
        data = r4.json()
        print(f"{PASS} Protected endpoint works — found {len(data)} admin(s)")
    else:
        print(f"{FAIL} Protected endpoint returned {r4.status_code}: {r4.text[:200]}")

    section("6. UNAUTHENTICATED REQUEST (should return 401)")
    r5 = requests.get(f"{API_BASE}/api/admin/users/admins", timeout=5)
    print(f"   HTTP Status : {r5.status_code}")
    if r5.status_code == 401:
        print(f"{PASS} Unauthenticated request correctly returns 401")
    else:
        print(f"{WARN} Expected 401, got {r5.status_code}")

    section("7. REFRESH TOKEN")
    refresh_token = body.get("refresh_token", "")
    if refresh_token:
        r6 = requests.post(
            f"{API_BASE}/api/admin/auth/refresh",
            json={"refresh_token": refresh_token},
            timeout=5
        )
        print(f"   HTTP Status : {r6.status_code}")
        if r6.status_code == 200:
            new_token = r6.json().get("access_token","")
            print(f"{PASS} Refresh works — new token: {new_token[:40]}...")
        else:
            print(f"{FAIL} Refresh failed: {r6.json()}")
    else:
        print(f"{WARN} No refresh token in login response")

    section("SUMMARY")
    all_pass = (r2.status_code == 200 and r3.status_code == 200 and r4.status_code == 200)
    if all_pass:
        print(f"{PASS} ALL CRITICAL TESTS PASSED")
        print(f"   Login      : {PASS}")
        print(f"   /auth/me   : {PASS}")
        print(f"   Protected  : {PASS}")
        print("\n   The redirect loop is FIXED.")
        print("   You can now run the admin dashboard:")
        print(f"   streamlit run admin_app.py")
    else:
        print(f"{FAIL} SOME TESTS FAILED — see details above")

if __name__ == "__main__":
    run_tests()

