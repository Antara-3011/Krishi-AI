"""
Module for intelligent query handling and generating responses.
"""

import json
import os
import re
import uuid
from typing import Dict, List, Any, Optional

# Import modules
from src.models.multilingual import translate
from src.models.language_processor import normalize_code_switched_query, extract_keywords
from src.models.explainability import generate_explainable_answer
from src.models.offline_manager import cache_query_response, get_cached_response, add_to_user_history

# Load data from JSON files
def load_json_data(file_path: str) -> Dict:
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)

# Get project root directory
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data')

# Load datasets
def load_all_data():
    crops_data = load_json_data(os.path.join(DATA_DIR, 'crops.json'))
    weather_data = load_json_data(os.path.join(DATA_DIR, 'weather_impacts.json'))
    finance_data = load_json_data(os.path.join(DATA_DIR, 'financial_schemes.json'))
    
    # Load state-specific data
    state_data = load_json_data(os.path.join(DATA_DIR, 'state_data.json'))
    state_pests = load_json_data(os.path.join(DATA_DIR, 'state_pests_diseases.json'))
    state_climate = load_json_data(os.path.join(DATA_DIR, 'state_climate_forecasts.json'))
    
    return {
        'crops': crops_data['crops'],
        'weather_impacts': weather_data['weather_impacts'],
        'financial_schemes': finance_data['financial_schemes'],
        'states': state_data['states'],
        'state_pests': state_pests['pests_diseases'],
        'state_climate': state_climate['climate_forecasts']
    }

# Identify query type and extract relevant entities
def classify_query(query: str) -> Dict[str, Any]:
    query = query.lower()
    
    # Define patterns for different query types
    patterns = {
        'irrigation': r'(irrigat|water|moisture|flood|drought)',
        'seed_variety': r'(seed|variet|which (crop|seed)|suitable (crop|seed))',
        'weather_impact': r'(weather|temperature|rain|climate|frost|flood|drought)',
        'market_timing': r'(market|price|sell|wait|when to sell)',
        'finance': r'(credit|loan|finance|money|bank|scheme|yojana|subsidy|insurance)',
        'pest_disease': r'(pest|disease|insect|infection|blight|rot|borer|worm)',
        'soil_health': r'(soil|fertility|nutrient|organic|compost|manure)'
    }
    
    # Check which patterns match the query
    query_type = None
    for type_name, pattern in patterns.items():
        if re.search(pattern, query):
            query_type = type_name
            break
    
    # If no specific type is identified, use a generic approach
    if not query_type:
        query_type = 'general'
    
    # Extract crop names if mentioned
    crops = ['rice', 'wheat', 'cotton', 'sugarcane', 'maize', 'potato', 'groundnut', 'jute']
    mentioned_crops = [crop for crop in crops if crop in query]
    
    # Extract state names if mentioned
    states = ['punjab', 'maharashtra', 'west bengal', 'tamil nadu', 'gujarat', 'uttar pradesh']
    mentioned_states = [state for state in states if state in query]
    
    return {
        'type': query_type,
        'crops': mentioned_crops,
        'states': mentioned_states,
        'query': query
    }

# Generate response based on query classification and available data
def generate_response(query_info: Dict[str, Any], data: Dict) -> str:
    query_type = query_info['type']
    mentioned_crops = query_info['crops']
    mentioned_states = query_info.get('states', [])
    original_query = query_info['query']
    
    # Get state-specific data if a state is mentioned
    state_info = None
    if mentioned_states:
        state_name = mentioned_states[0].title()  # Convert to title case
        for state in data['states']:
            if state['name'].lower() == state_name.lower():
                state_info = state
                break
    
    # If no crop is mentioned but needed, and a state is specified, suggest state-specific crops
    if not mentioned_crops and query_type in ['irrigation', 'seed_variety', 'weather_impact', 'pest_disease']:
        if state_info:
            state_crops = ", ".join(state_info['crops'][:4])  # List first 4 crops
            return f"Could you please specify which crop you're asking about? In {state_info['name']}, common crops include {state_crops}."
        else:
            return "Could you please specify which crop you're asking about? I can provide information about rice, wheat, cotton, sugarcane, and more."
    
    # Handle different types of queries
    if query_type == 'irrigation':
        # For state-specific irrigation advice
        if state_info and mentioned_crops:
            crop = mentioned_crops[0].title()
            
            # Find crop calendar entry
            crop_calendar = None
            for calendar in state_info.get('crop_calendar', []):
                if calendar['crop'].lower() == crop.lower():
                    crop_calendar = calendar
                    break
            
            if crop_calendar:
                return f"In {state_info['name']}, for {crop}, {crop_calendar['irrigation_schedule']}. The typical sowing time is {crop_calendar['sowing_time']} and harvesting time is {crop_calendar['harvesting_time']}. {state_info['name']} receives average annual rainfall of {state_info['avg_rainfall']} and common irrigation sources are {', '.join(state_info['irrigation_sources'][:2])}."
        
        # Generic crop irrigation advice if no state or no state-specific data
        if mentioned_crops:
            crop = mentioned_crops[0]
            for crop_data in data['crops']:
                if crop_data['name'].lower() == crop:
                    return f"For {crop_data['name']}, {crop_data['irrigation_schedule']}. Water requirements are {crop_data['water_requirements'].lower()}."
    
    elif query_type == 'seed_variety':
        # State-specific seed varieties
        if state_info and mentioned_crops:
            crop = mentioned_crops[0].title()
            
            # Check if this crop is grown in the state
            if crop.lower() in [c.lower() for c in state_info['crops']]:
                generic_response = f"{crop} is a suitable crop for {state_info['name']}, which has primarily {state_info['soil_types'][0]} and a {state_info['climate']} climate."
                
                # Get generic varieties from main crop data
                varieties = None
                for crop_data in data['crops']:
                    if crop_data['name'].lower() == crop.lower():
                        varieties = ", ".join(crop_data['common_varieties'])
                        break
                
                if varieties:
                    return f"{generic_response} Recommended varieties include: {varieties}. These are suitable for {state_info['soil_types'][0]} soils common in {state_info['name']}."
                else:
                    return generic_response
            else:
                return f"{crop} is not commonly grown in {state_info['name']}. Common crops in this state include {', '.join(state_info['crops'][:3])}."
        
        # Generic seed variety advice
        if mentioned_crops:
            crop = mentioned_crops[0]
            for crop_data in data['crops']:
                if crop_data['name'].lower() == crop:
                    varieties = ", ".join(crop_data['common_varieties'])
                    return f"Recommended varieties for {crop_data['name']} include: {varieties}. These are suitable for {crop_data['suitable_soil']} soils and ideal temperature of {crop_data['ideal_temperature']}."
    
    elif query_type == 'weather_impact':
        # State-specific weather impact and forecasts
        if state_info and mentioned_crops:
            crop = mentioned_crops[0].title()
            
            # Find state climate forecast
            climate_forecast = None
            for forecast in data['state_climate']:
                if forecast['state'].lower() == state_info['name'].lower():
                    climate_forecast = forecast
                    break
            
            if climate_forecast:
                current_forecast = climate_forecast['forecast']
                recommendations = climate_forecast['recommendations']
                
                response = f"For {state_info['name']}, the current {climate_forecast['current_season']} season forecast shows {current_forecast['rainfall']} rainfall with {current_forecast['temperature']} temperatures. "
                
                if 'warnings' in current_forecast and current_forecast['warnings']:
                    response += f"Warning: {current_forecast['warnings']}. "
                
                # Add crop-specific advice if we have data
                crop_matches = False
                for calendar in state_info.get('crop_calendar', []):
                    if calendar['crop'].lower() == crop.lower():
                        crop_matches = True
                        response += f"For {crop} in {state_info['name']}, sowing time is typically {calendar['sowing_time']} and harvesting is {calendar['harvesting_time']}. "
                        break
                
                # Add a general recommendation
                if recommendations:
                    response += f"Recommendation: {recommendations[0]}"
                
                return response
        
        # Generic weather impact response
        responses = []
        # Check for weather condition terms in the query
        weather_conditions = {
            'heat': 'high_temperature',
            'hot': 'high_temperature',
            'cold': 'frost',
            'frost': 'frost',
            'rain': 'heavy_rainfall',
            'flood': 'flood',
            'drought': 'drought',
            'dry': 'drought'
        }
        
        condition = None
        for term, cond in weather_conditions.items():
            if term in original_query:
                condition = cond
                break
        
        if not condition:
            condition = 'general'
            
        for crop in mentioned_crops:
            crop_impacts = [impact for impact in data['weather_impacts'] 
                          if impact['crop'].lower() == crop and 
                          (condition == 'general' or impact['condition'] == condition)]
            
            if crop_impacts:
                for impact in crop_impacts:
                    responses.append(f"For {impact['crop']}, {impact['impact']} {impact['recommendation']}")
            else:
                for crop_data in data['crops']:
                    if crop_data['name'].lower() == crop:
                        responses.append(f"{crop_data['name']} grows best in {crop_data['ideal_temperature']} temperatures and requires {crop_data['water_requirements'].lower()} water.")
        
        return " ".join(responses) if responses else "I don't have specific weather impact information for the mentioned crops and conditions."
    
    elif query_type == 'pest_disease':
        # State-specific pest and disease information
        if mentioned_states:
            state_name = mentioned_states[0].title()
            
            # Find pest/disease data for this state
            state_pest_data = None
            for pest_data in data['state_pests']:
                if pest_data['state'].lower() == state_name.lower():
                    state_pest_data = pest_data
                    break
            
            if state_pest_data:
                # If crop is mentioned, give specific advice
                if mentioned_crops:
                    crop = mentioned_crops[0].title()
                    
                    # Find pest data for this crop
                    pest_info = None
                    for pest in state_pest_data.get('common_pests', []):
                        if pest['crop'].lower() == crop.lower():
                            pest_info = pest
                            break
                    
                    # Find disease data for this crop
                    disease_info = None
                    for disease in state_pest_data.get('common_diseases', []):
                        if disease['crop'].lower() == crop.lower():
                            disease_info = disease
                            break
                    
                    response = f"For {crop} in {state_name}, "
                    
                    if pest_info:
                        pests = ", ".join(pest_info['pests'])
                        response += f"common pests include {pests}. Management: {pest_info['management']} "
                    
                    if disease_info:
                        diseases = ", ".join(disease_info['diseases'])
                        response += f"Common diseases include {diseases}. Management: {disease_info['management']}"
                    
                    return response
                else:
                    # List crops for which we have pest/disease data
                    crops_with_data = []
                    for pest in state_pest_data.get('common_pests', []):
                        crops_with_data.append(pest['crop'])
                    
                    crops_str = ", ".join(crops_with_data[:3])
                    return f"In {state_name}, I have pest and disease information for {crops_str}. Please specify which crop you're interested in."
            else:
                return f"I don't have specific pest and disease information for {state_name}. Please try another state or ask about general pest management practices."
        
        # Generic pest/disease response if no state mentioned
        if mentioned_crops:
            crop = mentioned_crops[0].title()
            for crop_data in data['crops']:
                if crop_data['name'].lower() == crop.lower():
                    pests = ", ".join(crop_data.get('common_pests', ['No data available']))
                    return f"Common pests for {crop} include {pests}. For effective management, regular monitoring, maintaining field hygiene, and timely application of approved pesticides are recommended."
    
    elif query_type == 'market_timing':
        # State-specific market information
        if state_info:
            markets = ", ".join(state_info['market_information']['major_markets'])
            price_trends = state_info['market_information']['price_trends']
            
            return f"In {state_info['name']}, major agricultural markets include {markets}. {price_trends}. Market prices fluctuate based on supply and demand. Monitor government portals like Agmarknet or e-NAM for current prices. Consider holding if you have storage capacity and prices are expected to rise."
        else:
            return "Market prices fluctuate based on supply and demand. It's generally advisable to monitor market trends through government portals like Agmarknet or e-NAM. Consider holding if you have storage capacity and prices are expected to rise post-harvest season."
    
    elif query_type == 'finance':
        # State-specific financial schemes
        if state_info:
            local_schemes = state_info.get('local_schemes', [])
            
            if local_schemes:
                scheme_info = f"In {state_info['name']}, specific schemes include:\n"
                for scheme in local_schemes:
                    scheme_info += f"- {scheme['name']}: {scheme['details']}. Eligibility: {scheme['eligibility']}\n"
                
                scheme_info += "\nIn addition to these state schemes, you can also access national programs."
                
                # Add national scheme based on query
                if 'loan' in original_query or 'credit' in original_query:
                    for scheme in data['financial_schemes']:
                        if scheme['type'] == 'Credit':
                            scheme_info += f"\n\nNational scheme: {scheme['name']}: {scheme['details']} Eligibility: {scheme['eligibility']}"
                            break
                
                return scheme_info
        
        # Generic financial schemes information
        schemes = data['financial_schemes']
        if 'loan' in original_query or 'credit' in original_query:
            for scheme in schemes:
                if scheme['type'] == 'Credit':
                    return f"{scheme['name']}: {scheme['details']} Eligibility: {scheme['eligibility']} Benefits: {scheme['benefits']} How to apply: {scheme['application']}"
        
        elif 'insurance' in original_query:
            for scheme in schemes:
                if scheme['type'] == 'Insurance':
                    return f"{scheme['name']}: {scheme['details']} Eligibility: {scheme['eligibility']} Benefits: {scheme['benefits']} How to apply: {scheme['application']}"
        
        elif 'subsidy' in original_query:
            for scheme in schemes:
                if scheme['type'] == 'Subsidy':
                    return f"{scheme['name']}: {scheme['details']} Eligibility: {scheme['eligibility']} Benefits: {scheme['benefits']} How to apply: {scheme['application']}"
        
        else:
            schemes_info = "\n".join([f"- {scheme['name']}: {scheme['details']}" for scheme in schemes[:3]])
            return f"Several government schemes are available for farmers:\n{schemes_info}\nFor more details on a specific scheme, please ask."
    
    # For state-specific general queries
    elif query_type == 'general' and mentioned_states:
        state_name = mentioned_states[0].title()
        for state in data['states']:
            if state['name'].lower() == state_name.lower():
                crops = ", ".join(state['crops'][:4])
                soil = ", ".join(state['soil_types'][:2])
                return f"{state['name']} has a {state['climate']} climate with average annual rainfall of {state['avg_rainfall']}. Major crops grown include {crops}. The main soil types are {soil}. Major agricultural seasons are {', '.join(state['major_seasons'])}."
    
    else:  # general query
        return "I'm your AI agriculture advisor. I can help with questions about irrigation, seed varieties, weather impacts, market timing, finance, and pest management for crops like rice, wheat, cotton, and sugarcane. I also have state-specific information for Punjab, Maharashtra, West Bengal, Tamil Nadu, Gujarat, and Uttar Pradesh. How can I assist you today?"

# Main function to process query and generate response
# Main function to process query and generate response
def process_query(query: str, language: str = "en", session_id: str = None) -> Dict[str, Any]:
    try:
        # Generate session ID if not provided
        if not session_id:
            session_id = str(uuid.uuid4())
            
        # Try to get cached response first (for offline mode)
        cached_response = get_cached_response(query)
        if cached_response:
            return json.loads(cached_response)
        
        # Normalize code-switched query
        normalized_query, detected_language = normalize_code_switched_query(query)
        if detected_language != "en" and language == "en":
            language = detected_language  # Use detected language if not specified
            
        # Load data
        data = load_all_data()
        
        # Extract keywords and classify query
        keywords = extract_keywords(normalized_query)
        query_info = classify_query(normalized_query)
        query_info['keywords'] = keywords
        
        # Add to user history for personalization
        crops = query_info.get('crops', [])
        crop = crops[0] if crops else None
        add_to_user_history(session_id, query, crop)
        
        # Generate raw answer
        raw_answer = generate_response(query_info, data)
        
        # Get data sources used
        sources = []
        if query_info['type'] in ['irrigation', 'seed_variety']:
            sources.append({"name": "Crop Database", "type": "structured"})
        elif query_info['type'] == 'weather_impact':
            sources.append({"name": "Weather Impact Analysis", "type": "structured"})
        elif query_info['type'] == 'finance':
            sources.append({"name": "Government Schemes Database", "type": "structured"})
            
        # Generate explainable answer
        result = generate_explainable_answer(query, raw_answer, sources)
        
        # Translate if needed
        if language != "en":
            result["formatted_response"] = translate(result["formatted_response"], language)
            
        # Cache the response for offline use
        cache_query_response(query, json.dumps(result))
        
        return result
    except Exception as e:
        error_msg = f"Sorry, I encountered an error processing your query. Error: {str(e)}"
        if language != "en":
            error_msg = translate(error_msg, language)
        return {"answer": error_msg, "formatted_response": error_msg, "confidence": 0.1}
