from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

VALID = {
    "name": "Test Lead",
    "email": "lead@example.com",
    "company": "Example Co",
    "role": "decision_maker",
    "company_size": "11_50",
    "budget": "2000_10000",
    "timeline": "1_3_months",
    "need": "We want an assistant that answers customer questions about orders and returns on our site.",
}


def test_index_serves_form(monkeypatch):
    res = client.get("/")
    assert res.status_code == 200
    assert "Tell us about your project" in res.text


def test_submit_returns_score_and_tier(monkeypatch):
    monkeypatch.setattr("app.main.notify", lambda *a, **k: ["console"])
    res = client.post("/submit", json=VALID)
    assert res.status_code == 200
    body = res.json()
    assert body["tier"] in {"HOT", "WARM", "COLD"}
    assert 0 <= body["score"] <= 100
    assert body["notified_via"] == ["console"]


def test_invalid_email_is_rejected(monkeypatch):
    monkeypatch.setattr("app.main.notify", lambda *a, **k: ["console"])
    res = client.post("/submit", json={**VALID, "email": "not-an-email"})
    assert res.status_code == 422


def test_missing_name_is_rejected(monkeypatch):
    monkeypatch.setattr("app.main.notify", lambda *a, **k: ["console"])
    res = client.post("/submit", json={**VALID, "name": ""})
    assert res.status_code == 422
