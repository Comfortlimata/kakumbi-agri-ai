"""
Test script to verify KrishiMitra system setup
"""
import sys
import importlib

def test_imports():
    """Test if all required packages are installed"""
    print("Testing package imports...")
    packages = [
        ('streamlit', 'Streamlit'),
        ('fastapi', 'FastAPI'),
        ('uvicorn', 'Uvicorn'),
        ('requests', 'Requests'),
        ('pandas', 'Pandas'),
        ('pydantic', 'Pydantic'),
        ('gtts', 'gTTS'),
    ]

    failed = []
    for package, name in packages:
        try:
            importlib.import_module(package)
            print(f"✓ {name} installed")
        except ImportError:
            print(f"✗ {name} NOT installed")
            failed.append(name)

    return len(failed) == 0, failed

def test_backend_modules():
    """Test if backend modules can be imported"""
    print("\nTesting backend modules...")
    sys.path.insert(0, '.')

    modules = [
        'backend.main',
        'backend.config',
        'backend.features.chatbot',
        'backend.features.agri_advisor',
        'backend.features.productivity_booster',
    ]

    failed = []
    for module in modules:
        try:
            importlib.import_module(module)
            print(f"✓ {module} loaded")
        except Exception as e:
            print(f"✗ {module} failed: {e}")
            failed.append(module)

    return len(failed) == 0, failed

def test_config():
    """Test if configuration is set"""
    print("\nTesting configuration...")
    try:
        from backend import config

        checks = [
            ('WEATHER_API_KEY', config.WEATHER_API_KEY),
            ('GEMINI_API_KEY', config.GEMINI_API_KEY),
            ('DATA_GOV_API_KEY', config.DATA_GOV_API_KEY),
        ]

        all_set = True
        for key, value in checks:
            if value and len(value) > 10:
                print(f"✓ {key} is configured")
            else:
                print(f"⚠ {key} may not be set properly")
                all_set = False

        return all_set
    except Exception as e:
        print(f"✗ Config error: {e}")
        return False

def main():
    print("=" * 60)
    print("KrishiMitra System Verification")
    print("=" * 60)

    imports_ok, failed_imports = test_imports()
    backend_ok, failed_backend = test_backend_modules()
    config_ok = test_config()

    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)

    if imports_ok:
        print("✓ All required packages are installed")
    else:
        print(f"✗ Missing packages: {', '.join(failed_imports)}")
        print(f"  Run: pip install -r requirements.txt")

    if backend_ok:
        print("✓ All backend modules loaded successfully")
    else:
        print(f"✗ Backend module errors detected")

    if config_ok:
        print("✓ API keys configured")
    else:
        print("⚠ Check backend/config.py for API keys")

    if imports_ok and backend_ok:
        print("\n🎉 System is ready!")
        print("\nTo start the application:")
        print("  1. Run: python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000")
        print("  2. Run: streamlit run app.py")
        print("\nOr use the startup scripts:")
        print("  - Windows: start.bat or start.ps1")
    else:
        print("\n⚠ Please fix the errors above before starting")

    print("=" * 60)

if __name__ == "__main__":
    main()

