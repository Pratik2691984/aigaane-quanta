"""Bridge to _sandhi_gen -- samasa never reimplements sandhi."""
import sys
from dataclasses import dataclass
from pathlib import Path

_ENGINE_DIR = Path(__file__).resolve().parent.parent
if str(_ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(_ENGINE_DIR))

try:
    from _sandhi_gen import combine_sandhi, invert_sandhi
    _HAS_SANDHI = True
except Exception:
    _HAS_SANDHI = False


@dataclass(frozen=True)
class JoinResult:
    surface: str
    rule: str = None
    sutra: str = None
    score: float = 0.5


@dataclass(frozen=True)
class SplitCandidate:
    left: str
    right: str
    rule: str
    sutra: str
    score: float


def join_with_sandhi(left, right):
    """Single junction. Concatenation with score=0.5 if no rule fires."""
    if not _HAS_SANDHI:
        return JoinResult(left + right)
    try:
        cands, _ = combine_sandhi(left, right)
        if not cands:
            return JoinResult(left + right)
        surface, rule, sutra, score = cands[0]
        return JoinResult(surface, rule, sutra, score)
    except Exception:
        return JoinResult(left + right)


def split_with_sandhi(surface):
    """All reverse-sandhi splits at every internal position."""
    if not _HAS_SANDHI:
        return []
    try:
        cands, _ = invert_sandhi(surface)
        out = []
        for item in (cands or []):
            split_list = item[0]
            if isinstance(split_list, (list, tuple)) and len(split_list) >= 2:
                out.append(SplitCandidate(
                    split_list[0], split_list[1],
                    item[1], item[2], item[3],
                ))
        return out
    except Exception:
        return []
