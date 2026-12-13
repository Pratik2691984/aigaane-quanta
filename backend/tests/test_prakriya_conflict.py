"""Unit tests for RuleConflictResolver (Tripādī Path B — Session B1)."""

import sys
from pathlib import Path

_ENGINE_DIR = Path(__file__).resolve().parent.parent / "engine"
if str(_ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(_ENGINE_DIR))

from _prakriya import CompetingRuleSpec, DerivationState, RuleConflictResolver


def test_apavada_beats_later_utsarga_and_records_rejection():
    resolver = RuleConflictResolver()
    state = DerivationState(derivation_id="b1-apavada", environment="sandhi-test")
    general_later = CompetingRuleSpec(
        sutra_id="6.1.101",
        rule_name="savarna_dirgha",
        is_apavada=False,
        is_nitya=True,
        is_antaranga=False,
        sutra_order=101,
    )
    exception_earlier = CompetingRuleSpec(
        sutra_id="6.1.94",
        rule_name="pararupa_exception",
        is_apavada=True,
        is_nitya=False,
        is_antaranga=False,
        sutra_order=94,
    )
    winner = resolver.resolve([general_later, exception_earlier], state=state)
    assert winner is not None
    assert winner.sutra_id == "6.1.94"
    assert len(state.rejections) == 1
    assert state.rejections[0].sutra_id == "6.1.101"
    assert state.rejections[0].reason == "superseded"


def test_nitya_and_antaranga_precedence_over_utsarga():
    resolver = RuleConflictResolver()
    nitya_rule = CompetingRuleSpec(
        sutra_id="8.2.39",
        rule_name="jastva_nitya",
        is_nitya=True,
        is_antaranga=False,
        sutra_order=39,
    )
    anitya_rule = CompetingRuleSpec(
        sutra_id="8.3.36",
        rule_name="va_sari_optional",
        is_nitya=False,
        is_antaranga=True,
        sutra_order=80,
    )
    assert resolver.resolve([anitya_rule, nitya_rule]).sutra_id == "8.2.39"

    antaranga_rule = CompetingRuleSpec(
        sutra_id="7.3.84",
        rule_name="guna_antaranga",
        is_antaranga=True,
        sutra_order=84,
    )
    bahiranga_rule = CompetingRuleSpec(
        sutra_id="6.1.87",
        rule_name="ad_guna_bahiranga",
        is_antaranga=False,
        sutra_order=87,
    )
    assert resolver.resolve([bahiranga_rule, antaranga_rule]).sutra_id == "7.3.84"


def test_vipratisedha_1_4_2_breaks_equal_strength_tie_by_later_sutra():
    resolver = RuleConflictResolver()
    earlier = CompetingRuleSpec(sutra_id="6.1.77", rule_name="yan", sutra_order=77)
    later = CompetingRuleSpec(sutra_id="6.1.87", rule_name="guna", sutra_order=87)
    winner = resolver.resolve([earlier, later])
    assert winner is not None
    assert winner.sutra_id == "6.1.87"
