"""
Kakumbi Agri AI - Gen-Z Theme Helper
Provides utilities to apply and manage the Gen-Z theme in Streamlit
"""

import streamlit as st
from pathlib import Path


def apply_genz_theme():
    """
    Apply the Gen-Z theme to the Streamlit app.
    
    This function injects custom CSS and sets up the theme styling.
    Call this at the beginning of your Streamlit app.
    
    Usage:
        import streamlit as st
        from theme_genz import apply_genz_theme
        
        apply_genz_theme()
        st.title("My App with Gen-Z Theme")
    """
    # Gen-Z color palette
    genz_colors = {
        "bg": "#FFF7F3",           # Soft cream
        "surface": "#FFFFFF",      # White
        "primary": "#8B5CF6",      # Deeper lavender (better contrast)
        "secondary": "#059669",    # Darker mint (better contrast)
        "accent": "#F43F5E",       # Deeper coral (better contrast)
        "text": "#0F172A",         # Dark slate
        "muted": "#6B7280",        # Gray
        "light_bg": "#F5F0FF",     # Light lavender
    }
    
    # Inject custom CSS
    css = f"""
    <style>
    :root {{
        --genz-bg: {genz_colors['bg']};
        --genz-surface: {genz_colors['surface']};
        --genz-primary: {genz_colors['primary']};
        --genz-secondary: {genz_colors['secondary']};
        --genz-accent: {genz_colors['accent']};
        --genz-text: {genz_colors['text']};
        --genz-muted: {genz_colors['muted']};
        --genz-light-bg: {genz_colors['light_bg']};
        --genz-gradient-primary: linear-gradient(135deg, {genz_colors['primary']} 0%, {genz_colors['secondary']} 100%);
        --genz-gradient-warm: linear-gradient(135deg, {genz_colors['accent']} 0%, #FFB6C1 100%);
    }}
    
    .theme--genz {{
        background-color: var(--genz-bg);
        color: var(--genz-text);
    }}
    
    .theme--genz * {{
        --primary-color: var(--genz-primary);
        --secondary-bg-color: var(--genz-light-bg);
        --text-color: var(--genz-text);
    }}
    
    [data-testid="stAppViewContainer"] {{
        background-color: {genz_colors['bg']};
    }}
    
    [data-testid="stSidebar"] {{
        background-color: {genz_colors['surface']};
        border-right: 1px solid rgba(191, 162, 255, 0.1);
    }}
    
    button[kind="primary"] {{
        background: var(--genz-gradient-primary) !important;
        color: {genz_colors['text']} !important;
        border: none !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
    }}
    
    button[kind="primary"]:hover {{
        transform: translateY(-2px) !important;
        box-shadow: 0 4px 12px rgba(191, 162, 255, 0.3) !important;
    }}
    
    [data-testid="stTabs"] [role="tablist"] button {{
        color: {genz_colors['muted']};
        border-bottom: 2px solid transparent;
        transition: all 0.3s ease;
    }}
    
    [data-testid="stTabs"] [role="tablist"] button[aria-selected="true"] {{
        color: {genz_colors['primary']};
        border-bottom-color: {genz_colors['primary']};
    }}
    
    [data-testid="stContainer"] {{
        background-color: {genz_colors['surface']};
        border-radius: 12px;
        border: 1px solid rgba(191, 162, 255, 0.1);
    }}
    
    input, textarea, select {{
        background-color: {genz_colors['light_bg']} !important;
        border: 1px solid rgba(191, 162, 255, 0.2) !important;
        color: {genz_colors['text']} !important;
        border-radius: 6px !important;
        transition: all 0.3s ease !important;
    }}
    
    input:focus, textarea:focus, select:focus {{
        border-color: {genz_colors['primary']} !important;
        box-shadow: 0 0 0 3px rgba(191, 162, 255, 0.1) !important;
    }}
    
    [data-testid="stAlert"] {{
        border-radius: 8px;
        border-left: 4px solid {genz_colors['primary']};
    }}
    
    [data-testid="stAlert"][kind="info"] {{
        background-color: rgba(191, 162, 255, 0.05);
        border-left-color: {genz_colors['primary']};
    }}
    
    [data-testid="stAlert"][kind="success"] {{
        background-color: rgba(164, 244, 215, 0.05);
        border-left-color: {genz_colors['secondary']};
    }}
    
    [data-testid="stAlert"][kind="warning"] {{
        background-color: rgba(255, 138, 155, 0.05);
        border-left-color: {genz_colors['accent']};
    }}
    
    [data-testid="stAlert"][kind="error"] {{
        background-color: rgba(255, 138, 155, 0.1);
        border-left-color: {genz_colors['accent']};
    }}
    
    [data-testid="stExpander"] {{
        border: 1px solid rgba(191, 162, 255, 0.1);
        border-radius: 8px;
    }}
    
    [data-testid="stExpander"] button {{
        color: {genz_colors['primary']};
    }}
    
    [data-testid="stMetric"] {{
        background-color: {genz_colors['light_bg']};
        border-radius: 8px;
        padding: 16px;
        border: 1px solid rgba(191, 162, 255, 0.1);
    }}
    
    [data-testid="stSpinner"] {{
        color: {genz_colors['primary']};
    }}
    
    [data-testid="stMarkdown"] h1,
    [data-testid="stMarkdown"] h2,
    [data-testid="stMarkdown"] h3 {{
        color: {genz_colors['primary']};
    }}
    
    a {{
        color: {genz_colors['primary']};
        text-decoration: none;
        border-bottom: 1px solid transparent;
        transition: all 0.3s ease;
    }}
    
    a:hover {{
        border-bottom-color: {genz_colors['primary']};
    }}
    
    [data-testid="stDataFrame"] th {{
        background-color: {genz_colors['light_bg']};
        color: {genz_colors['primary']};
        font-weight: 600;
    }}
    
    [data-testid="stDataFrame"] tr:hover {{
        background-color: rgba(191, 162, 255, 0.05);
    }}
    
    hr {{
        border: none;
        border-top: 1px solid rgba(191, 162, 255, 0.1);
        margin: 1.5rem 0;
    }}
    
    [data-testid="stCaption"] {{
        color: {genz_colors['muted']};
    }}
    
    [data-testid="stFileUploader"] {{
        border: 2px dashed rgba(191, 162, 255, 0.3);
        border-radius: 8px;
        background-color: rgba(191, 162, 255, 0.02);
    }}
    
    [data-testid="stFileUploader"]:hover {{
        border-color: {genz_colors['primary']};
        background-color: rgba(191, 162, 255, 0.05);
    }}
    
    [data-testid="stChatMessage"] {{
        border-radius: 8px;
        padding: 12px 16px;
    }}
    
    ::-webkit-scrollbar {{
        width: 8px;
        height: 8px;
    }}
    
    ::-webkit-scrollbar-track {{
        background: {genz_colors['light_bg']};
    }}
    
    ::-webkit-scrollbar-thumb {{
        background: {genz_colors['primary']};
        border-radius: 4px;
    }}
    
    ::-webkit-scrollbar-thumb:hover {{
        background: rgba(191, 162, 255, 0.8);
    }}
    </style>
    """
    
    st.markdown(css, unsafe_allow_html=True)


def get_genz_colors():
    """
    Get the Gen-Z color palette as a dictionary.
    
    Returns:
        dict: Color palette with keys: bg, surface, primary, secondary, accent, text, muted, light_bg
    """
    return {
        "bg": "#FFF7F3",           # Soft cream
        "surface": "#FFFFFF",      # White
        "primary": "#8B5CF6",      # Deeper lavender (better contrast)
        "secondary": "#059669",    # Darker mint (better contrast)
        "accent": "#F43F5E",       # Deeper coral (better contrast)
        "text": "#0F172A",         # Dark slate
        "muted": "#6B7280",        # Gray
        "light_bg": "#F5F0FF",     # Light lavender
    }


def get_genz_theme_config():
    """
    Get the Gen-Z theme configuration for Streamlit config.toml.
    
    Returns:
        dict: Theme configuration that can be used in .streamlit/config.toml
    """
    return {
        "primaryColor": "#8B5CF6",
        "backgroundColor": "#FFF7F3",
        "secondaryBackgroundColor": "#F5F0FF",
        "textColor": "#0F172A",
        "font": "sans serif",
    }


# ======================================
# GEN-Z PREMIUM THEME
# ======================================

def apply_genz_premium_theme():
    """
    Apply the Gen-Z PREMIUM theme to the Streamlit app.

    This function injects custom CSS with premium dark styling, glass effects,
    colorful heading bands, and premium card styles.

    Usage:
        import streamlit as st
        from theme_genz import apply_genz_premium_theme

        apply_genz_premium_theme()
        st.title("My App with Gen-Z Premium Theme")
    """
    # Gen-Z Premium color palette
    premium_colors = {
        "bg": "#0F0F23",              # Deep dark
        "surface": "#1A1A2E",         # Dark surface
        "glass": "rgba(255, 255, 255, 0.05)",
        "glass_border": "rgba(255, 255, 255, 0.1)",
        "gold": "#F59E0B",            # Amber
        "purple": "#7C3AED",          # Violet
        "teal": "#0D9488",            # Teal
        "pink": "#EC4899",            # Pink
        "blue": "#3B82F6",            # Blue
        "green": "#10B981",           # Emerald
        "text": "#F8FAFC",            # Light text
        "text_muted": "#94A3B8",      # Muted text
        "text_subtle": "#64748B",     # Subtle text
    }

    # Load CSS from file if available, otherwise use inline
    css_file = Path(".streamlit/theme-genz-premium.css")

    if css_file.exists():
        with open(css_file, "r", encoding="utf-8") as f:
            css_content = f.read()
        css = f"<style>{css_content}</style>"
    else:
        # Fallback inline CSS (minimal version)
        css = f"""
        <style>
        :root {{
            --genz-premium-bg: {premium_colors['bg']};
            --genz-premium-surface: {premium_colors['surface']};
            --genz-premium-gold: {premium_colors['gold']};
            --genz-premium-purple: {premium_colors['purple']};
            --genz-premium-teal: {premium_colors['teal']};
            --genz-premium-pink: {premium_colors['pink']};
            --genz-premium-text: {premium_colors['text']};
        }}
        
        [data-testid="stAppViewContainer"] {{
            background: {premium_colors['bg']};
            color: {premium_colors['text']};
        }}
        
        [data-testid="stSidebar"] {{
            background: {premium_colors['surface']};
        }}
        
        [data-testid="stMarkdown"] h1 {{
            background: linear-gradient(135deg, {premium_colors['gold']} 0%, #D97706 100%);
            color: #0F0F23 !important;
            padding: 16px 24px;
            border-radius: 12px;
            text-align: center;
        }}
        
        [data-testid="stMarkdown"] h2 {{
            background: linear-gradient(135deg, {premium_colors['purple']} 0%, #5B21B6 100%);
            color: #FFFFFF !important;
            padding: 12px 20px;
            border-radius: 8px;
        }}
        
        [data-testid="stMarkdown"] h3 {{
            background: linear-gradient(135deg, {premium_colors['teal']} 0%, #0F766E 100%);
            color: #FFFFFF !important;
            padding: 10px 16px;
            border-radius: 8px;
        }}
        
        button[kind="primary"] {{
            background: linear-gradient(135deg, {premium_colors['gold']} 0%, #D97706 100%) !important;
            color: #0F0F23 !important;
            border: none !important;
            border-radius: 12px !important;
            font-weight: 700 !important;
        }}
        
        [data-testid="stContainer"] {{
            background: {premium_colors['glass']};
            backdrop-filter: blur(16px);
            border: 1px solid {premium_colors['glass_border']};
            border-radius: 16px;
        }}
        </style>
        """

    # Add wrapper class for the theme
    wrapper_script = """
    <script>
    (function() {
        // Add theme class to body
        document.body.classList.add('theme--genz-premium');
        
        // Also try to add to the main app container
        const appContainer = document.querySelector('[data-testid="stAppViewContainer"]');
        if (appContainer) {
            appContainer.classList.add('theme--genz-premium');
        }
    })();
    </script>
    """

    st.markdown(css, unsafe_allow_html=True)
    st.markdown(wrapper_script, unsafe_allow_html=True)


def get_genz_premium_colors():
    """
    Get the Gen-Z PREMIUM color palette as a dictionary.

    Returns:
        dict: Premium color palette with dark theme colors
    """
    return {
        "bg": "#0F0F23",              # Deep dark
        "surface": "#1A1A2E",         # Dark surface
        "glass": "rgba(255, 255, 255, 0.05)",
        "glass_border": "rgba(255, 255, 255, 0.1)",
        "gold": "#F59E0B",            # Amber - primary accent
        "purple": "#7C3AED",          # Violet
        "teal": "#0D9488",            # Teal
        "pink": "#EC4899",            # Pink
        "blue": "#3B82F6",            # Blue
        "green": "#10B981",           # Emerald
        "text": "#F8FAFC",            # Light text
        "text_muted": "#94A3B8",      # Muted text
        "text_subtle": "#64748B",     # Subtle text
    }


def get_genz_premium_theme_config():
    """
    Get the Gen-Z PREMIUM theme configuration for Streamlit config.toml.

    Returns:
        dict: Theme configuration for premium dark theme
    """
    return {
        "primaryColor": "#F59E0B",
        "backgroundColor": "#0F0F23",
        "secondaryBackgroundColor": "#1A1A2E",
        "textColor": "#F8FAFC",
        "font": "sans serif",
    }

