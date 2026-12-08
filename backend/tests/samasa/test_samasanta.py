from backend.engine.samasa.samasanta import attach_samasanta


def test_avyayibhava_unchanged():
    assert attach_samasanta("upanadi", "avyayibhava") == "upanadi"


def test_tatpurusha_unchanged():
    assert attach_samasanta("rājapuruṣa", "tatpurusha") == "rājapuruṣa"


def test_bahuvrihi_zero_form_a_stem():
    assert attach_samasanta("pītāmbara", "bahuvrihi") == "pītāmbara"
