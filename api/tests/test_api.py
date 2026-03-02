"""Integration tests for the REST API endpoints."""

import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_generate_batch():
    r = client.post("/api/v1/batches/generate", json={"truck_number": 42})
    assert r.status_code == 200
    data = r.json()
    assert data["truck_number"] == 42
    assert "composition" in data
    assert data["composition"]["li_pct"] > 0


def test_analyze_process_case():
    """High-grade POLY ore should be approved (solidly above breakeven)."""
    r = client.post("/api/v1/batches/analyze", json={
        "composition": {
            "li_pct":       0.42,
            "k_pct":        2.0,
            "ca_pct":       1.2,
            "moisture_pct": 8.0,
            "clay_type":    "POLY",
        },
        "weight_tons":  30.0,
        "truck_number": 1,
    })
    assert r.status_code == 200
    data = r.json()
    assert data["action"] == "PROCESS"
    assert data["expected_profit_usd"] > 0
    assert data["optimized_params"] is not None


def test_analyze_reject_case():
    """Very low-grade ore should be rejected (fast-reject path < 0.12% Li)."""
    r = client.post("/api/v1/batches/analyze", json={
        "composition": {
            "li_pct":       0.08,
            "k_pct":        0.40,
            "ca_pct":       1.5,
            "moisture_pct": 10.0,
            "clay_type":    "HEC",
        },
        "weight_tons":  28.0,
        "truck_number": 2,
    })
    assert r.status_code == 200
    data = r.json()
    assert data["action"] == "REJECT"
    assert data["expected_profit_usd"] < 0
    assert data["optimized_params"] is None


def test_generate_and_analyze():
    r = client.post("/api/v1/batches/generate-and-analyze", json={})
    assert r.status_code == 200
    data = r.json()
    assert "batch" in data
    assert "decision" in data
    assert data["decision"]["action"] in ("PROCESS", "REJECT")
    assert 0.0 <= data["decision"]["confidence"] <= 1.0


def test_reasoning_is_non_empty():
    r = client.post("/api/v1/batches/analyze", json={
        "composition": {
            "li_pct":       0.38,
            "k_pct":        1.82,
            "ca_pct":       1.2,
            "moisture_pct": 8.0,
            "clay_type":    "POLY",
        },
        "weight_tons":  28.0,
        "truck_number": 3,
    })
    data = r.json()
    assert len(data["reasoning"]) > 20
