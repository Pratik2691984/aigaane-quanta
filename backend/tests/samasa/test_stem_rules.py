from backend.engine.samasa.stem_rules import apply_stem_rules


def test_mahat_to_maha():
    assert apply_stem_rules("mahat", position="purva") == "mahā"


def test_rajan_to_raja():
    assert apply_stem_rules("rājan", position="purva") == "rāja"


def test_no_rule_fires():
    assert apply_stem_rules("rāja", position="purva") == "rāja"


def test_fem_to_masc():
    assert apply_stem_rules("sundarī", position="purva") == "sundara"


def test_non_purva_unchanged():
    assert apply_stem_rules("mahat", position="uttara") == "mahat"
