"""Academic verification & acceptance checks for Tripādī Path B (Session B8)."""

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent.parent.parent
_ENGINE_DIR = Path(__file__).resolve().parent.parent / "engine"
if str(_ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(_ENGINE_DIR))

from _prakriya import DerivationState
from _sandhi_gen import derive_sandhi


def test_tripadi_acceptance_doc_exists_and_states_tag_gate():
    doc = _REPO_ROOT / "docs" / "TRIPADI_ACCEPTANCE.md"
    assert doc.exists()
    content = doc.read_text(encoding="utf-8")
    assert "8.2.1" in content
    assert "6.1.86" in content
    assert "6.4.22" in content
    assert "tripadi-v0.9" in content
    assert "tripadi-v1.0" in content


def test_sequential_derivation_distinguishes_main_and_tripadi_contexts():
    state_main = DerivationState(derivation_id="b8-main", current_form="tat + iti")
    assert derive_sandhi("tat", "iti", state=state_main) is None
    assert state_main.applications == []

    state_trip = DerivationState(
        derivation_id="b8-trip",
        current_form="tat + iti",
        active_visibility_context="tripadi",
    )
    out = derive_sandhi("tat", "iti", state=state_trip)
    assert out == ("taditi", "jastva", "8.2.39", 0.95)
    assert [a.sutra_id for a in state_trip.applications] == ["8.2.39"]
