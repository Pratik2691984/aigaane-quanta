"""Reverse analysis: surface -> ranked AnalysisResult list."""
from dataclasses import dataclass, field

from .classify import classify
from .internal_sandhi import split_with_sandhi
from .morphology import parse_pada
from .taxonomy import sutras_for


@dataclass
class AnalysisResult:
    tree: dict
    samasa_type: str
    constituents: list
    vigraha_laukika: str
    vigraha_alaukika: str
    confidence: float
    status: str
    sutras_applied: list = field(default_factory=list)


def _crude_splits(surface):
    """Enumerate candidate (left, right, base_score) without lexicon lock-in."""
    n = len(surface)
    for i in range(2, n - 1):
        yield (surface[:i], surface[i:], 0.55)
    for i, ch in enumerate(surface):
        if not (1 <= i < n - 1):
            continue
        if ch == "o":
            yield (surface[:i] + "a", "u" + surface[i + 1:], 0.78)
            yield (surface[:i] + "a", "ū" + surface[i + 1:], 0.60)
        elif ch == "e":
            yield (surface[:i] + "a", "i" + surface[i + 1:], 0.78)
            yield (surface[:i] + "a", "ī" + surface[i + 1:], 0.60)
        elif ch == "ā":
            yield (surface[:i] + "a", "a" + surface[i + 1:], 0.70)
            yield (surface[:i], "ā" + surface[i + 1:], 0.55)


def _dedupe(candidates):
    seen = set()
    out = []
    for left, right, score in candidates:
        key = (left, right)
        if key not in seen:
            seen.add(key)
            out.append((left, right, score))
    return out


def analyze_samasa(surface, *, max_depth=3, max_candidates=5, min_confidence=0.5):
    """Reverse. Returns ranked AnalysisResult list, or [] if no analysis."""
    if not surface or not surface.strip():
        return []

    raw = []
    for sp in split_with_sandhi(surface):
        raw.append((sp.left, sp.right, sp.score))
    for left, right, score in _crude_splits(surface):
        raw.append((left, right, score))

    candidates = _dedupe(raw)
    results = []
    for left_s, right_s, base_score in candidates:
        left = parse_pada(left_s)
        right = parse_pada(right_s)
        stype = classify(left, right)
        confidence = base_score * 0.9

        tree = {
            "samasa_id": "S_GEN_0",
            "component_surface": surface,
            "role": "single",
            "type": stype,
            "vigraha": f"{left_s} + {right_s}",
            "confidence": confidence,
            "children": [
                {"samasa_id": "S_GEN_0.1", "component_surface": left_s,
                 "role": "purva_pada", "confidence": base_score},
                {"samasa_id": "S_GEN_0.2", "component_surface": right_s,
                 "role": "uttara_pada", "confidence": base_score},
            ],
        }

        results.append(AnalysisResult(
            tree=tree,
            samasa_type=stype,
            constituents=[left_s, right_s],
            vigraha_laukika=f"{left_s} {right_s}",
            vigraha_alaukika=f"{left_s} ca {right_s}",
            confidence=confidence,
            status="PHONOLOGICALLY_POSSIBLE",
            sutras_applied=sutras_for(stype),
        ))

    results.sort(key=lambda r: -r.confidence)
    results = [r for r in results if r.confidence >= min_confidence]
    return results[:max_candidates]
