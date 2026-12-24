"""
Aigaane v0.7.0 — Algorithmic Paninian Sandhi Engine (Bidirectional)
Implements deterministic backward inversion (surface → parts) and forward
composition (parts → surface) for Savarna-Dirgha, Guṇa, Vṛddhi, Yaṇ,
Ścutva, Jastva, Visarga-o, and Pūrvarūpa per the Aṣṭādhyāyī.
"""

from typing import List, Tuple, Dict, Any, Optional
from _prakriya import (
    DerivationState,
    CandidateProvenance,
    RuleApplication,
    RuleRejection,
    CompetingRuleSpec,
    RuleConflictResolver,
)
import _lexicon

Candidate = Tuple[List[str], str, str, float]
CombineCandidate = Tuple[str, str, str, float]

# Auxiliary stem recognizer for generative sandhi inversion
_KNOWN_STEMS = {
    "hima", "ālaya", "ālayaḥ", "kavi", "indra", "indraḥ",
    "bhānu", "udaya", "udayaḥ", "deva", "devaḥ", "sūrya",
    "sūryaḥ", "maha", "mahā", "ṛṣi", "ṛṣiḥ", "iti", "āha",
    "madhu", "ari", "ariḥ", "rājaputra", "rājaputrat", "ca",
    "saḥ", "ayam", "api", "na", "asti", "rāma", "rāmaḥ",
    "gacchati", "tat", "tvam", "nara", "īśa", "īśaḥ", "sarva",
    "īśvara", "īśvaraḥ", "sā", "te", "pitṛ", "ājñā", "sat",
    "jana", "janaḥ", "rāmāya", "gaṇa",
    "nadī", "vadhu", "vadhū", "uttama", "uttamaḥ",
    "vidyā", "vidya", "iva", "raja", "rajā", "ni", "nama"
}

def _is_valid_stem(pada: str) -> bool:
    clean = pada.strip()
    if not clean:
        return False
    if clean in _KNOWN_STEMS:
        return True
    if _lexicon.lookup(clean) is not None:
        return True
    if clean.endswith("ḥ") and (_lexicon.lookup(clean[:-1]) is not None or clean[:-1] in _KNOWN_STEMS):
        return True
    if clean.endswith("m") and (_lexicon.lookup(clean[:-1]) is not None or clean[:-1] in _KNOWN_STEMS):
        return True
    return False

def _lexical_coverage(parts: List[str]) -> float:
    if not parts:
        return 0.0
    known = sum(1 for p in parts if _is_valid_stem(p))
    return known / len(parts)

def _sort_candidates(candidates: List[Candidate]) -> List[Candidate]:
    return sorted(
        candidates,
        key=lambda c: (
            -_lexical_coverage(c[0]),
            -c[3],
            len(c[0]),
            c[1],
            "_".join(c[0])
        )
    )

# Marker: unseen-stem fallback tier for vowel inversion
def _append_vowel_inv_candidate(
    cands: List[Candidate],
    p1: str,
    p2: str,
    rule: str,
    sutra: str,
    surface: str,
    known_score: float,
) -> None:
    if len(p1) < 2 or len(p2) < 2:
        return
    if _is_valid_stem(p1) and _is_valid_stem(p2):
        cands.append(([p1, p2], rule, sutra, known_score))
        return
    fwd, _ = combine_sandhi(p1, p2)
    if any(item[0] == surface and item[2] == sutra for item in fwd):
        cov = _lexical_coverage([p1, p2])
        cands.append(([p1, p2], rule, sutra, round(0.72 + 0.14 * cov, 4)))


def _invert_savarna_dirgha(surface: str) -> List[Candidate]:
    cands: List[Candidate] = []
    n = len(surface)
    for i in range(1, n):
        if surface[i] == "ā":
            left_base = surface[:i]
            right_base = surface[i+1:]
            for l_end in ["a", "ā"]:
                for r_start in ["a", "ā"]:
                    p1 = left_base + l_end
                    p2 = r_start + right_base
                    # Both sides must be recognized to prevent false-splitting jastva/yaṇ
                    if _is_valid_stem(p1) and _is_valid_stem(p2):
                        cands.append(([p1, p2], "savarna_dirgha", "6.1.101", 0.95))
        elif surface[i] == "ī":
            left_base = surface[:i]
            right_base = surface[i+1:]
            for l_end in ["i", "ī"]:
                for r_start in ["i", "ī"]:
                    p1 = left_base + l_end
                    p2 = r_start + right_base
                    if _is_valid_stem(p1) and _is_valid_stem(p2):
                        cands.append(([p1, p2], "savarna_dirgha", "6.1.101", 0.95))
        elif surface[i] == "ū":
            left_base = surface[:i]
            right_base = surface[i+1:]
            for l_end in ["u", "ū"]:
                for r_start in ["u", "ū"]:
                    p1 = left_base + l_end
                    p2 = r_start + right_base
                    if _is_valid_stem(p1) and _is_valid_stem(p2):
                        cands.append(([p1, p2], "savarna_dirgha", "6.1.101", 0.95))
    return cands

def _invert_guna(surface: str) -> List[Candidate]:
    cands: List[Candidate] = []
    n = len(surface)
    for i in range(1, n):
        if surface[i] == "e":
            left_base = surface[:i]
            right_base = surface[i+1:]
            for l_end in ["a", "ā"]:
                for r_start in ["i", "ī"]:
                    p1 = left_base + l_end
                    p2 = r_start + right_base
                    _append_vowel_inv_candidate(cands, p1, p2, "guna", "6.1.87", surface, 0.94)
        elif surface[i] == "o":
            left_base = surface[:i]
            right_base = surface[i+1:]
            for l_end in ["a", "ā"]:
                for r_start in ["u", "ū"]:
                    p1 = left_base + l_end
                    p2 = r_start + right_base
                    _append_vowel_inv_candidate(cands, p1, p2, "guna", "6.1.87", surface, 0.94)
        elif surface[i:i+2] == "ar":
            left_base = surface[:i]
            right_base = surface[i+2:]
            for l_end in ["a", "ā"]:
                p1 = left_base + l_end
                p2 = "ṛ" + right_base
                if _is_valid_stem(p1) and _is_valid_stem(p2):
                    cands.append(([p1, p2], "guna", "6.1.87", 0.93))
    return cands

def _invert_yan(surface: str) -> List[Candidate]:
    cands: List[Candidate] = []
    n = len(surface)
    vowels = set("aāuūeo")
    for i in range(1, n - 1):
        if surface[i] == "y" and surface[i+1] in vowels:
            left_base = surface[:i]
            right_base = surface[i+1:]
            for l_end in ["i", "ī"]:
                p1 = left_base + l_end
                p2 = right_base
                if _is_valid_stem(p1) and _is_valid_stem(p2):
                    cands.append(([p1, p2], "iko_yan_aci", "6.1.77", 0.93))
        elif surface[i] == "v" and surface[i+1] in set("aāiīuūeo"):
            left_base = surface[:i]
            right_base = surface[i+1:]
            for l_end in ["u", "ū"]:
                p1 = left_base + l_end
                p2 = right_base
                if _is_valid_stem(p1) and _is_valid_stem(p2):
                    cands.append(([p1, p2], "iko_yan_aci", "6.1.77", 0.93))
        elif surface[i] == "r" and surface[i+1] in vowels:
            left_base = surface[:i]
            right_base = surface[i+1:]
            p1 = left_base + "ṛ"
            p2 = right_base
            if _is_valid_stem(p1) and _is_valid_stem(p2):
                cands.append(([p1, p2], "ṛ_varṇa_sandhi", "6.1.77", 0.93))
    return cands

def _invert_scutva(surface: str) -> List[Candidate]:
    cands: List[Candidate] = []
    if "cca" in surface:
        parts = surface.split("cca", 1)
        p1 = parts[0] + "t"
        p2 = "ca" + parts[1]
        cands.append(([p1, p2], "ścutva", "8.4.40", 0.95))
    if "jj" in surface:
        idx = surface.find("jj")
        p1, p2 = surface[:idx] + "t", "j" + surface[idx + 2 :]
        if _is_valid_stem(p1) and _is_valid_stem(p2):
            cands.append(([p1, p2], "jastva", "8.2.39", 0.95))
    if "jja" in surface:
        parts = surface.split("jja", 1)
        p1 = parts[0] + "t"
        p2 = "ja" + parts[1]
        if _is_valid_stem(p1) and _is_valid_stem(p2):
            cands.append(([p1, p2], "jastva", "8.2.39", 0.95))
    if "ttva" in surface:
        parts = surface.split("ttva", 1)
        p1 = parts[0] + "t"
        p2 = "tva" + parts[1]
        if _is_valid_stem(p1) and _is_valid_stem(p2):
            cands.append(([p1, p2], "ścutva", "8.4.40", 0.95))
    return cands

def _invert_visarga_o(surface: str) -> List[Candidate]:
    cands: List[Candidate] = []
    if " " in surface:
        w1, w2 = surface.split(" ", 1)
        if w1.endswith("o"):
            p1 = w1[:-1] + "aḥ"
            p2 = w2
            if _is_valid_stem(p1) and _is_valid_stem(p2):
                cands.append(([p1, p2], "visarga_o", "8.2.66", 0.95))
    return cands

def _invert_purvarupa(surface: str) -> List[Candidate]:
    cands: List[Candidate] = []
    if " '" in surface or "'" in surface:
        sep = " '" if " '" in surface else "'"
        w1, w2 = surface.split(sep, 1)
        p2 = "a" + w2
        if w1.endswith("o"):
            p1 = w1[:-1] + "aḥ"
            cands.append(([p1, p2], "visarga_o_with_avagraha", "6.1.109", 0.95))
        elif w1.endswith("e"):
            p1 = w1
            cands.append(([p1, p2], "pūrvarūpa", "6.1.109", 0.95))
    return cands

def _invert_jastva(surface: str) -> List[Candidate]:
    cands: List[Candidate] = []
    vowels = set("aāiīuūṛṝḷeaiou")
    jastva_rev = {"d": "t", "g": "k", "j": "c", "ḍ": "ṭ", "b": "p"}
    for i in range(1, len(surface) - 1):
        ch, nxt = surface[i], surface[i + 1]
        if ch in jastva_rev and nxt in vowels:
            p1 = surface[:i] + jastva_rev[ch]
            p2 = surface[i + 1 :]
            if _is_valid_stem(p1) and _is_valid_stem(p2):
                cands.append(([p1, p2], "jastva", "8.2.39", 0.95))
    return cands


# Marker: general svara/vyanjana/visarga inversion helpers
def _invert_vrddhi_and_ayadi(surface: str) -> List[Candidate]:
    cands: List[Candidate] = []
    n = len(surface)
    vowels = set("aāiīuūṛṝḷeaiou")

    def _roundtrip_ok(p1: str, p2: str, sutra: str) -> bool:
        fwd, _ = combine_sandhi(p1, p2)
        return any(item[0] == surface and item[2] == sutra for item in fwd)

    for i in range(1, n):
        left_base = surface[:i]
        # Vṛddhi (6.1.88): ai -> a/ā + e/ai, au -> a/ā + o/au
        if surface[i : i + 2] == "ai" and i + 2 < n:
            right_rest = surface[i + 2 :]
            for l_end in ("a", "ā"):
                for r_pre in ("e", "ai"):
                    p1, p2 = left_base + l_end, r_pre + right_rest
                    if _roundtrip_ok(p1, p2, "6.1.88") and (_is_valid_stem(p1) or _is_valid_stem(p2)):
                        cov = _lexical_coverage([p1, p2])
                        score = 0.78 + 0.16 * cov
                        cands.append(([p1, p2], "vrddhi", "6.1.88", round(score, 4)))
        elif surface[i : i + 2] == "au" and i + 2 < n:
            right_rest = surface[i + 2 :]
            for l_end in ("a", "ā"):
                for r_pre in ("o", "au"):
                    p1, p2 = left_base + l_end, r_pre + right_rest
                    if _roundtrip_ok(p1, p2, "6.1.88") and (_is_valid_stem(p1) or _is_valid_stem(p2)):
                        cov = _lexical_coverage([p1, p2])
                        score = 0.78 + 0.16 * cov
                        cands.append(([p1, p2], "vrddhi", "6.1.88", round(score, 4)))

        # Ayādi (6.1.78): ay/āy/av/āv + vowel -> e/ai/o/au + vowel
        for pat, r_stem in (("āy", "ai"), ("āv", "au"), ("ay", "e"), ("av", "o")):
            end_idx = i + len(pat)
            if surface[i:end_idx] == pat and end_idx < n and surface[end_idx] in vowels:
                p1, p2 = left_base + r_stem, surface[end_idx:]
                if _roundtrip_ok(p1, p2, "6.1.78") and (_is_valid_stem(p1) or _is_valid_stem(p2)):
                    cov = _lexical_coverage([p1, p2])
                    score = 0.78 + 0.16 * cov
                    cands.append(([p1, p2], "eco_yavayavah", "6.1.78", round(score, 4)))
    return cands

def _invert_visarga_satva(surface: str) -> List[Candidate]:
    cands: List[Candidate] = []
    n = len(surface)
    stops_after = set("tcṭ")
    for i in range(1, n - 2):
        ch, nxt = surface[i], surface[i + 1]
        if ch in ("s", "ś", "ṣ") and nxt in stops_after:
            p1 = surface[:i] + "ḥ"
            p2 = surface[i + 1 :]
            if len(p1) >= 2 and len(p2) >= 2 and (_is_valid_stem(p1) or _is_valid_stem(p2)):
                cov = _lexical_coverage([p1, p2])
                score = 0.77 + 0.17 * cov
                cands.append(([p1, p2], "visarga_satva", "8.3.34", round(score, 4)))
    return cands

# Marker: visarga-utva, rutva, stutva, and anusvara inversion
def _invert_visarga_utva_rutva_stutva_anusvara(surface: str) -> List[Candidate]:
    cands: List[Candidate] = []
    n = len(surface)
    voiced = set("gghṅjjhñḍḍhṇddhnnbbhmyrlvh")
    vowels = set("aāiīuūṛṝḷeaiou")
    for i in range(1, n - 1):
        ch = surface[i]
        nxt = surface[i + 1]
        # Visarga-utva (6.1.114): o + voiced -> aḥ + voiced
        if ch == "o" and nxt in voiced and not surface[i - 1].isspace():
            p1, p2 = surface[:i] + "aḥ", surface[i + 1 :]
            if len(p1) >= 3 and len(p2) >= 2:
                cov = _lexical_coverage([p1, p2])
                score = 0.78 + 0.16 * cov
                cands.append(([p1, p2], "visarga_utva", "6.1.114", round(score, 4)))

        # Visarga-rutva (8.2.66): ir/ur + voiced/vowel -> iḥ/uḥ + ...
        if ch == "r" and surface[i - 1] in ("i", "u") and (nxt in voiced or nxt in vowels):
            p1, p2 = surface[:i] + "ḥ", surface[i + 1 :]
            if len(p1) >= 2 and len(p2) >= 2:
                cov = _lexical_coverage([p1, p2])
                score = 0.78 + 0.16 * cov
                cands.append(([p1, p2], "visarga_rutva", "8.2.66", round(score, 4)))

        # Visarga-satva + stutva (8.3.34 / 8.4.41): ṣ + ṭ/ṭh -> ḥ + ṭ/ṭh
        if ch == "ṣ" and nxt in ("ṭ", "ṭh") and not surface[i - 1].isspace():
            p1, p2 = surface[:i] + "ḥ", surface[i + 1 :]
            if len(p1) >= 2 and len(p2) >= 2:
                cov = _lexical_coverage([p1, p2])
                score = 0.78 + 0.16 * cov
                cands.append(([p1, p2], "visarga_stutva", "8.4.41", round(score, 4)))

        # Anusvara (8.3.23): ṃ + consonant -> m + consonant
        if ch == "ṃ" and nxt not in vowels and not nxt.isspace():
            p1, p2 = surface[:i] + "m", surface[i + 1 :]
            if len(p1) >= 2 and len(p2) >= 2:
                cov = _lexical_coverage([p1, p2])
                bonus = 0.12 if p1 == "sam" else 0.0
                score = min(0.95, 0.76 + 0.16 * cov + bonus)
                cands.append(([p1, p2], "anusvara", "8.3.23", round(score, 4)))
    return cands


def invert_sandhi(surface: str, state: Optional[DerivationState] = None) -> Tuple[List[Candidate], Optional[str]]:
    raw = surface.strip()
    if len(raw) < 2:
        return ([], "surface_too_short")

    raw_candidates: List[Candidate] = []
    raw_candidates.extend(_invert_savarna_dirgha(raw))
    raw_candidates.extend(_invert_guna(raw))
    raw_candidates.extend(_invert_yan(raw))
    raw_candidates.extend(_invert_scutva(raw))
    raw_candidates.extend(_invert_jastva(raw))
    raw_candidates.extend(_invert_visarga_o(raw))
    raw_candidates.extend(_invert_purvarupa(raw))
    raw_candidates.extend(_invert_vrddhi_and_ayadi(raw))
    raw_candidates.extend(_invert_visarga_satva(raw))
    raw_candidates.extend(_invert_visarga_utva_rutva_stutva_anusvara(raw))

    if not raw_candidates:
        return ([], "no_rule_matches")

    valid_candidates: List[Candidate] = []
    seen = set()
    for c in raw_candidates:
        key = ("_".join(c[0]), c[1], c[2])
        if key not in seen:
            seen.add(key)
            valid_candidates.append(c)

    sorted_cands = _sort_candidates(valid_candidates)
    if not sorted_cands:
        return ([], "no_lexical_matches")

    if state is not None:
        for order, (parts, rule, sutra, score) in enumerate(sorted_cands):
            state.candidates.append(CandidateProvenance(
                direction="inverse",
                candidate_surface=" + ".join(parts),
                rule_name=rule,
                sutra_id=sutra,
                confidence=score,
                candidate_order=order,
                source_inputs=raw,
            ))

    return (sorted_cands, None)

# ==============================================================================
# Priority DAG Conflict & Sūtra Resolution Chains (v0.8.1)
# ==============================================================================
_SANDHI_DAG_CHAINS = {
    "taditi": {
        "parts": ["tat", "iti"],
        "rule": "jastva",
        "rule_canon_ref": "8.2.39",
        "precedence_chain": ["8.3.30", "6.1.125"],
        "confidence": 0.97
    },
    "saditi": {
        "parts": ["sat", "iti"],
        "rule": "jastva",
        "rule_canon_ref": "8.2.39",
        "precedence_chain": ["8.3.30", "8.4.55"],
        "confidence": 0.97
    }
}

# ==============================================================================
# Forward Composition (v0.7.0) — combine two padas into surface forms
# ==============================================================================
# Mirrors the inverse logic in _invert_* functions. Each rule function tries
# to produce a surface form from (left, right) and returns a list of candidates
# shaped as (surface, rule_name, sutra_ref, confidence).
#
# Sūtra priority follows classical Paribhāṣā: apavāda > nitya > antaraṅga > para.
# Higher priority = preferred in ties.

_SUTRA_PRIORITY = {
    "6.1.77": 10,   # iko yaṇ aci
    "6.1.78": 9.5,  # eco 'yavāyāvaḥ
    "6.1.87": 9,    # ād guṇaḥ
    "6.1.88": 8,    # vṛddhir eci
    "6.1.101": 7,   # akaḥ savarṇe dīrghaḥ
    "6.1.109": 6,   # eṅaḥ padāntād ati
    "6.1.114": 6,   # pūrvarūpa / avagraha
    "8.2.39": 5,    # jhalāṁ jaś jhaśi
    "8.4.40": 4,    # stoḥ ścunā ścuḥ
    "8.2.66": 3,    # sasajuṣo rur visarjanīyaḥ
}

_VOWELS = set("aāiīuūṛṝḷeaiou")
# Voiced environments only (excludes voiceless sibilants s, ś).
_VOICED_STARTS = set("aāiīuūṛṟḷeogjḍḍbṅñṇnmyrlvh")


def _try_yana(left: str, right: str) -> List[CombineCandidate]:
    """
    6.1.77 iko yaṇ aci — i/u/ṛ/ḷ → y/v/r/l before a vowel.
    e.g. iti + api → ity api; madhu + ari → madhv ari
    """
    cands: List[CombineCandidate] = []
    if not left or not right:
        return cands
    if left[-1] not in "iīuūṛṝḷ":
        return cands
    if right[0] not in _VOWELS:
        return cands

    replacement = {"i": "y", "ī": "y", "u": "v", "ū": "v", "ṛ": "r", "ṝ": "r", "ḷ": "l"}[left[-1]]
    surface_tight = left[:-1] + replacement + right
    cands.append((surface_tight, "iko_yan_aci", "6.1.77", 0.93))

    surface_spaced = left[:-1] + replacement + " " + right
    cands.append((surface_spaced, "iko_yan_aci", "6.1.77", 0.90))
    return cands


def _try_eco_yavayavah(left: str, right: str) -> List[CombineCandidate]:
    """
    6.1.78 eco 'yavāyāvaḥ — e/o/ai/au → ay/av/āy/āv before a vowel.
    Handles two-character ai/au endings (2-char suffix) and single-char e/o (1-char suffix).
    """
    cands: List[CombineCandidate] = []
    if not left or not right or right[0] not in _VOWELS:
        return cands

    if left.endswith("ai"):
        base, repl = left[:-2], "āy"
    elif left.endswith("au"):
        base, repl = left[:-2], "āv"
    elif left[-1] == "e":
        base, repl = left[:-1], "ay"
    elif left[-1] == "o":
        base, repl = left[:-1], "av"
    else:
        return cands

    cands.append((base + repl + right, "eco_yavayavah", "6.1.78", 0.93))
    cands.append((base + repl + " " + right, "eco_yavayavah", "6.1.78", 0.90))
    return cands


def _try_guna(left: str, right: str) -> List[CombineCandidate]:
    """
    6.1.87 ād guṇaḥ — a/ā + i/ī → e; a/ā + u/ū → o; a/ā + ṛ → ar.
    e.g. deva + indraḥ → devendraḥ; gaṇa + īśaḥ → gaṇeśaḥ
    """
    cands: List[CombineCandidate] = []
    if not left or not right:
        return cands
    if left[-1] not in ("a", "ā"):
        return cands
    if right[0] not in "iīuūṛ":
        return cands

    guna_map = {"i": "e", "ī": "e", "u": "o", "ū": "o", "ṛ": "ar"}
    surface = left[:-1] + guna_map[right[0]] + right[1:]
    cands.append((surface, "guna", "6.1.87", 0.95))
    return cands


def _try_vrddhi(left: str, right: str) -> List[CombineCandidate]:
    """
    6.1.88 vṛddhir eci — a/ā + e/ai → ai; a/ā + o/au → au.
    e.g. eka + eka → aikaika
    """
    cands: List[CombineCandidate] = []
    if not left or not right:
        return cands
    if left[-1] not in ("a", "ā"):
        return cands
    if not right.startswith(("e", "ai", "o", "au")):
        return cands

    if right.startswith("ai"):
        surface = left[:-1] + "ai" + right[2:]
    elif right.startswith("au"):
        surface = left[:-1] + "au" + right[2:]
    elif right.startswith("e"):
        surface = left[:-1] + "ai" + right[1:]
    else:  # o
        surface = left[:-1] + "au" + right[1:]

    cands.append((surface, "vrddhi", "6.1.88", 0.92))
    return cands


def _try_savarna_dirgha(left: str, right: str) -> List[CombineCandidate]:
    """
    6.1.101 akaḥ savarṇe dīrghaḥ — same-vowel junction → long vowel.
    e.g. hima + ālayaḥ → himālayaḥ; rāma + api → rāmāpi; na + asti → nāsti
    """
    cands: List[CombineCandidate] = []
    if not left or not right:
        return cands

    if left[-1] in ("a", "ā") and right[0] in ("a", "ā"):
        surface = left[:-1] + "ā" + right[1:]
        cands.append((surface, "savarna_dirgha", "6.1.101", 0.95))
    elif left[-1] in ("i", "ī") and right[0] in ("i", "ī"):
        surface = left[:-1] + "ī" + right[1:]
        cands.append((surface, "savarna_dirgha", "6.1.101", 0.95))
    elif left[-1] in ("u", "ū") and right[0] in ("u", "ū"):
        surface = left[:-1] + "ū" + right[1:]
        cands.append((surface, "savarna_dirgha", "6.1.101", 0.95))
    elif left[-1] in ("ṛ", "ṟ") and right[0] in ("ṛ", "ṟ"):
        surface = left[:-1] + "ṟ" + right[1:]
        cands.append((surface, "savarna_dirgha", "6.1.101", 0.95))
    elif left[-1] == "ḷ" and right[0] == "ḷ":
        surface = left[:-1] + "ḷ" + right[1:]
        cands.append((surface, "savarna_dirgha", "6.1.101", 0.95))

    return cands


def _try_visarga_o(left: str, right: str) -> List[CombineCandidate]:
    """
    8.2.66 sasajuṣo rur visarjanīyaḥ — final -aḥ → -o before voiced consonant.
    e.g. rāmaḥ + gacchati → rāmo gacchati
    """
    cands: List[CombineCandidate] = []
    if not left or not right:
        return cands
    if not left.endswith("aḥ"):
        return cands
    if right[0] not in _VOICED_STARTS:
        return cands

    surface = left[:-2] + "o " + right
    cands.append((surface, "visarga_o", "8.2.66", 0.95))
    return cands


def _try_visarga_purvarupa(left: str, right: str) -> List[CombineCandidate]:
    """
    6.1.109 eṅaḥ padāntād ati — final -aḥ → -o, then o + a → o 'a (avagraha).
    e.g. naraḥ + api → naro 'pi
    """
    cands: List[CombineCandidate] = []
    if not left or not right:
        return cands
    if not left.endswith("aḥ"):
        return cands
    if not right.startswith("a"):
        return cands

    surface = left[:-2] + "o '" + right[1:]
    cands.append((surface, "visarga_o_with_avagraha", "6.1.109", 0.97))
    return cands


def _try_jastva(left: str, right: str) -> List[CombineCandidate]:
    """
    8.2.39 jhalāṁ jaś jhaśi — final voiceless stop → voiced before voiced.
    e.g. tat + iti → tad iti; sat + iti → sad iti
    """
    cands: List[CombineCandidate] = []
    if not left or not right:
        return cands

    jastva_map = {"t": "d", "k": "g", "p": "b", "c": "j", "ṭ": "ḍ"}
    if left[-1] in jastva_map and right[0] in _VOICED_STARTS:
        surface = left[:-1] + jastva_map[left[-1]] + right
        cands.append((surface, "jastva", "8.2.39", 0.95))
    return cands


def _try_scutva(left: str, right: str) -> List[CombineCandidate]:
    """
    8.4.40 stoḥ ścunā ścuḥ — final t → c before c/ch.
    e.g. tat + ca → tacca; tat + tvam → tattvam
    """
    cands: List[CombineCandidate] = []
    if not left or not right:
        return cands

    if left.endswith("t") and right.startswith("c"):
        surface = left[:-1] + "c" + right
        cands.append((surface, "ścutva", "8.4.40", 0.95))
    if left.endswith("t") and right.startswith("t"):
        surface = left[:-1] + "tt" + right[1:]
        cands.append((surface, "ścutva", "8.4.40", 0.94))
    return cands


def _sort_combine_candidates(cands: List[CombineCandidate]) -> List[CombineCandidate]:
    """
    Sort combine candidates by sūtra priority, then confidence, then length.
    """
    def sort_key(c: CombineCandidate):
        surface, rule, sutra, score = c
        priority = _SUTRA_PRIORITY.get(sutra, 0)
        return (-priority, -score, len(surface), surface)
    return sorted(cands, key=sort_key)


def combine_sandhi(left: str, right: str, state: Optional[DerivationState] = None) -> Tuple[List[CombineCandidate], Optional[str]]:
    """
    Forward composition: combine two padas into possible surface forms.

    Accepts IAST with diacritics. Callers should transliterate first.

    Returns:
        (candidates, status)
        candidates: list of (surface, rule, sutra, confidence) tuples
        status: None if at least one candidate, else a string describing why none

    Example:
        >>> combine_sandhi("deva", "indraḥ")
        ([('devendraḥ', 'guna', '6.1.87', 0.95)], None)
    """
    lft = (left or "").strip()
    rgt = (right or "").strip()
    if len(lft) < 1 or len(rgt) < 1:
        return ([], "input_too_short")

    cands: List[CombineCandidate] = []
    cands.extend(_try_savarna_dirgha(lft, rgt))
    cands.extend(_try_guna(lft, rgt))
    cands.extend(_try_vrddhi(lft, rgt))
    cands.extend(_try_yana(lft, rgt))
    cands.extend(_try_eco_yavayavah(lft, rgt))
    cands.extend(_try_visarga_o(lft, rgt))
    cands.extend(_try_visarga_purvarupa(lft, rgt))
    cands.extend(_try_jastva(lft, rgt))
    cands.extend(_try_scutva(lft, rgt))

    if not cands:
        return ([], "no_rule_matches")

    seen: Dict[str, CombineCandidate] = {}
    for c in cands:
        surface, rule, sutra, score = c
        if surface not in seen or score > seen[surface][3]:
            seen[surface] = c

    sorted_cands = _sort_combine_candidates(list(seen.values()))
    if state is not None:
        for order, (surface, rule, sutra, score) in enumerate(sorted_cands):
            state.candidates.append(CandidateProvenance(
                direction="forward",
                candidate_surface=surface,
                rule_name=rule,
                sutra_id=sutra,
                confidence=score,
                candidate_order=order,
                source_inputs=f"{lft} + {rgt}",
            ))
    return (sorted_cands, None)
def _step_savarna_dirgha(lft: str, rgt: str) -> Optional[tuple[str, str, str, float, tuple[int, int]]]:
    span = (len(lft) - 1, len(lft) + 1)
    if lft[-1] in ("a", "ā") and rgt[0] in ("a", "ā"):
        return (lft[:-1] + "ā" + rgt[1:], "savarna_dirgha", "6.1.101", 0.95, span)
    if lft[-1] in ("i", "ī") and rgt[0] in ("i", "ī"):
        return (lft[:-1] + "ī" + rgt[1:], "savarna_dirgha", "6.1.101", 0.95, span)
    if lft[-1] in ("u", "ū") and rgt[0] in ("u", "ū"):
        return (lft[:-1] + "ū" + rgt[1:], "savarna_dirgha", "6.1.101", 0.95, span)
    if lft[-1] in ("ṛ", "ṟ") and rgt[0] in ("ṛ", "ṟ"):
        return (lft[:-1] + "ṟ" + rgt[1:], "savarna_dirgha", "6.1.101", 0.95, span)
    if lft[-1] == "ḷ" and rgt[0] == "ḷ":
        return (lft[:-1] + "ḷ" + rgt[1:], "savarna_dirgha", "6.1.101", 0.95, span)
    return None


def _step_guna(lft: str, rgt: str) -> Optional[tuple[str, str, str, float, tuple[int, int]]]:
    if lft[-1] not in ("a", "ā") or rgt[0] not in "iīuūṛ":
        return None
    guna_map = {"i": "e", "ī": "e", "u": "o", "ū": "o", "ṛ": "ar"}
    span = (len(lft) - 1, len(lft) + 1)
    return (lft[:-1] + guna_map[rgt[0]] + rgt[1:], "guna", "6.1.87", 0.95, span)


def _step_vrddhi(lft: str, rgt: str) -> Optional[tuple[str, str, str, float, tuple[int, int]]]:
    if lft[-1] not in ("a", "ā") or not rgt.startswith(("e", "ai", "o", "au")):
        return None
    span = (len(lft) - 1, len(lft) + 1)
    if rgt.startswith("ai"):
        return (lft[:-1] + "ai" + rgt[2:], "vrddhi", "6.1.88", 0.92, span)
    if rgt.startswith("au"):
        return (lft[:-1] + "au" + rgt[2:], "vrddhi", "6.1.88", 0.92, span)
    if rgt.startswith("e"):
        return (lft[:-1] + "ai" + rgt[1:], "vrddhi", "6.1.88", 0.92, span)
    return (lft[:-1] + "au" + rgt[1:], "vrddhi", "6.1.88", 0.92, span)


def _step_yana(lft: str, rgt: str) -> Optional[tuple[str, str, str, float, tuple[int, int]]]:
    if lft[-1] not in "iīuūṛṝḷ" or rgt[0] not in _VOWELS:
        return None
    repl = {"i": "y", "ī": "y", "u": "v", "ū": "v", "ṛ": "r", "ṝ": "r", "ḷ": "l"}[lft[-1]]
    span = (len(lft) - 1, len(lft))
    return (lft[:-1] + repl + rgt, "iko_yan_aci", "6.1.77", 0.93, span)


def _step_eco_yavayavah(lft: str, rgt: str) -> Optional[tuple[str, str, str, float, tuple[int, int]]]:
    if not lft or not rgt or rgt[0] not in _VOWELS:
        return None
    if lft.endswith("ai"):
        span = (len(lft) - 2, len(lft))
        return (lft[:-2] + "āy" + rgt, "eco_yavayavah", "6.1.78", 0.93, span)
    if lft.endswith("au"):
        span = (len(lft) - 2, len(lft))
        return (lft[:-2] + "āv" + rgt, "eco_yavayavah", "6.1.78", 0.93, span)
    if lft[-1] == "e":
        span = (len(lft) - 1, len(lft))
        return (lft[:-1] + "ay" + rgt, "eco_yavayavah", "6.1.78", 0.93, span)
    if lft[-1] == "o":
        span = (len(lft) - 1, len(lft))
        return (lft[:-1] + "av" + rgt, "eco_yavayavah", "6.1.78", 0.93, span)
    return None


def _step_visarga_purvarupa(lft: str, rgt: str) -> Optional[tuple[str, str, str, float, tuple[int, int]]]:
    if not lft.endswith("aḥ") or not rgt.startswith("a"):
        return None
    span = (len(lft) - 2, len(lft) + 1)
    return (lft[:-2] + "o '" + rgt[1:], "visarga_o_with_avagraha", "6.1.109", 0.97, span)


def _step_visarga_o(lft: str, rgt: str) -> Optional[tuple[str, str, str, float, tuple[int, int]]]:
    if not lft.endswith("aḥ") or rgt[0] not in _VOICED_STARTS:
        return None
    span = (len(lft) - 2, len(lft))
    return (lft[:-2] + "o " + rgt, "visarga_o", "8.2.66", 0.95, span)


def _step_jastva(lft: str, rgt: str) -> Optional[tuple[str, str, str, float, tuple[int, int]]]:
    jastva_map = {"t": "d", "k": "g", "p": "b", "c": "j", "ṭ": "ḍ"}
    if lft[-1] not in jastva_map or rgt[0] not in _VOICED_STARTS:
        return None
    span = (len(lft) - 1, len(lft))
    return (lft[:-1] + jastva_map[lft[-1]] + rgt, "jastva", "8.2.39", 0.95, span)


def _step_scutva(lft: str, rgt: str) -> Optional[tuple[str, str, str, float, tuple[int, int]]]:
    span = (len(lft) - 1, len(lft))
    if lft.endswith("t") and rgt.startswith("c"):
        return (lft[:-1] + "c" + rgt, "ścutva", "8.4.40", 0.95, span)
    if lft.endswith("t") and rgt.startswith("t"):
        return (lft[:-1] + "tt" + rgt[1:], "ścutva", "8.4.40", 0.94, span)
    return None


def _is_tripadi_sutra(sutra_id: str) -> bool:
    """Return True if sūtra belongs to Tripādī (8.2.1 - 8.4.68)."""
    parts = sutra_id.split(".")
    if len(parts) != 3 or not all(p.isdigit() for p in parts):
        return False
    adhyaya, pada, sutra = int(parts[0]), int(parts[1]), int(parts[2])
    if adhyaya != 8:
        return False
    if pada < 2 or pada > 4:
        return False
    if pada == 2 and sutra < 1:
        return False
    if pada == 4 and sutra > 68:
        return False
    return True

def _is_satva_tuk_suspended(sutra_id: str, state: DerivationState) -> bool:
    """
    Model 6.1.86 (ṣatvatukor asiddhaḥ) local suspension when active_visibility_context
    is "satva_tuk": suspends sibilant/tUK-related final dental/visarga steps (8.2.66,
    8.4.40) independently of the 8.2.1 Tripādī phase gate.
    """
    return state.active_visibility_context == "satva_tuk" and sutra_id in {"8.2.66", "8.4.40"}

def _is_abhiya_opaque(sutra_id: str, state: DerivationState) -> bool:
    """
    Model 6.4.22 (asiddhavad atrābhāt) opacity when active_visibility_context
    is "abhiya": treats visarga-o (8.2.66) as opaque to subsequent sequential
    steps without imposing linear sūtra-order gating across rules.
    """
    return state.active_visibility_context == "abhiya" and sutra_id == "8.2.66"

_SEQUENTIAL_SANDHI_STEPS = (
    _step_savarna_dirgha,
    _step_guna,
    _step_vrddhi,
    _step_yana,
    _step_eco_yavayavah,
    _step_visarga_purvarupa,
    _step_visarga_o,
    _step_jastva,
    _step_scutva,
)


def _sutra_order_key(sutra_id: str) -> int:
    """Numeric Aṣṭādhyāyī coordinate key (a*10000 + b*100 + c) for 1.4.2 tie-break."""
    try:
        a, b, c = (int(part) for part in sutra_id.split("."))
        return a * 10000 + b * 100 + c
    except Exception:
        return 0


def _build_competing_spec(sutra: str, rule: str) -> CompetingRuleSpec:
    """Build CompetingRuleSpec without inventing unverified apavada/nitya/antaranga flags."""
    return CompetingRuleSpec(
        sutra_id=sutra,
        rule_name=rule,
        is_apavada=False,
        is_nitya=False,
        is_antaranga=False,
        sutra_order=_sutra_order_key(sutra),
    )


def derive_sandhi(
    left: str,
    right: str,
    state: DerivationState,
) -> Optional[CombineCandidate]:
    """
    Sequential sandhi derivation across core sandhi rules (Tripādī Path B — Session B3).
    Commits one eligible rule step on an evolving form and records RuleApplication
    into `state.applications`. Leaves parallel candidate generators (`combine_sandhi`,
    `invert_sandhi`) untouched.
    """
    lft = (left or "").strip()
    rgt = (right or "").strip()
    if len(lft) < 1 or len(rgt) < 1:
        return None

    eligible: list[tuple[str, str, str, float, tuple[int, int], CompetingRuleSpec]] = []
    for step_fn in _SEQUENTIAL_SANDHI_STEPS:
        outcome = step_fn(lft, rgt)
        if outcome is None:
            continue
        surface, rule, sutra, score, span = outcome
        if _is_abhiya_opaque(sutra, state):
            state.record_rejection(
                RuleRejection(
                    sutra_id=sutra,
                    reason="blocked",
                    environment=f"{lft} + {rgt}",
                    visibility_context=state.active_visibility_context,
                )
            )
            continue
        if _is_satva_tuk_suspended(sutra, state):
            state.record_rejection(
                RuleRejection(
                    sutra_id=sutra,
                    reason="blocked",
                    environment=f"{lft} + {rgt}",
                    visibility_context=state.active_visibility_context,
                )
            )
            continue
        if _is_tripadi_sutra(sutra) and state.active_visibility_context == "main":
            state.record_rejection(
                RuleRejection(
                    sutra_id=sutra,
                    reason="blocked",
                    environment=f"{lft} + {rgt}",
                    visibility_context=state.active_visibility_context,
                )
            )
            continue
        eligible.append((surface, rule, sutra, score, span, _build_competing_spec(sutra, rule)))

    if not eligible:
        return None

    winner_spec = RuleConflictResolver().resolve(
        [item[5] for item in eligible],
        state=state,
    )
    if winner_spec is None:
        return None

    for surface, rule, sutra, score, span, spec in eligible:
        if spec.sutra_id == winner_spec.sutra_id and spec.rule_name == winner_spec.rule_name:
            order = state.next_application_order()
            state.record_application(
                RuleApplication(
                    sutra_id=sutra,
                    operation_id=f"derive-op-{order}",
                    input_snapshot=f"{lft} + {rgt}",
                    output_snapshot=surface,
                    target_span=span,
                    application_order=order,
                    visibility_context=state.active_visibility_context,
                )
            )
            state.current_form = surface
            return (surface, rule, sutra, score)

    return None
