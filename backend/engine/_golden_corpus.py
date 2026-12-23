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
    GoldenSandhiEntry(
        entry_id="GC-6.1.101-03",
        left="rāma",
        right="api",
        expected_surface="rāmāpi",
        rule="savarna_dirgha",
        sutra="6.1.101",
        source_ref="Aṣṭādhyāyī 6.1.101; test_sandhi_roundtrip.COMBINE_CASES",
    ),
    GoldenSandhiEntry(
        entry_id="GC-6.1.101-04",
        left="na",
        right="asti",
        expected_surface="nāsti",
        rule="savarna_dirgha",
        sutra="6.1.101",
        source_ref="Aṣṭādhyāyī 6.1.101; test_sandhi_roundtrip.COMBINE_CASES",
    ),
    GoldenSandhiEntry(
        entry_id="GC-6.1.101-05",
        left="kavi",
        right="indraḥ",
        expected_surface="kavīndraḥ",
        rule="savarna_dirgha",
        sutra="6.1.101",
        source_ref="Aṣṭādhyāyī 6.1.101; test_sandhi_roundtrip.COMBINE_CASES",
    ),
    GoldenSandhiEntry(
        entry_id="GC-6.1.101-06",
        left="nadī",
        right="īśaḥ",
        expected_surface="nadīśaḥ",
        rule="savarna_dirgha",
        sutra="6.1.101",
        source_ref="Aṣṭādhyāyī 6.1.101; test_sandhi_roundtrip.COMBINE_CASES",
    ),
    GoldenSandhiEntry(
        entry_id="GC-6.1.101-07",
        left="vadhu",
        right="udayaḥ",
        expected_surface="vadhūdayaḥ",
        rule="savarna_dirgha",
        sutra="6.1.101",
        source_ref="Aṣṭādhyāyī 6.1.101; test_sandhi_roundtrip.COMBINE_CASES",
    ),
    GoldenSandhiEntry(
        entry_id="GC-6.1.87-03",
        left="gaṇa",
        right="īśaḥ",
        expected_surface="gaṇeśaḥ",
        rule="guna",
        sutra="6.1.87",
        source_ref="Aṣṭādhyāyī 6.1.87; test_sandhi_roundtrip.COMBINE_CASES",
    ),
    GoldenSandhiEntry(
        entry_id="GC-6.1.87-04",
        left="sūrya",
        right="udayaḥ",
        expected_surface="sūryodayaḥ",
        rule="guna",
        sutra="6.1.87",
        source_ref="Aṣṭādhyāyī 6.1.87; test_sandhi_roundtrip.COMBINE_CASES",
    ),
    GoldenSandhiEntry(
        entry_id="GC-6.1.87-05",
        left="mahā",
        right="ṛṣiḥ",
        expected_surface="maharṣiḥ",
        rule="guna",
        sutra="6.1.87",
        source_ref="Aṣṭādhyāyī 6.1.87; test_sandhi_roundtrip.COMBINE_CASES",
    ),
    GoldenSandhiEntry(
        entry_id="GC-6.1.87-06",
        left="nara",
        right="uttamaḥ",
        expected_surface="narottamaḥ",
        rule="guna",
        sutra="6.1.87",
        source_ref="Aṣṭādhyāyī 6.1.87; test_sandhi_roundtrip.COMBINE_CASES",
    ),
    GoldenSandhiEntry(
        entry_id="GC-6.1.87-07",
        left="gaṇa",
        right="īśvaraḥ",
        expected_surface="gaṇeśvaraḥ",
        rule="guna",
        sutra="6.1.87",
        source_ref="Aṣṭādhyāyī 6.1.87; test_sandhi_roundtrip.COMBINE_CASES",
    ),
    GoldenSandhiEntry(
        entry_id="GC-6.1.77-02",
        left="madhu",
        right="ari",
        expected_surface="madhvari",
        rule="iko_yan_aci",
        sutra="6.1.77",
        source_ref="Aṣṭādhyāyī 6.1.77; test_sandhi_roundtrip.COMBINE_CASES",
    ),
    GoldenSandhiEntry(
        entry_id="GC-6.1.77-03",
        left="iti",
        right="āha",
        expected_surface="ityāha",
        rule="iko_yan_aci",
        sutra="6.1.77",
        source_ref="Aṣṭādhyāyī 6.1.77; test_sandhi_roundtrip.COMBINE_CASES",
    ),
    GoldenSandhiEntry(
        entry_id="GC-8.4.40-02",
        left="tat",
        right="tvam",
        expected_surface="tattvam",
        rule="ścutva",
        sutra="8.4.40",
        source_ref="Aṣṭādhyāyī 8.4.40; test_sandhi_roundtrip.COMBINE_CASES",
        visibility_context="tripadi",
    ),
    GoldenSandhiEntry(
        entry_id="GC-8.4.40-03",
        left="sat",
        right="ca",
        expected_surface="sacca",
        rule="ścutva",
        sutra="8.4.40",
        source_ref="Aṣṭādhyāyī 8.4.40; test_sandhi_roundtrip.COMBINE_CASES",
        visibility_context="tripadi",
    ),
    GoldenSandhiEntry(
        entry_id="GC-8.2.39-02",
        left="sat",
        right="iti",
        expected_surface="saditi",
        rule="jastva",
        sutra="8.2.39",
        source_ref="Aṣṭādhyāyī 8.2.39; test_sandhi_roundtrip.COMBINE_CASES",
        visibility_context="tripadi",
    ),
    GoldenSandhiEntry(
        entry_id="GC-8.2.39-03",
        left="tat",
        right="api",
        expected_surface="tadapi",
        rule="jastva",
        sutra="8.2.39",
        source_ref="Aṣṭādhyāyī 8.2.39; test_sandhi_roundtrip.COMBINE_CASES",
        visibility_context="tripadi",
    ),
    GoldenSandhiEntry(
        entry_id="GC-8.2.66-01",
        left="rāmaḥ",
        right="gacchati",
        expected_surface="rāmo gacchati",
        rule="visarga_o",
        sutra="8.2.66",
        source_ref="Aṣṭādhyāyī 8.2.66; test_sandhi_roundtrip.COMBINE_CASES",
        visibility_context="tripadi",
    ),
    GoldenSandhiEntry(
        entry_id="GC-8.2.66-02",
        left="naraḥ",
        right="vadati",
        expected_surface="naro vadati",
        rule="visarga_o",
        sutra="8.2.66",
        source_ref="Aṣṭādhyāyī 8.2.66; test_sandhi_roundtrip.COMBINE_CASES",
        visibility_context="tripadi",
    ),
    GoldenSandhiEntry(
        entry_id="GC-8.2.66-03",
        left="rāmaḥ",
        right="labhate",
        expected_surface="rāmo labhate",
        rule="visarga_o",
        sutra="8.2.66",
        source_ref="Aṣṭādhyāyī 8.2.66; test_sandhi_roundtrip.COMBINE_CASES",
        visibility_context="tripadi",
    ),
    GoldenSandhiEntry(
        entry_id="GC-6.1.109-01",
        left="naraḥ",
        right="api",
        expected_surface="naro 'pi",
        rule="visarga_o_with_avagraha",
        sutra="6.1.109",
        source_ref="Aṣṭādhyāyī 6.1.109; test_sandhi_roundtrip.COMBINE_CASES",
    ),
    GoldenSandhiEntry(
        entry_id="GC-6.1.109-02",
        left="rāmaḥ",
        right="api",
        expected_surface="rāmo 'pi",
        rule="visarga_o_with_avagraha",
        sutra="6.1.109",
        source_ref="Aṣṭādhyāyī 6.1.109; test_sandhi_roundtrip.COMBINE_CASES",
    ),
)


def golden_sandhi_pairs() -> set[tuple[str, str, str]]:
    """Return (left, right, sutra) tuples for orchestrator 'Golden case' labeling."""
    return {(e.left, e.right, e.sutra) for e in GOLDEN_SANDHI_CORPUS}
