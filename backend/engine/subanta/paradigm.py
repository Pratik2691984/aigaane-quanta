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


def _generate_cell(stem: str, linga: str, vibhakti: str, vacana: str) -> Optional[str]:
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
    ]
    return presets
