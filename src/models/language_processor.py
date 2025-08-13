"""
Module for handling multilingual and code-switched text.

Addresses the hackathon requirement for understanding multilingual and code-switched queries.
"""

import re
from typing import Dict, List, Any, Tuple, Optional
from src.language_support import translate

# Common agricultural terms and their translations across languages
AGRI_TERMS = {
    # English terms
    "irrigation": {"hi": "सिंचाई", "ta": "நீர்ப்பாசனம்", "bn": "সেচ"},
    "fertilizer": {"hi": "उर्वरक", "ta": "உரம்", "bn": "সার"},
    "pesticide": {"hi": "कीटनाशक", "ta": "பூச்சிக்கொல்லி", "bn": "কীটনাশক"},
    "crop": {"hi": "फसल", "ta": "பயிர்", "bn": "ফসল"},
    "harvest": {"hi": "फसल कटाई", "ta": "அறுவடை", "bn": "ফসল কাটা"},
    "seed": {"hi": "बीज", "ta": "விதை", "bn": "বীজ"},
    
    # Hindi terms with English equivalents
    "सिंचाई": {"en": "irrigation"},
    "उर्वरक": {"en": "fertilizer"},
    "फसल": {"en": "crop"},
    
    # Tamil terms with English equivalents
    "நீர்ப்பாசனம்": {"en": "irrigation"},
    "உரம்": {"en": "fertilizer"},
    "பயிர்": {"en": "crop"},
    
    # Bengali terms with English equivalents
    "সেচ": {"en": "irrigation"},
    "সার": {"en": "fertilizer"},
    "ফসল": {"en": "crop"}
}

def detect_language(text: str) -> str:
    """
    Simple language detection based on character sets.
    For production use, consider using libraries like langdetect.
    
    Returns: 'en', 'hi', 'ta', 'bn', or 'mixed'
    """
    # Character patterns for different scripts
    devanagari = r'[\u0900-\u097F]'  # Hindi
    tamil = r'[\u0B80-\u0BFF]'  # Tamil
    bengali = r'[\u0980-\u09FF]'  # Bengali
    
    # Count characters in each script
    hi_chars = len(re.findall(devanagari, text))
    ta_chars = len(re.findall(tamil, text))
    bn_chars = len(re.findall(bengali, text))
    
    # Determine primary language
    counts = {'en': len(text) - (hi_chars + ta_chars + bn_chars), 'hi': hi_chars, 'ta': ta_chars, 'bn': bn_chars}
    primary_lang = max(counts, key=counts.get)
    
    # Check if it's mixed (code-switched)
    total_chars = sum(counts.values())
    if counts[primary_lang] < 0.7 * total_chars:  # If primary language is less than 70%
        return 'mixed'
    
    return primary_lang

def normalize_code_switched_query(query: str) -> Tuple[str, str]:
    """
    Handle code-switched queries by normalizing to a primary language.
    
    Returns:
        Tuple of (normalized_query, detected_language)
    """
    detected_lang = detect_language(query)
    
    # If single language or English, return as is
    if detected_lang in ['en', 'hi', 'ta', 'bn']:
        return query, detected_lang
    
    # For mixed queries, attempt to handle code-switching
    # This is a simplified approach - in production, use more sophisticated NLP
    normalized_query = query
    
    # Replace known agricultural terms with their English equivalents
    for term, translations in AGRI_TERMS.items():
        if term in query and 'en' in translations:
            normalized_query = normalized_query.replace(term, translations['en'])
    
    return normalized_query, 'en'  # Return normalized to English for processing

def extract_keywords(query: str) -> List[str]:
    """
    Extract agricultural keywords from a query, accounting for multiple languages.
    """
    keywords = []
    
    # Check for known agricultural terms
    for term in AGRI_TERMS.keys():
        if term.lower() in query.lower():
            keywords.append(term)
    
    # Add crop names if present
    crops = ["rice", "wheat", "cotton", "sugarcane", "धान", "गेहूं", "कपास", "गन्ना", 
             "நெல்", "கோதுமை", "பருத்தி", "கரும்பு",
             "ধান", "গম", "তুলা", "আখ"]
    
    for crop in crops:
        if crop.lower() in query.lower():
            keywords.append(crop)
    
    return keywords
