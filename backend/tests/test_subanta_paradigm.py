from pathlib import Path
import sys
from fastapi.testclient import TestClient

ROOT = Path(r"C:\aigaane-quanta")
BACKEND = ROOT / "backend"
ENGINE = BACKEND / "engine"

for p in (str(ROOT), str(BACKEND), str(ENGINE)):
    if p not in sys.path:
        sys.path.insert(0, p)

from subanta import paradigm, decline, list_stems  # noqa: E402
from backend.api.main import app  # noqa: E402


def test_paradigm_matrix_shape_and_vibhaktis():
    p = paradigm("deva", "pullinga")
    assert p["stem"] == "deva"
    assert p["linga"] == "pullinga"
    assert len(p["rows"]) == 8
    for row in p["rows"]:
        assert len(row["cells"]) == 3


def test_decline_neuter_and_feminine():
    nom_sg_n = decline("phala", "napumsakalinga", "prathama", "ekavacana")
    assert nom_sg_n["surface"] == "phalam"

    nom_sg_f = decline("latā", "strilinga", "prathama", "ekavacana")
    assert nom_sg_f["surface"] == "latā"


def test_subanta_paradigm_and_stems_endpoints():
    client = TestClient(app)
    r_stems = client.get("/api/v3/morphology/subanta/stems")
    assert r_stems.status_code == 200
    assert len(r_stems.json()["stems"]) >= 3

    r_par = client.get(
        "/api/v3/morphology/subanta/paradigm",
        params={"stem": "phala", "linga": "napumsakalinga"},
    )
    assert r_par.status_code == 200
    assert len(r_par.json()["rows"]) == 8