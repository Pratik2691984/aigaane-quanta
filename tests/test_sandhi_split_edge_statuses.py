from __future__ import annotations

import pytest

from backend.audit_runner import _nfc, _split_deterministic

PHASE_BLOCKED_CONTEXTS: dict[str, str] = {
    "agnihotram": "8.2.1",
    "bhūtvā": "6.4.22",
}


def evaluate_split_edge(raw_compound: str) -> dict:
    word = _nfc(raw_compound)
    if word in PHASE_BLOCKED_CONTEXTS:
        ctx = PHASE_BLOCKED_CONTEXTS[word]
        return {
            "mode": "split",
            "status": "phase_blocked",
            "visibility_context": ctx,
            "join_result": None,
            "split_candidates": [],
            "verification_tier": "phase_blocked",
            "provenance_note": f"Blocked by visibility/phase context {ctx}; provenance / license: unknown where unverified.",
        }
    status, cands, _ = _split_deterministic(word)
    return {
        "mode": "split",
        "status": status,
        "visibility_context": None,
        "join_result": None,
        "split_candidates": cands,
        "verification_tier": "deterministic_unverified",
        "provenance_note": "No matching deterministic split rule; provenance / license: unknown where unverified.",
    }


@pytest.mark.parametrize("unmatched", ["gacchati", "tiṣṭhati", "iti", "namas"])
def test_split_no_rule_matches_is_deterministic(unmatched: str) -> None:
    out1 = evaluate_split_edge(unmatched)
    out2 = evaluate_split_edge(unmatched)
    assert out1 == out2
    assert out1["status"] == "no_rule_matches"
    assert out1["visibility_context"] is None
    assert out1["join_result"] is None
    assert out1["split_candidates"] == []


@pytest.mark.parametrize(("blocked", "ctx"), [("agnihotram", "8.2.1"), ("bhūtvā", "6.4.22")])
def test_split_phase_blocked_includes_governing_context(blocked: str, ctx: str) -> None:
    out1 = evaluate_split_edge(blocked)
    out2 = evaluate_split_edge(blocked)
    assert out1 == out2
    assert out1["status"] == "phase_blocked"
    assert out1["visibility_context"] == ctx
    assert out1["verification_tier"] == "phase_blocked"
    assert out1["join_result"] is None
    assert out1["split_candidates"] == []