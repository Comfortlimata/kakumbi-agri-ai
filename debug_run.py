import subprocess, sys, os, traceback
os.chdir(r'C:\laragon\www\kakumbi-agri-ai')
sys.path.insert(0, '.')
# Test 1: init_admin_db
print("=== TEST init_admin_db ===")
try:
    from backend.init_admin_db import main
    main()
    print("init_admin_db: OK")
except Exception as e:
    print("init_admin_db ERROR:", e)
    traceback.print_exc()
# Test 2: import admin_app module-level
print("\n=== TEST admin_app import ===")
try:
    import importlib.util
    spec = importlib.util.spec_from_file_location("admin_app", r"C:\laragon\www\kakumbi-agri-ai\admin_app.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    print("admin_app import: OK")
except Exception as e:
    print("admin_app import ERROR:", e)
    traceback.print_exc()
# Test 3: import app_transformed
print("\n=== TEST app_transformed import ===")
try:
    spec2 = importlib.util.spec_from_file_location("app_transformed", r"C:\laragon\www\kakumbi-agri-ai\app_transformed.py")
    mod2 = importlib.util.module_from_spec(spec2)
    spec2.loader.exec_module(mod2)
    print("app_transformed import: OK")
except Exception as e:
    print("app_transformed import ERROR:", e)
    traceback.print_exc()
# Test 4: backend imports
print("\n=== TEST backend.main import ===")
try:
    from backend import main as bm
    print("backend.main import: OK")
except Exception as e:
    print("backend.main import ERROR:", e)
    traceback.print_exc()
