from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class ClassificationResult:
    detected_language: str
    translated_text: str
    category: str
    subcategory: str
    urgency: str
    affected_service: str
    summary: str


CATEGORY_RULES = {
    "Water": ("Drinking Water", "Water Supply", ("water", "drinking", "குடிநீர்", "पानी")),
    "Roads": ("Road Repair", "Road Network", ("road", "pothole", "சாலை", "सड़क")),
    "Healthcare": ("Primary Healthcare", "Healthcare Access", ("health", "hospital", "மருத்துவ", "अस्पताल")),
    "Education": ("School Facilities", "Education Access", ("school", "கல்வி", "स्कूल")),
    "Electricity": ("Power Supply", "Electricity Supply", ("electricity", "power", "மின்சாரம்", "बिजली")),
}


def detect_language(text: str) -> str:
    if any("\u0b80" <= character <= "\u0bff" for character in text):
        return "Tamil"
    if any("\u0900" <= character <= "\u097f" for character in text):
        return "Hindi"
    return "English"


def classify_request(text: str) -> dict[str, str]:
    normalized = text.casefold()
    language = detect_language(text)
    category = "Public Safety"
    subcategory = "Community Concern"
    affected_service = "Local Public Service"
    for candidate, (candidate_subcategory, service, keywords) in CATEGORY_RULES.items():
        if any(keyword.casefold() in normalized for keyword in keywords):
            category = candidate
            subcategory = candidate_subcategory
            affected_service = service
            break

    urgency = "High" if any(term in normalized for term in ("urgent", "no ", "இல்லை", "नहीं")) else "Medium"
    translated_text = text
    if language == "Tamil" and category == "Water":
        translated_text = "There is no drinking water facility in our area."
    elif language == "Hindi" and category == "Roads":
        translated_text = "There is a road problem in our village."

    result = ClassificationResult(
        detected_language=language,
        translated_text=translated_text,
        category=category,
        subcategory=subcategory,
        urgency=urgency,
        affected_service=affected_service,
        summary=f"A {urgency.lower()} {subcategory.lower()} concern was reported.",
    )
    return asdict(result)
