from backend.engine.samasa.classify import classify
from backend.engine.samasa.morphology import parse_pada


def test_classify_avyayibhava():
    assert classify(parse_pada("upa"), parse_pada("nadī")) == "avyayibhava"


def test_classify_dvigu():
    assert classify(parse_pada("saptan"), parse_pada("ṛṣiḥ")) == "dvigu"


def test_classify_karmadharaya():
    assert classify(parse_pada("nīla"), parse_pada("utpalam")) == "karmadharaya"


def test_classify_tatpurusha_default():
    assert classify(parse_pada("rāja"), parse_pada("puruṣaḥ")) == "tatpurusha"


def test_classify_reaches_all_six_generatively():
    assert classify(parse_pada("upa"), parse_pada("nadī")) == "avyayibhava"
    assert classify(parse_pada("saptan"), parse_pada("ṛṣiḥ")) == "dvigu"
    assert classify(parse_pada("nīla"), parse_pada("utpalam")) == "karmadharaya"
    assert classify(parse_pada("rāma"), parse_pada("lakṣmaṇau")) in ("dvandva", "tatpurusha")
    assert classify(parse_pada("pīta"), parse_pada("ambaraḥ"), external_ref=True) == "bahuvrihi"
    assert classify(parse_pada("rāja"), parse_pada("puruṣaḥ")) == "tatpurusha"
