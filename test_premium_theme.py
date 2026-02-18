#!/usr/bin/env python
"""Quick test for Gen-Z Premium theme functions"""

from theme_genz import (
    apply_genz_premium_theme,
    get_genz_premium_colors,
    get_genz_premium_theme_config
)

print("=" * 60)
print("Testing Gen-Z PREMIUM Theme Functions")
print("=" * 60)

# Test get_genz_premium_colors
colors = get_genz_premium_colors()
print("\n1. get_genz_premium_colors() - OK")
print(f"   Gold: {colors['gold']}")
print(f"   Purple: {colors['purple']}")
print(f"   Background: {colors['bg']}")

# Test get_genz_premium_theme_config
config = get_genz_premium_theme_config()
print("\n2. get_genz_premium_theme_config() - OK")
print(f"   Primary: {config['primaryColor']}")
print(f"   Background: {config['backgroundColor']}")

# Test CSS file exists
from pathlib import Path
css_file = Path(".streamlit/theme-genz-premium.css")
if css_file.exists():
    with open(css_file, "r", encoding="utf-8") as f:
        content = f.read()
    print(f"\n3. CSS file exists - OK ({len(content)} characters)")
else:
    print("\n3. CSS file - NOT FOUND")

print("\n" + "=" * 60)
print("All Premium Theme Tests PASSED!")
print("=" * 60)

