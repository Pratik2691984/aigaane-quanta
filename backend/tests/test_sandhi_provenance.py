"""Tests for non-gating CandidateProvenance recording in _sandhi_gen (Session 2)."""

import sys
from pathlib import Path

_ENGINE_DIR = Path(__file__).resolve().parent.parent / "engine"
if str(_ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(_ENGINE_DIR))

from _prakriya import DerivationState
from _sandhi_gen import combine_sandhi, invert_sandhi


def test_combine_sandhi_records_provenance_and_preserves_output():
    expected, status = combine_sandhi("hima", "ālayaḥ", state=None)
    assert status is None
    assert expected == [("himālayaḥ", "savarna_dirgha", "6.1.101", 0.95)]

    state = DerivationState(derivation_id="prov-fwd-1")
    got, status2 = combine_sandhi("hima", "ālayaḥ", state=state)
    assert status2 is None
    assert got == expected
    assert state.applications == []
    assert len(state.candidates) == 1
    ev = state.candidates[0]
    assert ev.direction == "forward"
    assert ev.candidate_surface == "himālayaḥ"
    assert ev.sutra_id == "6.1.101"
    assert ev.candidate_order == 0
    assert ev.source_inputs == "hima + ālayaḥ"


def test_combine_sandhi_records_multiple_candidates_in_order():
    state = DerivationState(derivation_id="prov-fwd-multi")
    cands, status = combine_sandhi("iti", "api", state=state)
    assert status is None
    assert len(cands) == len(state.candidates)
    assert len(state.candidates) >= 2
    assert [c.candidate_order for c in state.candidates] == list(range(len(cands)))
    assert all(c.direction == "forward" for c in state.candidates)
    assert state.applications == []


def test_invert_sandhi_records_inverse_provenance_without_applications():
    state = DerivationState(derivation_id="prov-inv-1")
    splits, status = invert_sandhi("ityapi", state=state)
    assert status is None
    assert len(splits) >= 1
    assert state.applications == []
    assert len(state.candidates) == len(splits)
    assert all(c.direction == "inverse" for c in state.candidates)
    assert all(c.source_inputs == "ityapi" for c in state.candidates)


def test_combine_api_include_provenance_flag():
    from fastapi.testclient import TestClient
    from backend.api.main import app

    client = TestClient(app)
    r_default = client.post(
        "/api/v3/sandhi/combine",
        json={"left": "hima", "right": "ālayaḥ"},
    )
    assert r_default.status_code == 200
    assert "provenance" not in r_default.json()

    r_prov = client.post(
        "/api/v3/sandhi/combine",
        json={"left": "hima", "right": "ālayaḥ", "include_provenance": True},
    )
    assert r_prov.status_code == 200
    body = r_prov.json()
    assert "provenance" in body
    assert len(body["provenance"]) >= 1
    assert body["provenance"][0]["direction"] == "forward"
    assert body["provenance"][0]["sutra_id"] == "6.1.101"


def test_split_api_include_provenance_flag():
    from fastapi.testclient import TestClient
    from backend.api.main import app

    client = TestClient(app)
    r_default = client.post(
        "/api/v3/sandhi/split",
        json={"text": "ityapi"},
    )
    assert r_default.status_code == 200
    assert "provenance" not in r_default.json()

    r_prov = client.post(
        "/api/v3/sandhi/split",
        json={"text": "ityapi", "include_provenance": True},
    )
    assert r_prov.status_code == 200
    body = r_prov.json()
    assert "provenance" in body
    assert len(body["provenance"]) >= 1
    assert body["provenance"][0]["direction"] == "inverse"
