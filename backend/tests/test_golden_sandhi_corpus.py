import sys
from pathlib import Path

ENGINE_DIR = Path(__file__).resolve().parents[1] / "engine"
if str(ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINE_DIR))

from _golden_corpus import GOLDEN_SANDHI_CORPUS, golden_sandhi_pairs
from _orchestrator import DerivationOrchestrator, DerivationRequest


def test_golden_sandhi_corpus_schema_and_review_gate():
    assert len(GOLDEN_SANDHI_CORPUS) >= 8
    seen_ids = set()
    for entry in GOLDEN_SANDHI_CORPUS:
        assert entry.entry_id and entry.entry_id not in seen_ids
        seen_ids.add(entry.entry_id)
        assert entry.left.strip() and entry.right.strip()
        assert entry.expected_surface.strip()
        assert entry.rule.strip() and entry.sutra.strip()
        assert entry.source_ref.strip()
        # Per docs/TRIPADI_ACCEPTANCE.md, external scholarly review is still pending.
        assert entry.expert_reviewed is False

    pairs = golden_sandhi_pairs()
    assert ("deva", "indraḥ", "6.1.87") in pairs
    assert ("hima", "ālayaḥ", "6.1.101") in pairs


def test_orchestrator_uses_frozen_golden_corpus_label():
    orch = DerivationOrchestrator()
    res = orch.derive(DerivationRequest(left="deva", right="indraḥ", visibility_context="main"))
    assert res.status == "Golden case"


def test_every_golden_corpus_entry_derives_with_golden_label():
    orch = DerivationOrchestrator()
    for entry in GOLDEN_SANDHI_CORPUS:
        ctx = entry.visibility_context
        res = orch.derive(
            DerivationRequest(
                left=entry.left,
                right=entry.right,
                visibility_context=ctx,
            )
        )
        assert res.status == "Golden case", f"Expected Golden case for {entry.entry_id} ({ctx}), got {res.status}"
        assert res.derived is not None, f"Expected derived result for {entry.entry_id}"
        surface = res.derived[0] if isinstance(res.derived, (tuple, list)) else getattr(res.derived, "surface", None)
        assert surface == entry.expected_surface, (
            f"{entry.entry_id}: expected {entry.expected_surface!r}, got {surface!r}"
        )
