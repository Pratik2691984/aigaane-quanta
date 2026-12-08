"""1.2.46, 2.4.1-31 -- final gender/number/vibhakti for the whole compound."""
from .internal_sandhi import join_with_sandhi


_ENDINGS = {
    ("m", "sg", "prathama"): "ḥ",
    ("m", "du", "prathama"): "au",
    ("m", "pl", "prathama"): "āḥ",
    ("n", "sg", "prathama"): "m",
    ("n", "du", "prathama"): "e",
    ("n", "pl", "prathama"): "āni",
    ("f", "sg", "prathama"): "ī",
    ("f", "du", "prathama"): "ī",
    ("f", "pl", "prathama"): "īḥ",
}


def inflect(stem, *, gender, number, case):
    """Attach final vibhakti ending, routed through sandhi for correct junction."""
    key = (gender, number, case)
    if key not in _ENDINGS:
        return stem
    ending = _ENDINGS[key]
    return join_with_sandhi(stem, ending).surface
