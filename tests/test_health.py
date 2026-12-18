from fastapi.testclient import TestClient

from src.main import create_app


def test_health_answers_ok():
    response = TestClient(create_app()).get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"
