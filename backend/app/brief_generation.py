from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict
import os
import google.generativeai as genai
import json

router = APIRouter()

# Configure Gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

class BriefRequest(BaseModel):
    queries: List[str]
    product_category: str = "General"
    additional_context: str = None

class BriefResponse(BaseModel):
    product_name: str
    description: str
    key_features: List[str]
    suggested_price: str
    estimated_lost_revenue: str
    raw_output: Dict

@router.post("/generate_brief", response_model=BriefResponse)
async def generate_brief(request: BriefRequest):
    if not request.queries:
        raise HTTPException(status_code=400, detail="No queries provided")
    
    if not GEMINI_API_KEY:
        # Fallback for dev without key
        return BriefResponse(
            product_name="[MOCK] AI-Generated Product",
            description="Gemini API key not found. This is a mock response.",
            key_features=["Mock Feature 1", "Mock Feature 2"],
            suggested_price="$0.00",
            estimated_lost_revenue="$0.00",
            raw_output={}
        )

    try:
        model = genai.GenerativeModel('gemini-2.0-flash-exp')
        
        prompt = f"""
        You are a Senior Product Manager for a high-end Shopify boutique.
        Analyze the following customer search queries which represent a missed opportunity (gap):
        {request.queries}
        
        Context: {request.product_category}
        
        Generate a comprehensive product brief in strict JSON format with the following keys:
        - product_name
        - description (compelling marketing copy)
        - key_features (list of 3-5 bullet points)
        - suggested_price (e.g. "$120")
        - estimated_lost_revenue (make a calculated guess based on high demand, e.g. "$15,000")
        
        Do not include markdown formatting like ```json. Just return the raw JSON string.
        """
        
        response = model.generate_content(prompt)
        text_response = response.text.strip()
        
        # Clean up potential markdown code blocks
        if text_response.startswith("```json"):
            text_response = text_response.replace("```json", "").replace("```", "")
            
        data = json.loads(text_response)
        
        return BriefResponse(
            product_name=data.get("product_name", "Unknown Product"),
            description=data.get("description", ""),
            key_features=data.get("key_features", []),
            suggested_price=data.get("suggested_price", "$0"),
            estimated_lost_revenue=data.get("estimated_lost_revenue", "$0"),
            raw_output=data
        )
        
    except Exception as e:
        print(f"Gemini Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
