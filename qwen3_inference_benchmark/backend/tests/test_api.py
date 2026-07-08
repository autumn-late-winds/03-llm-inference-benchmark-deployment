from fastapi.testclient import TestClient
from app.main import app


def test_health_endpoint():
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["model_download_allowed_here"] is False


def test_default_deployment():
    client = TestClient(app)
    response = client.get("/deployments")
    assert response.status_code == 200
    assert response.json()[0]["deployment_id"] == "local-mock"
