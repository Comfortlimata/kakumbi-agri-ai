# app.py - The Streamlit User Interface for Kakumbi Agri AI

import streamlit as st
import requests
import pandas as pd
from io import BytesIO

# --- Page Configuration ---
st.set_page_config(
    page_title="Kakumbi Agri AI - AI Farming Assistant for Zambia",
    page_icon="🇿🇲",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Backend API URL ---
BACKEND_URL = "http://127.0.0.1:8000"

# --- ZAMBIAN TRANSLATIONS (Professional & Authentic) ---
translations = {
    "en": {
        "header": "🇿🇲 Kakumbi Agri AI",
        "subheader": "Your AI-powered assistant for smart farming in Zambia 🌽",
        "bhashabuddy_header": "Language / Mulaka",
        "choose_language": "Choose Language:",
        "sidebar_info": "Select your preferred language for a fully translated experience.",
        "tab_expert_diagnosis": "👩‍⚕️ Expert Diagnosis",
        "tab_mandi": "📈 Market Prices",
        "tab_health": "🌿 Crop Health",
        "tab_schemes": "📜 Govt. Programs",
        "tab_recommendations": "🌍 Crop Recommendations",
        "expert_header": "🧠 Expert Diagnosis & Productivity Plan",
        "expert_desc": "Describe your crop's situation to get detailed advice from our AI agronomist.",
        "enter_crop": "1. Select Your Crop:",
        "crop_stage": "2. Select Crop Stage:",
        "problem_desc": "3. Describe the Problem:",
        "goal": "4. What is your primary goal?",
        "get_plan_button": "Generate Expert Plan",
        "ai_spinner": "🤖 Kakumbi AI is analyzing your situation...",
        "expert_plan_header": "Your Custom Action Plan:",
        "listen_plan": "🔊 Listen to this Plan",
        "audio_spinner": "Generating audio...",
        "audio_error": "Sorry, could not generate audio.",
        "audio_fallback_notice": "Audio in English is being played.",
        "audio_local_unavailable": "Audio in this language is not yet available. Playing English version instead.",
        "chatbot_header": "💬 Quick Chat",
        "chat_input_placeholder": "Ask a farming question...",
    },
    "bem": {  # Bemba language - Professional Agricultural Translations
        "header": "🇿🇲 Kakumbi Agri AI",
        "subheader": "Icitumbulusha ca Ukulima mu Zambia 🌽",
        "bhashabuddy_header": "Umulaka / Language",
        "choose_language": "Salako Umulaka:",
        "sidebar_info": "Salako umulaka uwikondwelesha kuti upate icitumbulusha ca Kakumbi.",
        "tab_expert_diagnosis": "👩‍⚕️ Ukubomfya Fyakula",
        "tab_mandi": "📈 Imtengo sha Misika",
        "tab_health": "🌿 Ubumi bwa Fyakula",
        "tab_schemes": "📜 Inshita sha Boma",
        "tab_recommendations": "🌍 Amalumbe ya Fyakula",
        "expert_header": "🧠 Ukubomfya Fyakula ndi Mapulani ya Kufuna",
        "expert_desc": "Landafye icipimo ca fyakula fyenu ukupata amalumbe a Kakumbi AI.",
        "enter_crop": "1. Salako Fyakula:",
        "crop_stage": "2. Salako Icipimo ca Fyakula:",
        "problem_desc": "3. Landafye Icitishe:",
        "goal": "4. Mwipingile Ukwingafye?",
        "get_plan_button": "Panga Mapulani",
        "ai_spinner": "🤖 Kakumbi AI yalelandapo icipimo...",
        "expert_plan_header": "Imapulani yenu:",
        "listen_plan": "🔊 Umfweni Imapulani",
        "audio_spinner": "Tulepanga Umfweni...",
        "audio_error": "Twapaila ukupanga umfweni.",
        "audio_fallback_notice": "Umfweni wa Kingelesa ukulipilila.",
        "audio_local_unavailable": "Umfweni wa Icibemba takakonkele. Tulepilila Umfweni wa Kingelesa.",
        "chatbot_header": "💬 Ukwipusha Kakumbi",
        "chat_input_placeholder": "Ipusheni Icepusho ca Ukulima...",
    },
    "ny": {  # Nyanja/Chichewa - Professional Agricultural Translations
        "header": "🇿🇲 Kakumbi Agri AI",
        "subheader": "Chithandizo cha Ulimi mu Zambia 🌽",
        "bhashabuddy_header": "Chilankhulo / Language",
        "choose_language": "Sankhani Chilankhulo:",
        "sidebar_info": "Sankhani chilankhulo chanu kuti mupeze chithandizo cha Kakumbi.",
        "tab_expert_diagnosis": "👩‍⚕️ Kufufuza Mbewu",
        "tab_mandi": "📈 Mitengo ya Msika",
        "tab_health": "🌿 Thanzi la Mbewu",
        "tab_schemes": "📜 Mapulogalamu a Boma",
        "tab_recommendations": "🌍 Malangizo a Mbewu",
        "expert_header": "🧠 Kufufuza Mbewu ndi Mapulani",
        "expert_desc": "Fotokozani vuto la mbewu zanu kuti mulandire malangizo a Kakumbi AI.",
        "enter_crop": "1. Sankhani Mbewu:",
        "crop_stage": "2. Sankhani Gawo la Mbewu:",
        "problem_desc": "3. Fotokozani Vuto:",
        "goal": "4. Mukufuna Chiyani?",
        "get_plan_button": "Pangani Mapulani",
        "ai_spinner": "🤖 Kakumbi AI ikuyang'ana vuto...",
        "expert_plan_header": "Mapulani anu:",
        "listen_plan": "🔊 Mverani Mapulani",
        "audio_spinner": "Tikupanga Mverani...",
        "audio_error": "Tinalephera kupanga mverani.",
        "audio_fallback_notice": "Mverani wa Chingelezi akuyang'ana.",
        "audio_local_unavailable": "Mverani wa Chinyanja sunapezeka. Tikuyang'ana Mverani wa Chingelezi.",
        "chatbot_header": "💬 Kufunsa Kakumbi",
        "chat_input_placeholder": "Funsani Funso la Ulimi...",
    },
    "to": {  # Tonga - Professional Agricultural Translations
        "header": "🇿🇲 Kakumbi Agri AI",
        "subheader": "Mwali wa Ulimi mu Zambia 🌽",
        "bhashabuddy_header": "Mulaka / Language",
        "choose_language": "Palila Mulaka:",
        "sidebar_info": "Palila mulaka wakho kuti upate chithandizo cha Kakumbi.",
        "tab_expert_diagnosis": "👩‍⚕️ Kufufuza Mbewu",
        "tab_mandi": "📈 Mitengo ya Mwao",
        "tab_health": "🌿 Ubomi bwa Mbewu",
        "tab_schemes": "📜 Mapulogalamu a Boma",
        "tab_recommendations": "🌍 Malangizo a Mbewu",
        "expert_header": "🧠 Kufufuza Mbewu ndi Mapulani",
        "expert_desc": "Landafye vuto la mbewu yako kuti upate malangizo a Kakumbi AI.",
        "enter_crop": "1. Palila Mbewu:",
        "crop_stage": "2. Palila Gawo la Mbewu:",
        "problem_desc": "3. Landafye Vuto:",
        "goal": "4. Mwipingile Nini?",
        "get_plan_button": "Panga Mapulani",
        "ai_spinner": "🤖 Kakumbi AI ilelandipo vuto...",
        "expert_plan_header": "Mapulani ako:",
        "listen_plan": "🔊 Umfweni Mapulani",
        "audio_spinner": "Lipangile Umfweni...",
        "audio_error": "Walitilila kupanga umfweni.",
        "audio_fallback_notice": "Umfweni wa Kingelesa ukulipilila.",
        "audio_local_unavailable": "Umfweni wa Tonga takakonkele. Tulepilila Umfweni wa Kingelesa.",
        "chatbot_header": "💬 Kufunsa Kakumbi",
        "chat_input_placeholder": "Ipushe Potulo la Ulimi...",
    },
    "lo": {  # Lozi - Professional Agricultural Translations
        "header": "🇿🇲 Kakumbi Agri AI",
        "subheader": "Musole wa Lilimo mu Zambia 🌽",
        "bhashabuddy_header": "Sinene / Language",
        "choose_language": "Lute Sinene:",
        "sidebar_info": "Lute sinene sa gago kuti upate musole wa Kakumbi.",
        "tab_expert_diagnosis": "👩‍⚕️ Kufufuzana Lusembu",
        "tab_mandi": "📈 Mazulo a Muano",
        "tab_health": "🌿 Mahlo a Lusembu",
        "tab_schemes": "📜 Mapulogalamu a Mulao",
        "tab_recommendations": "🌍 Malangizo a Lusembu",
        "expert_header": "🧠 Kufufuzana Lusembu ndi Mapulani",
        "expert_desc": "Bukazela muprublem wa lusembu lako kuti upate malangizo a Kakumbi AI.",
        "enter_crop": "1. Lute Lusembu:",
        "crop_stage": "2. Lute Nako la Lusembu:",
        "problem_desc": "3. Bukazela Muprublem:",
        "goal": "4. Muka Bushaka Kini?",
        "get_plan_button": "Lumela Mapulani",
        "ai_spinner": "🤖 Kakumbi AI ibukazela muprublem...",
        "expert_plan_header": "Mapulani ako:",
        "listen_plan": "🔊 Lumele Mapulani",
        "audio_spinner": "Kiti Kuumela...",
        "audio_error": "Kaluselo kupanga umfweni.",
        "audio_fallback_notice": "Umfweni wa Kingelesa ukulipilila.",
        "audio_local_unavailable": "Umfweni wa Lozi takakonkele. Tulepilila Umfweni wa Kingelesa.",
        "chatbot_header": "💬 Kopelo Kakumbi",
        "chat_input_placeholder": "Kopele Potulo la Lilimo...",
    }
}

# --- Initialize session state for language ---
if "selected_language_code" not in st.session_state:
    st.session_state.selected_language_code = "en"

# --- UI Components ---
with st.sidebar:
    st.header("🇿🇲 Language / Mulaka")

    # --- ZAMBIAN LANGUAGE OPTIONS (All 5 Languages) ---
    language_options = {
        "🇬🇧 English": "en",
        "🇿🇲 Bemba (iciBemba)": "bem",
        "🇿🇲 Nyanja (Chichewa)": "ny",
        "🇿🇲 Tonga": "to",
        "🇿🇲 Lozi": "lo"
    }
    
    selected_language_name = st.selectbox(
        "Choose Language:",
        list(language_options.keys()),
        index=list(language_options.values()).index(st.session_state.selected_language_code)
    )
    st.session_state.selected_language_code = language_options.get(selected_language_name, "en")
    t = translations.get(st.session_state.selected_language_code, translations["en"])

    st.markdown("---")
    st.info(t["sidebar_info"])

    # Zambian branding
    st.markdown("### 🌽 Kakumbi Agri AI")
    st.caption("Powered by Groq AI")
    st.caption("For Zambian Farmers")
    st.markdown("---")
    st.markdown("**Main Crops:** Maize, Tobacco, Cotton, Cassava, Groundnuts")
    st.markdown("**Seasons:**")
    st.markdown("🌧️ Rainy: Nov-Apr")
    st.markdown("☀️ Dry: May-Oct")

st.title(f"{t['header']}")
st.markdown(f"#### {t['subheader']}")

# --- Main Content Area using Tabs ---
tab1, tab2, tab3, tab4, tab5 = st.tabs([t["tab_expert_diagnosis"], t["tab_mandi"], t["tab_health"], t["tab_schemes"], t["tab_recommendations"]])

# --- Tab 1: Expert Diagnosis ---
with tab1:
    col1, col2 = st.columns([2, 1])
    with col1:
        with st.container(border=True):
            st.header(t["expert_header"])
            st.markdown(t["expert_desc"])

            # Zambian crop dropdown
            zambian_crops = [
                "Maize", "Tobacco", "Cotton", "Cassava",
                "Sweet Potato", "Groundnuts", "Soybean",
                "Wheat", "Beans", "Cowpeas", "Sunflower",
                "Sorghum", "Millet", "Rice"
            ]
            expert_crop = st.selectbox(
                t["enter_crop"],
                zambian_crops,
                index=0  # Default to Maize
            )

            # Crop stages suitable for Zambian agriculture
            crop_stages = [
                "Land Preparation",
                "Sowing/Planting",
                "Germination",
                "Vegetative Growth",
                "Flowering/Tasseling",
                "Grain Filling/Pod Development",
                "Maturity",
                "Harvesting",
                "Post-Harvest Storage"
            ]
            expert_stage = st.selectbox(t["crop_stage"], crop_stages)

            expert_problem = st.text_area(
                t["problem_desc"],
                "Example: Yellow spots on lower leaves with brown edges, or leaves being eaten"
            )

            # Goals relevant to Zambian farmers
            goals = [
                "Increase Yield",
                "Improve Quality",
                "Reduce Costs",
                "Control Pests/Diseases",
                "Drought Management",
                "Soil Improvement",
                "Better Market Price"
            ]
            expert_goal = st.selectbox(t["goal"], goals)

            if st.button(t["get_plan_button"], use_container_width=True, type="primary"):
                api_endpoint = f"{BACKEND_URL}/api/v1/expert_advice"
                payload = {
                    "crop": expert_crop, "crop_stage": expert_stage,
                    "problem_description": expert_problem, "goal": expert_goal,
                    "lang": st.session_state.selected_language_code
                }
                try:
                    with st.spinner(t["ai_spinner"]):
                        response = requests.post(api_endpoint, json=payload, timeout=60)
                        response.raise_for_status()
                        data = response.json()
                        st.subheader(t["expert_plan_header"])
                        expert_plan_text = data.get("expert_plan", "No plan generated.")
                        st.markdown(expert_plan_text)

                        # --- RE-INTEGRATED AUDIO ADVICE WITH SMART FALLBACK ---
                        if expert_plan_text:
                            st.markdown("---")
                            st.subheader(t["listen_plan"])
                            with st.spinner(t["audio_spinner"]):
                                # Try to generate audio in the selected language
                                tts_params = {"text": expert_plan_text, "lang": st.session_state.selected_language_code}
                                audio_response = requests.get(f"{BACKEND_URL}/api/v1/generate_audio", params=tts_params)
                                
                                if audio_response.status_code == 200:
                                    # Check if response is audio or error JSON
                                    try:
                                        error_data = audio_response.json()
                                        # If we get JSON, it's an error response
                                        if "error" in error_data and not error_data.get("success", True):
                                            # Language not supported - show notification and fallback to English
                                            st.warning(t["audio_local_unavailable"])
                                            
                                            # Generate English audio as fallback
                                            fallback_params = {"text": expert_plan_text, "lang": "en"}
                                            fallback_response = requests.get(f"{BACKEND_URL}/api/v1/generate_audio", params=fallback_params)
                                            
                                            if fallback_response.status_code == 200:
                                                try:
                                                    fallback_error = fallback_response.json()
                                                    if "error" in fallback_error:
                                                        st.error(t["audio_error"])
                                                    else:
                                                        st.audio(BytesIO(fallback_response.content), format='audio/mpeg')
                                                except:
                                                    st.audio(BytesIO(fallback_response.content), format='audio/mpeg')
                                            else:
                                                st.error(t["audio_error"])
                                        else:
                                            # Valid audio response
                                            st.audio(BytesIO(audio_response.content), format='audio/mpeg')
                                    except:
                                        # Not JSON, so it's audio - play it
                                        st.audio(BytesIO(audio_response.content), format='audio/mpeg')
                                else:
                                    st.error(t["audio_error"])

                except requests.exceptions.RequestException as e:
                    st.error(f"Connection Error: {e}")
    
    with col2:
        with st.container(border=True):
            st.header(t["chatbot_header"])
            if prompt := st.chat_input(t["chat_input_placeholder"]):
                with st.chat_message("user"):
                    st.markdown(prompt)
                with st.chat_message("assistant"):
                    response = requests.post(f"{BACKEND_URL}/api/v1/chatbot", json={"user_message": prompt, "language": st.session_state.selected_language_code})
                    st.markdown(response.json().get("response", "..."))

# --- Tab 2: Market Prices (Mandi) ---
with tab2:
    st.header(t["tab_mandi"])
    col1, col2 = st.columns(2)

    with col1:
        zambian_commodities = ["Maize", "Tobacco", "Cotton", "Cassava", "Groundnuts", "Soybean", "Wheat"]
        selected_commodity = st.selectbox("Select Commodity:", zambian_commodities, key="commodity_select")

    with col2:
        zambian_states = ["Lusaka", "Copperbelt", "Eastern", "Northern", "Southern", "Western", "Central", "North Western", "Muchinga"]
        selected_state = st.selectbox("Select Region:", zambian_states, key="state_select")

    if st.button("Get Market Prices", use_container_width=True, type="primary", key="mandi_btn"):
        try:
            with st.spinner("📊 Fetching market prices..."):
                response = requests.get(
                    f"{BACKEND_URL}/api/v1/mandi_prices",
                    params={"state": selected_state, "commodity": selected_commodity},
                    timeout=10
                )
                response.raise_for_status()
                prices_data = response.json()

                if prices_data:
                    st.subheader(f"💰 {selected_commodity} Prices in {selected_state}")

                    if isinstance(prices_data, dict):
                        # Display as formatted information with proper type handling
                        for key, value in prices_data.items():
                            if isinstance(value, (int, float)):
                                # Display numeric values as metrics
                                st.metric(label=key.replace("_", " ").title(), value=value)
                            elif isinstance(value, list):
                                # Display lists as formatted text
                                st.write(f"**{key.replace('_', ' ').title()}:**")
                                for item in value:
                                    st.write(f"  • {item}")
                            else:
                                # Display other values as text
                                st.write(f"**{key.replace('_', ' ').title()}:** {value}")
                    elif isinstance(prices_data, list):
                        # If it's a list, display as dataframe
                        st.dataframe(prices_data)
                    else:
                        # Display raw data
                        st.write(prices_data)
                else:
                    st.warning(f"No market data available for {selected_commodity} in {selected_state}")
        except requests.exceptions.RequestException as e:
            st.error(f"Failed to fetch market prices: {e}")

# --- Tab 3: Crop Health ---
with tab3:
    st.header(t["tab_health"])
    st.markdown("### 🔍 Monitor Your Crop Health")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📸 Disease Detection")
        uploaded_file = st.file_uploader("Upload a photo of your crop leaf:", type=["jpg", "jpeg", "png"], key="health_uploader")

        if uploaded_file is not None and st.button("Analyze Leaf Health", use_container_width=True, type="primary", key="detect_disease_btn"):
            try:
                with st.spinner("🔬 Analyzing leaf image..."):
                    files = {"image": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                    response = requests.post(
                        f"{BACKEND_URL}/api/v1/detect_disease",
                        files=files,
                        timeout=30
                    )
                    response.raise_for_status()
                    disease_result = response.json()

                    st.success("Analysis Complete!")
                    st.subheader("🦠 Disease Detection Results")

                    if isinstance(disease_result, dict):
                        for key, value in disease_result.items():
                            st.write(f"**{key}:** {value}")
                    else:
                        st.write(disease_result)
            except requests.exceptions.RequestException as e:
                st.error(f"Failed to analyze image: {e}")

    with col2:
        st.subheader("📋 Crop Health Tips")
        health_tips = {
            "Maize": [
                "🌽 Check for fall armyworm on tassels",
                "💧 Ensure consistent watering during grain filling",
                "🍃 Look for nitrogen deficiency (yellowing lower leaves)",
                "🔍 Monitor for leaf spot diseases in humid conditions"
            ],
            "Tobacco": [
                "🚭 Monitor for blue mold and black shank",
                "📏 Maintain optimal spacing for air circulation",
                "💨 Ensure good drainage to prevent diseases",
                "🌡️ Monitor temperature fluctuations"
            ],
            "Cotton": [
                "🐛 Scout for bollworms and spider mites",
                "🌿 Maintain soil moisture consistency",
                "🧴 Apply preventive fungicides in humid seasons",
                "📊 Monitor boll maturity for optimal picking"
            ],
            "Cassava": [
                "🦠 Watch for cassava brown streak virus",
                "🐛 Monitor for mealybugs and scale insects",
                "🌊 Ensure good drainage to prevent root rot",
                "📍 Select disease-free planting material"
            ]
        }

        selected_crop_health = st.selectbox("Select Crop for Tips:", list(health_tips.keys()), key="health_crop_select")

        st.info(f"**{selected_crop_health} Health Monitoring Tips:**")
        for tip in health_tips.get(selected_crop_health, []):
            st.markdown(f"• {tip}")

# --- Tab 4: Government Programs ---
with tab4:
    st.header(t["tab_schemes"])
    st.markdown("### 📋 Government Agricultural Programs & Schemes")

    col1, col2 = st.columns([1, 1])

    with col1:
        farmer_gender = st.selectbox("Your Gender:", ["Male", "Female", "Prefer not to say"], key="scheme_gender")
        land_size = st.number_input("Land Holding (acres):", min_value=0.1, value=5.0, key="scheme_land")

    with col2:
        is_loanee = st.checkbox("Are you currently a loanee?", key="scheme_loanee")
        selected_region = st.selectbox("Select Your Region:", zambian_states, key="scheme_state")

    if st.button("View Available Programs", use_container_width=True, type="primary", key="scheme_btn"):
        try:
            with st.spinner("📚 Fetching government programs..."):
                payload = {
                    "profile": {
                        "gender": farmer_gender,
                        "land_holding_acres": land_size,
                        "is_loanee": is_loanee
                    },
                    "state": selected_region,
                    "lang": st.session_state.selected_language_code
                }

                response = requests.post(
                    f"{BACKEND_URL}/api/v1/govt_schemes",
                    json=payload,
                    timeout=15
                )
                response.raise_for_status()
                schemes_data = response.json()

                st.success("Programs Found!")

                if isinstance(schemes_data, dict):
                    if "schemes" in schemes_data:
                        schemes_list = schemes_data["schemes"]
                        if schemes_list:
                            st.info(f"ℹ️ Found {len(schemes_list)} agricultural programs available in Zambia")
                            for i, scheme in enumerate(schemes_list, 1):
                                with st.expander(f"📌 {scheme.get('name', f'Program {i}')}"):
                                    col1, col2 = st.columns(2)
                                    with col1:
                                        st.write(f"**Description:** {scheme.get('description', 'N/A')}")
                                        st.write(f"**Category:** {scheme.get('category', 'General').replace('_', ' ').title()}")
                                    with col2:
                                        st.write(f"**Eligibility:** {scheme.get('eligibility_criteria', {}).get('description', 'Check with local office')}")

                                    st.markdown("---")
                                    st.write(f"**Benefits:** {scheme.get('benefits', 'N/A')}")

                                    if scheme.get('contact') or scheme.get('phone'):
                                        st.markdown("**Contact Information:**")
                                        if scheme.get('contact'):
                                            st.write(f"📍 {scheme.get('contact')}")
                                        if scheme.get('phone'):
                                            st.write(f"📞 {scheme.get('phone')}")
                        else:
                            st.info("No programs found for your profile. Please check with your local agricultural office.")
                    else:
                        st.write(schemes_data)
                else:
                    st.write(schemes_data)
        except requests.exceptions.RequestException as e:
            st.error(f"Failed to fetch programs: {e}")

# --- Tab 5: Crop Recommendations ---
with tab5:
    st.header(t["tab_recommendations"])
    st.markdown("### 🌍 Recommended Crops for Your Region")

    col1, col2 = st.columns(2)

    with col1:
        rec_district = st.text_input("Enter Your District/City:", value="Lusaka", key="rec_city")

    with col2:
        rec_region = st.selectbox("Select Your Region:", zambian_states, key="rec_state")

    if st.button("Get Crop Recommendations", use_container_width=True, type="primary", key="rec_btn"):
        try:
            with st.spinner("🌱 Analyzing agro-climatic zone..."):
                response = requests.get(
                    f"{BACKEND_URL}/api/v1/crop_recommendation",
                    params={"city": rec_district, "state": rec_region},
                    timeout=10
                )
                response.raise_for_status()
                rec_data = response.json()

                st.success("Recommendations Ready!")

                if "location" in rec_data:
                    location = rec_data["location"]
                    st.subheader(f"📍 {location.get('city', rec_district)}, {location.get('state', rec_region)}")
                    st.write(f"**Agro-climatic Zone:** {location.get('agro_climatic_zone', 'N/A')}")

                if "recommended_crops" in rec_data:
                    crops = rec_data["recommended_crops"]
                    st.subheader("🌽 Recommended Crops")

                    if isinstance(crops, list):
                        cols = st.columns(len(crops) if len(crops) <= 3 else 3)
                        for i, crop in enumerate(crops[:6]):
                            with cols[i % 3]:
                                st.info(f"✅ {crop}")
                    else:
                        for crop in crops:
                            st.write(f"✅ {crop}")
                else:
                    st.info(rec_data)
        except requests.exceptions.RequestException as e:
            st.error(f"Failed to fetch recommendations: {e}")
