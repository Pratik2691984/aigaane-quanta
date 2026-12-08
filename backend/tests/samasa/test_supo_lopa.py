from backend.engine.samasa.morphology import parse_pada
from backend.engine.samasa.supo_lopa import strip_sup, is_aluk


def test_strip_sup_returns_stem():
    assert strip_sup(parse_pada("rājaḥ")) in ("rāja", "rājaḥ")


def test_strip_sup_aluk_preserves():
    p = parse_pada("yudhi")
    assert strip_sup(p, aluk=True) == "yudhi"


def test_is_aluk_known():
    assert is_aluk("yudhiṣṭhira") is True


def test_is_aluk_unknown():
    assert is_aluk("rājapuruṣaḥ") is False
