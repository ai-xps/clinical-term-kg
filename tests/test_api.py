from __future__ import annotations

from fastapi.testclient import TestClient

from ctkg.api import app
from ctkg.config import clear_settings_cache

client = TestClient(app)


def test_root_safety_banner() -> None:
    response = client.get("/")
    assert response.status_code == 200
    body = response.json()
    assert body["safety"]["clinical_use"] is False
    assert body["safety"]["validation"] == "not_clinically_validated"
    assert body["flags"]["enable_ecl"] is False
    assert body["flags"]["enable_sparql"] is False


def test_health_ok() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["shacl_conforms"] is True
    assert body["entailment_inconsistent"] is False
    assert body["projection_present"] is True
    assert body["safety"]["clinical_use"] is False


def test_list_concepts_hides_inactive() -> None:
    response = client.get("/concepts")
    assert response.status_code == 200
    ids = {c["id"] for c in response.json()["concepts"]}
    assert "CTKG-ACS-0002" in ids
    assert "CTKG-ACS-0030" not in ids


def test_inactive_concept_history() -> None:
    response = client.get("/concepts/CTKG-ACS-0030")
    assert response.status_code == 200
    body = response.json()
    assert body["active"] is False
    assert body["history"]["replaced_by"] == "CTKG-ACS-0001"


def test_normalise_endpoint() -> None:
    response = client.post("/normalise", json={"surface": "No chest pain"})
    assert response.status_code == 200
    body = response.json()
    assert body["outcome"] == "matched"
    assert body["coding"]["code"] == "CTKG-ACS-0010"
    assert body["safety"]["clinical_use"] is False


def test_release_endpoint() -> None:
    response = client.get("/releases/synthetic-acs-2026.12.1")
    assert response.status_code == 200
    assert response.json()["release"]["licence"] == "CC0-1.0"


def test_ecl_disabled_by_default() -> None:
    response = client.post("/ecl", json={"expression": "<< CTKG-ACS-0001"})
    assert response.status_code == 404


def test_sparql_disabled_by_default() -> None:
    response = client.post("/sparql", json={"name": "preferred_terms"})
    assert response.status_code == 404


def test_api_key_enforced(monkeypatch) -> None:
    monkeypatch.setenv("CTKG_API_KEY", "secret-test")
    clear_settings_cache()
    try:
        denied = client.get("/concepts")
        assert denied.status_code == 401
        ok = client.get("/concepts", headers={"X-API-Key": "secret-test"})
        assert ok.status_code == 200
        # Health stays open.
        assert client.get("/health").status_code == 200
    finally:
        monkeypatch.delenv("CTKG_API_KEY", raising=False)
        clear_settings_cache()


def test_ecl_enabled(monkeypatch) -> None:
    monkeypatch.setenv("CTKG_ENABLE_ECL", "true")
    clear_settings_cache()
    try:
        response = client.post("/ecl", json={"expression": "<< CTKG-ACS-0001"})
        assert response.status_code == 200
        ids = response.json()["concept_ids"]
        assert "CTKG-ACS-0002" in ids
        assert "CTKG-ACS-0010" not in ids
    finally:
        monkeypatch.delenv("CTKG_ENABLE_ECL", raising=False)
        clear_settings_cache()
