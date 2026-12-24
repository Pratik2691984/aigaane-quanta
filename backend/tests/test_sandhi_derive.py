"""Unit tests for sequential derive_sandhi (Tripādī Path B — Sessions B2 & B3)."""

import sys
from pathlib import Path

_ENGINE_DIR = Path(__file__).resolve().parent.parent / "engine"
if str(_ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(_ENGINE_DIR))

import pytest
from _prakriya import DerivationState
from _sandhi_gen import combine_sandhi, derive_sandhi


def test_derive_sandhi_tat_iti_records_rule_application():
    state = DerivationState(derivation_id="b2-tat-iti", current_form="tat + iti")
    state.set_visibility_context("tripadi")
    res = derive_sandhi("tat", "iti", state=state)
    assert res == ("taditi", "jastva", "8.2.39", 0.95)
    assert state.current_form == "taditi"
    assert state.candidates == []
    assert len(state.applications) == 1
    app = state.applications[0]
    assert app.sutra_id == "8.2.39"
    assert app.input_snapshot == "tat + iti"
    assert app.output_snapshot == "taditi"
    assert app.application_order == 0


def test_derive_sandhi_ineligible_before_voiceless_sibilant():
    state = DerivationState(derivation_id="b2-ineligible", current_form="tat + sarvam")
    res = derive_sandhi("tat", "sarvam", state=state)
    assert res is None
    assert state.applications == []


def test_derive_sandhi_does_not_alter_combine_sandhi_null_state():
    cands, status = combine_sandhi("tat", "iti", state=None)
    assert status is None
    assert any(c == ("taditi", "jastva", "8.2.39", 0.95) for c in cands)


@pytest.mark.parametrize(
    "left,right,expected_surface,expected_rule,expected_sutra,requires_tripadi",
    [
        ("hima", "ālayaḥ", "himālayaḥ", "savarna_dirgha", "6.1.101", False),
        ("deva", "indraḥ", "devendraḥ", "guna", "6.1.87", False),
        ("eka", "ekam", "ekaikam", "vrddhi", "6.1.88", False),
        ("iti", "api", "ityapi", "iko_yan_aci", "6.1.77", False),
        ("tat", "ca", "tacca", "ścutva", "8.4.40", True),
    ],
)
def test_derive_sandhi_covers_core_sandhi_families(
    left, right, expected_surface, expected_rule, expected_sutra, requires_tripadi
):
    state = DerivationState(derivation_id=f"b3-{left}-{right}", current_form=f"{left} + {right}")
    if requires_tripadi:
        state.set_visibility_context("tripadi")
    res = derive_sandhi(left, right, state=state)
    assert res is not None
    assert res[0] == expected_surface
    assert res[1] == expected_rule
    assert res[2] == expected_sutra
    assert len(state.applications) == 1
    assert state.applications[0].sutra_id == expected_sutra
    assert state.current_form == expected_surface
def test_derive_sandhi_8_2_1_tripadi_gate_main_vs_tripadi():
    state_main = DerivationState(derivation_id="b4-main", current_form="tat + iti")
    assert state_main.active_visibility_context == "main"
    res_main = derive_sandhi("tat", "iti", state=state_main)
    assert res_main is None
    assert state_main.applications == []
    assert len(state_main.rejections) == 1
    assert state_main.rejections[0].sutra_id == "8.2.39"
    assert state_main.rejections[0].reason == "blocked"

    state_tripadi = DerivationState(
        derivation_id="b4-tripadi",
        current_form="tat + iti",
        active_visibility_context="tripadi",
    )
    res_tripadi = derive_sandhi("tat", "iti", state=state_tripadi)
    assert res_tripadi == ("taditi", "jastva", "8.2.39", 0.95)
    assert len(state_tripadi.applications) == 1
    assert state_tripadi.applications[0].sutra_id == "8.2.39"


def test_derive_sandhi_sapadasaptadhyayee_fires_in_main_context():
    state_main = DerivationState(derivation_id="b4-main-guna", current_form="deva + indraḥ")
    res = derive_sandhi("deva", "indraḥ", state=state_main)
    assert res == ("devendraḥ", "guna", "6.1.87", 0.95)
    assert len(state_main.applications) == 1
    assert state_main.applications[0].sutra_id == "6.1.87"
    assert state_main.rejections == []


def test_derive_sandhi_gate_leaves_combine_sandhi_untouched():
    cands, status = combine_sandhi("tat", "iti", state=None)
    assert status is None
    assert any(c == ("taditi", "jastva", "8.2.39", 0.95) for c in cands)
def test_derive_sandhi_6_1_86_satva_tuk_independent_of_tripadi():
    state = DerivationState(
        derivation_id="b5-satva-tuk",
        current_form="tat + ca",
        active_visibility_context="satva_tuk",
    )
    res = derive_sandhi("tat", "ca", state=state)
    assert res is None
    assert state.applications == []
    assert len(state.rejections) == 1
    assert state.rejections[0].sutra_id == "8.4.40"
    assert state.rejections[0].reason == "blocked"
    assert state.rejections[0].visibility_context == "satva_tuk"


def test_derive_sandhi_satva_tuk_does_not_block_adhyaya_6_rules():
    state = DerivationState(
        derivation_id="b5-satva-tuk-guna",
        current_form="deva + indraḥ",
        active_visibility_context="satva_tuk",
    )
    res = derive_sandhi("deva", "indraḥ", state=state)
    assert res == ("devendraḥ", "guna", "6.1.87", 0.95)
    assert len(state.applications) == 1
    assert state.rejections == []
def test_derive_sandhi_6_4_22_abhiya_opacity_without_order_gate():
    state = DerivationState(
        derivation_id="b6-abhiya-opaque",
        current_form="rāmaḥ + gacchati",
        active_visibility_context="abhiya",
    )
    res_blocked = derive_sandhi("rāmaḥ", "gacchati", state=state)
    assert res_blocked is None
    assert state.applications == []
    assert len(state.rejections) == 1
    assert state.rejections[0].sutra_id == "8.2.66"
    assert state.rejections[0].visibility_context == "abhiya"

    res_allowed = derive_sandhi("deva", "indraḥ", state=state)
    assert res_allowed == ("devendraḥ", "guna", "6.1.87", 0.95)
    assert len(state.applications) == 1
    assert state.applications[0].sutra_id == "6.1.87"


def test_derive_sandhi_abhiya_does_not_affect_combine_sandhi():
    cands, status = combine_sandhi("rāmaḥ", "gacchati", state=None)
    assert status is None
    assert any(c[1] == "visarga_o" for c in cands)
def test_derive_api_sutras_fired_in_main_and_tripadi_contexts():
    from fastapi.testclient import TestClient
    from backend.api.main import app

    client = TestClient(app)

    r_main = client.post(
        "/api/v3/sandhi/derive",
        json={"left": "deva", "right": "indraḥ", "visibility_context": "main"},
    )
    assert r_main.status_code == 200
    body_main = r_main.json()
    assert body_main["derived"]["surface"] == "devendraḥ"
    assert body_main["sutras_fired"] == ["6.1.87"]
    assert len(body_main["applications"]) == 1

    r_tripadi = client.post(
        "/api/v3/sandhi/derive",
        json={"left": "tat", "right": "iti", "visibility_context": "tripadi"},
    )
    assert r_tripadi.status_code == 200
    body_tripadi = r_tripadi.json()
    assert body_tripadi["derived"]["surface"] == "taditi"
    assert body_tripadi["sutras_fired"] == ["8.2.39"]


def test_derive_api_blocks_tripadi_sutra_in_main_context():
    from fastapi.testclient import TestClient
    from backend.api.main import app

    client = TestClient(app)
    r = client.post(
        "/api/v3/sandhi/derive",
        json={"left": "tat", "right": "iti", "visibility_context": "main"},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["derived"] is None
    assert body["sutras_fired"] == []
    assert body["applications"] == []


def test_derive_api_rejects_empty_sides():
    from fastapi.testclient import TestClient
    from backend.api.main import app

    client = TestClient(app)
    r = client.post("/api/v3/sandhi/derive", json={"left": "   ", "right": "iti"})
    assert r.status_code == 400


def test_derive_api_supports_satva_tuk_and_abhiya_contexts():
    from fastapi.testclient import TestClient
    from backend.api.main import app

    client = TestClient(app)
    r_satva = client.post(
        "/api/v3/sandhi/derive",
        json={"left": "tat", "right": "ca", "visibility_context": "satva_tuk"},
    )
    assert r_satva.status_code == 200
    assert r_satva.json()["derived"] is None
    assert r_satva.json()["sutras_fired"] == []

    r_abhiya = client.post(
        "/api/v3/sandhi/derive",
        json={"left": "rāmaḥ", "right": "gacchati", "visibility_context": "abhiya"},
    )
    assert r_abhiya.status_code == 200
    assert r_abhiya.json()["derived"] is None
    assert r_abhiya.json()["sutras_fired"] == []


def test_derive_api_leaves_combine_endpoint_contract_unchanged():
    from fastapi.testclient import TestClient
    from backend.api.main import app

    client = TestClient(app)
    r = client.post("/api/v3/sandhi/combine", json={"left": "hima", "right": "ālayaḥ"})
    assert r.status_code == 200
    assert "provenance" not in r.json()
    assert r.json()["candidates"][0]["sutra"] == "6.1.101"
# --- Tripadi v1.0: RuleConflictResolver dispatch verification ---

def test_derive_sandhi_resolver_supersedes_loser_not_first_match(monkeypatch):
    """derive_sandhi must resolve competing steps via RuleConflictResolver, not first-match."""
    import backend.engine._sandhi_gen as sg
    from backend.engine._prakriya import DerivationState

    def _stub_guna(lft, rgt):
        return ("STUB-GUNA", "guna", "6.1.87", 0.95, (0, 1))

    def _stub_vrddhi(lft, rgt):
        return ("STUB-VRDDHI", "vrddhi", "6.1.88", 0.95, (0, 1))

    monkeypatch.setattr(sg, "_SEQUENTIAL_SANDHI_STEPS", (_stub_guna, _stub_vrddhi))

    state = DerivationState(derivation_id="test-resolver-dispatch-1")
    state.set_visibility_context("main")

    result = sg.derive_sandhi("a", "i", state)

    assert result is not None
    assert result[0] == "STUB-VRDDHI"
    assert result[2] == "6.1.88"
    assert state.applied_sutras() == ["6.1.88"]
    assert any(
        r.sutra_id == "6.1.87" and r.reason == "superseded"
        for r in state.rejections
    )


def test_derive_sandhi_blocked_still_blocked_not_superseded():
    """Visibility gates must block Tripādī rules in main context rather than marking superseded."""
    import backend.engine._sandhi_gen as sg
    from backend.engine._prakriya import DerivationState

    state = DerivationState(derivation_id="test-resolver-blocked-1")
    state.set_visibility_context("main")

    result = sg.derive_sandhi("tat", "iti", state)

    assert result is None
    assert any(
        r.sutra_id == "8.2.39" and r.reason == "blocked"
        for r in state.rejections
    )


def test_derive_sandhi_combine_invert_unchanged():
    """Wiring RuleConflictResolver into derive_sandhi must leave combine_sandhi and invert_sandhi unchanged."""
    import backend.engine._sandhi_gen as sg

    cands, status = sg.combine_sandhi("deva", "indrah")
    splits, inv_status = sg.invert_sandhi("devendrah")
    splits_again, inv_status_again = sg.invert_sandhi("devendrah")
    assert status is None
    assert any(c[2] == "6.1.87" for c in cands)
    assert inv_status in (None, "no_rule_matches")
    assert splits == splits_again and inv_status == inv_status_again
    if splits:
        assert any(s[2] == "6.1.87" for s in splits)
# --- Tripadi v1.0: DerivationOrchestrator verification ---

def test_orchestrator_status_labels():
    from backend.engine._orchestrator import DerivationOrchestrator, DerivationRequest

    orch = DerivationOrchestrator()

    ok = orch.derive(DerivationRequest(left="deva", right="indrah", visibility_context="main"))
    assert ok.derived is not None
    surface = ok.derived[0] if isinstance(ok.derived, (tuple, list)) else ok.derived.surface
    assert surface == "devendrah"
    assert ok.sutras_fired == ["6.1.87"]
    assert ok.status in ("Golden case", "Deterministic (unverified)")
    assert ok.engine_version and ok.git_commit

    uncovered = orch.derive(DerivationRequest(left="tat", right="iti", visibility_context="main"))
    assert uncovered.derived is None
    assert uncovered.status.startswith("Phase-blocked (")
    assert any(r.reason == "blocked" for r in uncovered.rejections)


def test_orchestrator_tripadi_still_works():
    from backend.engine._orchestrator import DerivationOrchestrator, DerivationRequest

    out = DerivationOrchestrator().derive(
        DerivationRequest(left="tat", right="iti", visibility_context="tripadi")
    )
    assert out.derived is not None
    surface = out.derived[0] if isinstance(out.derived, (tuple, list)) else out.derived.surface
    assert surface == "taditi"
    assert out.sutras_fired == ["8.2.39"]
