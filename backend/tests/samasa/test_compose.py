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



# Phase 3A: all six types

def test_tatpurusha_raja_purusha():
    r = compose_samasa(["rāja", "puruṣa"], "tatpurusha")
    assert not r.errors, r.errors
    assert r.surface == "rājapuruṣaḥ"
    assert "2.4.71" in r.sutras_applied


def test_tatpurusha_maha_raja_via_stem_rule():
    r = compose_samasa(["mahat", "rāja"], "tatpurusha")
    assert not r.errors, r.errors
    assert r.surface == "mahārājaḥ"
    assert "6.3.46" in r.sutras_applied


def test_karmadharaya_nila_utpala():
    r = compose_samasa(["nīla", "utpala"], "karmadharaya")
    assert not r.errors, r.errors
    assert r.surface == "nīlotpalam"
    assert any(t.rule == "guna" for t in r.sandhi_trace)


def test_dvigu_pancan_vati():
    r = compose_samasa(["pañcan", "vaṭī"], "dvigu")
    assert not r.errors, r.errors
    assert r.surface == "pañcavaṭī"


def test_bahuvrihi_pita_ambara():
    r = compose_samasa(["pīta", "ambara"], "bahuvrihi")
    assert not r.errors, r.errors
    assert r.surface == "pītāmbaraḥ"


def test_dvandva_rama_lakshmana():
    r = compose_samasa(["rāma", "lakṣmaṇa"], "dvandva")
    assert not r.errors, r.errors
    assert r.surface == "rāmalakṣmaṇau"
