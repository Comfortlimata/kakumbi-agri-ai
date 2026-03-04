import streamlit as st
from backend import profile_store
from backend.locations import LOCATIONS

st.set_page_config(page_title="Farmer Profile", layout="centered")

st.title("Farmer Profile Setup")

# Try to get latest farmer (demo)
latest = profile_store.get_latest_farmer()

provinces = list(LOCATIONS.keys())
province = st.selectbox("Province", provinces, index=0 if not latest else provinces.index(latest.get("province") if latest.get("province") in provinces else provinces[0]))

districts = list(LOCATIONS.get(province, {}).keys())
district = st.selectbox("District", districts, index=0 if not latest else (districts.index(latest.get("district")) if latest and latest.get("district") in districts else 0))

main_crop = st.text_input("Main Crop", value=latest.get("main_crop") if latest else "maize")
irrigation = st.radio("Irrigation?", [True, False], index=0 if (latest and latest.get("irrigation")) else 1)
farm_size = st.number_input("Farm size (hectares, optional)", min_value=0.0, value=latest.get("farm_size") if latest and latest.get("farm_size") else 0.0, step=0.1)

if st.button("Save Profile"):
    profile = {
        "province": province,
        "district": district,
        "main_crop": main_crop.strip().lower(),
        "irrigation": bool(irrigation),
        "farm_size": farm_size,
    }
    farmer_id = profile_store.save_farmer(profile)
    st.success(f"Profile saved (id={farmer_id})")
    st.experimental_rerun()

