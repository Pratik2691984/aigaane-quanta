"""6.3.34-139 purvapada stem substitutions."""
_FEM_TO_MASC = {
    "sundarī": "sundara",
    "patnī": "pati",
    "mātṛ": "mātṛ",
}

_PURVAPADA_RULES = {
    "mahat": "mahā",
    "rājan": "rāja",
    "sakhi": "sakha",
    "dhanus": "dhanvan",
    "jāyā": "jāni",
}


def apply_stem_rules(stem, *, position="purva", samasa_type=None):
    """Apply purvapada substitutions. Returns unchanged stem if no rule fires."""
    if position != "purva":
        return stem
    if stem in _PURVAPADA_RULES:
        return _PURVAPADA_RULES[stem]
    if stem in _FEM_TO_MASC:
        return _FEM_TO_MASC[stem]
    return stem
