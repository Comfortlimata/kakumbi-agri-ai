import streamlit as st
from backend.profile_store import get_latest_farmer
from backend.weather_client import get_current_and_forecast_by_district
from backend.rule_engine import evaluate_rules
from backend.ai_enhancer import enhance_advice
from backend.i18n import t

st.set_page_config(page_title="Weather Intelligence", layout="wide")

st.title("Weather Intelligence")

lang = st.selectbox("Language", ["en", "bem", "ny"], index=0)

farmer = get_latest_farmer()
if not farmer:
    st.warning("Please set up your farmer profile first.")
    if st.button("Open Profile Setup"):
        st.experimental_set_query_params(page="profile")
    st.stop()

st.sidebar.markdown(f"**Farmer:** {farmer.get('main_crop').title()} in {farmer.get('district')}, {farmer.get('province')}")

weather = get_current_and_forecast_by_district(farmer.get("province"), farmer.get("district"))
if not weather:
    st.error("Weather data for your location is not available. Please check your profile coordinates or contact admin.")
    st.stop()

col1, col2 = st.columns(2)
with col1:
    st.subheader(t("weather_summary", lang) or "Weather summary")
    cur = weather.get("current", {})
    st.metric("Temperature (°C)", cur.get("temperature_c"))
    st.metric("Rain (mm)", cur.get("rain_mm"))
    st.metric("Humidity (%)", cur.get("humidity_pct"))
    st.metric("Wind (km/h)", cur.get("wind_kmh"))

with col2:
    st.subheader(t("crop_advice", lang) or "Crop-specific advice")
    if st.button(t("what_should_i_do", lang) or "What should I do today?"):
        outcomes = evaluate_rules(farmer, weather)
        enhanced = enhance_advice(farmer, weather, outcomes, lang=lang)
        st.write("### Summary")
        st.write(enhanced.get("summary"))
        st.write("### 3-day plan")
        for i, d in enumerate(enhanced.get("three_day_plan", []), start=1):
            st.write(f"Day {i}: {d}")
        st.write("### Fun fact")
        st.info(enhanced.get("fun_fact"))
    else:
        st.write("Press the button to get tailored advice for today.")

st.markdown("---")
st.write("Forecast (3 days):")
for f in weather.get("forecast", []):
    st.write(f"{f.get('date')}: Temp {f.get('temperature_c')}°C, Rain {f.get('rain_mm')}mm, Humidity {f.get('humidity_pct')}%")

