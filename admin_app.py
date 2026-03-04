# admin_app.py
# Kakumbi Agri AI - Admin Dashboard
# Streamlit-based admin interface

import streamlit as st
import requests
import pandas as pd
from datetime import datetime, timedelta
import json
import os
import uuid

# ============================================
# CONFIGURATION
# ============================================
API_BASE_URL = "http://127.0.0.1:8000"

# Page config
st.set_page_config(
    page_title="Kakumbi Admin Dashboard",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================
# CUSTOM STYLING
# ============================================
def apply_admin_theme():
    st.markdown("""
    <style>
    /* Admin Dashboard Theme */
    .stApp {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f3460 0%, #1a1a2e 100%);
        border-right: 2px solid #e94560;
    }
    
    /* Cards */
    .admin-card {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(233, 69, 96, 0.3);
        border-radius: 12px;
        padding: 1.5rem;
        margin: 1rem 0;
    }
    
    /* Metrics */
    [data-testid="stMetric"] {
        background: linear-gradient(135deg, rgba(233, 69, 96, 0.1), rgba(15, 52, 96, 0.3));
        border: 1px solid rgba(233, 69, 96, 0.3);
        border-radius: 12px;
        padding: 1rem;
    }
    
    [data-testid="stMetricValue"] {
        color: #e94560 !important;
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #e94560 0%, #0f3460 100%);
        color: white;
        border: none;
        border-radius: 8px;
    }
    
    /* Tables */
    .stDataFrame {
        border: 1px solid rgba(233, 69, 96, 0.3);
        border-radius: 8px;
    }
    
    /* Headers */
    h1, h2, h3 {
        color: #e94560 !important;
    }
    
    /* Text */
    p, span, label {
        color: #eaeaea !important;
    }
    
    /* Login form */
    .login-container {
        max-width: 400px;
        margin: 100px auto;
        padding: 2rem;
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(233, 69, 96, 0.3);
        border-radius: 16px;
    }
    </style>
    """, unsafe_allow_html=True)

# ============================================
# SESSION STATE MANAGEMENT
# ============================================
def init_session_state():
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if 'access_token' not in st.session_state:
        st.session_state.access_token = None
    if 'admin_info' not in st.session_state:
        st.session_state.admin_info = None
    if 'requires_2fa' not in st.session_state:
        st.session_state.requires_2fa = False
    if 'token_validated' not in st.session_state:
        st.session_state.token_validated = False

def get_headers():
    """Get authorization headers"""
    if st.session_state.access_token:
        return {"Authorization": f"Bearer {st.session_state.access_token}"}
    return {}

def validate_session():
    """
    Call /auth/me to confirm the stored token is still valid.
    Returns True if valid, False otherwise (and clears session).
    Only hits the API once per Streamlit session (cached via token_validated flag).
    """
    if not st.session_state.get('access_token'):
        st.session_state.authenticated = False
        return False

    # Already validated this token in this session
    if st.session_state.get('token_validated'):
        return True

    try:
        response = requests.get(
            f"{API_BASE_URL}/api/admin/auth/me",
            headers=get_headers(),
            timeout=5
        )
        if response.status_code == 200:
            # Refresh admin_info from server (authoritative)
            st.session_state.admin_info = response.json()
            st.session_state.token_validated = True
            return True
        else:
            # Token rejected by backend — clear everything
            st.session_state.authenticated = False
            st.session_state.access_token = None
            st.session_state.admin_info = None
            st.session_state.token_validated = False
            return False
    except Exception:
        # Network error — keep session alive to avoid false logouts
        st.session_state.token_validated = True
        return True

# ============================================
# API HELPERS
# ============================================
def handle_auth_failure(response=None):
    """Reset session on auth failures without causing rerun loops"""
    st.session_state.authenticated = False
    st.session_state.access_token = None
    st.session_state.admin_info = None
    st.session_state.token_validated = False
    detail = None
    if response is not None:
        try:
            detail = response.json().get("detail")
        except Exception:
            detail = None
    st.warning(f"Session expired or not authorized. Please log in again.{f' ({detail})' if detail else ''}")
    st.stop()

def api_get(endpoint):
    """Make GET request to API"""
    try:
        response = requests.get(f"{API_BASE_URL}{endpoint}", headers=get_headers())
        if response.status_code == 401:
            handle_auth_failure(response)
        return response.json() if response.status_code == 200 else None
    except Exception as e:
        st.error(f"API Error: {e}")
        return None

def api_post(endpoint, data):
    """Make POST request to API"""
    try:
        response = requests.post(f"{API_BASE_URL}{endpoint}", json=data, headers=get_headers())
        if response.status_code == 401:
            handle_auth_failure(response)
        return response.json(), response.status_code
    except Exception as e:
        st.error(f"API Error: {e}")
        return None, 500

def api_put(endpoint, data):
    """Make PUT request to API"""
    try:
        response = requests.put(f"{API_BASE_URL}{endpoint}", json=data, headers=get_headers())
        if response.status_code == 401:
            handle_auth_failure(response)
        return response.json(), response.status_code
    except Exception as e:
        st.error(f"API Error: {e}")
        return None, 500

def api_delete(endpoint):
    """Make DELETE request to API"""
    try:
        response = requests.delete(f"{API_BASE_URL}{endpoint}", headers=get_headers())
        if response.status_code == 401:
            handle_auth_failure(response)
        return response.json(), response.status_code
    except Exception as e:
        st.error(f"API Error: {e}")
        return None, 500

# ============================================
# LOGIN PAGE
# ============================================
def login_page():
    # ── Handle Google OAuth redirect (token arrives as query param) ──────────
    try:
        qp = st.query_params
        oauth_token = qp.get("access_token", None)
        if oauth_token:
            # Validate the token against /auth/me
            resp = requests.get(
                f"{API_BASE_URL}/api/admin/auth/me",
                headers={"Authorization": f"Bearer {oauth_token}"},
                timeout=5,
            )
            if resp.status_code == 200:
                admin_info = resp.json()
                st.session_state.authenticated   = True
                st.session_state.access_token    = oauth_token
                st.session_state.admin_info      = admin_info
                st.session_state.token_validated = True
                st.query_params.clear()
                st.rerun()
            else:
                st.error("❌ Google OAuth login failed — admin not found.")
                st.query_params.clear()
    except Exception:
        pass

    st.markdown("""
    <div style="text-align: center; margin-top: 50px;">
        <h1>🌾 Kakumbi Agri AI</h1>
        <h3>Admin Dashboard</h3>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 1, 1])

    with col2:
        st.markdown("### 🔐 Admin Login")

        # Use a form to prevent rerun on every keystroke (fixes blinking issue)
        with st.form("login_form"):
            username = st.text_input("Username or Email")
            password = st.text_input("Password", type="password")

            # Always show 2FA field but make it optional
            totp_code = st.text_input("2FA Code (leave empty if not enabled)", help="Only required if you have 2FA enabled")

            submitted = st.form_submit_button("Login", use_container_width=True, type="primary")

        # Handle submission outside the form context
        if submitted:
            if not username or not password:
                st.error("Please enter username and password")
            else:
                login_data = {
                    "username": username,
                    "password": password
                }
                if totp_code:
                    login_data["totp_code"] = totp_code

                with st.spinner("Logging in..."):
                    response, status = api_post("/api/admin/auth/login", login_data)

                if response is None:
                    st.error("❌ Cannot connect to backend API. Make sure the backend is running on http://127.0.0.1:8000")
                    st.info("Run this command in terminal: python -m uvicorn backend.main:app --reload --port 8000")
                elif status == 200:
                    if response.get("requires_2fa") and not response.get("access_token"):
                        st.warning("⚠️ 2FA is enabled. Please enter your 2FA code and try again.")
                    else:
                        st.session_state.authenticated = True
                        st.session_state.access_token = response.get("access_token")
                        st.session_state.admin_info = response.get("admin")
                        st.session_state.token_validated = True  # skip /auth/me re-check after fresh login
                        st.success("✅ Login successful! Redirecting...")
                        st.rerun()
                else:
                    st.error(f"❌ {response.get('detail', 'Login failed')}")

        # ── Google OAuth button ───────────────────────────────────────────────
        st.markdown("---")
        st.markdown("**Or sign in with:**")
        google_url = f"{API_BASE_URL}/api/auth/admin/google/login"
        st.markdown(
            f"""<a href="{google_url}" target="_self">
            <button style="background:#4285F4;color:white;border:none;padding:10px 24px;
            border-radius:6px;cursor:pointer;font-size:15px;width:100%;">
            🔑 &nbsp; Sign in with Google
            </button></a>""",
            unsafe_allow_html=True,
        )
        st.caption("Google login only works if your Google email is registered as an admin account.")

# ============================================
# DASHBOARD PAGE
# ============================================
def dashboard_page():
    st.markdown("## 📊 Dashboard Overview")

    # Fetch dashboard stats
    stats = api_get("/api/admin/analytics/dashboard")

    if stats:
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Total Users", stats.get("total_users", 0))
        with col2:
            st.metric("Active (24h)", stats.get("active_users_24h", 0))
        with col3:
            st.metric("Queries Today", stats.get("queries_today", 0))
        with col4:
            st.metric("Provinces", stats.get("provinces_coverage", 0))

        st.markdown("---")

        # Feature usage chart
        st.markdown("### 📈 Feature Usage (Last 30 Days)")
        feature_stats = api_get("/api/admin/analytics/feature-usage?days=30")
        if feature_stats:
            df = pd.DataFrame(feature_stats)
            if not df.empty:
                st.bar_chart(df.set_index('feature')['total_usage'])

        # Two columns for province and language stats
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### 🗺️ Usage by Province")
            province_stats = api_get("/api/admin/analytics/by-province?days=30")
            if province_stats:
                df = pd.DataFrame(province_stats)
                if not df.empty:
                    st.dataframe(df, use_container_width=True)

        with col2:
            st.markdown("### 🌐 Usage by Language")
            lang_stats = api_get("/api/admin/analytics/by-language?days=30")
            if lang_stats:
                df = pd.DataFrame(lang_stats)
                if not df.empty:
                    st.dataframe(df, use_container_width=True)
    else:
        st.info("No analytics data available yet.")

# ============================================
# USER MANAGEMENT PAGE
# ============================================
def users_page():
    st.markdown("## 👥 User Management")

    tab1, tab2 = st.tabs(["App Users", "Admin Users"])

    with tab1:
        st.markdown("### 📱 App Users (Farmers)")

        # Search and filters
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            search = st.text_input("🔍 Search users", key="user_search")
        with col2:
            province_filter = st.selectbox("Province", ["All", "Central", "Copperbelt", "Eastern", "Luapula", "Lusaka", "Muchinga", "Northern", "North-Western", "Southern", "Western"])
        with col3:
            blocked_filter = st.selectbox("Status", ["All", "Active", "Blocked"])

        # Fetch users
        params = []
        if search:
            params.append(f"search={search}")
        if province_filter != "All":
            params.append(f"province={province_filter}")
        if blocked_filter == "Blocked":
            params.append("is_blocked=true")
        elif blocked_filter == "Active":
            params.append("is_blocked=false")

        query_string = "&".join(params)
        users = api_get(f"/api/admin/users/app-users?{query_string}")

        if users:
            for user in users:
                with st.expander(f"👤 {user.get('full_name') or user.get('username') or user.get('phone_number', 'Unknown')}"):
                    col1, col2 = st.columns([2, 1])
                    with col1:
                        st.write(f"**Province:** {user.get('province', 'N/A')}")
                        st.write(f"**Farm Size:** {user.get('farm_size_ha', 'N/A')} ha")
                        st.write(f"**Primary Crop:** {user.get('primary_crop', 'N/A')}")
                        st.write(f"**Language:** {user.get('language_preference', 'en')}")
                        st.write(f"**Last Active:** {user.get('last_active', 'N/A')}")
                    with col2:
                        if user.get('is_blocked'):
                            st.error(f"⛔ Blocked: {user.get('block_reason', 'No reason')}")
                            if st.button("Unblock", key=f"unblock_{user['id']}"):
                                result, status = api_post(f"/api/admin/users/app-users/{user['id']}/unblock", {})
                                if status == 200:
                                    st.success("User unblocked!")
                                    st.rerun()
                        else:
                            st.success("✅ Active")
                            reason = st.text_input("Block reason", key=f"reason_{user['id']}")
                            if st.button("Block User", key=f"block_{user['id']}", type="secondary"):
                                if reason:
                                    result, status = api_post(f"/api/admin/users/app-users/{user['id']}/block", {"reason": reason})
                                    if status == 200:
                                        st.success("User blocked!")
                                        st.rerun()
                                else:
                                    st.warning("Please provide a reason")
        else:
            st.info("No users found")

    with tab2:
        st.markdown("### 👑 Admin Users")

        admins = api_get("/api/admin/users/admins")

        if admins:
            df = pd.DataFrame(admins)
            st.dataframe(df[['username', 'email', 'role_name', 'is_active', 'is_2fa_enabled', 'last_login']], use_container_width=True)

            st.markdown("#### ➕ Create New Admin")
            with st.form("create_admin_form"):
                col1, col2 = st.columns(2)
                with col1:
                    new_username = st.text_input("Username")
                    new_email = st.text_input("Email")
                with col2:
                    new_password = st.text_input("Password", type="password")
                    roles = api_get("/api/admin/users/roles")
                    role_options = {r['name']: r['id'] for r in roles} if roles else {}
                    new_role = st.selectbox("Role", list(role_options.keys()))

                new_fullname = st.text_input("Full Name")

                if st.form_submit_button("Create Admin", type="primary"):
                    result, status = api_post("/api/admin/users/admins", {
                        "username": new_username,
                        "email": new_email,
                        "password": new_password,
                        "full_name": new_fullname,
                        "role_id": role_options.get(new_role)
                    })
                    if status == 200:
                        st.success("Admin created successfully!")
                        st.rerun()
                    else:
                        st.error(result.get("detail", "Failed to create admin"))

# ============================================
# CONTENT MANAGEMENT PAGE
# ============================================
def content_page():
    st.markdown("## 📝 Content Management")

    tab1, tab2 = st.tabs(["Treatment Plans", "Translation Status"])

    with tab1:
        st.markdown("### 🌱 Treatment Plans & Advice")

        # Search
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            search = st.text_input("🔍 Search", key="content_search")
        with col2:
            crop_filter = st.selectbox("Crop", ["All", "Maize", "Cassava", "Groundnuts", "Cotton", "Tobacco", "Soybean"])
        with col3:
            verified_filter = st.selectbox("Verification", ["All", "Verified", "Unverified"])

        # Fetch treatment plans
        params = []
        if search:
            params.append(f"search={search}")
        if crop_filter != "All":
            params.append(f"crop={crop_filter}")
        if verified_filter == "Verified":
            params.append("is_verified=true")
        elif verified_filter == "Unverified":
            params.append("is_verified=false")

        query_string = "&".join(params)
        plans = api_get(f"/api/admin/content/treatment-plans?{query_string}")

        if plans:
            for plan in plans:
                with st.expander(f"{'✅' if plan['is_verified'] else '⏳'} {plan['crop']} - {plan['disease_or_issue']}"):
                    st.markdown(f"**Severity:** {plan.get('severity_level', 'N/A')}")
                    st.markdown(f"**Symptoms:** {plan.get('symptoms', 'N/A')}")
                    st.markdown("**Treatment (English):**")
                    st.write(plan.get('treatment_en', 'N/A'))

                    # Translation status
                    missing = plan.get('missing_translations', [])
                    if missing:
                        st.warning(f"Missing translations: {', '.join(missing)}")
                    else:
                        st.success("All translations complete")

                    col1, col2, col3 = st.columns(3)
                    with col1:
                        if not plan['is_verified']:
                            if st.button("✅ Verify", key=f"verify_{plan['id']}"):
                                result, status = api_post(f"/api/admin/content/treatment-plans/{plan['id']}/verify", {})
                                if status == 200:
                                    st.success("Verified!")
                                    st.rerun()
                    with col2:
                        if st.button("✏️ Edit", key=f"edit_{plan['id']}"):
                            st.session_state[f"editing_{plan['id']}"] = True
                    with col3:
                        if st.button("🗑️ Delete", key=f"delete_{plan['id']}"):
                            result, status = api_delete(f"/api/admin/content/treatment-plans/{plan['id']}")
                            if status == 200:
                                st.success("Deleted!")
                                st.rerun()

        # Add new treatment plan
        st.markdown("---")
        st.markdown("#### ➕ Add New Treatment Plan")
        with st.form("new_treatment_plan"):
            col1, col2 = st.columns(2)
            with col1:
                new_crop = st.selectbox("Crop", ["Maize", "Cassava", "Groundnuts", "Cotton", "Tobacco", "Soybean", "Sweet Potato", "Beans"])
                new_issue = st.text_input("Disease/Issue Name")
            with col2:
                new_severity = st.selectbox("Severity", ["low", "medium", "high", "critical"])
                new_symptoms = st.text_area("Symptoms", height=80)

            new_treatment = st.text_area("Treatment (English)", height=150)
            new_prevention = st.text_area("Prevention Tips", height=80)

            if st.form_submit_button("Create Treatment Plan", type="primary"):
                result, status = api_post("/api/admin/content/treatment-plans", {
                    "crop": new_crop,
                    "disease_or_issue": new_issue,
                    "symptoms": new_symptoms,
                    "treatment_en": new_treatment,
                    "prevention_tips": new_prevention,
                    "severity_level": new_severity
                })
                if status == 200:
                    st.success("Treatment plan created!")
                    st.rerun()
                else:
                    st.error(result.get("detail", "Failed to create"))

    with tab2:
        st.markdown("### 🌐 Translation Status")

        status = api_get("/api/admin/content/translation-status")
        if status:
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Plans", status.get("total_treatment_plans", 0))
            with col2:
                st.metric("Fully Translated", status.get("fully_translated", 0))
            with col3:
                st.metric("Completion", f"{status.get('completion_percentage', 0)}%")

            st.markdown("#### Missing by Language")
            missing = status.get("missing_by_language", {})
            df = pd.DataFrame([
                {"Language": "Bemba", "Missing": missing.get("bem", 0)},
                {"Language": "Nyanja", "Missing": missing.get("ny", 0)},
                {"Language": "Tonga", "Missing": missing.get("to", 0)},
                {"Language": "Lozi", "Missing": missing.get("lo", 0)}
            ])
            st.bar_chart(df.set_index("Language"))

# ============================================
# MARKET PRICES PAGE
# ============================================
def market_page():
    st.markdown("## 📈 Market Price Management")

    tab1, tab2 = st.tabs(["Price Entries", "Add Prices"])

    with tab1:
        st.markdown("### 💰 Current Prices")

        col1, col2, col3 = st.columns([1, 1, 1])
        with col1:
            commodity = st.selectbox("Commodity", ["All", "Maize", "Groundnuts", "Soybean", "Cotton", "Tobacco", "Cassava"])
        with col2:
            province = st.selectbox("Province", ["All", "Central", "Copperbelt", "Eastern", "Luapula", "Lusaka", "Muchinga", "Northern", "North-Western", "Southern", "Western"], key="market_province")
        with col3:
            days = st.number_input("Days", min_value=7, max_value=365, value=30)

        params = [f"days={days}"]
        if commodity != "All":
            params.append(f"commodity={commodity}")
        if province != "All":
            params.append(f"province={province}")

        prices = api_get(f"/api/admin/market/prices?{'&'.join(params)}")

        if prices:
            df = pd.DataFrame(prices)
            st.dataframe(df[['commodity', 'market_name', 'province', 'price_per_kg', 'price_per_50kg', 'price_date', 'is_verified']], use_container_width=True)
        else:
            st.info("No prices found")

    with tab2:
        st.markdown("### ➕ Add Market Price")

        with st.form("add_price"):
            col1, col2 = st.columns(2)
            with col1:
                new_commodity = st.selectbox("Commodity", ["Maize", "Groundnuts", "Soybean", "Cotton", "Tobacco", "Cassava", "Beans", "Rice"])
                new_market = st.text_input("Market Name")
                new_province = st.selectbox("Province", ["Central", "Copperbelt", "Eastern", "Luapula", "Lusaka", "Muchinga", "Northern", "North-Western", "Southern", "Western"])
            with col2:
                new_price_kg = st.number_input("Price per Kg (ZMW)", min_value=0.0, step=0.5)
                new_price_50kg = st.number_input("Price per 50Kg (ZMW)", min_value=0.0, step=10.0)
                new_date = st.date_input("Price Date")

            if st.form_submit_button("Add Price", type="primary"):
                result, status = api_post("/api/admin/market/prices", {
                    "commodity": new_commodity,
                    "market_name": new_market,
                    "province": new_province,
                    "price_per_kg": new_price_kg if new_price_kg > 0 else None,
                    "price_per_50kg": new_price_50kg if new_price_50kg > 0 else None,
                    "price_date": new_date.isoformat()
                })
                if status == 200:
                    st.success("Price added!")
                    st.rerun()
                else:
                    st.error(result.get("detail", "Failed to add price"))

# ============================================
# NOTIFICATIONS PAGE
# ============================================
def notifications_page():
    st.markdown("## 📢 Notifications")

    tab1, tab2 = st.tabs(["Active Notifications", "Create New"])

    with tab1:
        st.markdown("### 📋 Notification List")

        notifications = api_get("/api/admin/notifications/?include_expired=true")

        if notifications:
            for notif in notifications:
                status_icon = "🟢" if notif['is_active'] else "🔴"
                priority_color = {"urgent": "🔴", "high": "🟠", "normal": "🟡", "low": "🟢"}.get(notif['priority'], "⚪");

                with st.expander(f"{status_icon} {priority_color} {notif['title']}"):
                    st.write(f"**Type:** {notif['notification_type']}")
                    st.write(f"**Priority:** {notif['priority']}")
                    st.write(f"**Message:** {notif['message']}")

                    if notif.get('target_provinces'):
                        st.write(f"**Target Provinces:** {', '.join(notif['target_provinces'])}")
                    if notif.get('target_crops'):
                        st.write(f"**Target Crops:** {', '.join(notif['target_crops'])}")
                    if notif.get('expires_at'):
                        st.write(f"**Expires:** {notif['expires_at']}")

                    col1, col2, col3 = st.columns(3)
                    with col1:
                        if notif['is_active']:
                            if st.button("🔴 Deactivate", key=f"deact_{notif['id']}"):
                                api_post(f"/api/admin/notifications/{notif['id']}/deactivate", {})
                                st.rerun()
                        else:
                            if st.button("🟢 Activate", key=f"act_{notif['id']}"):
                                api_post(f"/api/admin/notifications/{notif['id']}/activate", {})
                                st.rerun()
                    with col3:
                        if st.button("🗑️ Delete", key=f"del_notif_{notif['id']}"):
                            api_delete(f"/api/admin/notifications/{notif['id']}")
                            st.rerun()
        else:
            st.info("No notifications found")

    with tab2:
        st.markdown("### ➕ Create Notification")

        with st.form("create_notification"):
            title = st.text_input("Title")
            message = st.text_area("Message (English)", height=100)

            col1, col2 = st.columns(2)
            with col1:
                notif_type = st.selectbox("Type", ["advice", "alert", "market_update", "weather", "program"])
                priority = st.selectbox("Priority", ["normal", "low", "high", "urgent"])
            with col2:
                target_provinces = st.multiselect("Target Provinces (leave empty for all)",
                    ["Central", "Copperbelt", "Eastern", "Luapula", "Lusaka", "Muchinga", "Northern", "North-Western", "Southern", "Western"])
                target_crops = st.multiselect("Target Crops (leave empty for all)",
                    ["Maize", "Groundnuts", "Soybean", "Cotton", "Tobacco", "Cassava"])

            st.markdown("#### Translations (Optional)")
            col1, col2 = st.columns(2)
            with col1:
                message_bem = st.text_area("Bemba", height=60)
                message_ny = st.text_area("Nyanja", height=60)
            with col2:
                message_to = st.text_area("Tonga", height=60)
                message_lo = st.text_area("Lozi", height=60)

            if st.form_submit_button("Send Notification", type="primary"):
                result, status = api_post("/api/admin/notifications/", {
                    "title": title,
                    "message": message,
                    "message_bem": message_bem or None,
                    "message_ny": message_ny or None,
                    "message_to": message_to or None,
                    "message_lo": message_lo or None,
                    "notification_type": notif_type,
                    "priority": priority,
                    "target_provinces": target_provinces or None,
                    "target_crops": target_crops or None
                })
                if status == 200:
                    st.success("Notification created!")
                    st.rerun()
                else:
                    st.error(result.get("detail", "Failed to create"))

# ============================================
# REPORTS PAGE
# ============================================
def reports_page():
    st.markdown("## 📊 Reports & Export")

    tab1, tab2 = st.tabs(["Analytics", "Audit Logs"])

    with tab1:
        st.markdown("### 📈 Usage Analytics")

        days = st.slider("Time Range (days)", 7, 365, 30)

        # Usage over time chart
        usage_data = api_get(f"/api/admin/analytics/usage-over-time?days={days}")
        if usage_data:
            st.markdown("#### Daily Usage")
            df = pd.DataFrame(usage_data)
            if not df.empty:
                st.line_chart(df.set_index('date')['count'])

        # New users over time
        new_users = api_get(f"/api/admin/analytics/new-users-over-time?days={days}")
        if new_users:
            st.markdown("#### New User Registrations")
            df = pd.DataFrame(new_users)
            if not df.empty:
                st.area_chart(df.set_index('date')['count'])

        st.markdown("---")
        st.markdown("### 📥 Export Data")

        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("📥 Export Users CSV", use_container_width=True):
                st.markdown(f"[Download Users CSV]({API_BASE_URL}/api/admin/analytics/export/users)")
        with col2:
            if st.button("📥 Export Analytics CSV", use_container_width=True):
                st.markdown(f"[Download Analytics CSV]({API_BASE_URL}/api/admin/analytics/export/analytics?days={days})")
        with col3:
            if st.button("📥 Export Audit Logs CSV", use_container_width=True):
                st.markdown(f"[Download Audit Logs CSV]({API_BASE_URL}/api/admin/analytics/export/audit-logs?days={days})")

    with tab2:
        st.markdown("### 🔒 Security Audit Logs")

        col1, col2, col3 = st.columns([1, 1, 1])
        with col1:
            log_days = st.number_input("Days", min_value=1, max_value=365, value=30, key="log_days")
        with col2:
            action_filter = st.text_input("Filter by action", key="action_filter")
        with col3:
            target_filter = st.selectbox("Target type", ["All", "admin", "app_user", "treatment_plan", "market_price", "notification"])

        params = [f"days={log_days}"]
        if action_filter:
            params.append(f"action={action_filter}")
        if target_filter != "All":
            params.append(f"target_type={target_filter}")

        logs = api_get(f"/api/admin/analytics/audit-logs?{'&'.join(params)}")

        if logs:
            df = pd.DataFrame(logs)
            st.dataframe(df[['timestamp', 'admin_username', 'action', 'target_type', 'details', 'ip_address']], use_container_width=True)
        else:
            st.info("No audit logs found")

# ============================================
# SETTINGS PAGE
# ============================================
def settings_page():
    st.markdown("## ⚙️ Settings")

    admin = st.session_state.admin_info

    st.markdown("### 👤 Your Profile")
    st.write(f"**Username:** {admin.get('username', 'N/A')}")
    st.write(f"**Email:** {admin.get('email', 'N/A')}")
    st.write(f"**Role:** {admin.get('role', 'N/A')}")

    st.markdown("---")

    st.markdown("### 🔐 Change Password")
    with st.form("change_password"):
        current_pwd = st.text_input("Current Password", type="password")
        new_pwd = st.text_input("New Password", type="password")
        confirm_pwd = st.text_input("Confirm New Password", type="password")

        if st.form_submit_button("Update Password"):
            if new_pwd != confirm_pwd:
                st.error("Passwords don't match")
            elif len(new_pwd) < 8:
                st.error("Password must be at least 8 characters")
            else:
                result, status = api_post("/api/admin/auth/change-password", {
                    "current_password": current_pwd,
                    "new_password": new_pwd
                })
                if status == 200:
                    st.success("Password changed successfully!")
                else:
                    st.error(result.get("detail", "Failed to change password"))

    st.markdown("---")

    st.markdown("### 🔑 Two-Factor Authentication")
    me = api_get("/api/admin/auth/me")
    if me:
        if me.get('is_2fa_enabled'):
            st.success("✅ 2FA is enabled")
            st.write("To disable 2FA, enter your current 2FA code:")
            totp_code = st.text_input("2FA Code", key="disable_2fa_code")
            if st.button("Disable 2FA"):
                result, status = api_post("/api/admin/auth/2fa/disable", {"totp_code": totp_code})
                if status == 200:
                    st.success("2FA disabled")
                    st.rerun()
                else:
                    st.error(result.get("detail", "Failed to disable 2FA"))
        else:
            st.warning("⚠️ 2FA is not enabled")
            if st.button("Enable 2FA"):
                pwd = st.text_input("Enter your password to enable 2FA", type="password", key="enable_2fa_pwd")
                if pwd:
                    result, status = api_post("/api/admin/auth/2fa/enable", {"password": pwd})
                    if status == 200:
                        st.info("Scan this QR code with your authenticator app:")
                        if result.get("qr_code"):
                            st.image(result["qr_code"])
                        st.code(result.get("secret", ""))

                        verify_code = st.text_input("Enter code from app to verify")
                        if st.button("Verify & Enable"):
                            verify_result, verify_status = api_post("/api/admin/auth/2fa/verify", {"totp_code": verify_code})
                            if verify_status == 200:
                                st.success("2FA enabled successfully!")
                                st.rerun()
                            else:
                                st.error("Invalid code")

# ============================================
# CAROUSEL MANAGER PAGE
# ============================================

CAROUSEL_DATA_FILE = os.path.join(
    os.path.dirname(__file__), "backend", "data", "carousel_slides.json"
)
CAROUSEL_IMAGES_DIR = os.path.join(
    os.path.dirname(__file__), "backend", "data", "carousel_images"
)

GRADIENT_PRESETS = {
    "🌿 AgriGreen":    "linear-gradient(135deg, #1b5e20 0%, #2e7d32 55%, #388e3c 100%)",
    "🌧️ SkyBlue":     "linear-gradient(135deg, #0d47a1 0%, #1565c0 55%, #1976d2 100%)",
    "🔴 AlertRed":     "linear-gradient(135deg, #b71c1c 0%, #c62828 55%, #d32f2f 100%)",
    "🟠 MarketOrange": "linear-gradient(135deg, #e65100 0%, #ef6c00 55%, #f57c00 100%)",
    "🟣 ProgramPurple":"linear-gradient(135deg, #4a148c 0%, #6a1b9a 55%, #7b1fa2 100%)",
    "🔵 OceanTeal":    "linear-gradient(135deg, #004d40 0%, #00695c 55%, #00796b 100%)",
    "⚫ SlateNight":   "linear-gradient(135deg, #212121 0%, #37474f 55%, #455a64 100%)",
    "✏️ Custom":       "__custom__",
}


def _load_carousel_data():
    """Return (slides_list, global_duration_ms)."""
    try:
        if os.path.exists(CAROUSEL_DATA_FILE):
            with open(CAROUSEL_DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict):
                return data.get("slides", []), data.get("slide_duration_ms", 4000)
            return data, 4000        # legacy plain-list format
    except Exception:
        pass
    return [], 4000


def _save_carousel_data(slides, duration_ms):
    """Save wrapper object {slide_duration_ms, slides} to JSON."""
    os.makedirs(os.path.dirname(CAROUSEL_DATA_FILE), exist_ok=True)
    with open(CAROUSEL_DATA_FILE, "w", encoding="utf-8") as f:
        json.dump({"slide_duration_ms": int(duration_ms), "slides": slides},
                  f, indent=2, ensure_ascii=False)


def _save_uploaded_image(uploaded_file, slide_id: str) -> str:
    """
    Save an uploaded image to backend/data/carousel_images/<slide_id>.<ext>
    and return a data-URI string so the iframe can display it without a server.
    """
    import base64
    os.makedirs(CAROUSEL_IMAGES_DIR, exist_ok=True)
    ext  = uploaded_file.name.rsplit(".", 1)[-1].lower()
    path = os.path.join(CAROUSEL_IMAGES_DIR, f"{slide_id}.{ext}")
    data = uploaded_file.read()
    with open(path, "wb") as f:
        f.write(data)
    mime = {"jpg": "image/jpeg", "jpeg": "image/jpeg",
            "png": "image/png", "gif": "image/gif",
            "webp": "image/webp"}.get(ext, "image/png")
    b64  = base64.b64encode(data).decode()
    return f"data:{mime};base64,{b64}"


def _slide_preview(slide):
    gradient    = slide.get("bg_gradient", "linear-gradient(135deg,#1b5e20,#2e7d32)")
    badge       = slide.get("badge", "")
    badge_color = slide.get("badge_color", "#66bb6a")
    title       = slide.get("title", "")
    subtitle    = slide.get("subtitle", "")
    icon        = slide.get("icon", "🌾")
    image_url   = slide.get("image_url", "")

    badge_html = (
        f'<span style="display:inline-block;padding:3px 12px;border-radius:30px;'
        f'font-size:0.65rem;font-weight:800;letter-spacing:1.5px;text-transform:uppercase;'
        f'background:{badge_color}30;border:1px solid {badge_color};color:{badge_color};'
        f'margin-bottom:8px;">{badge}</span>'
    ) if badge else ""

    right_html = (
        f'<img src="{image_url}" style="height:80px;border-radius:10px;'
        f'object-fit:cover;border:2px solid rgba(255,255,255,0.25);'
        f'box-shadow:0 4px 12px rgba(0,0,0,0.35);">'
        if image_url else
        f'<span style="font-size:2.8rem;filter:drop-shadow(0 3px 8px rgba(0,0,0,0.3));">{icon}</span>'
    )

    return f"""
    <div style="background:{gradient};border-radius:14px;
                padding:1.1rem 1.6rem 1.3rem 1.6rem;
                display:flex;align-items:center;justify-content:space-between;
                gap:1.2rem;min-height:100px;margin-bottom:0.6rem;
                box-shadow:0 8px 24px rgba(0,0,0,0.4);
                position:relative;overflow:hidden;">
      <div style="position:absolute;inset:0;
                  background:linear-gradient(180deg,rgba(255,255,255,0.07) 0%,transparent 55%);
                  pointer-events:none;"></div>
      <div style="flex:1;min-width:0;">
        {badge_html}
        <div style="color:#fff;font-size:1.35rem;font-weight:900;
                    text-shadow:0 2px 8px rgba(0,0,0,0.45);
                    white-space:nowrap;overflow:hidden;text-overflow:ellipsis;
                    letter-spacing:-0.2px;">{title}</div>
        <div style="color:rgba(255,255,255,0.88);font-size:0.88rem;
                    white-space:nowrap;overflow:hidden;text-overflow:ellipsis;
                    margin-top:3px;">{subtitle}</div>
      </div>
      <div style="flex-shrink:0;">{right_html}</div>
    </div>"""


def carousel_manager_page():
    st.markdown("## 🎠 Carousel Header Manager")
    st.markdown(
        "Manage the rotating header shown on the AgriTech dashboard. "
        "All changes take effect immediately — no restart needed."
    )

    slides, global_dur = _load_carousel_data()

    # ── Global Settings bar ──────────────────────────────────────────
    st.markdown("---")
    st.markdown("### ⚙️ Global Settings")
    g1, g2, g3 = st.columns([2, 1, 1])
    with g1:
        new_dur = st.slider(
            "⏱️ Auto-slide duration (seconds)",
            min_value=1, max_value=30,
            value=int(global_dur // 1000),
            step=1,
            help="How many seconds each slide is shown before auto-advancing."
        )
    with g2:
        st.metric("Total slides", len(slides))
    with g3:
        active_count = sum(1 for s in slides if s.get("is_active", True))
        st.metric("Active slides", active_count)

    if st.button("💾 Save Duration Setting", type="primary"):
        _save_carousel_data(slides, new_dur * 1000)
        st.success(f"✅ Slide duration set to {new_dur} seconds!")
        st.rerun()

    st.markdown("---")

    # ── Tabs ────────────────────────────────────────────────────────
    tab_list, tab_add = st.tabs(["📋 Manage Slides", "➕ Add New Slide"])

    # ── Tab 1: List + Edit + Delete ─────────────────────────────────
    with tab_list:
        if not slides:
            st.info("No slides yet. Use the **➕ Add New Slide** tab to create the first one.")
        else:
            for idx, slide in enumerate(slides):
                is_active   = slide.get("is_active", True)
                order       = slide.get("order", idx + 1)
                status_icon = "🟢" if is_active else "🔴"

                with st.expander(
                    f"{status_icon} #{order} — {slide.get('title', 'Untitled')}",
                    expanded=False
                ):
                    # Live mini-preview
                    st.markdown(_slide_preview(slide), unsafe_allow_html=True)

                    with st.form(f"edit_slide_{slide['id']}_{idx}"):
                        c1, c2 = st.columns(2)
                        with c1:
                            new_title  = st.text_input("Title", value=slide.get("title",""), key=f"t_{idx}")
                            new_badge  = st.text_input("Badge label", value=slide.get("badge",""), key=f"b_{idx}")
                            new_icon   = st.text_input("Icon (emoji — used when no image)", value=slide.get("icon","🌾"), key=f"i_{idx}")
                            new_order  = st.number_input("Display order", min_value=1, max_value=99,
                                                         value=int(order), key=f"o_{idx}")
                        with c2:
                            new_subtitle   = st.text_area("Subtitle", value=slide.get("subtitle",""),
                                                          height=80, key=f"s_{idx}")
                            new_badge_color= st.color_picker("Badge colour",
                                                             value=slide.get("badge_color","#66bb6a"),
                                                             key=f"bc_{idx}")
                            new_active = st.checkbox("Active", value=is_active, key=f"a_{idx}")

                        # gradient
                        cur_grad   = slide.get("bg_gradient", GRADIENT_PRESETS["🌿 AgriGreen"])
                        pkeys      = list(GRADIENT_PRESETS.keys())
                        matched    = next((k for k,v in GRADIENT_PRESETS.items() if v==cur_grad), "✏️ Custom")
                        chosen     = st.selectbox("Background gradient", pkeys,
                                                  index=pkeys.index(matched), key=f"gp_{idx}")
                        new_grad   = (st.text_input("Custom CSS gradient", value=cur_grad, key=f"cg_{idx}")
                                      if GRADIENT_PRESETS[chosen]=="__custom__"
                                      else GRADIENT_PRESETS[chosen])

                        # ── Image upload ──
                        st.markdown("**🖼️ Slide Image** *(replaces the emoji icon when set)*")
                        cur_img = slide.get("image_url", "")
                        if cur_img:
                            st.markdown(
                                f'<img src="{cur_img}" style="height:64px;border-radius:8px;'
                                f'object-fit:cover;margin-bottom:6px;">',
                                unsafe_allow_html=True
                            )
                            remove_img = st.checkbox("🗑️ Remove current image", key=f"ri_{idx}")
                        else:
                            remove_img = False

                        uploaded = st.file_uploader(
                            "Upload new image (JPG / PNG / WEBP, max 2 MB)",
                            type=["jpg","jpeg","png","gif","webp"],
                            key=f"up_{idx}"
                        )

                        col_sv, col_dl = st.columns([3,1])
                        with col_sv:
                            if st.form_submit_button("💾 Save Changes", type="primary",
                                                     use_container_width=True):
                                # resolve image
                                if uploaded:
                                    new_img = _save_uploaded_image(uploaded, slide["id"])
                                elif remove_img:
                                    new_img = ""
                                else:
                                    new_img = cur_img

                                slides[idx].update({
                                    "title":       new_title,
                                    "subtitle":    new_subtitle,
                                    "badge":       new_badge,
                                    "badge_color": new_badge_color,
                                    "icon":        new_icon,
                                    "bg_gradient": new_grad,
                                    "image_url":   new_img,
                                    "is_active":   new_active,
                                    "order":       int(new_order),
                                })
                                _save_carousel_data(slides, global_dur)
                                st.success("✅ Slide updated!")
                                st.rerun()
                        with col_dl:
                            if st.form_submit_button("🗑️ Delete", use_container_width=True):
                                slides.pop(idx)
                                _save_carousel_data(slides, global_dur)
                                st.warning("Slide deleted.")
                                st.rerun()

        if slides:
            st.markdown("---")
            if st.button("🔃 Re-sort slides by order number", use_container_width=True):
                slides.sort(key=lambda x: x.get("order", 99))
                _save_carousel_data(slides, global_dur)
                st.success("Slides re-sorted!")
                st.rerun()

    # ── Tab 2: Add new slide ─────────────────────────────────────────
    with tab_add:
        st.markdown("### 🆕 New Carousel Slide")

        with st.form("add_slide_form", clear_on_submit=True):
            c1, c2 = st.columns(2)
            with c1:
                a_title  = st.text_input("Title *", placeholder="e.g. 🌾 Planting Season Open")
                a_badge  = st.text_input("Badge label", placeholder="e.g. ALERT")
                a_icon   = st.text_input("Icon (emoji)", value="🌾")
                a_order  = st.number_input("Display order", min_value=1, max_value=99,
                                           value=len(slides)+1)
            with c2:
                a_subtitle    = st.text_area("Subtitle", height=80,
                                             placeholder="Short description below the title")
                a_badge_color = st.color_picker("Badge colour", value="#66bb6a")
                a_active      = st.checkbox("Active immediately", value=True)

            pkeys    = list(GRADIENT_PRESETS.keys())
            a_preset = st.selectbox("Background gradient", pkeys, index=0)
            a_grad   = (st.text_input("Custom CSS gradient",
                                      placeholder="linear-gradient(135deg, #1b5e20, #2e7d32)")
                        if GRADIENT_PRESETS[a_preset]=="__custom__"
                        else GRADIENT_PRESETS[a_preset])

            # image upload on creation
            st.markdown("**🖼️ Slide Image** *(optional — leave blank to use emoji icon)*")
            a_upload = st.file_uploader(
                "Upload image (JPG / PNG / WEBP, max 2 MB)",
                type=["jpg","jpeg","png","gif","webp"],
                key="add_img"
            )

            if st.form_submit_button("➕ Add Slide", type="primary", use_container_width=True):
                if not a_title.strip():
                    st.error("Title is required.")
                else:
                    new_id  = f"slide_{uuid.uuid4().hex[:8]}"
                    new_img = _save_uploaded_image(a_upload, new_id) if a_upload else ""
                    new_slide = {
                        "id":          new_id,
                        "title":       a_title.strip(),
                        "subtitle":    a_subtitle.strip(),
                        "badge":       a_badge.strip(),
                        "badge_color": a_badge_color,
                        "bg_gradient": a_grad,
                        "icon":        a_icon.strip() or "🌾",
                        "image_url":   new_img,
                        "is_active":   a_active,
                        "order":       int(a_order),
                    }
                    slides.append(new_slide)
                    _save_carousel_data(slides, global_dur)
                    st.success(f"✅ Slide '{a_title}' added!")
                    st.rerun()

        st.markdown("---")
        st.markdown("#### 🎨 Gradient Presets Preview")
        for name, grad in GRADIENT_PRESETS.items():
            if grad == "__custom__":
                continue
            st.markdown(
                f'<div style="background:{grad};border-radius:10px;padding:0.6rem 1.2rem;'
                f'color:#fff;font-weight:700;margin-bottom:7px;'
                f'box-shadow:0 3px 10px rgba(0,0,0,0.25);">{name}</div>',
                unsafe_allow_html=True
            )



# ============================================
# ACCESS CONTROL PAGE
# ============================================

def access_control_page():
    st.markdown("## 🔐 Access Control")
    st.markdown(
        "Control how many free AI prompts a guest can use before being asked to sign in, "
        "and view registered user statistics."
    )

    GUEST_API = f"{API_BASE_URL}/api/guest"

    # ── fetch current config & stats ──────────────────────────────────────
    try:
        cfg_r   = requests.get(f"{GUEST_API}/admin/config",   timeout=4)
        stats_r = requests.get(f"{GUEST_API}/admin/stats",    timeout=4)
        current_limit = cfg_r.json().get("free_prompts", 2)   if cfg_r.ok   else 2
        stats         = stats_r.json()                         if stats_r.ok else {}
    except Exception:
        current_limit = 2
        stats         = {}

    # ── Stats row ──────────────────────────────────────────────────────────
    st.markdown("### 📊 Guest & User Stats")
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Guest Sessions",    stats.get("total",            "—"))
    c2.metric("Registered Users",  stats.get("registered_users", "—"))
    c3.metric("Converted",         stats.get("converted",        "—"))
    c4.metric("Hit Prompt Limit",  stats.get("blocked_today",    "—"))
    c5.metric("Avg Prompts/Visit", stats.get("avg_prompts",      "—"))

    st.divider()

    # ── Free prompt limit ──────────────────────────────────────────────────
    st.markdown("### 🎯 Guest Free Prompt Limit")
    st.caption(
        "Number of AI requests a visitor can make before the login wall appears. "
        "**0** = login required immediately. Recommended: **2 – 5**."
    )

    col_sl, col_cur, col_save = st.columns([4, 1, 1])
    with col_sl:
        new_limit = st.slider(
            "Free prompts before sign-in required",
            min_value=0, max_value=20,
            value=int(current_limit),
            step=1,
            label_visibility="collapsed",
        )
    with col_cur:
        st.metric("Current", current_limit)
    with col_save:
        st.write("")   # vertical align
        st.write("")
        if st.button("💾 Save", use_container_width=True, type="primary"):
            try:
                r = requests.put(
                    f"{GUEST_API}/admin/config",
                    json={"free_prompts": new_limit},
                    timeout=4,
                )
                if r.ok:
                    st.success(f"✅ Limit updated to **{new_limit}** prompt{'s' if new_limit!=1 else ''}!")
                    st.rerun()
                else:
                    st.error(f"API error: {r.text}")
            except Exception as e:
                st.error(f"Connection error: {e}")

    # preview what the user sees
    remaining = new_limit
    pct       = 0
    color     = "#66bb6a"
    st.markdown(
        f'<div style="background:#0d1b12;border:1px solid {color}50;border-radius:10px;'
        f'padding:.5rem 1rem;display:flex;align-items:center;gap:1rem;margin-top:.5rem;max-width:500px;">'
        f'<span style="color:{color};font-weight:700;">🔓 {remaining} free AI prompt'
        f'{"s" if remaining!=1 else ""} remaining</span>'
        f'<div style="flex:1;background:#1a2a1a;border-radius:4px;height:5px;">'
        f'<div style="background:{color};width:{pct}%;height:5px;border-radius:4px;"></div>'
        f'</div></div>'
        f'<small style="color:#667;margin-left:.4rem;">↑ Preview of what guests see</small>',
        unsafe_allow_html=True,
    )

    st.divider()

    # ── Sign-in options info ───────────────────────────────────────────────
    st.markdown("### 🔑 Sign-In Methods")
    st.caption("Currently active authentication methods on the main app.")

    col_a, col_b = st.columns(2)

    with col_a:
        st.markdown("""
        <div style="background:#1a301e;border:1px solid #2e7d3250;border-radius:14px;
                    padding:1.2rem 1.4rem;margin-bottom:.6rem;">
            <div style="font-size:1.5rem">📧</div>
            <div style="color:#fff;font-weight:800;margin:.3rem 0 .2rem;">Email & Password</div>
            <div style="color:#66bb6a;font-size:.85rem;font-weight:700;">✅ ACTIVE</div>
            <div style="color:#a5d6a7;font-size:.82rem;margin-top:.4rem;">
                Users register with name, email & password.<br>
                Accounts stored in <code>backend/data/app_users.json</code>.
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col_b:
        st.markdown("""
        <div style="background:#1a1a2e;border:1px solid #555;border-radius:14px;
                    padding:1.2rem 1.4rem;margin-bottom:.6rem;opacity:.7;">
            <div style="font-size:1.5rem">🔑</div>
            <div style="color:#aaa;font-weight:800;margin:.3rem 0 .2rem;">Google / GitHub OAuth</div>
            <div style="color:#ffa726;font-size:.85rem;font-weight:700;">⏸ NOT CONFIGURED</div>
            <div style="color:#888;font-size:.82rem;margin-top:.4rem;">
                Requires API credentials from Google Cloud or GitHub.<br>
                Contact your developer to enable OAuth providers.
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    # ── Registered users table ─────────────────────────────────────────────
    st.markdown("### 👥 Registered App Users")

    import os, json as _json
    users_file = os.path.join(os.path.dirname(__file__), "backend", "data", "app_users.json")
    if os.path.exists(users_file):
        try:
            with open(users_file, "r", encoding="utf-8") as f:
                users_data = _json.load(f)
            if users_data:
                rows = []
                for email, u in users_data.items():
                    rows.append({
                        "Name":       u.get("name", "—"),
                        "Email":      email,
                        "Registered": u.get("created_at", "—")[:10],
                        "Last Login":  u.get("last_login", "Never") or "Never",
                    })
                import pandas as _pd
                st.dataframe(_pd.DataFrame(rows), use_container_width=True)
                st.caption(f"Total: **{len(rows)}** registered users")
            else:
                st.info("No registered users yet.")
        except Exception as e:
            st.error(f"Could not load users: {e}")
    else:
        st.info("No registered users yet — the users file will be created when the first person signs up.")

    st.divider()

    # ── How it works ──────────────────────────────────────────────────────
    with st.expander("ℹ️ How the guest → login flow works"):
        st.markdown(f"""
**Flow:**
1. Visitor opens the app → gets **{current_limit} free AI prompt{"s" if current_limit!=1 else ""}**
2. After limit → login wall appears with Sign In / Register options
3. User registers (name + email + password) or signs in → **unlimited access**
4. Session marked as "converted" — prompt counter resets

**Files used:**
- `backend/data/guest_sessions.json` — tracks each browser session & prompt count
- `backend/data/app_users.json` — stores registered user accounts (hashed passwords)
- `backend/data/guest_config.json` — stores the free prompt limit you set above

**To change the limit:** Use the slider above and click 💾 Save — takes effect immediately for new visitors.
        """)


# ============================================
# SECURITY AUDIT PAGE
# ============================================
def security_audit_page():
    st.markdown("## 🛡️ Security Audit Log")
    st.markdown("Real-time visibility into every login, logout, registration, Google OAuth event and suspicious probe across **admin and frontend users**.")

    # ── Summary row ──────────────────────────────────────────────────────────
    summary = api_get("/api/admin/analytics/security-summary?days=7")
    if summary:
        c1, c2, c3, c4, c5, c6 = st.columns(6)
        c1.metric("✅ Logins (7d)",      summary.get("total_logins", 0))
        c2.metric("❌ Failed (7d)",      summary.get("failed_logins", 0))
        c3.metric("🚨 Suspicious (7d)",  summary.get("suspicious_hits", 0))
        c4.metric("📝 Registrations",    summary.get("registrations", 0))
        c5.metric("🔑 OAuth Logins",     summary.get("oauth_logins", 0))
        c6.metric("🔒 Locked Accounts",  summary.get("locked_users", 0) + summary.get("locked_admins", 0))
        st.markdown("---")

    # ── Filters ───────────────────────────────────────────────────────────────
    with st.expander("🔎 Filters", expanded=True):
        fc1, fc2, fc3, fc4, fc5 = st.columns(5)
        with fc1:
            days = st.selectbox("Period", [1, 7, 14, 30, 90], index=1, key="sa_days")
        with fc2:
            user_type = st.selectbox("User Type", ["All", "admin", "frontend", "guest"], key="sa_utype")
        with fc3:
            event_type = st.selectbox("Event", ["All", "login", "logout", "register", "oauth", "suspicious", "admin_action"], key="sa_etype")
        with fc4:
            susp_filter = st.selectbox("Suspicious", ["All", "Yes", "No"], key="sa_susp")
        with fc5:
            ip_filter = st.text_input("IP Address", placeholder="e.g. 192.168.1.1", key="sa_ip")

    # Build query string
    params = [f"days={days}"]
    if user_type  != "All": params.append(f"user_type={user_type}")
    if event_type != "All": params.append(f"event_type={event_type}")
    if susp_filter == "Yes": params.append("is_suspicious=true")
    elif susp_filter == "No": params.append("is_suspicious=false")
    if ip_filter: params.append(f"ip_address={ip_filter}")
    qs = "&".join(params)

    logs = api_get(f"/api/admin/analytics/security-audit-logs?{qs}")

    if logs:
        import pandas as _pd

        df = _pd.DataFrame(logs)
        if not df.empty:
            # Format columns
            df["timestamp"]        = _pd.to_datetime(df["timestamp"]).dt.strftime("%Y-%m-%d %H:%M:%S")
            df["is_suspicious"]    = df["is_suspicious"].apply(lambda x: "🚨 YES" if x else "✅ no")
            df["user_agent_short"] = df["user_agent"].apply(
                lambda ua: (ua[:60] + "…") if ua and len(ua) > 60 else (ua or "—")
            )

            display_cols = ["timestamp", "user_type", "username_or_email", "action",
                            "event_type", "ip_address", "user_agent_short", "is_suspicious"]
            existing = [c for c in display_cols if c in df.columns]

            st.dataframe(
                df[existing].rename(columns={
                    "timestamp":          "Time (UTC)",
                    "user_type":          "Type",
                    "username_or_email":  "User",
                    "action":             "Action",
                    "event_type":         "Event",
                    "ip_address":         "IP",
                    "user_agent_short":   "User Agent",
                    "is_suspicious":      "Suspicious",
                }),
                use_container_width=True,
                height=500,
            )
            st.caption(f"Showing **{len(df)}** events | Period: last {days} day(s)")

            # ── CSV Export ────────────────────────────────────────────────────
            st.markdown("---")
            col1, col2 = st.columns(2)
            with col1:
                csv_url = f"/api/admin/analytics/export/security-audit-logs?days={days}"
                if susp_filter == "Yes":
                    csv_url += "&is_suspicious=true"
                elif susp_filter == "No":
                    csv_url += "&is_suspicious=false"

                try:
                    import requests as _req
                    csv_resp = _req.get(
                        f"{API_BASE_URL}{csv_url}",
                        headers=get_headers(),
                        timeout=30,
                    )
                    if csv_resp.status_code == 200:
                        st.download_button(
                            "⬇️ Export as CSV",
                            data=csv_resp.content,
                            file_name=f"security_audit_{days}d.csv",
                            mime="text/csv",
                        )
                    else:
                        st.warning("CSV export not available")
                except Exception:
                    st.warning("CSV export: backend not reachable")

            with col2:
                suspicious_count = df[df["is_suspicious"] == "🚨 YES"].shape[0] if "is_suspicious" in df.columns else 0
                if suspicious_count > 0:
                    st.error(f"⚠️ {suspicious_count} suspicious event(s) in this view — review immediately!")
        else:
            st.info("No security events found for the selected filters.")
    else:
        st.info("No security events recorded yet, or the backend is not running.")

    # ── Suspicious UA explanation ─────────────────────────────────────────────
    with st.expander("ℹ️ What is flagged as Suspicious?"):
        st.markdown("""
The system automatically flags any request to **sensitive endpoints** (login, register, admin auth, OAuth)
coming from non-browser user-agents:

| User-Agent Pattern | Reason |
|---|---|
| `curl/...` | Command-line tool |
| `python-requests` | Automated Python script |
| `PostmanRuntime` | Postman API testing |
| `insomnia` | Insomnia REST client |
| `wget/...` | Command-line downloader |
| `httpie/...` | HTTPie CLI |
| `Go-http-client` | Go automated client |
| `okhttp` | Android/Java HTTP library |

> **Note:** Normal browsers (Chrome, Firefox, Edge, Safari) are never flagged.
> DevTools Network tab makes requests with the *same* browser user-agent, so they appear as regular traffic.
> You can detect specific DevTools abuse patterns by reviewing the **IP + timing** columns.
        """)


# ============================================
# MAIN APP
# ============================================
def main():
    init_session_state()
    apply_admin_theme()

    if not st.session_state.authenticated:
        login_page()
    else:
        # Validate token against backend before rendering any admin page.
        # This is the guard that prevents the redirect loop:
        # if token is missing or rejected, go back to login.
        if not validate_session():
            st.warning("⚠️ Session invalid or expired. Please log in again.")
            login_page()
            return

        # Sidebar navigation
        with st.sidebar:
            st.markdown(f"""
            <div style="text-align: center; padding: 1rem;">
                <h2>⚙️ Admin Panel</h2>
                <p>Welcome, {st.session_state.admin_info.get('username', 'Admin')}</p>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("---")

            page = st.radio("Navigation", [
                "📊 Dashboard",
                "👥 Users",
                "📝 Content",
                "📈 Market Prices",
                "📢 Notifications",
                "🎠 Carousel",
                "🔐 Access Control",
                "🛡️ Security Audit",
                "📊 Reports",
                "⚙️ Settings"
            ])

            st.markdown("---")

            if st.button("🚪 Logout", use_container_width=True):
                api_post("/api/admin/auth/logout", {})
                st.session_state.authenticated = False
                st.session_state.access_token = None
                st.session_state.admin_info = None
                st.session_state.token_validated = False
                st.rerun()

        # Page routing
        if page == "📊 Dashboard":
            dashboard_page()
        elif page == "👥 Users":
            users_page()
        elif page == "📝 Content":
            content_page()
        elif page == "📈 Market Prices":
            market_page()
        elif page == "📢 Notifications":
            notifications_page()
        elif page == "🎠 Carousel":
            carousel_manager_page()
        elif page == "🔐 Access Control":
            access_control_page()
        elif page == "🛡️ Security Audit":
            security_audit_page()
        elif page == "📊 Reports":
            reports_page()
        elif page == "⚙️ Settings":
            settings_page()

if __name__ == "__main__":
    main()

