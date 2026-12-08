"""Best-effort Pada parsing -- never raises."""
from dataclasses import dataclass

try:
    import _lexicon  # type: ignore
    _HAS_LEXICON = True
except Exception:
    _HAS_LEXICON = False


_AVYAYA = {
    "upa", "anu", "prati", "yatha", "yathā", "sa", "nir", "dur",
    "ava", "apa", "vi", "a", "ā", "pra", "para", "adhi", "api",
}

_SAMKHYA = {
    "eka", "dvi", "tri", "catur", "panca", "pañca", "pancan", "pañcan",
    "sas", "ṣaṣ", "saptam", "saptan", "astam", "astan", "aṣṭan",
    "navam", "navan", "dasam", "dasan", "daśan",
    "sata", "śata", "sahasra",
}

_MODIFIER_STEMS = {
    "nila", "nīla", "pita", "pīta", "maha", "mahā", "mahat",
    "sukla", "śukla", "krsna", "kṛṣṇa", "sundara", "ghana",
    "priya", "satya", "dharma", "raja", "rāja", "deva",
    "parama", "uttama", "ksudra", "kṣudra", "sadhu", "sādhu",
}


@dataclass(frozen=True)
class Pada:
    surface: str
    stem: str
    case: str = None
    number: str = None
    gender: str = None
    is_avyaya: bool = False
    is_samkhya: bool = False


def parse_pada(surface):
    """Best-effort parse. Always returns a Pada; fields are heuristic."""
    s = (surface or "").strip()
    is_avyaya = s in _AVYAYA
    is_samkhya = s in _SAMKHYA
    stem = s
    case = None
    number = None

    if not is_avyaya and not is_samkhya and _HAS_LEXICON:
        try:
            hit = _lexicon.lookup(s) or _lexicon.lookup(s + "a")
            if hit and isinstance(hit, dict) and hit.get("stem"):
                stem = hit["stem"]
        except Exception:
            pass

    if not is_avyaya and not is_samkhya and stem == s:
        if s.endswith("aḥ") and len(s) > 2:
            stem = s[:-1]
            case = "prathama"
            number = "sg"
        elif s.endswith("am") and len(s) > 2:
            stem = s[:-1]
            case = "dvitiya"
            number = "sg"
        elif s.endswith("au") and len(s) > 2:
            stem = s[:-2] + "a"
            number = "du"

    is_avyaya = stem in _AVYAYA or s in _AVYAYA
    is_samkhya = stem in _SAMKHYA or s in _SAMKHYA

    return Pada(
        surface=s, stem=stem, case=case, number=number,
        gender=None, is_avyaya=is_avyaya, is_samkhya=is_samkhya,
    )


def is_visheshana(left, right):
    """Heuristic: is left a modifier of right?"""
    return left.stem in _MODIFIER_STEMS


_BAHUVRIHI_HEAD_STEMS = {
    "ambara", "āmbara", "pāṇi", "pani", "akṣa", "aksa",
    "mukha", "netra", "locana", "bāhu", "bahu", "jaṭā", "jata",
}


def is_bahuvrihi_candidate(left: Pada, right: Pada, compound_gender: str | None = None) -> bool:
    """Heuristic exocentric check: modifier + head/characteristic stem without head-match lock."""
    if left.is_avyaya or left.is_samkhya:
        return False
    left_mod = left.stem in _MODIFIER_STEMS or (
        left.stem.endswith("ā") and (left.stem[:-1] + "a") in _MODIFIER_STEMS
    )
    right_head = right.stem in _BAHUVRIHI_HEAD_STEMS or any(
        right.stem.startswith(h) for h in _BAHUVRIHI_HEAD_STEMS
    )
    if left_mod and right_head:
        return True
    if compound_gender == "m" and left_mod and not right.case:
        return True
    return False
