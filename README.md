# Krishi-AI: Intelligent Agriculture Advisor

## Overview
Krishi-AI is an innovative AI-powered advisor designed to address the agricultural needs of farmers and stakeholders across India. This intelligent system provides data-driven insights and answers to a wide range of agriculture-related queries, from crop management and irrigation scheduling to financial assistance and policy information.

## Features
- **Natural language query support** in multiple Indian languages
- **State-specific agricultural insights** for major states in India
- **Comprehensive information** on crops, weather, pests, soil health, and finance
- **Offline functionality** for areas with limited connectivity
- **Explainable AI** with confidence scoring and source attribution
- **Multilingual interface** supporting English, Hindi, Tamil, and Bengali

## Technical Details
- **Backend**: Python, FastAPI
- **Frontend**: Streamlit
- **Data**: Structured JSON datasets on crops, weather, finance, and region-specific information
- **Processing**: Custom NLP modules for query classification and multilingual support
- **Storage**: Local SQLite database for offline caching

## Getting Started

### Prerequisites
- Python 3.7+
- Required Python packages (install via requirements.txt)

### Installation
1. Clone the repository
```
git clone <repository-url>
cd krishi-ai
```

2. Install dependencies
```
pip install -r requirements.txt
```

3. Run the application
```
# Start the backend API
uvicorn src.main:app --reload

# In a separate terminal, start the frontend
streamlit run src/frontend.py
```

4. Access the web interface at http://localhost:8501

## Usage Examples
- "When should I irrigate my rice crop in Punjab?"
- "What are common cotton pests in Gujarat?"
- "Can I get a loan for my wheat farming in Uttar Pradesh?"
- "Will next week's temperature drop affect my sugarcane yield in Tamil Nadu?"

## Data Sources
This project uses only publicly available agricultural datasets, properly cited and attributed.

## License
This project is for educational and research purposes only.

## Acknowledgements
- Indian Agricultural Research Institute for crop data
- Indian Meteorological Department for weather insights
- Ministry of Agriculture & Farmers Welfare for policy information
