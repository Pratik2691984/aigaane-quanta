import pytest
from fastapi.testclient import TestClient
from backend.api.main import app


@pytest.fixture
def client():
    return TestClient(app)


def test_paradigm_returns_9_cells_for_verified_root(client):
    """bhū / laṭ / parasmaipada: all 9 cells from table."""
    r = client.get(
        "/api/v3/morphology/tinanta/paradigm",
        params={"dhatu": "bhū", "lakara": "laṭ", "pada": "parasmaipada"},
    )
    assert r.status_code == 200
    data = r.json()
    assert data["dhatu"] == "bhū"
    assert data["lakara"] == "laṭ"
    rows = data["rows"]
    assert len(rows) == 3
    total = 0
    for row in rows:
        for cell in row["cells"]:
            assert cell["source"] == "table"
            total += 1
    assert total == 9


def test_paradigm_marks_non_table_for_lit(client):
    """liṭ is not in PARADIGMS -- cells must be non-table (generated)."""
    r = client.get(
        "/api/v3/morphology/tinanta/paradigm",
        params={"dhatu": "bhū", "lakara": "liṭ", "pada": "parasmaipada"},
    )
    assert r.status_code == 200
    data = r.json()
    sources = {c["source"] for row in data["rows"] for c in row["cells"]}
    assert sources != {"table"}, "liṭ should not be fully table-verified"


def test_dhatus_endpoint_lists_20_roots(client):
    """Document current 20-root ceiling."""
    r = client.get("/api/v3/morphology/tinanta/dhatus")
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data["dhatus"], list)
    assert len(data["dhatus"]) == 20


@pytest.mark.xfail(reason="v1.1 gap: only 20 roots; target 50 common roots")
def test_dhatus_expanded_to_50_common_roots(client):
    r = client.get("/api/v3/morphology/tinanta/dhatus")
    data = r.json()
    assert len(data["dhatus"]) >= 50


@pytest.mark.xfail(reason="v1.1 gap: no /tinanta/probe endpoint")
def test_tinanta_probe_endpoint_exists(client):
    r = client.get("/api/v3/morphology/tinanta/probe")
    assert r.status_code == 200