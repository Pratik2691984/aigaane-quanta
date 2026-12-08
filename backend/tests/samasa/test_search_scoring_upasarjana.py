from backend.engine.samasa import analyze_samasa
from backend.engine.samasa.morphology import parse_pada
from backend.engine.samasa.scoring import score_candidate
from backend.engine.samasa.search import enumerate_splits
from backend.engine.samasa.upasarjana import order_dvandva_members


def test_enumerate_splits_respects_max_depth():
    nodes = enumerate_splits("nīlotpalam", max_depth=2)
    assert len(nodes) > 0
    assert all(1 <= n.depth <= 2 for n in nodes)


def test_score_candidate_depth_penalty():
    l = parse_pada("nīla")
    r = parse_pada("utpala")
    s1 = score_candidate(0.8, l, r, "karmadharaya", depth=1)
    s2 = score_candidate(0.8, l, r, "karmadharaya", depth=3)
    assert s1 > s2


def test_order_dvandva_members_deterministic():
    assert order_dvandva_members(["rāma", "bharata", "lakṣmaṇa"]) == sorted(
        ["rāma", "bharata", "lakṣmaṇa"], key=lambda m: (len(m), m)
    )


def test_generative_reaches_all_six_types():
    samples = {
        "upanadi": "avyayibhava",
        "pañcavaṭī": "dvigu",
        "nīlotpalam": "karmadharaya",
        "pītāmbaraḥ": "bahuvrihi",
        "rāmalakṣmaṇau": "dvandva",
        "rājapuruṣaḥ": "tatpurusha",
    }
    for word, expected_type in samples.items():
        res = analyze_samasa(word, max_depth=3, max_candidates=5, min_confidence=0.3)
        found_types = {item.samasa_type for item in res}
        assert expected_type in found_types, f"{word} -> {found_types}, expected {expected_type}"
