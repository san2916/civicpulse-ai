from __future__ import annotations

import os

from pydantic import BaseModel, Field
from dotenv import load_dotenv

from backend.services.classification_service import classify_request

load_dotenv()


class AIAnalysis(BaseModel):
    detected_language: str = Field(pattern="^(English|Tamil|Hindi)$")
    translated_text: str
    category: str
    subcategory: str
    urgency: str = Field(pattern="^(Low|Medium|High|Critical)$")
    affected_service: str
    summary: str


def analyze_request(text: str) -> dict[str, str]:
    fallback = classify_request(text)
    api_key = os.getenv("GOOGLE_API_KEY", "").strip()
    if not api_key:
        return fallback

    try:
        from google import genai

        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
            contents=(
                "Analyze this public-service request. Return only facts present in "
                "the request. Do not invent statistics or locations.\n\n" + text
            ),
            config={
                "response_mime_type": "application/json",
                "response_schema": AIAnalysis,
                "temperature": 0,
            },
        )
        parsed = response.parsed
        if isinstance(parsed, AIAnalysis):
            return parsed.model_dump()
    except Exception:
        pass
    return fallback
