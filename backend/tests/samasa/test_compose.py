from backend.engine.samasa.compose import compose_samasa


def test_avyayibhava_upa_nadi():
    r = compose_samasa(["upa", "nadī"], "avyayibhava")
    assert not r.errors, "errors: " + str(r.errors)
    assert r.surface == "upanadi"
    assert "2.4.71" in r.sutras_applied
    assert "1.2.47" in r.sutras_applied
    assert "2.4.18" in r.sutras_applied


def test_avyayibhava_yathashakti():
    r = compose_samasa(["yathā", "śakti"], "avyayibhava")
    assert not r.errors
    assert r.surface == "yathāśakti"


def test_avyayibhava_requires_two_tokens():
    r = compose_samasa(["upa"], "avyayibhava")
    assert r.errors


def test_unknown_type_rejected():
    r = compose_samasa(["a", "b"], "not_a_real_type")
    assert r.errors


def test_other_types_not_yet_implemented():
    r = compose_samasa(["rāja", "puruṣa"], "tatpurusha")
    assert r.errors
    assert "not yet implemented" in r.errors[0]
