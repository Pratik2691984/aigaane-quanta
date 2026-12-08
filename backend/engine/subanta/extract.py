"""Extract attested subanta paradigm cells from _lexicon modules."""

from typing import Dict, Tuple, Optional

VIBHAKTIS = [
    "prathama",
    "dvitiya",
    "trtiya",
    "caturthi",
    "pancami",
    "shasthi",
    "saptami",
    "sambodhana",
]

VACANAS = ["ekavacana", "dvivacana", "bahuvacana"]

_VIBHAKTI_ALIASES = {
    "sasthi": "shasthi",
    "ṣaṣṭhī": "shasthi",
    "prathamā": "prathama",
    "dvitīyā": "dvitiya",
    "tṛtīyā": "trtiya",
    "caturthī": "caturthi",
    "pañcamī": "pancami",
    "saptamī": "saptami",
}


def normalize_vibhakti(vib: Optional[str]) -> Optional[str]:
    if not vib or vib == "na":
        return None
    v = vib.strip().lower()
    return _VIBHAKTI_ALIASES.get(v, v)


def extract_lexicon_cells() -> Dict[Tuple[str, str, str, str], str]:
    """Return {(stem, linga, vibhakti, vacana): surface_form} from _lexicon dicts."""
    import _lexicon

    cells: Dict[Tuple[str, str, str, str], str] = {}
    candidate_dicts = [
        getattr(_lexicon, "_STATIC_LEXICON", {}),
        getattr(_lexicon, "_PRONOUNS_EXACT", {}),
        getattr(_lexicon, "_HALANTA_LOOKUP", {}),
        getattr(_lexicon, "SUPPLEMENT_STEMS", {}),
    ]

    for d in candidate_dicts:
        if not isinstance(d, dict):
            continue
        for surface, entry in d.items():
            if not isinstance(entry, dict) or entry.get("pos") != "subhanta":
                continue
            stem = entry.get("stem")
            linga = entry.get("linga")
            vib = normalize_vibhakti(entry.get("vibhakti"))
            vac = entry.get("vacana")
            if stem and linga and vib in VIBHAKTIS and vac in VACANAS:
                key = (stem, linga, vib, vac)
                if key not in cells:
                    cells[key] = surface

    return cells
