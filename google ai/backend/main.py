from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from backend.services.ai_service import analyze_request
from backend.services.similarity_service import find_similar_from_csv
from backend.services.workflow_service import STATUSES, validate_transition

app = FastAPI(title="CivicPulse AI API", version="0.1.0")
REQUESTS: dict[str, dict[str, object]] = {}
AUDIT_LOG: list[dict[str, str]] = []


class CitizenRequest(BaseModel):
    language: str = Field(pattern="^(English|Tamil|Hindi)$")
    state: str = Field(min_length=1, max_length=100)
    district: str = Field(min_length=1, max_length=100)
    location: str = Field(min_length=1, max_length=100)
    citizen_text: str = Field(min_length=10, max_length=2_000)


class StatusUpdate(BaseModel):
    status: str


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "healthy"}


@app.post("/requests", status_code=201)
def create_request(request: CitizenRequest) -> dict[str, str]:
    analysis = analyze_request(request.citizen_text)
    similarity = find_similar_from_csv(request.citizen_text, Path(__file__).resolve().parents[1] / "data")
    request_id = f"CP-{uuid4().hex[:10].upper()}"
    result = {
        "request_id": request_id,
        "category": analysis["category"],
        "subcategory": analysis["subcategory"],
        "urgency": analysis["urgency"],
        "detected_language": analysis["detected_language"],
        "translated_text": analysis["translated_text"],
        "affected_service": analysis["affected_service"],
        "similar_count": str(similarity["similar_count"]),
        "similarity_engine": str(similarity["engine"]),
        "location": request.location,
        "summary": analysis["summary"],
        "status": "Submitted",
        "submitted_at": datetime.now(timezone.utc).isoformat(),
    }
    REQUESTS[request_id] = result
    AUDIT_LOG.append({"request_id": request_id, "from_status": "New", "to_status": "Submitted"})
    return result


@app.patch("/requests/{request_id}/status")
def update_status(request_id: str, update: StatusUpdate) -> dict[str, object]:
    record = REQUESTS.get(request_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Request not found")
    current_status = str(record["status"])
    try:
        validate_transition(current_status, update.status)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    record["status"] = update.status
    AUDIT_LOG.append({"request_id": request_id, "from_status": current_status, "to_status": update.status})
    return record


@app.get("/workflow")
def workflow() -> dict[str, object]:
    return {"statuses": STATUSES, "audit_log": AUDIT_LOG}
