from __future__ import annotations

from fastapi.testclient import TestClient

from trials_ai.api.server import api

client = TestClient(api)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    data = r.json()
    assert data["ok"] is True
    assert data["allow_live_registries"] is False     # conftest forces this
    assert "csv" in data["plugins"]["edc"]


def test_edc_validate():
    r = client.post("/edc/validate")
    assert r.status_code == 200
    body = r.json()
    assert body["counts"]["subjects"] >= 5
    assert any(f["check_id"] == "EC001" for f in body["findings"])


def test_safety_digest():
    r = client.get("/safety/digest")
    assert r.status_code == 200
    body = r.json()
    assert body["total_events"] >= 5
    assert body["sae_count"] >= 1


def test_cohort_summary():
    r = client.get("/cohort/summary")
    assert r.status_code == 200
    assert r.json()["n"] >= 5


def test_overview_one_shot():
    r = client.get("/overview")
    assert r.status_code == 200
    body = r.json()
    assert "counts" in body and "safety_digest" in body and "cohort" in body


def test_deidentify_endpoint():
    r = client.post("/deidentify", json={"text": "Call +91 9812345678 about MRN-1234"})
    assert r.status_code == 200
    assert "REDACTED:PHONE_IN" in r.json()["text"]
    assert "REDACTED:MRN" in r.json()["text"]


def test_trials_search_uses_mock_when_live_blocked():
    # ALLOW_LIVE_REGISTRIES=false → orchestrator switches to mock plugin.
    r = client.post("/trials/search", json={"query": "asthma", "limit": 5})
    assert r.status_code == 200
    data = r.json()
    # Mock fixture contains an asthma trial.
    assert data["count"] >= 1
    assert any("asthma" in t["title"].lower() for t in data["trials"])
