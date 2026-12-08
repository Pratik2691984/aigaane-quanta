"""Legacy-shape builders for backward compatibility with _samasa.py callers."""
from .analyze import analyze_samasa


def build_tree_compat(surface):
    """Return legacy build_tree shape or None."""
    results = analyze_samasa(surface, max_candidates=1)
    if not results:
        return None
    return results[0].tree


def recursive_split_compat(word, depth=1):
    """Phase 2: 2-way split only. Deep recursion arrives in Phase 3."""
    results = analyze_samasa(word, max_candidates=1, max_depth=depth)
    if not results:
        return None
    r = results[0]
    return {
        "surface": word,
        "compound_type": r.samasa_type,
        "components": r.constituents,
        "left_stem": r.constituents[0] if r.constituents else "",
        "right_stem": r.constituents[1] if len(r.constituents) > 1 else "",
        "depth": depth,
        "sub_tree": None,
        "confidence": r.confidence,
    }
