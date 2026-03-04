# backend/auth/two_factor.py
# Two-Factor Authentication (TOTP) Implementation

import pyotp
import base64
import os
from typing import Optional

# ============================================
# TOTP CONFIGURATION
# ============================================

APP_NAME = "Kakumbi AgriAI Admin"
TOTP_INTERVAL = 30  # Seconds each code is valid
TOTP_DIGITS = 6

# ============================================
# TOTP FUNCTIONS
# ============================================

def generate_totp_secret() -> str:
    """Generate a new TOTP secret key"""
    return pyotp.random_base32()

def verify_totp(secret: str, code: str) -> bool:
    """Verify a TOTP code against a secret"""
    if not secret or not code:
        return False

    totp = pyotp.TOTP(secret, interval=TOTP_INTERVAL, digits=TOTP_DIGITS)
    # Allow 1 window of tolerance (30 seconds before/after)
    return totp.verify(code, valid_window=1)

def get_totp_uri(secret: str, email: str) -> str:
    """Generate the otpauth:// URI for QR code generation"""
    totp = pyotp.TOTP(secret, interval=TOTP_INTERVAL, digits=TOTP_DIGITS)
    return totp.provisioning_uri(name=email, issuer_name=APP_NAME)

def get_current_totp(secret: str) -> str:
    """Get the current TOTP code (for testing only)"""
    if not secret:
        return None
    totp = pyotp.TOTP(secret, interval=TOTP_INTERVAL, digits=TOTP_DIGITS)
    return totp.now()

# ============================================
# QR CODE GENERATION (Optional - for Streamlit UI)
# ============================================

def generate_qr_code_base64(uri: str) -> Optional[str]:
    """Generate a QR code as base64 string for displaying in UI"""
    try:
        import qrcode
        import io

        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(uri)
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white")

        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)

        img_base64 = base64.b64encode(buffer.getvalue()).decode()
        return f"data:image/png;base64,{img_base64}"
    except ImportError:
        # qrcode library not installed
        return None

