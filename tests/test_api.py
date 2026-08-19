from fastapi.testclient import TestClient
from app.main import app

def test_health():
    c=TestClient(app)
    r=c.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"

def test_create_investigation():
    c=TestClient(app)
    r=c.post("/api/v1/investigations",json={"incident":"Investigate churn degradation in production","labels_available":True})
    assert r.status_code == 200
    body=r.json()
    assert body["status"] == "awaiting_approval"
    assert body["evidence_count"] >= 4
