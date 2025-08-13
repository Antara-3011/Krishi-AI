"""
Enhanced multilingual support for the AI agriculture advisor.
"""

import json
import os
from typing import Dict, Any, Optional

# Get project root directory
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_DIR = os.path.join(BASE_DIR, 'data')

# Load UI translations
def load_ui_translations():
    """Load UI translations from JSON file"""
    try:
        with open(os.path.join(DATA_DIR, 'ui_translations.json'), 'r', encoding='utf-8') as f:
            return json.load(f)['translations']
    except Exception as e:
        print(f"Error loading UI translations: {str(e)}")
        return {}

# Global translations dictionary
_translations = load_ui_translations()

def get_ui_text(key: str, language: str = "en") -> str:
    """
    Get UI text in the specified language
    
    Args:
        key: The text key
        language: The language code (en, hi, ta, bn)
        
    Returns:
        Translated text or English text if translation not available
    """
    # Default to English if language not supported
    if language not in _translations:
        language = "en"
        
    # Get the translations for this language
    lang_texts = _translations.get(language, {})
    
    # Return the translated text or English text if not available
    if key in lang_texts:
        return lang_texts[key]
    elif language != "en" and key in _translations.get("en", {}):
        return _translations["en"][key]
    else:
        return key

# Translation dictionaries for domain-specific content
# In a real application, these would also be loaded from files

# Hindi translations
hi_translations = {
    # Common responses
    "I'm your AI agriculture advisor": "मैं आपका कृषि सलाहकार हूँ",
    "Could you please specify which crop": "कृपया बताएं कि आप किस फसल के बारे में पूछ रहे हैं",
    "I can provide information about": "मैं इनके बारे में जानकारी दे सकता हूँ",
    "Sorry, I encountered an error": "क्षमा करें, एक त्रुटि हुई",
    
    # Crop names
    "rice": "धान",
    "wheat": "गेहूं",
    "cotton": "कपास",
    "sugarcane": "गन्ना",
    
    # Query types
    "irrigation": "सिंचाई",
    "seed variety": "बीज किस्म",
    "weather impact": "मौसम का प्रभाव",
    "market timing": "बाजार समय",
    "finance": "वित्त",
    
    # Common terms
    "water requirements": "पानी की आवश्यकता",
    "ideal temperature": "आदर्श तापमान",
    "suitable soil": "उपयुक्त मिट्टी",
    "common varieties": "सामान्य किस्में",
    "irrigation schedule": "सिंचाई कार्यक्रम",
}

# Tamil translations
ta_translations = {
    # Common responses
    "I'm your AI agriculture advisor": "நான் உங்கள் விவசாய ஆலோசகர்",
    "Could you please specify which crop": "எந்த பயிர் பற்றி கேட்கிறீர்கள் என்பதை குறிப்பிடவும்",
    "I can provide information about": "நான் இவற்றைப் பற்றிய தகவல்களை வழங்க முடியும்",
    "Sorry, I encountered an error": "மன்னிக்கவும், ஒரு பிழை ஏற்பட்டது",
    
    # Crop names
    "rice": "நெல்",
    "wheat": "கோதுமை",
    "cotton": "பருத்தி",
    "sugarcane": "கரும்பு",
}

# Bengali translations
bn_translations = {
    # Common responses
    "I'm your AI agriculture advisor": "আমি আপনার কৃষি উপদেষ্টা",
    "Could you please specify which crop": "অনুগ্রহ করে উল্লেখ করুন আপনি কোন ফসল সম্পর্কে জিজ্ঞাসা করছেন",
    "I can provide information about": "আমি এই সম্পর্কে তথ্য প্রদান করতে পারি",
    "Sorry, I encountered an error": "দুঃখিত, একটি ত্রুটি ঘটেছে",
    
    # Crop names
    "rice": "ধান",
    "wheat": "গম",
    "cotton": "তুলা",
    "sugarcane": "আখ",
}

def translate(text: str, target_language: str) -> str:
    """
    Translate text to target language using simple dictionary replacements.
    This is just a demo - in production, use proper translation services.
    """
    if target_language == "en":
        return text
    
    # Select dictionary based on target language
    if target_language == "hi":
        translations = hi_translations
    elif target_language == "ta":
        translations = ta_translations
    elif target_language == "bn":
        translations = bn_translations
    else:
        return text  # Return original text if language not supported
    
    # Simple word replacement (very basic approach)
    for eng, trans in translations.items():
        text = text.replace(eng, trans)
    
    return text

def get_supported_languages():
    """Return a list of supported language codes"""
    return list(_translations.keys())

def get_language_name(language_code: str) -> str:
    """Get the full name of a language from its code"""
    language_names = {
        "en": "English",
        "hi": "हिन्दी (Hindi)",
        "ta": "தமிழ் (Tamil)",
        "bn": "বাংলা (Bengali)"
    }
    return language_names.get(language_code, language_code)
