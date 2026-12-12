"""Unit tests for event-based DerivationState (Tripādī Session 1)."""

from backend.engine._prakriya import (
    DerivationState,
    RuleApplication,
    RuleRejection,
)


def test_derivation_state_initial_and_context_transition():
    state = DerivationState(derivation_id="drv-001", current_form="tat + iti")
    assert state.applications == []
    assert state.rejections == []
    assert state.active_visibility_context == "main"
    assert state.is_tripadi() is False
    assert state.applied_sutras() == []
    assert state.rejected_sutras() == []

    state.set_visibility_context("tripadi")
    assert state.active_visibility_context == "tripadi"
    assert state.is_tripadi() is True
    assert len(state.applications) == 0


def test_record_application_preserves_duplicates_and_order():
    state = DerivationState(derivation_id="drv-002")
    spans = [(0, 1), (3, 4), (0, 2)]
    for idx, span in enumerate(spans):
        state.record_application(
            RuleApplication(
                sutra_id="6.1.87",
                operation_id=f"op-{idx}",
                input_snapshot=f"in-{idx}",
                output_snapshot=f"out-{idx}",
                target_span=span,
                application_order=idx,
                visibility_context="main",
            )
        )

    assert len(state.applications) == 3
    assert state.applied_sutras() == ["6.1.87", "6.1.87", "6.1.87"]
    assert [app.target_span for app in state.applications] == spans
    assert [app.application_order for app in state.applications] == [0, 1, 2]
    assert state.next_application_order() == 3


def test_record_rejection_carries_reason_and_context():
    state = DerivationState(derivation_id="drv-003")
    state.record_rejection(
        RuleRejection(
            sutra_id="8.2.39",
            reason="ineligible",
            environment="word-boundary",
            visibility_context="main",
        )
    )
    state.record_rejection(
        RuleRejection(
            sutra_id="8.4.40",
            reason="blocked",
            environment="word-boundary",
            visibility_context="main",
        )
    )

    assert len(state.rejections) == 2
    assert state.rejected_sutras() == ["8.2.39", "8.4.40"]
    assert state.rejections[0].reason == "ineligible"
    assert state.rejections[1].reason == "blocked"
