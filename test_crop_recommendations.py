#!/usr/bin/env python
# Quick test to verify crop recommendations work

from backend.features import location_info

# Test Lusaka
print("=" * 60)
print("Testing Crop Recommendations - Zambian Provinces")
print("=" * 60)

provinces = ["lusaka", "copperbelt", "eastern", "northern", "southern"]

for province in provinces:
    zone = location_info.get_agro_climatic_zone_info(province, province)
    if zone:
        print(f"\n📍 {province.upper()}")
        print(f"   Zone: {zone['name']}")
        print(f"   Crops: {', '.join(zone['crops'])}")
    else:
        print(f"\n❌ {province.upper()} - NO DATA FOUND")

print("\n" + "=" * 60)
print("✅ Test Complete!")
print("=" * 60)

