from backend.engine.samasa.taxonomy import SAMASA_TYPES, sutras_for


def test_all_six_types_present():
    expected = {"avyayibhava", "tatpurusha", "karmadharaya",
                "dvigu", "bahuvrihi", "dvandva"}
    assert set(SAMASA_TYPES.keys()) == expected


def test_every_type_has_adhikara():
    for name, spec in SAMASA_TYPES.items():
        assert spec.adhikara
        assert spec.adhikara[0].isdigit()
        assert "." in spec.adhikara


def test_sutras_for_avyayibhava_chain():
    chain = sutras_for("avyayibhava")
    assert "2.4.71" in chain
    assert "1.2.47" in chain
    assert "2.4.18" in chain


def test_sutras_for_all_types_includes_supo_lopa():
    for name in SAMASA_TYPES:
        chain = sutras_for(name)
        assert "2.4.71" in chain
