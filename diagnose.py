import os, sys, sqlite3
sys.path.insert(0, '.')

db_path = 'backend/data/kakumbi_admin.db'
print('DB exists:', os.path.exists(db_path))

if os.path.exists(db_path):
    print('DB size:', os.path.getsize(db_path), 'bytes')
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cur.fetchall()
    print('Tables:', [t[0] for t in tables])
    try:
        cur.execute("SELECT id, username, email, is_active, hashed_password, failed_login_attempts, locked_until FROM admin_users")
        rows = cur.fetchall()
        for r in rows:
            print(f"\nAdmin user: id={r[0]}, username={r[1]}, email={r[2]}, is_active={r[3]}")
            print(f"  failed_attempts={r[5]}, locked_until={r[6]}")
            print(f"  hash_prefix: {r[4][:30] if r[4] else 'NONE'}")
    except Exception as e:
        print('Error reading admin_users:', e)
    conn.close()
else:
    print('DB does NOT exist - it needs to be created each run')

# Check if bcrypt works
print('\n--- bcrypt test ---')
try:
    import bcrypt
    pw = b"Admin@123"
    h = bcrypt.hashpw(pw, bcrypt.gensalt())
    ok = bcrypt.checkpw(pw, h)
    print(f'bcrypt version: {bcrypt.__version__}, checkpw works: {ok}')
except Exception as e:
    print(f'bcrypt ERROR: {e}')

# Check passlib
print('\n--- passlib test ---')
try:
    from passlib.context import CryptContext
    ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")
    h = ctx.hash("Admin@123")
    ok = ctx.verify("Admin@123", h)
    print(f'passlib bcrypt works: {ok}')
except Exception as e:
    print(f'passlib ERROR: {e}')

# Check carousel json
print('\n--- carousel config ---')
carousel_path = 'backend/data/carousel_slides.json'
print('carousel_slides.json exists:', os.path.exists(carousel_path))
if os.path.exists(carousel_path):
    import json
    with open(carousel_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    print('slide_duration_ms:', data.get('slide_duration_ms'))
    print('slides count:', len(data.get('slides', [])))

# Check guest config
guest_path = 'backend/data/guest_config.json'
print('\nguest_config.json exists:', os.path.exists(guest_path))
if os.path.exists(guest_path):
    import json
    with open(guest_path, 'r', encoding='utf-8') as f:
        d = json.load(f)
    print('guest config:', d)

print('\n--- DONE ---')

