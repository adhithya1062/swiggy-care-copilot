
from fastapi.testclient import TestClient
from app import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_ticket_triage_endpoint():
    response = client.post(
        "/triage",
        json={"text": "My order has not arrived and it is late"}
    )

    assert response.status_code == 200
    assert response.json()["category"] == "late_delivery"


def test_empty_triage_request():
    response = client.post(
        "/triage",
        json={"text": ""}
    )

    assert response.status_code == 422


def test_empty_ask_request():
    response = client.post(
        "/ask",
        json={"message": "", "session_id": "test_session"}
    )

    assert response.status_code == 422
