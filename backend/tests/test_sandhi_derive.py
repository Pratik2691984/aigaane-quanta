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
    "left,right,expected_surface,expected_rule,expected_sutra",
    [
        ("hima", "ālayaḥ", "himālayaḥ", "savarna_dirgha", "6.1.101"),
        ("deva", "indraḥ", "devendraḥ", "guna", "6.1.87"),
        ("eka", "ekam", "ekaikam", "vrddhi", "6.1.88"),
        ("iti", "api", "ityapi", "iko_yan_aci", "6.1.77"),
        ("tat", "ca", "tacca", "ścutva", "8.4.40"),
    ],
)
def test_derive_sandhi_covers_core_sandhi_families(
    left, right, expected_surface, expected_rule, expected_sutra
):
    state = DerivationState(derivation_id=f"b3-{left}-{right}", current_form=f"{left} + {right}")
    res = derive_sandhi(left, right, state=state)
    assert res is not None
    assert res[0] == expected_surface
    assert res[1] == expected_rule
    assert res[2] == expected_sutra
    assert len(state.applications) == 1
    assert state.applications[0].sutra_id == expected_sutra
    assert state.current_form == expected_surface
