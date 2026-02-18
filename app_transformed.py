# app_transformed.py
# COMPLETELY REDESIGNED UI - Same Functions, New Appearance
# Agricultural Intelligence Platform (Rebranded from Kakumbi)

import streamlit as st
import requests
import pandas as pd
from io import BytesIO

# ============================================
# NEW THEME: MODERN TECH GRADIENT
# ============================================
def apply_custom_theme():
    st.markdown("""
    <style>
    /* COMPLETE VISUAL OVERHAUL */
    
    /* Main Background - Dark Tech Gradient */
    .stApp {
        background: linear-gradient(135deg, #0a0a1a 0%, #1a1a3a 50%, #0d0d2b 100%) !important;
    }
    
    /* Hide default Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Custom Header Bar */
    .custom-header {
        background: linear-gradient(90deg, #6366f1 0%, #8b5cf6 50%, #a855f7 100%);
        padding: 1.5rem 2rem;
        border-radius: 0 0 20px 20px;
        margin: -1rem -1rem 2rem -1rem;
        box-shadow: 0 10px 40px rgba(99, 102, 241, 0.3);
    }
    
    .custom-header h1 {
        color: white !important;
        font-size: 2.2rem !important;
        font-weight: 800 !important;
        margin: 0 !important;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
    }
    
    .custom-header p {
        color: rgba(255,255,255,0.9) !important;
        font-size: 1rem !important;
        margin: 0.5rem 0 0 0 !important;
    }
    
    /* Sidebar Styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1e1e3f 0%, #2d2d5a 100%) !important;
        border-right: 3px solid #6366f1 !important;
    }
    
    [data-testid="stSidebar"] .stMarkdown {
        color: #e2e8f0 !important;
    }
    
    /* Cards - Glassmorphism Style */
    .glass-card {
        background: rgba(255, 255, 255, 0.05) !important;
        backdrop-filter: blur(20px) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 16px !important;
        padding: 1.5rem !important;
        margin: 1rem 0 !important;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3) !important;
    }
    
    /* Tabs - Pill Style */
    .stTabs [data-baseweb="tab-list"] {
        background: rgba(30, 30, 63, 0.8) !important;
        border-radius: 50px !important;
        padding: 8px !important;
        gap: 8px !important;
        border: 1px solid rgba(99, 102, 241, 0.3) !important;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: transparent !important;
        border-radius: 40px !important;
        color: #a5b4fc !important;
        font-weight: 600 !important;
        padding: 12px 24px !important;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
        color: white !important;
        box-shadow: 0 4px 15px rgba(99, 102, 241, 0.4) !important;
    }
    
    /* Buttons - Neon Glow */
    .stButton > button {
        background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.75rem 2rem !important;
        font-weight: 700 !important;
        text-transform: uppercase !important;
        letter-spacing: 1px !important;
        box-shadow: 0 4px 20px rgba(99, 102, 241, 0.4) !important;
    }
    
    .stButton > button:hover {
        transform: translateY(-3px) !important;
        box-shadow: 0 8px 30px rgba(139, 92, 246, 0.6) !important;
    }
    
    /* Input Fields - Dark Mode */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stSelectbox > div > div > div {
        background: rgba(30, 30, 63, 0.8) !important;
        border: 2px solid rgba(99, 102, 241, 0.3) !important;
        border-radius: 12px !important;
        color: #e2e8f0 !important;
    }
    
    /* Metrics - Gradient Cards */
    [data-testid="stMetric"] {
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.15), rgba(139, 92, 246, 0.15)) !important;
        border: 1px solid rgba(99, 102, 241, 0.3) !important;
        border-radius: 16px !important;
        padding: 1.25rem !important;
    }
    
    [data-testid="stMetricValue"] {
        color: #a5b4fc !important;
        font-size: 2rem !important;
        font-weight: 800 !important;
    }
    
    [data-testid="stMetricLabel"] {
        color: #94a3b8 !important;
        font-weight: 600 !important;
        text-transform: uppercase !important;
    }
    
    /* Expanders */
    .streamlit-expanderHeader {
        background: rgba(30, 30, 63, 0.6) !important;
        border: 1px solid rgba(99, 102, 241, 0.3) !important;
        border-radius: 12px !important;
        color: #e2e8f0 !important;
    }
    
    /* Typography */
    h1, h2, h3, h4, h5, h6 {
        color: #e2e8f0 !important;
        font-weight: 700 !important;
    }
    
    p, span, div, label {
        color: #cbd5e1 !important;
    }
    
    /* Info/Warning/Error */
    .stAlert {
        border-radius: 12px !important;
    }
    
    /* Custom Scrollbar */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: #1a1a3a;
    }
    
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(180deg, #6366f1, #8b5cf6);
        border-radius: 4px;
    }
    
    /* File Uploader */
    [data-testid="stFileUploader"] {
        background: rgba(30, 30, 63, 0.5) !important;
        border: 2px dashed rgba(99, 102, 241, 0.5) !important;
        border-radius: 16px !important;
    }
    
    hr {
        border: none !important;
        height: 2px !important;
        background: linear-gradient(90deg, transparent, rgba(99, 102, 241, 0.5), transparent) !important;
    }
    </style>
    """, unsafe_allow_html=True)


# ============================================
# CONFIGURATION - REBRANDED
# ============================================
BACKEND_URL = "http://127.0.0.1:8000"

APP_NAME = "AgriTech Intelligence"
APP_TAGLINE = "Smart Farming Solutions for Modern Agriculture"
APP_VERSION = "2.0"

# Regions (reordered)
REGIONS = [
    "Central", "Copperbelt", "Eastern", "Luapula", "Lusaka",
    "Muchinga", "Northern", "North Western", "Southern", "Western"
]

# Commodities
COMMODITIES = [
    "Maize", "Groundnuts", "Soybean", "Cotton", "Tobacco",
    "Cassava", "Rice", "Wheat", "Sunflower", "Beans",
    "Sweet Potato", "Sorghum", "Millet", "Cowpeas"
]

# Crop stages
CROP_STAGES = [
    "Land Preparation", "Sowing/Planting", "Germination",
    "Vegetative Growth", "Flowering/Tasseling", "Grain Filling",
    "Maturity", "Harvesting", "Post-Harvest Storage"
]

# Goals
GOALS = [
    "Increase Yield", "Improve Quality", "Reduce Costs",
    "Control Pests/Diseases", "Drought Management",
    "Soil Improvement", "Better Market Price"
]


# ============================================
# MAIN APPLICATION
# ============================================
def main():
    # Page Configuration - SIDEBAR COLLAPSED
    st.set_page_config(
        page_title=f"{APP_NAME} | Smart Farming",
        page_icon="🚀",
        layout="wide",
        initial_sidebar_state="collapsed"  # Hide sidebar
    )

    # Apply Custom Theme
    apply_custom_theme()

    # Add CSS to hide sidebar completely
    st.markdown("""
    <style>
    [data-testid="stSidebar"] {
        display: none !important;
    }
    [data-testid="collapsedControl"] {
        display: none !important;
    }
    
    /* Top Control Panel Styling */
    .top-control-panel {
        background: linear-gradient(135deg, rgba(30, 30, 63, 0.95), rgba(45, 45, 90, 0.95));
        backdrop-filter: blur(20px);
        border: 1px solid rgba(99, 102, 241, 0.3);
        border-radius: 16px;
        padding: 1rem 1.5rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
    }
    
    .control-title {
        color: #a5b4fc !important;
        font-size: 1.1rem !important;
        font-weight: 700 !important;
        margin-bottom: 0.5rem !important;
        text-align: center;
    }
    </style>
    """, unsafe_allow_html=True)

    # Custom Header
    st.markdown(f"""
    <div class="custom-header">
        <h1>🚀 {APP_NAME}</h1>
        <p>{APP_TAGLINE} • v{APP_VERSION}</p>
    </div>
    """, unsafe_allow_html=True)

    # ============================================
    # TOP CONTROL PANEL (moved from sidebar)
    # ============================================
    st.markdown('<p class="control-title">🎛️ CONTROL PANEL</p>', unsafe_allow_html=True)

    # Create horizontal control panel with columns
    ctrl_col1, ctrl_col2, ctrl_col3, ctrl_col4, ctrl_col5 = st.columns([1.5, 1.5, 1.5, 1, 1])

    with ctrl_col1:
        language_options = {
            "🇬🇧 English": "en",
            "🇿🇲 Bemba": "bem",
            "🇿🇲 Nyanja": "ny",
            "🇿🇲 Tonga": "to",
            "🇿🇲 Lozi": "lo"
        }
        selected_language_name = st.selectbox(
            "🌐 Language",
            list(language_options.keys()),
            key="lang_select"
        )
        selected_language = language_options.get(selected_language_name, "en")

    with ctrl_col2:
        selected_region = st.selectbox("📍 Province", REGIONS, index=4, key="region")

    with ctrl_col3:
        land_size = st.number_input("🌿 Farm Size (ha)", 0.5, 100.0, 5.0, 0.5, key="land")

    with ctrl_col4:
        st.metric("📅 Season", "24/25")

    with ctrl_col5:
        st.metric("🟢 Status", "Active")

    st.markdown("---")


    # ============================================
    # MAIN TABS - REORGANIZED
    # ============================================
    tabs = st.tabs([
        "🔬 Crop Analyzer",
        "📈 Market Intel",
        "🌿 Health Monitor",
        "📋 Programs",
        "🌱 Recommendations",
        "💬 AI Assistant"
    ])

    # ============================================
    # TAB 1: CROP ANALYZER (formerly Expert Diagnosis)
    # ============================================
    with tabs[0]:
        st.markdown("## 🔬 Intelligent Crop Analyzer")
        st.markdown("*AI-powered diagnosis and productivity planning*")

        col1, col2 = st.columns([2, 1])

        with col1:
            st.markdown("""
            <div class="glass-card">
                <h4>📝 Analysis Input</h4>
            </div>
            """, unsafe_allow_html=True)

            crop = st.selectbox("🌾 Select Crop:", COMMODITIES[:8], key="diag_crop")
            stage = st.selectbox("📅 Growth Stage:", CROP_STAGES, key="diag_stage")
            problem = st.text_area(
                "🔍 Describe the Issue:",
                "Example: Yellow spots on lower leaves with brown edges",
                height=100,
                key="diag_problem"
            )
            goal = st.selectbox("🎯 Primary Goal:", GOALS, key="diag_goal")

            if st.button("🚀 GENERATE ANALYSIS", use_container_width=True, key="analyze_btn"):
                try:
                    with st.spinner("🤖 AI analyzing your situation..."):
                        response = requests.post(
                            f"{BACKEND_URL}/api/v1/expert_advice",
                            json={
                                "crop": crop,
                                "crop_stage": stage,
                                "problem_description": problem,
                                "goal": goal,
                                "lang": selected_language
                            },
                            timeout=60
                        )
                        response.raise_for_status()
                        data = response.json()

                        st.success("✅ Analysis Complete!")
                        st.markdown("### 📋 Your Action Plan")
                        st.markdown(data.get("expert_plan", "No plan generated."))

                        # Audio option
                        if st.button("🔊 Listen to Plan", key="listen_plan"):
                            audio_response = requests.get(
                                f"{BACKEND_URL}/api/v1/generate_audio",
                                params={"text": data.get("expert_plan", ""), "lang": selected_language}
                            )
                            if audio_response.status_code == 200:
                                st.audio(BytesIO(audio_response.content), format='audio/mpeg')
                except Exception as e:
                    st.error(f"❌ Connection Error: {e}")

        with col2:
            st.markdown("""
            <div class="glass-card">
                <h4>💬 Quick Chat</h4>
            </div>
            """, unsafe_allow_html=True)

            if prompt := st.chat_input("Ask a question...", key="chat1"):
                with st.chat_message("user"):
                    st.markdown(prompt)
                with st.chat_message("assistant"):
                    try:
                        response = requests.post(
                            f"{BACKEND_URL}/api/v1/chatbot",
                            json={"user_message": prompt, "language": selected_language}
                        )
                        st.markdown(response.json().get("response", "..."))
                    except:
                        st.markdown("Unable to connect to AI assistant.")

    # ============================================
    # TAB 2: MARKET INTELLIGENCE
    # ============================================
    with tabs[1]:
        st.markdown("## 📈 Market Intelligence Center")
        st.markdown("*Real-time commodity prices and trends*")

        col1, col2 = st.columns(2)

        with col1:
            market_commodity = st.selectbox("🌾 Commodity:", COMMODITIES[:7], key="mkt_commodity")
        with col2:
            market_region = st.selectbox("📍 Region:", REGIONS, key="mkt_region")

        if st.button("🔄 FETCH PRICES", use_container_width=True, key="fetch_prices"):
            try:
                with st.spinner("📊 Loading market data..."):
                    response = requests.get(
                        f"{BACKEND_URL}/api/v1/mandi_prices",
                        params={"state": market_region, "commodity": market_commodity},
                        timeout=10
                    )
                    response.raise_for_status()
                    prices_data = response.json()

                    st.success("✅ Prices Retrieved!")
                    st.subheader(f"💰 {market_commodity} in {market_region}")

                    if isinstance(prices_data, dict):
                        for key, value in prices_data.items():
                            if isinstance(value, (int, float)):
                                st.metric(label=key.replace("_", " ").title(), value=f"K{value}")
                            elif isinstance(value, list):
                                st.write(f"**{key.replace('_', ' ').title()}:**")
                                for item in value:
                                    st.write(f"  • {item}")
                            else:
                                st.write(f"**{key.replace('_', ' ').title()}:** {value}")
                    elif isinstance(prices_data, list):
                        st.dataframe(prices_data)
                    else:
                        st.write(prices_data)
            except Exception as e:
                st.error(f"❌ Failed to fetch prices: {e}")

    # ============================================
    # TAB 3: HEALTH MONITOR
    # ============================================
    with tabs[2]:
        st.markdown("## 🌿 Crop Health Monitor")
        st.markdown("*Disease detection and health tips*")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### 📸 Disease Detection")
            uploaded_file = st.file_uploader(
                "Upload a leaf photo:",
                type=["jpg", "jpeg", "png"],
                key="health_upload"
            )

            if uploaded_file and st.button("🔬 ANALYZE IMAGE", key="analyze_health"):
                try:
                    with st.spinner("🔬 Analyzing..."):
                        files = {"image": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                        response = requests.post(
                            f"{BACKEND_URL}/api/v1/detect_disease",
                            files=files,
                            timeout=30
                        )
                        response.raise_for_status()
                        result = response.json()

                        st.success("✅ Analysis Complete!")
                        for key, value in result.items():
                            st.write(f"**{key}:** {value}")
                except Exception as e:
                    st.error(f"❌ Analysis failed: {e}")

        with col2:
            st.markdown("### 📋 Health Tips")

            tips = {
                "Maize": ["Check for fall armyworm", "Monitor nitrogen levels", "Watch for leaf blight"],
                "Tobacco": ["Scout for blue mold", "Check plant spacing", "Monitor curing process"],
                "Cotton": ["Watch for bollworms", "Monitor water stress", "Check for aphids"],
                "Cassava": ["Watch for mosaic virus", "Check for mealybugs", "Ensure drainage"]
            }

            health_crop = st.selectbox("Select Crop:", list(tips.keys()), key="health_crop")

            st.info(f"**{health_crop} Tips:**")
            for tip in tips.get(health_crop, []):
                st.markdown(f"• {tip}")

    # ============================================
    # TAB 4: GOVERNMENT PROGRAMS
    # ============================================
    with tabs[3]:
        st.markdown("## 📋 Government Programs")
        st.markdown("*Agricultural support schemes*")

        col1, col2 = st.columns([1, 1])

        with col1:
            gender = st.selectbox("Gender:", ["Male", "Female", "Other"], key="prog_gender")
            land = st.number_input("Land (acres):", 0.1, 100.0, 5.0, key="prog_land")

        with col2:
            loanee = st.checkbox("Currently a loanee?", key="prog_loanee")
            prog_region = st.selectbox("Region:", REGIONS, key="prog_region")

        if st.button("🔍 FIND PROGRAMS", use_container_width=True, key="find_prog"):
            try:
                with st.spinner("📚 Searching programs..."):
                    response = requests.post(
                        f"{BACKEND_URL}/api/v1/govt_schemes",
                        json={
                            "profile": {"gender": gender, "land_holding_acres": land, "is_loanee": loanee},
                            "state": prog_region,
                            "lang": selected_language
                        },
                        timeout=15
                    )
                    response.raise_for_status()
                    data = response.json()

                    st.success("✅ Programs Found!")

                    if "schemes" in data:
                        st.info(f"Found {len(data['schemes'])} programs")
                        for scheme in data["schemes"]:
                            with st.expander(f"📌 {scheme.get('name', 'Program')}"):
                                st.write(f"**Description:** {scheme.get('description', 'N/A')}")
                                st.write(f"**Category:** {scheme.get('category', 'General').replace('_', ' ').title()}")
                                st.write(f"**Benefits:** {scheme.get('benefits', 'N/A')}")
                                if scheme.get('contact'):
                                    st.write(f"📍 {scheme.get('contact')}")
                                if scheme.get('phone'):
                                    st.write(f"📞 {scheme.get('phone')}")
                    else:
                        st.write(data)
            except Exception as e:
                st.error(f"❌ Failed to fetch programs: {e}")

    # ============================================
    # TAB 5: CROP RECOMMENDATIONS
    # ============================================
    with tabs[4]:
        st.markdown("## 🌱 Smart Crop Advisor")
        st.markdown("*Location-based recommendations*")

        col1, col2 = st.columns(2)

        with col1:
            rec_district = st.text_input("District/City:", "Lusaka", key="rec_district")
        with col2:
            rec_region = st.selectbox("Province:", REGIONS, key="rec_region")

        if st.button("🌱 GET RECOMMENDATIONS", use_container_width=True, key="get_recs"):
            try:
                with st.spinner("🌱 Analyzing zone..."):
                    response = requests.get(
                        f"{BACKEND_URL}/api/v1/crop_recommendation",
                        params={"city": rec_district, "state": rec_region},
                        timeout=10
                    )
                    response.raise_for_status()
                    data = response.json()

                    st.success("✅ Recommendations Ready!")

                    if "location" in data:
                        loc = data["location"]
                        st.subheader(f"📍 {loc.get('city', rec_district)}, {loc.get('state', rec_region)}")
                        st.write(f"**Zone:** {loc.get('agro_climatic_zone', 'N/A')}")

                    if "recommended_crops" in data:
                        st.subheader("🌽 Recommended Crops")
                        crops = data["recommended_crops"]

                        if isinstance(crops, list):
                            cols = st.columns(min(len(crops), 3))
                            for i, crop in enumerate(crops[:6]):
                                with cols[i % 3]:
                                    st.info(f"✅ {crop}")
                        else:
                            st.write(crops)
            except Exception as e:
                st.error(f"❌ Failed: {e}")

    # ============================================
    # TAB 6: AI ASSISTANT
    # ============================================
    with tabs[5]:
        st.markdown("## 💬 AI Farm Assistant")
        st.markdown("*Ask anything about farming*")

        # Initialize chat history
        if "messages" not in st.session_state:
            st.session_state.messages = []

        # Display chat history
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

        # Chat input
        if prompt := st.chat_input("Ask your farming question...", key="main_chat"):
            st.session_state.messages.append({"role": "user", "content": prompt})

            with st.chat_message("user"):
                st.markdown(prompt)

            with st.chat_message("assistant"):
                try:
                    with st.spinner("🤔 Thinking..."):
                        response = requests.post(
                            f"{BACKEND_URL}/api/v1/chatbot",
                            json={"user_message": prompt, "language": selected_language},
                            timeout=30
                        )
                        answer = response.json().get("response", "Sorry, I couldn't process that.")
                        st.markdown(answer)
                        st.session_state.messages.append({"role": "assistant", "content": answer})
                except:
                    error_msg = "Unable to connect. Please try again."
                    st.markdown(error_msg)
                    st.session_state.messages.append({"role": "assistant", "content": error_msg})

        # Quick questions
        st.markdown("---")
        st.markdown("### 💡 Quick Questions")

        quick_qs = [
            "Best time to plant maize?",
            "How to control fall armyworm?",
            "Current fertilizer recommendations?",
            "Weather forecast this week?"
        ]

        cols = st.columns(4)
        for i, q in enumerate(quick_qs):
            with cols[i]:
                if st.button(q, key=f"quick_{i}", use_container_width=True):
                    st.session_state.messages.append({"role": "user", "content": q})
                    st.rerun()

    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; padding: 1rem; color: #64748b;">
        <p>🚀 <strong>AgriTech Intelligence</strong> v2.0 | Powered by AI</p>
        <p style="font-size: 0.8rem;">Transforming Agriculture Through Technology</p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()

