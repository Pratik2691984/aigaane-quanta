import pytest
from backend.engine import _samasa


def test_build_tree_uses_lookup_for_known_compounds():
    """Current: 15 hardcoded entries win over generation."""
    assert "nīlotpalam" in _samasa._COMPOUND_DATA
    tree = _samasa.build_tree("nīlotpalam")
    assert tree is not None
    assert tree["type"] == "karmadharaya"


@pytest.mark.xfail(reason="v1.0 gap: generative path cannot reach karmadharaya without lookup")
def test_generative_reaches_karmadharaya_without_lookup():
    import backend.engine._samasa as m
    saved = dict(m._COMPOUND_DATA)
    try:
        m._COMPOUND_DATA.clear()
        tree = m.build_tree("nīlotpalam")
        assert tree is not None
        assert tree["type"] == "karmadharaya"
    finally:
        m._COMPOUND_DATA.clear()
        m._COMPOUND_DATA.update(saved)


@pytest.mark.xfail(reason="v1.0 gap: generative path cannot reach bahuvrihi without lookup")
def test_generative_reaches_bahuvrihi_without_lookup():
    import backend.engine._samasa as m
    saved = dict(m._COMPOUND_DATA)
    try:
        m._COMPOUND_DATA.clear()
        tree = m.build_tree("pītāmbaraḥ")
        assert tree is not None
        assert tree["type"] == "bahuvrihi"
    finally:
        m._COMPOUND_DATA.clear()
        m._COMPOUND_DATA.update(saved)


def test_infer_compound_type_never_returns_karmadharaya():
    """Current dispatch can only return avyayibhava, dvigu, dvandva, or tatpurusha."""
    from backend.engine._samasa import _infer_compound_type
    for left in ["nīla", "pīta", "mahā", "sundara", "rāja"]:
        result = _infer_compound_type(left, "utpalam")
        assert result != "karmadharaya"


def test_recursive_split_fails_outside_prefix_list():
    """20-prefix scan: 'kavi' is not in the prefix list."""
    node = _samasa.recursive_split_compound("kavīndraḥ")
    assert node is None or node.get("confidence", 1.0) < 0.9