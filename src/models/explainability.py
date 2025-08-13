"""
Module for explainable answers with confidence scoring and source attribution.

Addresses the hackathon requirement for reliability, explainability, and trust.
"""

from typing import Dict, List, Any, Tuple, Optional
import re
import json
import os

class ExplainableResponse:
    """
    A class that provides explainable responses with confidence scores and source attribution.
    """
    
    def __init__(self, question: str, raw_answer: str, sources: List[Dict] = None, confidence: float = None):
        self.question = question
        self.raw_answer = raw_answer
        self.sources = sources or []
        self.confidence = confidence or self._calculate_confidence()
        
    def _calculate_confidence(self) -> float:
        """
        Calculate a confidence score based on various factors:
        - Presence of structured data
        - Specificity of the answer
        - Number of sources
        """
        confidence = 0.5  # Base confidence
        
        # Adjust based on source count and quality
        if self.sources:
            confidence += min(0.3, len(self.sources) * 0.1)  # Up to +0.3 for sources
        
        # Adjust based on answer specificity (contains numbers, specific terms)
        if re.search(r'\d+', self.raw_answer):  # Contains numbers
            confidence += 0.1
            
        # Reduce confidence for uncertain language
        if re.search(r'(may|might|possibly|perhaps|not sure|unclear)', self.raw_answer, re.IGNORECASE):
            confidence -= 0.1
            
        # Cap confidence between 0.1 and 0.95
        return max(0.1, min(0.95, confidence))
    
    def format_with_explanation(self) -> Dict[str, Any]:
        """
        Format the response with explanations, confidence score, and sources.
        """
        confidence_level = "High" if self.confidence > 0.8 else "Medium" if self.confidence > 0.5 else "Low"
        
        # Add explanation section if confidence is not high
        explanation = ""
        if self.confidence <= 0.8:
            explanation = "\n\n**Note:** This answer is based on limited data and should be verified with local experts."
        
        # Format sources if available
        sources_text = ""
        if self.sources:
            sources_text = "\n\n**Sources:**\n" + "\n".join([f"- {source['name']}" for source in self.sources])
        
        return {
            "answer": self.raw_answer,
            "confidence": self.confidence,
            "confidence_level": confidence_level,
            "explanation": explanation,
            "sources": self.sources,
            "formatted_response": f"{self.raw_answer}{explanation}{sources_text}\n\nConfidence: {confidence_level}"
        }

def generate_explainable_answer(question: str, raw_answer: str, data_sources: List[Dict] = None) -> Dict[str, Any]:
    """
    Generate an explainable answer with confidence scores and source attribution.
    
    Args:
        question: The original user question
        raw_answer: The raw answer text
        data_sources: List of data sources used for the answer
        
    Returns:
        Formatted response with explanation and confidence information
    """
    explainable = ExplainableResponse(question, raw_answer, data_sources)
    return explainable.format_with_explanation()
