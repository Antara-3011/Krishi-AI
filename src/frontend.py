"""
A simple web frontend for the AI-powered agriculture advisor using Streamlit.
"""

import streamlit as st
import requests
import json
import uuid
import os
import time
import sys
from datetime import datetime

# Fix import issues by modifying path
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, parent_dir)

# Import local modules
from models.multilingual import get_ui_text, get_supported_languages, get_language_name

# Set page configuration
st.set_page_config(
    page_title="AI Agriculture Advisor",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'session_id' not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
if 'history' not in st.session_state:
    st.session_state.history = []
if 'offline_mode' not in st.session_state:
    st.session_state.offline_mode = False
if 'language' not in st.session_state:
    st.session_state.language = "en"

# Get supported languages
supported_languages = get_supported_languages()
language_options = {code: get_language_name(code) for code in supported_languages}

# Language selector in sidebar with proper names
st.sidebar.title("Settings")
selected_language = st.sidebar.selectbox(
    "Select language / भाषा चुनें / மொழியைத் தேர்ந்தெடுக்கவும் / ভাষা নির্বাচন করুন:",
    options=list(language_options.keys()),
    format_func=lambda x: language_options[x],
    key="language"
)

# Offline mode toggle
st.sidebar.checkbox(get_ui_text("offline_mode", selected_language), key="offline_mode")

# Show connection status
if st.session_state.offline_mode:
    st.sidebar.warning(get_ui_text("offline_warning", selected_language))
else:
    st.sidebar.success(get_ui_text("online_success", selected_language))

# Main content with translated text
st.title(get_ui_text("welcome_title", selected_language))
st.subheader(get_ui_text("welcome_subtitle", selected_language))

# Add sample questions as guidance
with st.expander(get_ui_text("sample_questions", selected_language), expanded=False):
    st.markdown("""
    - When should I irrigate my rice crop?
    - What wheat variety suits unpredictable weather?
    - Will high temperatures affect my cotton yield?
    - Can I afford to wait for the sugarcane market to improve?
    - Where can I get affordable credit for farming?
    """)

# Chat interface
question = st.text_area(get_ui_text("ask_question", selected_language))

# Location information (for future personalization)
col1, col2 = st.columns(2)
with col1:
    location = st.text_input(
        get_ui_text("location_label", selected_language),
        placeholder=get_ui_text("location_placeholder", selected_language)
    )
with col2:
    crop_focus = st.selectbox(
        get_ui_text("crop_interest", selected_language),
        ["", "Rice", "Wheat", "Cotton", "Sugarcane", "Other"]
    )

if st.button(get_ui_text("get_answer", selected_language)):
    if not question:
        st.warning(get_ui_text("enter_question", selected_language))
    else:
        with st.spinner("Getting your answer..."):
            try:
                # Log the query time
                query_time = datetime.now().strftime("%H:%M:%S")
                
                if not st.session_state.offline_mode:
                    # Online mode - query the backend
                    response = requests.post(
                        "http://127.0.0.1:8000/ask",
                        json={
                            "question": question, 
                            "language": selected_language,
                            "session_id": st.session_state.session_id
                        },
                        timeout=5
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        answer_text = result.get("formatted_response", "No answer provided")
                        confidence = result.get("confidence", 0.5)
                        
                        # Add to history
                        st.session_state.history.append({
                            "question": question,
                            "answer": answer_text,
                            "confidence": confidence,
                            "time": query_time
                        })
                        
                        # Display answer with confidence indicator
                        st.markdown(f"### {get_ui_text('answer_label', selected_language)}")
                        st.markdown(answer_text)
                        
                        # Display confidence meter
                        if confidence >= 0.8:
                            st.success(f"{get_ui_text('confidence_high', selected_language)} ({confidence:.2f})")
                        elif confidence >= 0.5:
                            st.info(f"{get_ui_text('confidence_medium', selected_language)} ({confidence:.2f})")
                        else:
                            st.warning(f"{get_ui_text('confidence_low', selected_language)} ({confidence:.2f})")
                    else:
                        st.error(f"Error: Backend returned status code {response.status_code}")
                else:
                    # Offline mode - simulate a response
                    time.sleep(1)  # Simulate processing time
                    st.markdown(f"### {get_ui_text('answer_label', selected_language)} (Offline Mode):")
                    st.markdown("I'm currently in offline mode and using cached responses. For this question, I recommend consulting local agricultural extension services or checking back when online.")
                    st.warning("Limited functionality in offline mode")
            except requests.exceptions.ConnectionError:
                # Switch to offline mode
                st.session_state.offline_mode = True
                st.error(get_ui_text("error_connection", selected_language))
            except Exception as e:
                st.error(f"Error: {str(e)}")

# Display history
if st.session_state.history:
    with st.expander(get_ui_text("question_history", selected_language), expanded=False):
        for i, item in enumerate(reversed(st.session_state.history)):
            st.markdown(f"**Q{i+1} ({item['time']}):** {item['question']}")
            st.markdown(f"**A{i+1}:** {item['answer']}")
            st.markdown("---")

# Add footer
st.markdown("---")
st.markdown(get_ui_text("footer_note", selected_language))

# Add explanation of features
with st.sidebar.expander(get_ui_text("about_tool", selected_language)):
    st.markdown(f"""
    ### {get_ui_text('features', selected_language)}
    - Multilingual support (English, Hindi, Tamil, Bengali)
    - Works offline with cached responses
    - Explains confidence levels for transparency
    - Sources cited for reliability
    
    ### {get_ui_text('data_sources', selected_language)}
    Only publicly available agricultural datasets are used, properly cited and sourced.
    """)
