"""
test_kakumbi_system.py
Comprehensive test suite for Kakumbi Agri AI system
"""

import sys
import io

# Enable UTF-8 output on Windows
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

sys.path.insert(0, '.')

def test_groq_connection():
    """Test Groq API connection"""
    print("\n" + "="*70)
    print("TEST 1: Groq API Connection")
    print("="*70)

    try:
        from groq import Groq
        from backend import config

        if not config.GROQ_API_KEY or config.GROQ_API_KEY == "gsk_placeholder_replace_with_your_actual_key":
            print("⚠️  GROQ_API_KEY not set or is placeholder")
            print("📝 Please update backend/config.py with your actual Groq API key")
            print("   Get your key from: https://console.groq.com/keys")
            return False

        client = Groq(api_key=config.GROQ_API_KEY)

        response = client.chat.completions.create(
            model=config.AI_MODEL,
            messages=[{
                "role": "user",
                "content": "What are common maize diseases in Zambia? Answer in one sentence."
            }],
            max_tokens=100
        )

        result = response.choices[0].message.content
        print("✅ Groq API working!")
        print(f"📝 Response: {result[:150]}...")
        print(f"🤖 Model: {config.AI_MODEL}")
        return True

    except Exception as e:
        print(f"❌ Groq API failed: {e}")
        return False

def test_backend_imports():
    """Test if backend modules load"""
    print("\n" + "="*70)
    print("TEST 2: Backend Module Imports")
    print("="*70)

    modules = [
        ('backend.config', 'Configuration'),
        ('backend.features.chatbot', 'Chatbot'),
        ('backend.features.productivity_booster', 'Productivity Booster'),
        ('backend.features.agri_advisor', 'Agri Advisor'),
        ('backend.features.mandi_prices', 'Market Prices'),
        ('backend.features.weather', 'Weather'),
        ('backend.features.location_info', 'Location Info'),
        ('backend.features.disease_detection', 'Disease Detection'),
        ('backend.features.govt_schemes', 'Government Schemes'),
        ('backend.features.tts', 'Text-to-Speech')
    ]

    all_passed = True
    for module, name in modules:
        try:
            __import__(module)
            print(f"✅ {name:.<50} loaded")
        except Exception as e:
            print(f"❌ {name:.<50} failed: {e}")
            all_passed = False

    return all_passed

def test_config():
    """Test configuration"""
    print("\n" + "="*70)
    print("TEST 3: Configuration Check")
    print("="*70)

    try:
        from backend import config

        checks = [
            ('GROQ_API_KEY', hasattr(config, 'GROQ_API_KEY') and len(config.GROQ_API_KEY) > 20, config.GROQ_API_KEY[:20] + "..." if hasattr(config, 'GROQ_API_KEY') else "N/A"),
            ('AI_MODEL', hasattr(config, 'AI_MODEL'), getattr(config, 'AI_MODEL', 'N/A')),
            ('AI_PROVIDER', hasattr(config, 'AI_PROVIDER'), getattr(config, 'AI_PROVIDER', 'N/A')),
            ('ZAMBIAN_CROPS', hasattr(config, 'ZAMBIAN_CROPS'), f"{len(getattr(config, 'ZAMBIAN_CROPS', []))} crops"),
            ('ZAMBIAN_PROVINCES', hasattr(config, 'ZAMBIAN_PROVINCES'), f"{len(getattr(config, 'ZAMBIAN_PROVINCES', []))} provinces"),
            ('CURRENCY', hasattr(config, 'CURRENCY'), getattr(config, 'CURRENCY', 'N/A')),
            ('DEFAULT_CITY', hasattr(config, 'DEFAULT_CITY'), getattr(config, 'DEFAULT_CITY', 'N/A')),
            ('RAINY_SEASON', hasattr(config, 'RAINY_SEASON'), getattr(config, 'RAINY_SEASON', 'N/A')),
            ('DRY_SEASON', hasattr(config, 'DRY_SEASON'), getattr(config, 'DRY_SEASON', 'N/A'))
        ]

        all_passed = True
        for key, passed, value in checks:
            if passed:
                print(f"✅ {key:.<30} = {value}")
            else:
                print(f"❌ {key:.<30} not configured")
                all_passed = False

        return all_passed

    except Exception as e:
        print(f"❌ Config test failed: {e}")
        return False

def test_market_data():
    """Test Zambian market data"""
    print("\n" + "="*70)
    print("TEST 4: Zambian Market Data")
    print("="*70)

    try:
        import pandas as pd

        df = pd.read_csv('backend/data/zambian_markets.csv')
        print(f"✅ Market data loaded: {len(df)} entries")
        print(f"📊 Crops: {', '.join(df['Crop'].unique()[:8])}...")
        print(f"📍 Provinces: {', '.join(df['Province'].unique()[:8])}...")
        print(f"💰 Price range: K{df['Price_per_kg_ZMW'].min():.2f} - K{df['Price_per_kg_ZMW'].max():.2f} per kg")
        return True

    except FileNotFoundError:
        print(f"❌ Market data file not found at: backend/data/zambian_markets.csv")
        return False
    except Exception as e:
        print(f"⚠️ Market data error: {e}")
        return False

def test_zambian_programs():
    """Test Zambian government programs data"""
    print("\n" + "="*70)
    print("TEST 5: Zambian Government Programs")
    print("="*70)

    try:
        import json

        with open('backend/data/zambian_programs.json', 'r', encoding='utf-8') as f:
            programs = json.load(f)

        print(f"✅ Programs data loaded: {len(programs)} programs")
        print("📜 Available programs:")
        for key, program in list(programs.items())[:5]:
            print(f"   • {program['name']}")

        return True

    except FileNotFoundError:
        print(f"⚠️ Programs file not found (optional): backend/data/zambian_programs.json")
        return True  # Non-critical
    except Exception as e:
        print(f"⚠️ Programs data error: {e}")
        return True  # Non-critical

def test_market_prices_function():
    """Test market prices function"""
    print("\n" + "="*70)
    print("TEST 6: Market Prices Function")
    print("="*70)

    try:
        from backend.features import mandi_prices

        result = mandi_prices.get_zambian_market_prices(province="Lusaka", commodity="Maize")

        if result.get("status") == "success":
            print(f"✅ Market prices function working")
            print(f"📊 Found {result.get('count', 0)} price entries")
            print(f"💡 Summary: {result.get('summary', 'N/A')}")
            return True
        else:
            print(f"⚠️ Function returned error: {result.get('error', 'Unknown')}")
            return False

    except Exception as e:
        print(f"❌ Market prices function failed: {e}")
        return False

def test_dependencies():
    """Test required Python packages"""
    print("\n" + "="*70)
    print("TEST 7: Required Dependencies")
    print("="*70)

    packages = [
        'streamlit',
        'fastapi',
        'uvicorn',
        'requests',
        'pandas',
        'groq',
        'gtts',
        'pydantic'
    ]

    all_passed = True
    for package in packages:
        try:
            __import__(package)
            print(f"✅ {package:.<30} installed")
        except ImportError:
            print(f"❌ {package:.<30} NOT INSTALLED")
            all_passed = False

    return all_passed

def main():
    """Run all tests"""
    print("\n")
    print("╔══════════════════════════════════════════════════════════════════╗")
    print("║           🇿🇲 Kakumbi Agri AI System Test Suite 🇿🇲              ║")
    print("╚══════════════════════════════════════════════════════════════════╝")

    results = {
        "Dependencies": test_dependencies(),
        "Backend Modules": test_backend_imports(),
        "Configuration": test_config(),
        "Market Data": test_market_data(),
        "Government Programs": test_zambian_programs(),
        "Market Prices Function": test_market_prices_function(),
        "Groq API": test_groq_connection()
    }

    print("\n" + "="*70)
    print("SUMMARY")
    print("="*70)

    all_passed = all(results.values())

    for test, passed in results.items():
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{test:.<50} {status}")

    print("="*70)

    if all_passed:
        print("\n🎉 ALL TESTS PASSED! System is ready!")
        print("\n🚀 Next steps:")
        print("   1. Make sure you've added your Groq API key to backend/config.py")
        print("   2. Start backend:  python -m uvicorn backend.main:app --reload")
        print("   3. Start frontend: streamlit run app.py")
        print("   4. Open: http://localhost:8501")
    else:
        print("\n⚠️  Some tests failed. Please fix errors above.")
        print("💡 Most common issues:")
        print("   • Missing Groq API key in backend/config.py")
        print("   • Missing Python packages (run: pip install -r requirements.txt)")
        print("   • Missing data files")

    print("="*70 + "\n")

if __name__ == "__main__":
    main()

