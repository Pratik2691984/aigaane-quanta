"""Deterministic subanta paradigm generation (table-backed + rule-based)."""

import re
from typing import Dict, List, Optional, Tuple

from .extract import VIBHAKTIS, VACANAS, extract_lexicon_cells

LINGAS = ["pullinga", "strilinga", "napumsakalinga"]
SUPPORTED_LINGAS = tuple(LINGAS)

_EXTRACTED_CELLS: Optional[Dict[Tuple[str, str, str, str], str]] = None


def _get_extracted() -> Dict[Tuple[str, str, str, str], str]:
    global _EXTRACTED_CELLS
    if _EXTRACTED_CELLS is None:
        _EXTRACTED_CELLS = extract_lexicon_cells()
    return _EXTRACTED_CELLS


def _apply_natva(form: str, stem: str) -> str:
    """Apply retroflex n -> ṇ when stem contains r/ṛ/ṝ/ṣ without intervening obstruents."""
    if "n" not in form:
        return form
    if not re.search(r"[rṛṝṣ]", stem):
        return form
    if re.search(r"[cchjjñṭṭhḍḍhtthddhn]", stem):
        return form
    return form.replace("n", "ṇ")


def _generate_a_masculine(stem: str, vibhakti: str, vacana: str) -> Optional[str]:
    """Standard -a masculine declension (e.g., deva, rāma)."""
    if not stem.endswith("a") or len(stem) < 2:
        return None
    base = stem[:-1]
    table = {
        ("prathama",   "ekavacana"):  stem + "ḥ",
        ("prathama",   "dvivacana"):  base + "au",
        ("prathama",   "bahuvacana"): base + "āḥ",
        ("dvitiya",    "ekavacana"):  stem + "m",
        ("dvitiya",    "dvivacana"):  base + "au",
        ("dvitiya",    "bahuvacana"): _apply_natva(base + "ān", stem),
        ("trtiya",     "ekavacana"):  _apply_natva(base + "ena", stem),
        ("trtiya",     "dvivacana"):  base + "ābhyām",
        ("trtiya",     "bahuvacana"): base + "aiḥ",
        ("caturthi",   "ekavacana"):  base + "āya",
        ("caturthi",   "dvivacana"):  base + "ābhyām",
        ("caturthi",   "bahuvacana"): base + "ebhyaḥ",
        ("pancami",    "ekavacana"):  base + "āt",
        ("pancami",    "dvivacana"):  base + "ābhyām",
        ("pancami",    "bahuvacana"): base + "ebhyaḥ",
        ("shasthi",    "ekavacana"):  stem + "sya",
        ("shasthi",    "dvivacana"):  base + "ayoḥ",
        ("shasthi",    "bahuvacana"): _apply_natva(base + "ānām", stem),
        ("saptami",    "ekavacana"):  base + "e",
        ("saptami",    "dvivacana"):  base + "ayoḥ",
        ("saptami",    "bahuvacana"): base + "eṣu",
        ("sambodhana", "ekavacana"):  stem,
        ("sambodhana", "dvivacana"):  base + "au",
        ("sambodhana", "bahuvacana"): base + "āḥ",
    }
    return table.get((vibhakti, vacana))


def _generate_a_neuter(stem: str, vibhakti: str, vacana: str) -> Optional[str]:
    """Standard -a neuter declension (e.g., phala, vana)."""
    if not stem.endswith("a") or len(stem) < 2:
        return None
    base = stem[:-1]
    nom_acc = {
        ("ekavacana",  "prathama"): stem + "m",
        ("dvivacana",  "prathama"): base + "e",
        ("bahuvacana", "prathama"): _apply_natva(base + "āni", stem),
        ("ekavacana",  "dvitiya"):  stem + "m",
        ("dvivacana",  "dvitiya"):  base + "e",
        ("bahuvacana", "dvitiya"):  _apply_natva(base + "āni", stem),
    }
    if (vacana, vibhakti) in nom_acc:
        return nom_acc[(vacana, vibhakti)]
    if vibhakti == "sambodhana":
        return {
            "ekavacana":  stem,
            "dvivacana":  base + "e",
            "bahuvacana": _apply_natva(base + "āni", stem),
        }.get(vacana)
    return _generate_a_masculine(stem, vibhakti, vacana)


def _generate_aa_feminine(stem: str, vibhakti: str, vacana: str) -> Optional[str]:
    """Standard -ā feminine declension (e.g., latā, sītā)."""
    if not stem.endswith("ā") or len(stem) < 2:
        return None
    base = stem[:-1]
    table = {
        ("prathama",   "ekavacana"):  stem,
        ("prathama",   "dvivacana"):  base + "e",
        ("prathama",   "bahuvacana"): stem + "ḥ",
        ("dvitiya",    "ekavacana"):  stem + "m",
        ("dvitiya",    "dvivacana"):  base + "e",
        ("dvitiya",    "bahuvacana"): stem + "ḥ",
        ("trtiya",     "ekavacana"):  base + "ayā",
        ("trtiya",     "dvivacana"):  stem + "bhyām",
        ("trtiya",     "bahuvacana"): stem + "bhiḥ",
        ("caturthi",   "ekavacana"):  base + "āyai",
        ("caturthi",   "dvivacana"):  stem + "bhyām",
        ("caturthi",   "bahuvacana"): stem + "bhyaḥ",
        ("pancami",    "ekavacana"):  base + "āyāḥ",
        ("pancami",    "dvivacana"):  stem + "bhyām",
        ("pancami",    "bahuvacana"): stem + "bhyaḥ",
        ("shasthi",    "ekavacana"):  base + "āyāḥ",
        ("shasthi",    "dvivacana"):  base + "ayoḥ",
        ("shasthi",    "bahuvacana"): _apply_natva(base + "ānām", stem),
        ("saptami",    "ekavacana"):  base + "āyām",
        ("saptami",    "dvivacana"):  base + "ayoḥ",
        ("saptami",    "bahuvacana"): stem + "su",
        ("sambodhana", "ekavacana"):  base + "e",
        ("sambodhana", "dvivacana"):  base + "e",
        ("sambodhana", "bahuvacana"): stem + "ḥ",
    }
    return table.get((vibhakti, vacana))


def _generate_pronoun_tad(linga: str, vibhakti: str, vacana: str) -> Optional[str]:
    """Pronoun paradigm for tad (that) across pullinga, strilinga, napumsakalinga."""
    table = {
        "pullinga": {
            ("prathama",   "ekavacana"):  "saḥ",
            ("prathama",   "dvivacana"):  "tau",
            ("prathama",   "bahuvacana"): "te",
            ("dvitiya",    "ekavacana"):  "tam",
            ("dvitiya",    "dvivacana"):  "tau",
            ("dvitiya",    "bahuvacana"): "tān",
            ("trtiya",     "ekavacana"):  "tena",
            ("trtiya",     "dvivacana"):  "tābhyām",
            ("trtiya",     "bahuvacana"): "taiḥ",
            ("caturthi",   "ekavacana"):  "tasmai",
            ("caturthi",   "dvivacana"):  "tābhyām",
            ("caturthi",   "bahuvacana"): "tebhyaḥ",
            ("pancami",    "ekavacana"):  "tasmāt",
            ("pancami",    "dvivacana"):  "tābhyām",
            ("pancami",    "bahuvacana"): "tebhyaḥ",
            ("shasthi",    "ekavacana"):  "tasya",
            ("shasthi",    "dvivacana"):  "tayoḥ",
            ("shasthi",    "bahuvacana"): "teṣām",
            ("saptami",    "ekavacana"):  "tasmin",
            ("saptami",    "dvivacana"):  "tayoḥ",
            ("saptami",    "bahuvacana"): "teṣu",
            ("sambodhana", "ekavacana"):  "saḥ",
            ("sambodhana", "dvivacana"):  "tau",
            ("sambodhana", "bahuvacana"): "te",
        },
        "strilinga": {
            ("prathama",   "ekavacana"):  "sā",
            ("prathama",   "dvivacana"):  "te",
            ("prathama",   "bahuvacana"): "tāḥ",
            ("dvitiya",    "ekavacana"):  "tām",
            ("dvitiya",    "dvivacana"):  "te",
            ("dvitiya",    "bahuvacana"): "tāḥ",
            ("trtiya",     "ekavacana"):  "tayā",
            ("trtiya",     "dvivacana"):  "tābhyām",
            ("trtiya",     "bahuvacana"): "tābhiḥ",
            ("caturthi",   "ekavacana"):  "tasyai",
            ("caturthi",   "dvivacana"):  "tābhyām",
            ("caturthi",   "bahuvacana"): "tābhyaḥ",
            ("pancami",    "ekavacana"):  "tasyāḥ",
            ("pancami",    "dvivacana"):  "tābhyām",
            ("pancami",    "bahuvacana"): "tābhyaḥ",
            ("shasthi",    "ekavacana"):  "tasyāḥ",
            ("shasthi",    "dvivacana"):  "tayoḥ",
            ("shasthi",    "bahuvacana"): "tāsām",
            ("saptami",    "ekavacana"):  "tasyām",
            ("saptami",    "dvivacana"):  "tayoḥ",
            ("saptami",    "bahuvacana"): "tāsu",
            ("sambodhana", "ekavacana"):  "sā",
            ("sambodhana", "dvivacana"):  "te",
            ("sambodhana", "bahuvacana"): "tāḥ",
        },
        "napumsakalinga": {
            ("prathama",   "ekavacana"):  "tat",
            ("prathama",   "dvivacana"):  "te",
            ("prathama",   "bahuvacana"): "tāni",
            ("dvitiya",    "ekavacana"):  "tat",
            ("dvitiya",    "dvivacana"):  "te",
            ("dvitiya",    "bahuvacana"): "tāni",
            ("trtiya",     "ekavacana"):  "tena",
            ("trtiya",     "dvivacana"):  "tābhyām",
            ("trtiya",     "bahuvacana"): "taiḥ",
            ("caturthi",   "ekavacana"):  "tasmai",
            ("caturthi",   "dvivacana"):  "tābhyām",
            ("caturthi",   "bahuvacana"): "tebhyaḥ",
            ("pancami",    "ekavacana"):  "tasmāt",
            ("pancami",    "dvivacana"):  "tābhyām",
            ("pancami",    "bahuvacana"): "tebhyaḥ",
            ("shasthi",    "ekavacana"):  "tasya",
            ("shasthi",    "dvivacana"):  "tayoḥ",
            ("shasthi",    "bahuvacana"): "teṣām",
            ("saptami",    "ekavacana"):  "tasmin",
            ("saptami",    "dvivacana"):  "tayoḥ",
            ("saptami",    "bahuvacana"): "teṣu",
            ("sambodhana", "ekavacana"):  "tat",
            ("sambodhana", "dvivacana"):  "te",
            ("sambodhana", "bahuvacana"): "tāni",
        },
    }
    return table.get(linga, {}).get((vibhakti, vacana))


def _generate_n_stem_rajan(stem: str, vibhakti: str, vacana: str) -> Optional[str]:
    """rājan paradigm (n-stem masculine) with weak-stem n-lopa / palatalization."""
    if stem != "rājan":
        return None
    return {
        ("prathama",   "ekavacana"):  "rājā",
        ("prathama",   "dvivacana"):  "rājānau",
        ("prathama",   "bahuvacana"): "rājānaḥ",
        ("dvitiya",    "ekavacana"):  "rājānam",
        ("dvitiya",    "dvivacana"):  "rājānau",
        ("dvitiya",    "bahuvacana"): "rājñaḥ",
        ("trtiya",     "ekavacana"):  "rājñā",
        ("trtiya",     "dvivacana"):  "rājabhyām",
        ("trtiya",     "bahuvacana"): "rājabhiḥ",
        ("caturthi",   "ekavacana"):  "rājñe",
        ("caturthi",   "dvivacana"):  "rājabhyām",
        ("caturthi",   "bahuvacana"): "rājabhyaḥ",
        ("pancami",    "ekavacana"):  "rājñaḥ",
        ("pancami",    "dvivacana"):  "rājabhyām",
        ("pancami",    "bahuvacana"): "rājabhyaḥ",
        ("shasthi",    "ekavacana"):  "rājñaḥ",
        ("shasthi",    "dvivacana"):  "rājñoḥ",
        ("shasthi",    "bahuvacana"): "rājñām",
        ("saptami",    "ekavacana"):  "rājñi",
        ("saptami",    "dvivacana"):  "rājñoḥ",
        ("saptami",    "bahuvacana"): "rājñasu",
        ("sambodhana", "ekavacana"):  "rājan",
        ("sambodhana", "dvivacana"):  "rājānau",
        ("sambodhana", "bahuvacana"): "rājānaḥ",
    }.get((vibhakti, vacana))


def _generate_n_stem_naman(stem: str, vibhakti: str, vacana: str) -> Optional[str]:
    """nāman paradigm (n-stem neuter)."""
    if stem != "nāman":
        return None
    return {
        ("prathama",   "ekavacana"):  "nāma",
        ("prathama",   "dvivacana"):  "nāmnī",
        ("prathama",   "bahuvacana"): "nāmāni",
        ("dvitiya",    "ekavacana"):  "nāma",
        ("dvitiya",    "dvivacana"):  "nāmnī",
        ("dvitiya",    "bahuvacana"): "nāmāni",
        ("trtiya",     "ekavacana"):  "nāmnā",
        ("trtiya",     "dvivacana"):  "nāmabhyām",
        ("trtiya",     "bahuvacana"): "nāmabhiḥ",
        ("caturthi",   "ekavacana"):  "nāmne",
        ("caturthi",   "dvivacana"):  "nāmabhyām",
        ("caturthi",   "bahuvacana"): "nāmabhyaḥ",
        ("pancami",    "ekavacana"):  "nāmnaḥ",
        ("pancami",    "dvivacana"):  "nāmabhyām",
        ("pancami",    "bahuvacana"): "nāmabhyaḥ",
        ("shasthi",    "ekavacana"):  "nāmnaḥ",
        ("shasthi",    "dvivacana"):  "nāmnoḥ",
        ("shasthi",    "bahuvacana"): "nāmnām",
        ("saptami",    "ekavacana"):  "nāmni",
        ("saptami",    "dvivacana"):  "nāmnoḥ",
        ("saptami",    "bahuvacana"): "nāmasu",
        ("sambodhana", "ekavacana"):  "nāma",
        ("sambodhana", "dvivacana"):  "nāmnī",
        ("sambodhana", "bahuvacana"): "nāmāni",
    }.get((vibhakti, vacana))


def _generate_t_stem_marut(stem: str, vibhakti: str, vacana: str) -> Optional[str]:
    """marut paradigm (t-stem masculine) with consonant sandhi (marudbhiḥ, marutsu)."""
    if stem != "marut":
        return None
    return {
        ("prathama",   "ekavacana"):  "marut",
        ("prathama",   "dvivacana"):  "marutau",
        ("prathama",   "bahuvacana"): "marutaḥ",
        ("dvitiya",    "ekavacana"):  "marutam",
        ("dvitiya",    "dvivacana"):  "marutau",
        ("dvitiya",    "bahuvacana"): "marutaḥ",
        ("trtiya",     "ekavacana"):  "marutā",
        ("trtiya",     "dvivacana"):  "marudbhyām",
        ("trtiya",     "bahuvacana"): "marudbhiḥ",
        ("caturthi",   "ekavacana"):  "marute",
        ("caturthi",   "dvivacana"):  "marudbhyām",
        ("caturthi",   "bahuvacana"): "marudbhyaḥ",
        ("pancami",    "ekavacana"):  "marutaḥ",
        ("pancami",    "dvivacana"):  "marudbhyām",
        ("pancami",    "bahuvacana"): "marudbhyaḥ",
        ("shasthi",    "ekavacana"):  "marutaḥ",
        ("shasthi",    "dvivacana"):  "marutoḥ",
        ("shasthi",    "bahuvacana"): "marutām",
        ("saptami",    "ekavacana"):  "maruti",
        ("saptami",    "dvivacana"):  "marutoḥ",
        ("saptami",    "bahuvacana"): "marutsu",
        ("sambodhana", "ekavacana"):  "marut",
        ("sambodhana", "dvivacana"):  "marutau",
        ("sambodhana", "bahuvacana"): "marutaḥ",
    }.get((vibhakti, vacana))


def _generate_c_stem_vac(stem: str, vibhakti: str, vacana: str) -> Optional[str]:
    """vāc paradigm (c-stem feminine) with consonant sandhi (vāgbhiḥ, vākṣu)."""
    if stem != "vāc":
        return None
    return {
        ("prathama",   "ekavacana"):  "vāk",
        ("prathama",   "dvivacana"):  "vācau",
        ("prathama",   "bahuvacana"): "vācaḥ",
        ("dvitiya",    "ekavacana"):  "vācam",
        ("dvitiya",    "dvivacana"):  "vācau",
        ("dvitiya",    "bahuvacana"): "vācaḥ",
        ("trtiya",     "ekavacana"):  "vācā",
        ("trtiya",     "dvivacana"):  "vāgbhyām",
        ("trtiya",     "bahuvacana"): "vāgbhiḥ",
        ("caturthi",   "ekavacana"):  "vāce",
        ("caturthi",   "dvivacana"):  "vāgbhyām",
        ("caturthi",   "bahuvacana"): "vāgbhyaḥ",
        ("pancami",    "ekavacana"):  "vācaḥ",
        ("pancami",    "dvivacana"):  "vāgbhyām",
        ("pancami",    "bahuvacana"): "vāgbhyaḥ",
        ("shasthi",    "ekavacana"):  "vācaḥ",
        ("shasthi",    "dvivacana"):  "vācoḥ",
        ("shasthi",    "bahuvacana"): "vācām",
        ("saptami",    "ekavacana"):  "vāci",
        ("saptami",    "dvivacana"):  "vācoḥ",
        ("saptami",    "bahuvacana"): "vākṣu",
        ("sambodhana", "ekavacana"):  "vāk",
        ("sambodhana", "dvivacana"):  "vācau",
        ("sambodhana", "bahuvacana"): "vācaḥ",
    }.get((vibhakti, vacana))


def _generate_in_stem(stem: str, vibhakti: str, vacana: str) -> Optional[str]:
    """-in stem (possessive adjective, e.g. hastin -> hastī)."""
    if not stem.endswith("in") or len(stem) < 3:
        return None
    base = stem[:-2]
    table = {
        ("prathama",   "ekavacana"):  base + "ī",
        ("prathama",   "dvivacana"):  stem + "au",
        ("prathama",   "bahuvacana"): stem + "aḥ",
        ("dvitiya",    "ekavacana"):  stem + "am",
        ("dvitiya",    "dvivacana"):  stem + "au",
        ("dvitiya",    "bahuvacana"): stem + "aḥ",
        ("trtiya",     "ekavacana"):  stem + "ā",
        ("trtiya",     "dvivacana"):  base + "ibhyām",
        ("trtiya",     "bahuvacana"):  base + "ibhiḥ",
        ("caturthi",   "ekavacana"):  base + "ine",
        ("caturthi",   "dvivacana"):  base + "ibhyām",
        ("caturthi",   "bahuvacana"):  base + "ibhyaḥ",
        ("pancami",    "ekavacana"):  base + "inaḥ",
        ("pancami",    "dvivacana"):  base + "ibhyām",
        ("pancami",    "bahuvacana"):  base + "ibhyaḥ",
        ("shasthi",    "ekavacana"):  base + "inaḥ",
        ("shasthi",    "dvivacana"):  base + "inoḥ",
        ("shasthi",    "bahuvacana"):  base + "inām",
        ("saptami",    "ekavacana"):  base + "ini",
        ("saptami",    "dvivacana"):  base + "inoḥ",
        ("saptami",    "bahuvacana"):  base + "iṣu",
        ("sambodhana", "ekavacana"):  base + "in",
        ("sambodhana", "dvivacana"):  stem + "au",
        ("sambodhana", "bahuvacana"): stem + "aḥ",
    }
    return table.get((vibhakti, vacana))


def _generate_as_neuter(stem: str, vibhakti: str, vacana: str) -> Optional[str]:
    """-as neuter s-stem (manas, tapas)."""
    if not stem.endswith("as") or len(stem) < 3:
        return None
    base = stem[:-2]
    table = {
        ("prathama",   "ekavacana"):  base + "aḥ",
        ("prathama",   "dvivacana"):  base + "asī",
        ("prathama",   "bahuvacana"):  base + "āṃsi",
        ("dvitiya",    "ekavacana"):  base + "aḥ",
        ("dvitiya",    "dvivacana"):  base + "asī",
        ("dvitiya",    "bahuvacana"):  base + "āṃsi",
        ("trtiya",     "ekavacana"):  base + "asā",
        ("trtiya",     "dvivacana"):  base + "obhyām",
        ("trtiya",     "bahuvacana"):  base + "obhiḥ",
        ("caturthi",   "ekavacana"):  base + "ase",
        ("caturthi",   "dvivacana"):  base + "obhyām",
        ("caturthi",   "bahuvacana"):  base + "obhyaḥ",
        ("pancami",    "ekavacana"):  base + "asaḥ",
        ("pancami",    "dvivacana"):  base + "obhyām",
        ("pancami",    "bahuvacana"):  base + "obhyaḥ",
        ("shasthi",    "ekavacana"):  base + "asaḥ",
        ("shasthi",    "dvivacana"):  base + "osoḥ",
        ("shasthi",    "bahuvacana"):  base + "asām",
        ("saptami",    "ekavacana"):  base + "asi",
        ("saptami",    "dvivacana"):  base + "osoḥ",
        ("saptami",    "bahuvacana"):  base + "aḥsu",
        ("sambodhana", "ekavacana"):  base + "aḥ",
        ("sambodhana", "dvivacana"):  base + "asī",
        ("sambodhana", "bahuvacana"):  base + "āṃsi",
    }
    return table.get((vibhakti, vacana))



def _generate_ii_uu_fem(stem: str, linga: str, vibhakti: str, vacana: str) -> Optional[str]:
    """-ī / -ū feminine stems (nadī, vadhū)."""
    if linga != "strilinga" or not stem.endswith(("ī", "ū")):
        return None
    base = stem[:-1] + "y" if stem.endswith("ī") else stem[:-1] + "v"
    table = {
        ("prathama",   "ekavacana"):  stem,
        ("prathama",   "dvivacana"):  base + "au",
        ("prathama",   "bahuvacana"): base + "aḥ",
        ("dvitiya",    "ekavacana"):  base + "am",
        ("dvitiya",    "dvivacana"):  base + "au",
        ("dvitiya",    "bahuvacana"): base + "aḥ",
        ("trtiya",     "ekavacana"):  base + "ā",
        ("trtiya",     "dvivacana"):  stem + "bhyām",
        ("trtiya",     "bahuvacana"): stem + "bhiḥ",
        ("caturthi",   "ekavacana"):  base + "ai",
        ("caturthi",   "dvivacana"):  stem + "bhyām",
        ("caturthi",   "bahuvacana"): stem + "bhyaḥ",
        ("pancami",    "ekavacana"):  base + "āḥ",
        ("pancami",    "dvivacana"):  stem + "bhyām",
        ("pancami",    "bahuvacana"): stem + "bhyaḥ",
        ("shasthi",    "ekavacana"):  base + "āḥ",
        ("shasthi",    "dvivacana"):  base + "oḥ",
        ("shasthi",    "bahuvacana"): stem + "nām",
        ("saptami",    "ekavacana"):  base + "ām",
        ("saptami",    "dvivacana"):  base + "oḥ",
        ("saptami",    "bahuvacana"): stem + "ṣu",
        ("sambodhana", "ekavacana"):  stem[:-1] + ("i" if stem.endswith("ī") else "u"),
        ("sambodhana", "dvivacana"):  base + "au",
        ("sambodhana", "bahuvacana"): base + "aḥ",
    }
    return table.get((vibhakti, vacana))


def _generate_r_stem(stem: str, vibhakti: str, vacana: str) -> Optional[str]:
    """-ṛ agent/kinship stems (pitṛ, mātṛ, dātṛ)."""
    if not stem.endswith("ṛ") or len(stem) < 4:
        return None
    base = stem[:-1]
    table = {
        ("prathama",   "ekavacana"):  base + "ā",
        ("prathama",   "dvivacana"):  base + "arau",
        ("prathama",   "bahuvacana"): base + "araḥ",
        ("dvitiya",    "ekavacana"):  base + "aram",
        ("dvitiya",    "dvivacana"):  base + "arau",
        ("dvitiya",    "bahuvacana"): base + "ṝn",
        ("trtiya",     "ekavacana"):  base + "rā",
        ("trtiya",     "dvivacana"):  base + "ṛbhyām",
        ("trtiya",     "bahuvacana"): base + "ṛbhiḥ",
        ("caturthi",   "ekavacana"):  base + "re",
        ("caturthi",   "dvivacana"):  base + "ṛbhyām",
        ("caturthi",   "bahuvacana"): base + "ṛbhyaḥ",
        ("pancami",    "ekavacana"):  base + "uḥ",
        ("pancami",    "dvivacana"):  base + "ṛbhyām",
        ("pancami",    "bahuvacana"): base + "ṛbhyaḥ",
        ("shasthi",    "ekavacana"):  base + "uḥ",
        ("shasthi",    "dvivacana"):  base + "roḥ",
        ("shasthi",    "bahuvacana"): base + "ṝṇām",
        ("saptami",    "ekavacana"):  base + "ari",
        ("saptami",    "dvivacana"):  base + "roḥ",
        ("saptami",    "bahuvacana"): base + "ṛṣu",
        ("sambodhana", "ekavacana"):  base + "aḥ",
        ("sambodhana", "dvivacana"):  base + "arau",
        ("sambodhana", "bahuvacana"): base + "araḥ",
    }
    return table.get((vibhakti, vacana))


def _generate_cell(stem: str, linga: str, vibhakti: str, vacana: str) -> Optional[str]:
    if stem == "tad":
        result = _generate_pronoun_tad(linga, vibhakti, vacana)
        if result is not None:
            return result
    if stem == "rājan":
        result = _generate_n_stem_rajan(stem, vibhakti, vacana)
        if result is not None:
            return result
    if stem == "nāman":
        result = _generate_n_stem_naman(stem, vibhakti, vacana)
        if result is not None:
            return result
    if stem == "marut":
        result = _generate_t_stem_marut(stem, vibhakti, vacana)
        if result is not None:
            return result
    if stem == "vāc":
        result = _generate_c_stem_vac(stem, vibhakti, vacana)
        if result is not None:
            return result
    if stem.endswith("in") and linga == "pullinga":
        result = _generate_in_stem(stem, vibhakti, vacana)
        if result is not None:
            return result
    if stem.endswith("as") and linga == "napumsakalinga":
        result = _generate_as_neuter(stem, vibhakti, vacana)
        if result is not None:
            return result
    if stem.endswith(("ī", "ū")) and linga == "strilinga":
        result = _generate_ii_uu_fem(stem, linga, vibhakti, vacana)
        if result is not None:
            return result
    if stem.endswith("ṛ") and linga == "pullinga":
        result = _generate_r_stem(stem, vibhakti, vacana)
        if result is not None:
            return result
    if linga == "pullinga":
        return _generate_a_masculine(stem, vibhakti, vacana)
    if linga == "napumsakalinga":
        return _generate_a_neuter(stem, vibhakti, vacana)
    if linga == "strilinga":
        return _generate_aa_feminine(stem, vibhakti, vacana)
    return None


def decline(stem: str, linga: str, vibhakti: str, vacana: str) -> dict:
    """Decline a single (stem, linga, vibhakti, vacana) cell deterministically."""
    clean_stem = (stem or "").strip()
    clean_linga = (linga or "pullinga").strip()
    extracted = _get_extracted()

    if not clean_stem:
        return {"error": "stem is required"}
    if clean_linga not in LINGAS:
        return {"error": f"unsupported linga '{clean_linga}'"}
    if vibhakti not in VIBHAKTIS:
        return {"error": f"unsupported vibhakti '{vibhakti}'"}
    if vacana not in VACANAS:
        return {"error": f"unsupported vacana '{vacana}'"}

    key = (clean_stem, clean_linga, vibhakti, vacana)
    if key in extracted:
        return {
            "stem": clean_stem,
            "linga": clean_linga,
            "vibhakti": vibhakti,
            "vacana": vacana,
            "surface": extracted[key],
            "source": "table",
            "verified": True,
        }

    gen_form = _generate_cell(clean_stem, clean_linga, vibhakti, vacana)
    if gen_form:
        return {
            "stem": clean_stem,
            "linga": clean_linga,
            "vibhakti": vibhakti,
            "vacana": vacana,
            "surface": gen_form,
            "source": "generated",
            "verified": False,
        }

    return {
        "stem": clean_stem,
        "linga": clean_linga,
        "vibhakti": vibhakti,
        "vacana": vacana,
        "surface": None,
        "source": "unresolved",
        "verified": False,
    }


def paradigm(stem: str, linga: str = "pullinga") -> dict:
    """Return the 8-vibhakti x 3-vacana paradigm matrix for (stem, linga)."""
    clean_stem = (stem or "").strip()
    clean_linga = (linga or "pullinga").strip()
    if not clean_stem:
        return {"error": "stem is required"}
    if clean_linga not in LINGAS:
        return {"error": f"unsupported linga '{clean_linga}'"}

    rows: List[dict] = []
    sources_seen = set()

    for vib in VIBHAKTIS:
        cells = []
        for vac in VACANAS:
            cell = decline(clean_stem, clean_linga, vib, vac)
            if "error" in cell:
                return cell
            sources_seen.add(cell["source"])
            cells.append({
                "vacana": vac,
                "surface": cell["surface"],
                "source": cell["source"],
                "verified": cell["verified"],
            })
        rows.append({"vibhakti": vib, "cells": cells})

    if sources_seen == {"table"}:
        classification = "TABLE_VERIFIED"
    elif "generated" in sources_seen:
        classification = "GENERATED"
    elif "table" in sources_seen:
        classification = "GENERATED"
    else:
        classification = "UNRESOLVED"

    return {
        "stem": clean_stem,
        "linga": clean_linga,
        "classification": classification,
        "rows": rows,
    }


def list_stems() -> List[dict]:
    """List common stems available for subanta paradigm lookup."""
    presets = [
        {"stem": "deva",   "linga": "pullinga",       "meaning": "god / deity (a-stem m.)"},
        {"stem": "phala",  "linga": "napumsakalinga", "meaning": "fruit / result (a-stem n.)"},
        {"stem": "latā",   "linga": "strilinga",      "meaning": "vine / creeper (ā-stem f.)"},
        {"stem": "rāma",   "linga": "pullinga",       "meaning": "Rāma (a-stem m.)"},
        {"stem": "sītā",   "linga": "strilinga",      "meaning": "Sītā (ā-stem f.)"},
        {"stem": "tad",    "linga": "pullinga",       "meaning": "that (pronoun m.)"},
        {"stem": "rājan",  "linga": "pullinga",       "meaning": "king (n-stem m.)"},
        {"stem": "nāman",  "linga": "napumsakalinga", "meaning": "name (n-stem n.)"},
        {"stem": "marut",  "linga": "pullinga",       "meaning": "wind / Marut (t-stem m.)"},
        {"stem": "vāc",    "linga": "strilinga",      "meaning": "speech / word (c-stem f.)"},
        {"stem": "hastin", "linga": "pullinga",       "meaning": "elephant (-in stem m.)"},
        {"stem": "balin",  "linga": "pullinga",       "meaning": "strong (-in stem m.)"},
        {"stem": "manas",  "linga": "napumsakalinga", "meaning": "mind (-as stem n.)"},
        {"stem": "tapas",  "linga": "napumsakalinga", "meaning": "austerity (-as stem n.)"},
        {"stem": "nadī",   "linga": "strilinga",      "meaning": "river (-ī stem f.)"},
        {"stem": "vadhū",  "linga": "strilinga",      "meaning": "bride (-ū stem f.)"},
        {"stem": "pitṛ",   "linga": "pullinga",       "meaning": "father (-ṛ stem m.)"},
        {"stem": "mātṛ",   "linga": "strilinga",      "meaning": "mother (-ṛ stem f.)"},
    ]
    return presets
