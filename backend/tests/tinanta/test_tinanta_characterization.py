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


def test_paradigm_table_verified_for_bhu_lit(client):
    """bhū / liṭ / parasmaipada: all 9 cells populated via extended conjugation."""
    r = client.get(
        "/api/v3/morphology/tinanta/paradigm",
        params={"dhatu": "bhū", "lakara": "liṭ", "pada": "parasmaipada"},
    )
    assert r.status_code == 200
    data = r.json()
    sources = {c["source"] for row in data["rows"] for c in row["cells"]}
    assert sources == {"table"}


def test_dhatus_endpoint_lists_50_roots(client):
    """Verify /tinanta/dhatus reflects Phase 2a expansion to 50 roots."""
    r = client.get("/api/v3/morphology/tinanta/dhatus")
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data["dhatus"], list)
    assert len(data["dhatus"]) == 50


def test_dhatus_expanded_to_50_common_roots(client):
    r = client.get("/api/v3/morphology/tinanta/dhatus")
    data = r.json()
    assert len(data["dhatus"]) >= 50


def test_tinanta_probe_endpoint_exists(client):
    r = client.get("/api/v3/morphology/tinanta/probe")
    assert r.status_code == 200
    data = r.json()
    assert data["conjugate_ok"] is True
    assert data["paradigm_ok"] is True
    assert data["dhatus_ok"] is True
    assert data["dhatupatha_count"] == 50


def test_extended_vidhiling_and_lit_top_roots(client):
    r_opt = client.get(
        "/api/v3/morphology/tinanta",
        params={
            "dhatu": "kṛ",
            "lakara": "vidhiliṅ",
            "purusha": "prathama_purusha",
            "vacana": "ekavacana",
            "pada": "parasmaipada",
        },
    )
    assert r_opt.status_code == 200
    assert r_opt.json()["surface"] == "kuryāt"

    r_perf = client.get(
        "/api/v3/morphology/tinanta",
        params={
            "dhatu": "gam",
            "lakara": "liṭ",
            "purusha": "prathama_purusha",
            "vacana": "ekavacana",
            "pada": "parasmaipada",
        },
    )
    assert r_perf.status_code == 200
    assert r_perf.json()["surface"] == "jagāma"