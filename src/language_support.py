"""
Basic multilingual support for the AI agriculture advisor.
This is a simple implementation; for production, consider using advanced NLP libraries.
"""

# Translation dictionaries (very basic - for demo purposes only)
# In a real application, use proper translation APIs or libraries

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

# Tamil translations (very basic)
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

# Bengali translations (very basic)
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
