from pathlib import Path

from fastapi.testclient import TestClient

from backend.main import app
from backend.services.budget_service import optimize_portfolio
from backend.services.classification_service import classify_request
from backend.services.priority_service import priority_level
from backend.services.similarity_service import find_similar_requests
from backend.services.workflow_service import validate_transition


client = TestClient(app)


def test_health_endpoint() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_tamil_water_classification() -> None:
    result = classify_request("எங்கள் பகுதியில் குடிநீர் வசதி இல்லை.")
    assert result["detected_language"] == "Tamil"
    assert result["category"] == "Water"
    assert result["urgency"] == "High"


def test_priority_level_boundaries() -> None:
    assert priority_level(39.99) == "Low"
    assert priority_level(40) == "Medium"
    assert priority_level(60) == "High"
    assert priority_level(80) == "Critical"


def test_similar_requests_are_grouped() -> None:
    result = find_similar_requests(
        "There are many potholes on our main road.",
        ["Our village road is damaged.", "The village road needs urgent repair.", "The school needs more classrooms."],
    )
    assert result["similar_count"] == 2


def test_budget_limits_selection() -> None:
    projects = [
        {"name": "Water", "cost": 30, "beneficiaries": 18_000, "priority": 94},
        {"name": "Roads", "cost": 20, "beneficiaries": 10_000, "priority": 80},
    ]
    assert optimize_portfolio(projects, 10)["selected_projects"] == []
    assert len(optimize_portfolio(projects, 100)["selected_projects"]) == 2


def test_invalid_workflow_transition_is_rejected() -> None:
    try:
        validate_transition("Submitted", "Completed")
    except ValueError:
        pass
    else:
        raise AssertionError("Skipped workflow stage was accepted")


def test_request_validation() -> None:
    response = client.post(
        "/requests",
        json={
            "language": "English",
            "state": "Tamil Nadu",
            "district": "District 01",
            "location": "Village C",
            "citizen_text": "short",
        },
    )
    assert response.status_code == 422
