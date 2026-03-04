# app_transformed.py
# COMPLETELY REDESIGNED UI - Same Functions, New Appearance
# Agricultural Intelligence Platform (Rebranded from Kakumbi)

import streamlit as st
import streamlit.components.v1 as components
import requests
import pandas as pd
from io import BytesIO
import json
import os
import secrets as _secrets

# ── Guest state keys initialised BEFORE any widget renders ───────────────────
def _init_guest_state():
    defaults = {
        "guest_token":     _secrets.token_hex(32),
        "guest_used":      0,
        "guest_limit":     2,
        "guest_synced":    False,
        "user_logged_in":  False,
        "user_name":       "",
        "user_email":      "",
        "auth_token":      None,
        "show_login_wall": False,
        "show_register":   False,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

_init_guest_state()


# ============================================
# NEW THEME: AGRICULTURE PREMIUM GREEN
# ============================================
def apply_custom_theme():
    # -------------------------------------------------
    # COLOUR TOKEN SYSTEM
    # --primary:       #1b5e20   Deep Farm Green
    # --primary-mid:   #2e7d32   Core Green
    # --primary-hover: #388e3c   Hover / Active Green
    # --accent:        #66bb6a   Light Leaf Accent
    # --bg-base:       #0c1a0f   Deep Forest Base
    # --bg-mid:        #112716   Mid Forest
    # --bg-top:        #0f2112   Top Forest
    # --surface:       #1a301e   Card / Panel Surface
    # --surface-mid:   #223d28   Elevated Surface
    # --border:        rgba(46,125,50,0.35)
    # --text-primary:  #e8f5e9
    # --text-secondary:#c8e6c9
    # --text-muted:    #a5d6a7
    # -------------------------------------------------
    st.markdown("""
    <style>
    /* COMPLETE VISUAL OVERHAUL — AGRICULTURE PREMIUM */

    /* Main Background - Deep Forest Gradient */
    .stApp {
        background: linear-gradient(135deg, #0c1a0f 0%, #112716 50%, #0f2112 100%) !important;
    }

    /* Hide default Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    /* ======== CAROUSEL HEADER — page-level fixes only ======== */

    /* Hide Streamlit's own top toolbar so carousel sits flush at top */
    .stApp > header { display: none !important; }

    /* Zero out the default block-container top padding */
    .block-container {
        padding-top: 0.5rem !important;
        margin-top: 0 !important;
    }

    /* Remove the extra gap Streamlit injects before the first element */
    .element-container:first-child { margin-top: 0 !important; }

    /* Strip border/margin from the components.html iframe wrapper */
    div[data-testid="stCustomComponentV1"] {
        margin-top: 0 !important;
        margin-bottom: 1rem !important;
        padding: 0 !important;
    }
    div[data-testid="stCustomComponentV1"] iframe {
        display: block !important;
        border: none !important;
    }

    /* Sidebar Styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a301e 0%, #223d28 100%) !important;
        border-right: 3px solid #2e7d32 !important;
    }

    [data-testid="stSidebar"] .stMarkdown {
        color: #e8f5e9 !important;
    }

    /* Cards - Glassmorphism Style */
    .glass-card {
        background: rgba(255, 255, 255, 0.04) !important;
        backdrop-filter: blur(20px) !important;
        border: 1px solid rgba(46, 125, 50, 0.25) !important;
        border-radius: 16px !important;
        padding: 1.5rem !important;
        margin: 1rem 0 !important;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.35) !important;
    }

    /* Tabs - Pill Style */
    .stTabs [data-baseweb="tab-list"] {
        background: rgba(26, 48, 30, 0.85) !important;
        border-radius: 50px !important;
        padding: 8px !important;
        gap: 8px !important;
        border: 1px solid rgba(46, 125, 50, 0.35) !important;
    }

    .stTabs [data-baseweb="tab"] {
        background: transparent !important;
        border-radius: 40px !important;
        color: #a5d6a7 !important;
        font-weight: 600 !important;
        padding: 12px 24px !important;
        transition: color 0.2s ease !important;
    }

    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #1b5e20, #2e7d32) !important;
        color: white !important;
        box-shadow: 0 4px 15px rgba(46, 125, 50, 0.45) !important;
    }

    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #1b5e20 0%, #2e7d32 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.75rem 2rem !important;
        font-weight: 700 !important;
        text-transform: uppercase !important;
        letter-spacing: 1px !important;
        box-shadow: 0 4px 20px rgba(27, 94, 32, 0.4) !important;
        transition: all 0.2s ease !important;
    }

    .stButton > button:hover {
        background: linear-gradient(135deg, #2e7d32 0%, #388e3c 100%) !important;
        transform: translateY(-3px) !important;
        box-shadow: 0 8px 30px rgba(56, 142, 60, 0.55) !important;
    }

    /* Input Fields - Black background */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stSelectbox > div > div > div {
        background: #000000 !important;
        border: 2px solid rgba(46, 125, 50, 0.35) !important;
        border-radius: 12px !important;
        color: #e8f5e9 !important;
    }

    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus {
        border-color: #2e7d32 !important;
        box-shadow: 0 0 0 3px rgba(46, 125, 50, 0.2) !important;
    }

    /* ── DROPDOWN POPUP ── deep forest black-green ── */

    /* Outer popover shell */
    [data-baseweb="popover"],
    [data-baseweb="popover"] > div,
    [data-baseweb="popover"] > div > div {
        background: #0f1f14 !important;
        border: 1px solid rgba(46, 125, 50, 0.55) !important;
        border-radius: 12px !important;
        box-shadow: 0 12px 40px rgba(0, 0, 0, 0.7) !important;
    }

    /* Menu / list container */
    [data-baseweb="menu"],
    [data-baseweb="menu"] ul,
    [data-baseweb="menu"] li {
        background: #0f1f14 !important;
        border: none !important;
    }

    /* Individual option rows — default */
    [data-baseweb="option"] {
        background: #0f1f14 !important;
        color: #e8f5e9 !important;
        font-weight: 500 !important;
        transition: background 0.15s ease, color 0.15s ease !important;
    }

    /* Option — hover state */
    [data-baseweb="option"]:hover,
    [data-baseweb="option"][data-highlighted="true"] {
        background: #1b5e20 !important;
        color: #ffffff !important;
        cursor: pointer !important;
    }

    /* Option — selected / active state */
    [data-baseweb="option"][aria-selected="true"],
    [data-baseweb="select"] [aria-selected="true"],
    [data-baseweb="menu"]  [aria-selected="true"] {
        background: #2e7d32 !important;
        color: #ffffff !important;
        font-weight: 700 !important;
    }

    /* Kill any white that leaks through generic child divs inside popover */
    [data-baseweb="popover"] *,
    [data-baseweb="menu"] * {
        background-color: transparent;
    }

    /* Selectbox trigger box */
    .stSelectbox [data-baseweb="select"] > div:first-child,
    [data-baseweb="select"] > div {
        background: #000000 !important;
        border-color: #2e7d32 !important;
        color: #e8f5e9 !important;
    }

    /* Multiselect tag chips */
    [data-baseweb="tag"] {
        background: #1b5e20 !important;
        color: #ffffff !important;
        border-radius: 6px !important;
    }

    /* Metrics - Gradient Cards */
    [data-testid="stMetric"] {
        background: linear-gradient(135deg, rgba(27, 94, 32, 0.18), rgba(46, 125, 50, 0.18)) !important;
        border: 1px solid rgba(46, 125, 50, 0.35) !important;
        border-radius: 16px !important;
        padding: 1.25rem !important;
    }

    [data-testid="stMetricValue"] {
        color: #66bb6a !important;
        font-size: 2rem !important;
        font-weight: 800 !important;
    }

    [data-testid="stMetricLabel"] {
        color: #a5d6a7 !important;
        font-weight: 600 !important;
        text-transform: uppercase !important;
    }

    /* Expanders */
    .streamlit-expanderHeader {
        background: rgba(26, 48, 30, 0.65) !important;
        border: 1px solid rgba(46, 125, 50, 0.35) !important;
        border-radius: 12px !important;
        color: #e8f5e9 !important;
    }

    /* Typography */
    h1, h2, h3, h4, h5, h6 {
        color: #e8f5e9 !important;
        font-weight: 700 !important;
    }

    p, span, div, label {
        color: #c8e6c9 !important;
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
        background: #112716;
    }

    ::-webkit-scrollbar-thumb {
        background: linear-gradient(180deg, #1b5e20, #2e7d32);
        border-radius: 4px;
    }

    ::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(180deg, #2e7d32, #388e3c);
    }

    /* File Uploader */
    [data-testid="stFileUploader"] {
        background: rgba(26, 48, 30, 0.5) !important;
        border: 2px dashed rgba(46, 125, 50, 0.55) !important;
        border-radius: 16px !important;
    }

    hr {
        border: none !important;
        height: 2px !important;
        background: linear-gradient(90deg, transparent, rgba(46, 125, 50, 0.55), transparent) !important;
    }

    /* Radio buttons and checkboxes accent */
    [data-testid="stRadio"] label span,
    [data-testid="stCheckbox"] label span {
        accent-color: #2e7d32 !important;
    }

    /* Slider */
    [data-testid="stSlider"] [role="slider"] {
        background: #2e7d32 !important;
    }

    /* Progress bar */
    .stProgress > div > div > div {
        background: linear-gradient(90deg, #1b5e20, #66bb6a) !important;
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
# GUEST / AUTH HELPERS  (need BACKEND_URL)
# ============================================

def _sync_guest():
    """Sync prompt count & limit from backend once per browser session."""
    if st.session_state.guest_synced:
        return
    try:
        r = requests.post(
            f"{BACKEND_URL}/api/guest/session",
            headers={"x-session-token": st.session_state.guest_token},
            timeout=3,
        )
        if r.ok:
            d = r.json()
            st.session_state.guest_used  = d.get("prompt_count", 0)
            st.session_state.guest_limit = d.get("limit", 2)
            if d.get("converted"):
                st.session_state.user_logged_in = True
    except Exception:
        pass
    st.session_state.guest_synced = True


def _check_prompt() -> bool:
    """
    Call before every AI request.
    True  → request is allowed.
    False → login wall triggered (rerun required).
    """
    if st.session_state.user_logged_in:
        return True
    try:
        r = requests.post(
            f"{BACKEND_URL}/api/guest/prompt",
            headers={"x-session-token": st.session_state.guest_token},
            timeout=3,
        )
        if r.ok:
            d = r.json()
            st.session_state.guest_used  = d.get("used", st.session_state.guest_used + 1)
            st.session_state.guest_limit = d.get("limit", st.session_state.guest_limit)
            if d.get("blocked"):
                st.session_state.show_login_wall = True
                return False
    except Exception:
        st.session_state.guest_used += 1
        if st.session_state.guest_used > st.session_state.guest_limit:
            st.session_state.show_login_wall = True
            return False
    return True


def _do_convert():
    """Tell backend this guest session converted to a real user."""
    try:
        requests.post(
            f"{BACKEND_URL}/api/guest/convert",
            headers={"x-session-token": st.session_state.guest_token},
            timeout=3,
        )
    except Exception:
        pass


# ============================================
# PROMPT BADGE  (top of every page)
# ============================================

def render_prompt_badge():
    """Shows sign-in status or free-prompt counter below the carousel."""
    if st.session_state.user_logged_in:
        name = st.session_state.user_name or "Farmer"
        col_b, col_out = st.columns([5, 1])
        with col_b:
            st.markdown(
                f'<div style="background:linear-gradient(90deg,#1b5e20,#2e7d32);'
                f'border-radius:10px;padding:.5rem 1.2rem;margin-bottom:.4rem;'
                f'display:flex;align-items:center;justify-content:space-between;">'
                f'<span style="color:#fff;font-weight:700;">✅ Signed in as '
                f'<b>{name}</b> — Unlimited Access 🚀</span></div>',
                unsafe_allow_html=True,
            )
        with col_out:
            if st.button("Sign Out", key="top_signout", use_container_width=True):
                for k in ("user_logged_in","user_name","user_email","auth_token"):
                    st.session_state[k] = False if k == "user_logged_in" else ""
                st.session_state.guest_synced = False
                st.rerun()
        return

    used      = st.session_state.guest_used
    limit     = st.session_state.guest_limit
    remaining = max(0, limit - used)
    pct       = min(100, int(used / max(limit, 1) * 100))
    color     = "#66bb6a" if remaining > 0 else "#ef5350"
    msg       = (f"{remaining} free AI prompt{'s' if remaining != 1 else ''} remaining"
                 if remaining > 0 else "Free prompts used — sign in for unlimited access")

    col_b, col_btn = st.columns([5, 1])
    with col_b:
        st.markdown(
            f'<div style="background:#0d1b12;border:1px solid {color}50;'
            f'border-radius:10px;padding:.45rem 1rem;'
            f'display:flex;align-items:center;gap:1rem;margin-bottom:.4rem;">'
            f'<span style="color:{color};font-weight:700;font-size:.9rem;">🔓 {msg}</span>'
            f'<div style="flex:1;background:#1a2a1a;border-radius:4px;height:5px;">'
            f'<div style="background:{color};width:{pct}%;height:5px;border-radius:4px;"></div>'
            f'</div></div>',
            unsafe_allow_html=True,
        )
    with col_btn:
        if st.button("🔐 Sign In", use_container_width=True, key="badge_signin"):
            st.session_state.show_login_wall = True
            st.rerun()


# ============================================
# LOGIN WALL  (full-page overlay)
# ============================================

def render_login_wall():
    """Full-page login / register form shown when free prompts are exhausted."""
    st.markdown("""
    <style>
    /* Login wall card */
    .lw-card {
        background:linear-gradient(160deg,#0a150d 0%,#0d1b26 100%);
        border:1px solid #2e7d3270;border-radius:24px;
        padding:2.4rem 2.8rem 2rem;max-width:460px;margin:2rem auto 0;
        box-shadow:0 32px 80px rgba(0,0,0,.75);
    }
    .lw-title { color:#fff;font-size:1.6rem;font-weight:900;
                text-align:center;margin:.3rem 0 .5rem; }
    .lw-sub   { color:#a5d6a7;font-size:.93rem;text-align:center;
                line-height:1.55;margin-bottom:1.4rem; }
    .lw-or    { color:#667;font-size:.82rem;text-align:center;
                display:flex;align-items:center;gap:.7rem;margin:1rem 0; }
    .lw-or::before,.lw-or::after {
        content:'';flex:1;height:1px;background:#2a3a2a; }
    </style>
    """, unsafe_allow_html=True)

    showing_register = st.session_state.get("show_register", False)
    _, col, _ = st.columns([1, 3, 1])

    with col:
        st.markdown('<div class="lw-card">', unsafe_allow_html=True)

        # ── REGISTER ──────────────────────────────────────────────
        if showing_register:
            st.markdown('<div class="lw-title">🌱 Create Free Account</div>',
                        unsafe_allow_html=True)
            st.markdown('<div class="lw-sub">Free forever · No credit card needed</div>',
                        unsafe_allow_html=True)

            with st.form("reg_form"):
                r_name  = st.text_input("Full Name", placeholder="e.g. John Banda")
                r_email = st.text_input("Email", placeholder="you@example.com")
                r_pass  = st.text_input("Password (min 6 chars)", type="password")
                r_pass2 = st.text_input("Confirm Password", type="password")
                submitted = st.form_submit_button("🚀 Create Account", type="primary",
                                                  use_container_width=True)
                if submitted:
                    if not r_name or not r_email or not r_pass:
                        st.error("All fields are required.")
                    elif r_pass != r_pass2:
                        st.error("Passwords do not match.")
                    elif len(r_pass) < 6:
                        st.error("Password must be at least 6 characters.")
                    else:
                        try:
                            resp = requests.post(
                                f"{BACKEND_URL}/api/guest/register",
                                json={"name": r_name, "email": r_email,
                                      "password": r_pass},
                                timeout=5,
                            )
                            if resp.status_code == 200:
                                d = resp.json()
                                st.session_state.user_logged_in  = True
                                st.session_state.user_name       = d["user"]["name"]
                                st.session_state.user_email      = d["user"]["email"]
                                st.session_state.auth_token      = d["access_token"]
                                st.session_state.show_login_wall = False
                                st.session_state.show_register   = False
                                _do_convert()
                                st.success(f"Welcome, {r_name}! 🎉")
                                st.rerun()
                            elif resp.status_code == 409:
                                st.error("Email already registered — sign in instead.")
                            else:
                                st.error(resp.json().get("detail", "Registration failed."))
                        except Exception as e:
                            st.error(f"Connection error: {e}")

            st.markdown('<div class="lw-or">already have an account?</div>',
                        unsafe_allow_html=True)
            if st.button("← Sign In Instead", use_container_width=True, key="go_login"):
                st.session_state.show_register = False
                st.rerun()

        # ── LOGIN ──────────────────────────────────────────────────
        else:
            used  = st.session_state.guest_used
            limit = st.session_state.guest_limit
            if used > limit:
                st.markdown('<div class="lw-title">🔐 Free Previews Used</div>',
                            unsafe_allow_html=True)
                st.markdown(
                    f'<div class="lw-sub">You\'ve used your '
                    f'<b style="color:#66bb6a">{limit} free AI prompt'
                    f'{"s" if limit != 1 else ""}</b>.<br>'
                    f'Sign in for <b>unlimited</b> access — it\'s free.</div>',
                    unsafe_allow_html=True,
                )
            else:
                st.markdown('<div class="lw-title">👋 Sign In</div>',
                            unsafe_allow_html=True)
                st.markdown('<div class="lw-sub">Access all features with a free account.</div>',
                            unsafe_allow_html=True)

            with st.form("login_form_wall"):
                l_email = st.text_input("Email", placeholder="you@example.com")
                l_pass  = st.text_input("Password", type="password")
                submitted = st.form_submit_button("🔑 Sign In", type="primary",
                                                  use_container_width=True)
                if submitted:
                    if not l_email or not l_pass:
                        st.error("Please enter your email and password.")
                    else:
                        try:
                            resp = requests.post(
                                f"{BACKEND_URL}/api/guest/login",
                                json={"email": l_email, "password": l_pass},
                                timeout=5,
                            )
                            if resp.status_code == 200:
                                d = resp.json()
                                st.session_state.user_logged_in  = True
                                st.session_state.user_name       = d["user"]["name"]
                                st.session_state.user_email      = d["user"]["email"]
                                st.session_state.auth_token      = d["access_token"]
                                st.session_state.show_login_wall = False
                                _do_convert()
                                st.success(f"Welcome back, {d['user']['name']}! 🎉")
                                st.rerun()
                            else:
                                st.error("❌ Invalid email or password.")
                        except Exception as e:
                            st.error(f"Connection error: {e}")

            st.markdown('<div class="lw-or">don\'t have an account?</div>',
                        unsafe_allow_html=True)
            if st.button("🌱 Create Free Account", use_container_width=True,
                         key="go_register"):
                st.session_state.show_register = True
                st.rerun()

            st.markdown('<div class="lw-or">or</div>', unsafe_allow_html=True)
            if st.button("← Continue with Limited Access",
                         use_container_width=True, key="dismiss_wall"):
                st.session_state.show_login_wall = False
                st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)

# ============================================
# CAROUSEL HEADER SYSTEM
# ============================================

CAROUSEL_DATA_FILE = os.path.join(
    os.path.dirname(__file__), "backend", "data", "carousel_slides.json"
)

DEFAULT_SLIDES = [
    {
        "id": "slide_001",
        "title": "🚀 AgriTech Intelligence v2.0",
        "subtitle": "Smart Farming Solutions for Modern Agriculture",
        "badge": "LIVE",
        "badge_color": "#66bb6a",
        "bg_gradient": "linear-gradient(135deg, #1b5e20 0%, #2e7d32 55%, #388e3c 100%)",
        "icon": "🌾",
        "is_active": True,
        "order": 1,
    }
]


def load_carousel_slides():
    """Load slides from JSON file; fall back to defaults.
    Also reads global 'slide_duration_ms' key if present in the file root."""
    try:
        if os.path.exists(CAROUSEL_DATA_FILE):
            with open(CAROUSEL_DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)

            # Support both plain list and {"duration_ms":…, "slides":[…]} wrapper
            if isinstance(data, dict):
                slides   = data.get("slides", [])
                duration = data.get("slide_duration_ms", 4000)
            else:
                slides   = data
                duration = 4000

            active = [s for s in slides if s.get("is_active", True)]
            active.sort(key=lambda x: x.get("order", 99))
            return active if active else DEFAULT_SLIDES, duration
    except Exception:
        pass
    return DEFAULT_SLIDES, 4000


def render_carousel_header(slides, duration_ms: int = 4000):
    """
    Render a tall, styled, image-capable auto-advancing carousel header.
    Uses components.html() so <script> executes freely inside the iframe.
    """
    if not slides:
        slides = DEFAULT_SLIDES

    # ── parent-page CSS: remove gap around the iframe ──
    st.markdown("""
    <style>
    div[data-testid="stCustomComponentV1"] {
        margin-top: -1rem !important;
        margin-bottom: 0.8rem !important;
        padding: 0 !important;
    }
    div[data-testid="stCustomComponentV1"] iframe {
        display:block !important;
        border:none !important;
    }
    </style>
    """, unsafe_allow_html=True)

    # ── build each slide ──
    slides_html = ""
    for s in slides:
        gradient    = s.get("bg_gradient", "linear-gradient(135deg,#1b5e20,#2e7d32)")
        badge       = s.get("badge", "")
        badge_color = s.get("badge_color", "#66bb6a")
        title       = s.get("title", "AgriTech Intelligence")
        subtitle    = s.get("subtitle", "")
        icon        = s.get("icon", "🌾")
        image_url   = s.get("image_url", "")   # optional uploaded image

        badge_html = (
            f'<span class="cbadge" style="background:{badge_color}28;'
            f'border:1px solid {badge_color};color:{badge_color};">{badge}</span>'
        ) if badge else ""

        # right side: image takes priority over emoji icon
        right_html = (
            f'<img class="cimg" src="{image_url}" alt="slide image">'
            if image_url else
            f'<div class="cicon">{icon}</div>'
        )

        slides_html += f"""
        <div class="cslide" style="background:{gradient};">
            <div class="ccontent">
                {badge_html}
                <h1 class="ctitle">{title}</h1>
                <p class="csub">{subtitle}</p>
            </div>
            {right_html}
        </div>"""

    # ── dot indicators ──
    dots_html = "".join(
        f'<button class="cdot{" active" if i == 0 else ""}" '
        f'onclick="goTo({i})" aria-label="Slide {i+1}"></button>'
        for i in range(len(slides))
    )

    total = len(slides)
    dur_s = duration_ms / 1000

    full_html = f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8">
<style>
*{{margin:0;padding:0;box-sizing:border-box;}}
html,body{{overflow:hidden;background:transparent;}}

/* ── wrapper ── */
.cwrap{{
  position:relative;
  width:100%;
  overflow:hidden;
  border-radius:0 0 28px 28px;
  box-shadow:0 16px 60px rgba(0,0,0,0.6);
  font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;
}}

/* ── slide track ── */
.ctrack{{
  display:flex;
  transition:transform 0.65s cubic-bezier(.77,0,.18,1);
  will-change:transform;
}}

/* ── individual slide ── */
.cslide{{
  min-width:100%;
  min-height:170px;
  padding:1.6rem 2.6rem 3rem 2.6rem;
  display:flex;
  align-items:center;
  justify-content:space-between;
  gap:1.5rem;
  position:relative;
  overflow:hidden;
}}

/* subtle inner shine */
.cslide::before{{
  content:'';
  position:absolute;
  inset:0;
  background:linear-gradient(180deg,rgba(255,255,255,0.07) 0%,transparent 60%);
  pointer-events:none;
}}

/* ── left content ── */
.ccontent{{flex:1;min-width:0;}}

/* badge */
.cbadge{{
  display:inline-flex;
  align-items:center;
  gap:5px;
  padding:4px 14px;
  border-radius:30px;
  font-size:0.68rem;
  font-weight:800;
  letter-spacing:1.8px;
  text-transform:uppercase;
  margin-bottom:0.55rem;
  backdrop-filter:blur(8px);
}}

/* title */
.ctitle{{
  color:#fff;
  font-size:clamp(1.5rem,3.8vw,2.3rem);
  font-weight:900;
  line-height:1.18;
  text-shadow:0 3px 12px rgba(0,0,0,0.45);
  margin-bottom:0.4rem;
  white-space:nowrap;
  overflow:hidden;
  text-overflow:ellipsis;
  letter-spacing:-0.3px;
}}

/* subtitle */
.csub{{
  color:rgba(255,255,255,0.9);
  font-size:clamp(0.85rem,1.7vw,1.05rem);
  font-weight:400;
  white-space:nowrap;
  overflow:hidden;
  text-overflow:ellipsis;
  text-shadow:0 1px 4px rgba(0,0,0,0.3);
}}

/* ── right: emoji icon ── */
.cicon{{
  font-size:clamp(3rem,7vw,5rem);
  opacity:0.88;
  flex-shrink:0;
  user-select:none;
  filter:drop-shadow(0 4px 12px rgba(0,0,0,0.35));
  animation:float 3s ease-in-out infinite;
}}
@keyframes float{{
  0%,100%{{transform:translateY(0)}}
  50%{{transform:translateY(-8px)}}
}}

/* ── right: uploaded image ── */
.cimg{{
  height:130px;
  max-width:240px;
  object-fit:cover;
  border-radius:16px;
  flex-shrink:0;
  box-shadow:0 8px 24px rgba(0,0,0,0.4);
  border:2px solid rgba(255,255,255,0.2);
}}

/* ── bottom control bar ── */
.cbar{{
  position:absolute;
  bottom:12px;
  left:0;
  right:0;
  display:flex;
  align-items:center;
  justify-content:center;
  gap:14px;
  z-index:10;
}}

/* dots */
.cdots{{display:flex;gap:7px;align-items:center;}}
.cdot{{
  width:8px;height:8px;
  border-radius:50%;
  background:rgba(255,255,255,0.38);
  border:none;cursor:pointer;
  transition:all .35s;outline:none;padding:0;
}}
.cdot.active{{
  background:#fff;
  width:26px;
  border-radius:5px;
  box-shadow:0 0 8px rgba(255,255,255,0.6);
}}

/* arrow buttons */
.cbtn{{
  background:rgba(255,255,255,0.15);
  border:1.5px solid rgba(255,255,255,0.4);
  color:#fff;
  border-radius:50%;
  width:36px;height:36px;
  cursor:pointer;
  font-size:1.1rem;
  display:flex;align-items:center;justify-content:center;
  transition:all .2s;
  outline:none;
  backdrop-filter:blur(10px);
  -webkit-backdrop-filter:blur(10px);
}}
.cbtn:hover{{
  background:rgba(255,255,255,0.3);
  transform:scale(1.1);
}}

/* slide counter label */
.ccounter{{
  color:rgba(255,255,255,0.75);
  font-size:0.72rem;
  font-weight:700;
  letter-spacing:1px;
  min-width:36px;
  text-align:center;
  user-select:none;
}}

/* ── progress bar ── */
.cprog{{
  position:absolute;
  bottom:0;left:0;
  height:4px;
  background:rgba(255,255,255,0.65);
  border-radius:0 3px 3px 0;
  animation:prog {dur_s:.2f}s linear infinite;
}}
@keyframes prog{{
  from{{width:0%}}
  to{{width:100%}}
}}

/* pause on hover */
.cwrap:hover .cprog{{animation-play-state:paused;}}
</style>
</head>
<body>
<div class="cwrap" id="cw">

  <div class="ctrack" id="ct">
    {slides_html}
  </div>

  <!-- bottom bar: prev | dots | counter | next -->
  <div class="cbar">
    <button class="cbtn" onclick="prev()" title="Previous">&#8592;</button>
    <div class="cdots" id="cdots">{dots_html}</div>
    <span class="ccounter" id="ccnt">1 / {total}</span>
    <button class="cbtn" onclick="next()" title="Next">&#8594;</button>
  </div>

  <div class="cprog" id="cp"></div>
</div>

<script>
(function(){{
  var track  = document.getElementById('ct');
  var bar    = document.getElementById('cp');
  var cnt    = document.getElementById('ccnt');
  var dots   = document.querySelectorAll('.cdot');
  var n      = {total};
  var cur    = 0;
  var timer  = null;
  var dur    = {duration_ms};

  function goTo(i){{
    cur = ((i%n)+n)%n;
    track.style.transform='translateX(-'+(cur*100)+'%)';
    dots.forEach(function(d,k){{
      d.className='cdot'+(k===cur?' active':'');
    }});
    cnt.textContent=(cur+1)+' / '+n;
    /* restart progress bar */
    bar.style.animation='none';
    bar.offsetHeight; /* reflow */
    bar.style.animation='prog '+(dur/1000).toFixed(2)+'s linear infinite';
  }}

  /* expose so inline onclick works */
  window.goTo=goTo;
  function next(){{clearInterval(timer);goTo(cur+1);start();}}
  function prev(){{clearInterval(timer);goTo(cur-1);start();}}
  window.next=next;
  window.prev=prev;

  function start(){{
    timer=setInterval(function(){{goTo(cur+1);}},dur);
  }}

  /* pause auto-slide while hovering */
  var wrap=document.getElementById('cw');
  wrap.addEventListener('mouseenter',function(){{clearInterval(timer);}});
  wrap.addEventListener('mouseleave',function(){{start();}});

  /* touch/swipe */
  var sx=0;
  wrap.addEventListener('touchstart',function(e){{sx=e.changedTouches[0].screenX;}},{{passive:true}});
  wrap.addEventListener('touchend',function(e){{
    var dx=sx-e.changedTouches[0].screenX;
    if(Math.abs(dx)>40){{dx>0?next():prev();}}
  }},{{passive:true}});

  /* keyboard left/right */
  document.addEventListener('keydown',function(e){{
    if(e.key==='ArrowRight')next();
    if(e.key==='ArrowLeft')prev();
  }});

  start();
}})();
</script>
</body>
</html>"""

    components.html(full_html, height=190, scrolling=False)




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
        background: linear-gradient(135deg, rgba(26, 48, 30, 0.95), rgba(34, 61, 40, 0.95));
        backdrop-filter: blur(20px);
        border: 1px solid rgba(46, 125, 50, 0.35);
        border-radius: 16px;
        padding: 1rem 1.5rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.35);
    }

    .control-title {
        color: #66bb6a !important;
        font-size: 1.1rem !important;
        font-weight: 700 !important;
        margin-bottom: 0.5rem !important;
        text-align: center;
    }
    </style>
    """, unsafe_allow_html=True)

    # ── Sync guest session with backend (once per browser load) ──
    _sync_guest()

    # ── If login wall is active, show only that ────────────────────
    if st.session_state.show_login_wall or st.session_state.show_register:
        render_login_wall()
        return

    # Dynamic Carousel Header
    carousel_slides, slide_duration = load_carousel_slides()
    render_carousel_header(carousel_slides, duration_ms=slide_duration)

    # ── Prompt usage / signed-in badge ───────────────────────────
    render_prompt_badge()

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
                if not _check_prompt():
                    st.warning("🔐 You've used your free AI prompts. Sign in to continue!")
                    st.session_state.show_login_wall = True
                    st.rerun()
                else:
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
                if not _check_prompt():
                    st.warning("🔐 Sign in for unlimited chat access.")
                    st.session_state.show_login_wall = True
                    st.rerun()
                else:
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

        # Prompt gate notice for guests
        if not st.session_state.user_logged_in:
            remaining = max(0, st.session_state.guest_limit - st.session_state.guest_used)
            if remaining == 0:
                st.warning("🔐 You've used all your free prompts. Sign in for unlimited AI access.")
                if st.button("🔑 Sign In / Register", key="chat_signin", type="primary"):
                    st.session_state.show_login_wall = True
                    st.rerun()
            else:
                st.info(f"💬 You have **{remaining}** free AI message{'s' if remaining != 1 else ''} remaining. "
                        f"[Sign in](#) for unlimited access.")

        # Chat input
        if prompt := st.chat_input("Ask your farming question...", key="main_chat"):
            if not _check_prompt():
                st.session_state.show_login_wall = True
                st.rerun()
            else:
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
                    except Exception:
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
                    if not _check_prompt():
                        st.session_state.show_login_wall = True
                        st.rerun()
                    else:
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

