"""Dedicated tests for 6.1.78 eco 'yavāyāvaḥ (e/o/ai/au → ay/av/āy/āv before vowel)."""

import sys
from pathlib import Path

_ENGINE_DIR = Path(__file__).resolve().parent.parent / "engine"
if str(_ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(_ENGINE_DIR))

import pytest
from _orchestrator import DerivationOrchestrator, DerivationRequest


@pytest.mark.parametrize(
    "left,right,expected_surface,expected_sutra",
    [
        ("hare", "iha", "harayiha", "6.1.78"),
        ("viṣṇo", "iha", "viṣṇaviha", "6.1.78"),
        ("guro", "atra", "guravatra", "6.1.78"),
        ("tau", "iha", "tāviha", "6.1.78"),
        ("kai", "atra", "kāyatra", "6.1.78"),
    ],
)
def test_sandhi_6_1_78_derives_expected_surface(left, right, expected_surface, expected_sutra):
    orch = DerivationOrchestrator()
    res = orch.derive(
        DerivationRequest(
            left=left,
            right=right,
            visibility_context="main",
        )
    )
    assert res.derived is not None
    surface = res.derived[0] if isinstance(res.derived, (tuple, list)) else getattr(res.derived, "surface", None)
    assert surface == expected_surface
    sutra = res.derived[2] if isinstance(res.derived, (tuple, list)) else getattr(res.derived, "sutra", None)
    assert sutra == expected_sutra


def test_tau_ubhau_current_conflict_resolution_preserved():
    orch = DerivationOrchestrator()
    res = orch.derive(
        DerivationRequest(
            left="tau",
            right="ubhau",
            visibility_context="main",
        )
    )
    assert res.derived is not None
    surface = res.derived[0] if isinstance(res.derived, (tuple, list)) else getattr(res.derived, "surface", None)
    assert surface == "taūbhau"
