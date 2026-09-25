import os

os.environ.setdefault("DEMO_MODE", "true")
os.environ.setdefault("ALLOW_DEMO_FALLBACK", "true")

from fastapi.testclient import TestClient

from tmt_mlops.api.main import app


def test_health():
    with TestClient(app) as client:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"


def test_dashboard():
    with TestClient(app) as client:
        response = client.get("/")
        assert response.status_code == 200
        assert "TMT Demand Intelligence" in response.text


def test_demo_predict():
    with TestClient(app) as client:
        sample = client.get("/api/v1/demo/sample").json()
        response = client.post("/api/v1/predict", json=sample)
        assert response.status_code == 200
        body = response.json()
        assert body["predicted_demand_tons"] >= 0
        assert body["request_id"]
