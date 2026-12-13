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
