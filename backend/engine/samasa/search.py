"""Depth-bounded compound split enumeration."""
from dataclasses import dataclass

from .internal_sandhi import split_with_sandhi


@dataclass(frozen=True)
class SplitNode:
    left: str
    right: str
    depth: int
    junction_score: float
    rule: str | None = None
    sutra: str | None = None
    right_child: "SplitNode | None" = None


def _sandhi_splits(surface: str):
    out = []
    for sp in split_with_sandhi(surface):
        if sp.left and sp.right:
            out.append((sp.left, sp.right, float(sp.score), sp.rule, sp.sutra))
    return out


def _heuristic_splits(surface: str):
    n = len(surface)
    for i in range(2, n - 1):
        yield (surface[:i], surface[i:], 0.55, None, None)
    for i, ch in enumerate(surface):
        if not (1 <= i < n - 1):
            continue
        if ch == "o":
            yield (surface[:i] + "a", "u" + surface[i + 1:], 0.78, "guna", "6.1.87")
            yield (surface[:i] + "a", "ū" + surface[i + 1:], 0.62, "guna", "6.1.87")
        elif ch == "e":
            yield (surface[:i] + "a", "i" + surface[i + 1:], 0.78, "guna", "6.1.87")
            yield (surface[:i] + "a", "ī" + surface[i + 1:], 0.62, "guna", "6.1.87")
        elif ch == "ā":
            yield (surface[:i] + "a", "a" + surface[i + 1:], 0.72, "savarna_dirgha", "6.1.101")
            yield (surface[:i] + "a", "ā" + surface[i + 1:], 0.68, "savarna_dirgha", "6.1.101")
            yield (surface[:i], "ā" + surface[i + 1:], 0.56, None, None)


def enumerate_splits(surface: str, *, max_depth: int = 3, _depth: int = 1) -> list[SplitNode]:
    """Enumerate candidate splits up to max_depth without lookup lock-in."""
    s = (surface or "").strip()
    if len(s) < 4 or _depth > max(1, max_depth):
        return []

    seen = set()
    ordered = []
    for item in _sandhi_splits(s):
        key = (item[0], item[1])
        if key not in seen:
            seen.add(key)
            ordered.append(item)
    for item in _heuristic_splits(s):
        key = (item[0], item[1])
        if key not in seen:
            seen.add(key)
            ordered.append(item)

    nodes: list[SplitNode] = []
    for left, right, score, rule, sutra in ordered:
        child = None
        if _depth < max_depth and len(right) >= 4:
            sub = enumerate_splits(right, max_depth=max_depth, _depth=_depth + 1)
            if sub:
                child = sub[0]
        nodes.append(
            SplitNode(
                left=left,
                right=right,
                depth=_depth,
                junction_score=score,
                rule=rule,
                sutra=sutra,
                right_child=child,
            )
        )
    return nodes
