"""
Main entry point for the AI-powered agriculture advisor.
"""

from fastapi import FastAPI, Depends, Header, Request
from pydantic import BaseModel
from typing import Optional, Dict, Any
from src.query_handler import process_query
import uuid

app = FastAPI(
    title="AI-Powered Agriculture Advisor",
    description="An AI-powered advisor for agriculture in India, providing insights on crops, weather, finance, and more.",
    version="1.0.0"
)

class QueryRequest(BaseModel):
    question: str
    language: Optional[str] = "en"
    session_id: Optional[str] = None

@app.post("/ask", response_model=Dict[str, Any])
def ask_query(request: QueryRequest, user_agent: Optional[str] = Header(None)):
    # Generate session ID if not provided
    session_id = request.session_id or str(uuid.uuid4())
    
    # Process the query using our query handler
    result = process_query(request.question, request.language, session_id)
    
    # Include session ID in response for client tracking
    result["session_id"] = session_id
    
    return result

@app.get("/")
def root():
    return {
        "message": "Welcome to the AI-powered Agriculture Advisor API.",
        "endpoints": {
            "/ask": "POST endpoint for asking agriculture-related questions",
            "/health": "GET endpoint for checking API health"
        },
        "version": "1.0.0"
    }

@app.get("/health")
def health_check():
    return {"status": "healthy", "offline_mode": False}
