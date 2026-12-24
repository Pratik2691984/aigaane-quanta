from __future__ import annotations

import pytest

from backend.audit_runner import _join_deterministic, _split_deterministic


@pytest.mark.parametrize(
    ("left", "right", "expected_combined", "expected_sutra"),
    [
        ("iti", "ādi", "ityādi", "6.1.77"),
        ("madhu", "ari", "madhvari", "6.1.77"),
        ("pitṛ", "ādeśa", "pitrādeśa", "6.1.77"),
        ("ḷ", "ākṛti", "lākṛti", "6.1.77"),
        ("rāma", "eva", "rāmaiva", "6.1.88"),
        ("sadā", "eka", "sadāika", "6.1.88"),
        ("mahā", "ojas", "mahaujas", "6.1.88"),
    ],
)
def test_yan_and_vrddhi_join_deterministic(
    left: str,
    right: str,
    expected_combined: str,
    expected_sutra: str,
) -> None:
    first = _join_deterministic(left, right)
    second = _join_deterministic(left, right)
    assert first == second
    status, combined, sutra_id, _, ok = first
    assert ok is True
    assert status == "rule_applied"
    assert combined == expected_combined
    assert sutra_id == expected_sutra


@pytest.mark.parametrize(
    ("compound", "expected_left", "expected_right", "expected_sutra"),
    [
        ("ityādi", "iti", "ādi", "6.1.77"),
        ("madhvari", "madhu", "ari", "6.1.77"),
        ("pitrādeśa", "pitṛ", "ādeśa", "6.1.77"),
        ("lākṛti", "ḷ", "ākṛti", "6.1.77"),
        ("rāmaiva", "rāma", "eva", "6.1.88"),
        ("sadāika", "sadā", "eka", "6.1.88"),
        ("mahaujas", "mahā", "ojas", "6.1.88"),
    ],
)
def test_yan_and_vrddhi_split_round_trip(
    compound: str,
    expected_left: str,
    expected_right: str,
    expected_sutra: str,
) -> None:
    status_a, cands_a, amb_a = _split_deterministic(compound)
    status_b, cands_b, amb_b = _split_deterministic(compound)
    assert status_a == status_b
    assert cands_a == cands_b
    assert amb_a == amb_b
    assert len(cands_a) >= 1
    top = cands_a[0]
    assert top["left"] == expected_left
    assert top["right"] == expected_right
    assert top["sutra_id"] == expected_sutra

    fwd_status, fwd_combined, fwd_sutra, _, fwd_ok = _join_deterministic(top["left"], top["right"])
    assert fwd_ok is True
    assert fwd_status == "rule_applied"
    assert fwd_sutra == expected_sutra
    assert fwd_combined == compound


def test_yan_rejects_homorganic_vowel_pair() -> None:
    status, _, _, _, ok = _join_deterministic("iti", "iva")
    assert status == "no_rule_matches"
    assert ok is False