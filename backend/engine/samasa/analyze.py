"""Reverse analysis: surface -> ranked AnalysisResult list."""
from dataclasses import dataclass, field

from .classify import classify
from .morphology import is_bahuvrihi_candidate, parse_pada
from .scoring import score_candidate
from .search import SplitNode, enumerate_splits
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


def _node_to_tree(surface: str, node: SplitNode, stype: str, confidence: float, min_confidence: float = 0.5) -> dict:
    children = [
        {
            "samasa_id": "S_GEN_0.1",
            "component_surface": node.left,
            "role": "purva_pada",
            "confidence": node.junction_score,
        },
        {
            "samasa_id": "S_GEN_0.2",
            "component_surface": node.right,
            "role": "uttara_pada",
            "confidence": node.junction_score,
        },
    ]
    tree: dict = {
        "samasa_id": "S_GEN_0",
        "component_surface": surface,
        "role": "single",
        "type": stype,
        "vigraha": f"{node.left} + {node.right}",
        "confidence": confidence,
        "children": children,
    }
    if node.right_child is not None:
        sub_conf = round(node.right_child.junction_score * 0.9, 4)
        if sub_conf >= min_confidence:
            sub_type = classify(parse_pada(node.right_child.left), parse_pada(node.right_child.right))
            tree["sub_tree"] = {
                "surface": node.right,
                "compound_type": sub_type,
                "components": [node.right_child.left, node.right_child.right],
                "left_stem": node.right_child.left,
                "right_stem": node.right_child.right,
                "depth": node.right_child.depth,
                "sub_tree": None,
                "confidence": sub_conf,
            }
    return tree


def _collect_constituents(node: SplitNode) -> list[str]:
    if node.right_child is None:
        return [node.left, node.right]
    return [node.left] + _collect_constituents(node.right_child)


def analyze_samasa(surface, *, max_depth=3, max_candidates=5, min_confidence=0.5):
    """Reverse. Returns ranked AnalysisResult list, or [] if no analysis."""
    if not surface or not surface.strip():
        return []

    nodes = enumerate_splits(surface, max_depth=max_depth)
    results: list[AnalysisResult] = []
    seen_pairs = set()

    for node in nodes:
        pair = (node.left, node.right)
        if pair in seen_pairs:
            continue
        seen_pairs.add(pair)

        left = parse_pada(node.left)
        right = parse_pada(node.right)
        ext_ref = is_bahuvrihi_candidate(left, right)
        stype = classify(left, right, external_ref=ext_ref)
        confidence = score_candidate(
            node.junction_score, left, right, stype, depth=node.depth
        )
        if confidence < min_confidence:
            continue

        tree = _node_to_tree(surface, node, stype, confidence, min_confidence=min_confidence)
        constituents = [c["component_surface"] for c in tree["children"]]
        status = (
            "MORPHOLOGICALLY_SUPPORTED"
            if confidence >= 0.72
            else "PHONOLOGICALLY_POSSIBLE"
        )

        results.append(
            AnalysisResult(
                tree=tree,
                samasa_type=stype,
                constituents=constituents,
                vigraha_laukika=" ".join(constituents),
                vigraha_alaukika=" + ".join(constituents),
                confidence=confidence,
                status=status,
                sutras_applied=sutras_for(stype),
            )
        )

    results.sort(key=lambda r: (-r.confidence, r.samasa_type != "bahuvrihi" if False else 0))
    results.sort(key=lambda r: -r.confidence)
    return results[:max_candidates]
