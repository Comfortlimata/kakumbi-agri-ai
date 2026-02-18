# backend/features/tts.py
# Enhanced Text-to-Speech for Kakumbi Agri AI
# Supports English, Bemba, Nyanja, Tonga, Lozi with Smart Fallback System

from gtts import gTTS
from io import BytesIO
import os

# ==========================================
# Language Support Configuration
# ==========================================
# Languages FULLY supported by gTTS
GTTS_SUPPORTED_LANGUAGES = {
    "en": "en",           # English - FULLY SUPPORTED
    "ny": "ny",           # Nyanja/Chichewa - SUPPORTED by gTTS
}

# Languages NOT supported by gTTS - will fallback to English with notification
UNSUPPORTED_LANGUAGES = {
    "bem": "Bemba",       # Bemba - NOT supported by gTTS
    "to": "Tonga",        # Tonga - NOT supported by gTTS
    "lo": "Lozi",         # Lozi - NOT supported by gTTS
}

# ==========================================
# Language Metadata
# ==========================================
LANGUAGE_NAMES = {
    "en": "English",
    "bem": "Bemba",
    "ny": "Nyanja",
    "to": "Tonga",
    "lo": "Lozi",
}

def get_language_name(language_code: str) -> str:
    """Get the full name of a language from its code."""
    return LANGUAGE_NAMES.get(language_code, "Unknown Language")

def is_language_supported(language_code: str) -> bool:
    """Check if a language is supported by gTTS."""
    return language_code in GTTS_SUPPORTED_LANGUAGES

def get_gtts_language_code(language_code: str) -> str:
    """
    Get the appropriate gTTS language code for a given language.
    
    Args:
        language_code: Language code (e.g., 'bem', 'ny', 'en')
    
    Returns:
        str: gTTS compatible language code, or None if not supported
    """
    return GTTS_SUPPORTED_LANGUAGES.get(language_code, None)

def generate_audio_from_text(text: str, language: str = 'en', slow: bool = False):
    """
    Generates an MP3 audio file from the given text and language.
    Implements smart fallback: if language not supported, returns error info
    so frontend can handle fallback to English.
    
    Args:
        text: The text to be converted to speech.
        language: The language code (e.g., 'en', 'bem', 'ny', 'to', 'lo')
        slow: If True, speaks slower (default: False for faster responses)
    
    Returns:
        dict: {
            'audio': BytesIO stream of MP3 audio or None,
            'success': bool indicating success,
            'language_used': str showing which language was actually used,
            'language_requested': str showing what was requested,
            'is_fallback': bool indicating if fallback was used,
            'message': str with status message
        }
    """
    try:
        # Validate text
        if not text or len(text.strip()) == 0:
            return {
                'audio': None,
                'success': False,
                'language_used': language,
                'language_requested': language,
                'is_fallback': False,
                'message': 'Error: Empty text provided'
            }
        
        language_name = get_language_name(language)
        
        # Check if language is supported by gTTS
        if not is_language_supported(language):
            # Language not supported - return error info for frontend to handle
            return {
                'audio': None,
                'success': False,
                'language_used': language,
                'language_requested': language,
                'is_fallback': False,
                'message': f'⚠️ Audio in {language_name} is not yet available. Please use English or try again later.'
            }
        
        # Generate audio with the supported language
        try:
            gtts_lang = get_gtts_language_code(language)
            tts = gTTS(text=text, lang=gtts_lang, slow=slow)
            audio_fp = BytesIO()
            tts.write_to_fp(audio_fp)
            audio_fp.seek(0)
            
            return {
                'audio': audio_fp,
                'success': True,
                'language_used': language,
                'language_requested': language,
                'is_fallback': False,
                'message': f'✅ Audio generated in {language_name}'
            }
        except Exception as e:
            error_msg = f"Error generating TTS audio: {str(e)}"
            print(error_msg)
            return {
                'audio': None,
                'success': False,
                'language_used': language,
                'language_requested': language,
                'is_fallback': False,
                'message': f'❌ {error_msg}'
            }
    
    except Exception as e:
        error_msg = f"Error in generate_audio_from_text: {str(e)}"
        print(error_msg)
        return {
            'audio': None,
            'success': False,
            'language_used': language,
            'language_requested': language,
            'is_fallback': False,
            'message': f'❌ {error_msg}'
        }

def generate_audio_for_response(text: str, language: str = 'en') -> tuple:
    """
    Wrapper function for generating audio that returns audio bytes and status.
    
    Args:
        text: The text to convert to speech
        language: The language code
    
    Returns:
        tuple: (audio_bytes, success_bool, message_str, is_fallback_bool)
    """
    result = generate_audio_from_text(text, language)
    
    if result['success'] and result['audio']:
        return result['audio'].getvalue(), True, result['message'], result['is_fallback']
    else:
        return None, False, result['message'], result['is_fallback']

def generate_fallback_english_audio(text: str, slow: bool = False):
    """
    Generate English audio as a fallback when local language is not supported.
    
    Args:
        text: The text to convert to speech
        slow: If True, speaks slower
    
    Returns:
        dict: Same format as generate_audio_from_text
    """
    try:
        if not text or len(text.strip()) == 0:
            return {
                'audio': None,
                'success': False,
                'language_used': 'en',
                'language_requested': 'en',
                'is_fallback': True,
                'message': 'Error: Empty text provided'
            }
        
        tts = gTTS(text=text, lang='en', slow=slow)
        audio_fp = BytesIO()
        tts.write_to_fp(audio_fp)
        audio_fp.seek(0)
        
        return {
            'audio': audio_fp,
            'success': True,
            'language_used': 'en',
            'language_requested': 'en',
            'is_fallback': True,
            'message': '✅ Audio generated in English (fallback)'
        }
    except Exception as e:
        error_msg = f"Error generating fallback English audio: {str(e)}"
        print(error_msg)
        return {
            'audio': None,
            'success': False,
            'language_used': 'en',
            'language_requested': 'en',
            'is_fallback': True,
            'message': f'❌ {error_msg}'
        }
