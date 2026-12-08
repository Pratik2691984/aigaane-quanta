"""Deterministic scoring: junction x lexicon x grammar x depth_penalty."""
from .morphology import _HAS_LEXICON, _MODIFIER_STEMS, Pada

try:
    import _lexicon  # type: ignore
except Exception:
    _lexicon = None


def _lexicon_factor(pada: Pada) -> float:
    if pada.is_avyaya or pada.is_samkhya:
        return 1.0
    if not _HAS_LEXICON or _lexicon is None:
        return 0.85
    for probe in (pada.surface, pada.stem, pada.stem + "a"):
        if not probe:
            continue
        try:
            if _lexicon.lookup(probe) is not None:
                return 1.0
        except Exception:
            pass
    return 0.78


def _grammar_factor(left: Pada, right: Pada, samasa_type: str) -> float:
    if samasa_type == "avyayibhava" and left.is_avyaya:
        return 1.05
    if samasa_type == "dvigu" and left.is_samkhya:
        return 1.04
    if samasa_type == "karmadharaya" and left.stem in _MODIFIER_STEMS:
        return 1.03
    if samasa_type == "bahuvrihi":
        return 1.02
    if samasa_type == "dvandva" and (right.surface.endswith("au") or right.number in ("du", "pl")):
        return 1.03
    return 0.92


def score_candidate(
    junction_score: float,
    left: Pada,
    right: Pada,
    samasa_type: str,
    *,
    depth: int = 1,
) -> float:
    """Compute bounded deterministic candidate confidence."""
    depth_penalty = max(0.70, 1.0 - 0.06 * max(0, depth - 1))
    lex_factor = 0.5 * (_lexicon_factor(left) + _lexicon_factor(right))
    gram_factor = _grammar_factor(left, right, samasa_type)
    raw = float(junction_score) * lex_factor * gram_factor * depth_penalty
    return round(min(0.99, max(0.0, raw)), 4)
