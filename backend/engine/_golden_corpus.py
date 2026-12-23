from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class GoldenSandhiEntry:
    """Test-covered sandhi corpus entry (NOT expert-verified until scholarly sign-off)."""

    entry_id: str
    left: str
    right: str
    expected_surface: str
    rule: str
    sutra: str
    source_ref: str
    expert_reviewed: bool = False
    visibility_context: str = "main"  # "tripadi" for 8.2.1-8.4.68


# Curated test-covered entries from sandhi derive/roundtrip suites.
# Per docs/TRIPADI_ACCEPTANCE.md, expert_reviewed remains False until
# independent external scholarly review is documented.
GOLDEN_SANDHI_CORPUS: tuple[GoldenSandhiEntry, ...] = (
    GoldenSandhiEntry(
        entry_id="GC-6.1.101-01",
        left="hima",
        right="ālayaḥ",
        expected_surface="himālayaḥ",
        rule="savarna_dirgha",
        sutra="6.1.101",
        source_ref="Aṣṭādhyāyī 6.1.101 (akaḥ savarṇe dīrghaḥ); test_sandhi_roundtrip.COMBINE_CASES",
    ),
    GoldenSandhiEntry(
        entry_id="GC-6.1.101-02",
        left="vidyā",
        right="ālaya",
        expected_surface="vidyālaya",
        rule="savarna_dirgha",
        sutra="6.1.101",
        source_ref="Aṣṭādhyāyī 6.1.101 (akaḥ savarṇe dīrghaḥ); sandhi combine golden vector",
    ),
    GoldenSandhiEntry(
        entry_id="GC-6.1.87-01",
        left="deva",
        right="indraḥ",
        expected_surface="devendraḥ",
        rule="guna",
        sutra="6.1.87",
        source_ref="Aṣṭādhyāyī 6.1.87 (ād guṇaḥ); test_sandhi_roundtrip.COMBINE_CASES",
    ),
    GoldenSandhiEntry(
        entry_id="GC-6.1.87-02",
        left="deva",
        right="indrah",
        expected_surface="devendrah",
        rule="guna",
        sutra="6.1.87",
        source_ref="Aṣṭādhyāyī 6.1.87 (ād guṇaḥ); test_sandhi_derive canonical/ASCII pair",
    ),
    GoldenSandhiEntry(
        entry_id="GC-6.1.88-01",
        left="eka",
        right="ekam",
        expected_surface="ekaikam",
        rule="vrddhi",
        sutra="6.1.88",
        source_ref="Aṣṭādhyāyī 6.1.88 (vṛddhir eci); test_sandhi_derive vector",
    ),
    GoldenSandhiEntry(
        entry_id="GC-6.1.77-01",
        left="iti",
        right="api",
        expected_surface="ityapi",
        rule="iko_yan_aci",
        sutra="6.1.77",
        source_ref="Aṣṭādhyāyī 6.1.77 (iko yaṇ aci); test_sandhi_roundtrip.COMBINE_CASES",
    ),
    GoldenSandhiEntry(
        entry_id="GC-8.4.40-01", visibility_context="tripadi",
        left="tat",
        right="ca",
        expected_surface="tacca",
        rule="ścutva",
        sutra="8.4.40",
        source_ref="Aṣṭādhyāyī 8.4.40 (stoḥ ścunā ścuḥ); test_sandhi_roundtrip.COMBINE_CASES",
    ),
    GoldenSandhiEntry(
        entry_id="GC-8.2.39-01", visibility_context="tripadi",
        left="tat",
        right="iti",
        expected_surface="taditi",
        rule="jastva",
        sutra="8.2.39",
        source_ref="Aṣṭādhyāyī 8.2.39 / 8.2.39-8.4.68 Tripādī jastva vector",
    ),
)


def golden_sandhi_pairs() -> set[tuple[str, str, str]]:
    """Return (left, right, sutra) tuples for orchestrator 'Golden case' labeling."""
    return {(e.left, e.right, e.sutra) for e in GOLDEN_SANDHI_CORPUS}
