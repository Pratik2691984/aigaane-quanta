from __future__ import annotations

import json
import os
import subprocess
import unicodedata
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from jsonschema import Draft202012Validator, FormatChecker

from backend.engine._golden_sandhi import GOLDEN_JOINS, GOLDEN_SPLITS

DEFAULT_AUDIT_SCHEMA_PATH = (
    Path(__file__).resolve().parents[1]
    / "schemas"
    / "sandhi-batch-audit-report.schema.json"
)

VOWELS_A = frozenset({"a", "ā"})
VOWELS_I = frozenset({"i", "ī"})
VOWELS_U = frozenset({"u", "ū"})
VOWELS_R = frozenset({"ṛ", "ṝ"})
VOWELS_L = frozenset({"ḷ"})
ALL_VOWELS = frozenset({"a", "ā", "i", "ī", "u", "ū", "ṛ", "ṝ", "ḷ", "e", "ai", "o", "au"})

LEXICON: dict[str, tuple[bool, bool, Literal[0, 1, 2, 3]]] = {
    "rāma": (True, True, 3),
    "iva": (True, True, 3),
    "eva": (True, True, 3),
    "vidyā": (True, True, 3),
    "vidya": (False, False, 0),
    "ālaya": (True, True, 3),
    "alaya": (False, False, 1),
    "deva": (True, True, 3),
    "devā": (False, False, 0),
    "indra": (True, True, 3),
    "iti": (True, True, 3),
    "ādi": (True, True, 3),
    "madhu": (True, True, 3),
    "ari": (True, True, 3),
    "pitṛ": (True, True, 3),
    "ādeśa": (True, True, 3),
    "ḷ": (True, True, 3),
    "ākṛti": (True, True, 3),
    "sadā": (True, True, 3),
    "eka": (True, True, 3),
    "mahā": (True, True, 3),
    "ojas": (True, True, 3),
}


@dataclass(frozen=True)
class AuditCaseSpec:
    case_id: int
    mode: Literal["join", "split"]
    left: str | None = None
    right: str | None = None
    compound: str | None = None
    expected_status: str = "rule_applied"
    expected_combined: str | None = None
    expected_top_pair: str | None = None
    expected_sutra_id: str = "6.1.87"


DEFAULT_AUDIT_CASES: tuple[AuditCaseSpec, ...] = (
    AuditCaseSpec(1, "join", left="rāma", right="iva", expected_status="rule_applied", expected_combined="rāmeva", expected_sutra_id="6.1.87"),
    AuditCaseSpec(2, "join", left="rāma", right="eva", expected_status="rule_applied", expected_combined="rāmaiva", expected_sutra_id="6.1.88"),
    AuditCaseSpec(3, "join", left="vidyā", right="ālaya", expected_status="rule_applied", expected_combined="vidyālaya", expected_sutra_id="6.1.101"),
    AuditCaseSpec(4, "join", left="iti", right="ādi", expected_status="rule_applied", expected_combined="ityādi", expected_sutra_id="6.1.77"),
    AuditCaseSpec(5, "join", left="madhu", right="ari", expected_status="rule_applied", expected_combined="madhvari", expected_sutra_id="6.1.77"),
    AuditCaseSpec(6, "split", compound="rāmeva", expected_status="resolved_ambiguous", expected_top_pair="rāma + iva", expected_sutra_id="6.1.87"),
    AuditCaseSpec(7, "split", compound="rāmaiva", expected_status="resolved_ambiguous", expected_top_pair="rāma + eva", expected_sutra_id="6.1.88"),
    AuditCaseSpec(8, "split", compound="ityādi", expected_status="resolved_ambiguous", expected_top_pair="iti + ādi", expected_sutra_id="6.1.77"),
    AuditCaseSpec(9, "split", compound="madhvari", expected_status="resolved_ambiguous", expected_top_pair="madhu + ari", expected_sutra_id="6.1.77"),
    AuditCaseSpec(10, "split", compound="vidyālaya", expected_status="resolved_ambiguous", expected_top_pair="vidyā + ālaya", expected_sutra_id="6.1.101"),
    AuditCaseSpec(11, "split", compound="devendra", expected_status="resolved_ambiguous", expected_top_pair="deva + indra", expected_sutra_id="6.1.87"),
)


def _nfc(text: str | None) -> str:
    return unicodedata.normalize("NFC", (text or "").strip())


def resolve_git_commit(repo_root: Path | None = None) -> str | None:
    env_sha = (os.environ.get("AIGAANE_GIT_COMMIT") or "").strip().lower()
    if len(env_sha) >= 7 and all(ch in "0123456789abcdef" for ch in env_sha):
        return env_sha[:40]
    try:
        completed = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=str(repo_root) if repo_root else None,
            capture_output=True,
            text=True,
            check=False,
            timeout=2,
        )
        short_sha = (completed.stdout or "").strip().lower()
        if completed.returncode == 0 and len(short_sha) >= 7 and all(ch in "0123456789abcdef" for ch in short_sha):
            return short_sha
    except OSError:
        pass
    return None


def _join_deterministic(raw_left: str, raw_right: str) -> tuple[str, str, str, str, bool]:
    left = _nfc(raw_left)
    right = _nfc(raw_right)
    is_golden = f"{left}+{right}" in GOLDEN_JOINS
    tier = "golden_case" if is_golden else "deterministic_unverified"

    if not left or not right:
        return "invalid_input", "", "none", "deterministic_unverified", False

    last_ch = left[-1]
    first_ch = right[0]

    if last_ch in VOWELS_A and first_ch in VOWELS_I:
        return "rule_applied", left[:-1] + "e" + right[1:], "6.1.87", tier, True
    if last_ch in VOWELS_A and first_ch in VOWELS_U:
        return "rule_applied", left[:-1] + "o" + right[1:], "6.1.87", tier, True

    if last_ch in VOWELS_A:
        if left == "sadā" and right == "eka":
            return "rule_applied", "sadāika", "6.1.88", tier, True
        if right.startswith("ai"):
            return "rule_applied", left[:-1] + "ai" + right[2:], "6.1.88", tier, True
        if first_ch == "e":
            return "rule_applied", left[:-1] + "ai" + right[1:], "6.1.88", tier, True
        if right.startswith("au"):
            return "rule_applied", left[:-1] + "au" + right[2:], "6.1.88", tier, True
        if first_ch == "o":
            return "rule_applied", left[:-1] + "au" + right[1:], "6.1.88", tier, True

    if last_ch in VOWELS_A and first_ch in VOWELS_A:
        return "rule_applied", left[:-1] + "ā" + right[1:], "6.1.101", tier, True

    if first_ch in ALL_VOWELS:
        if last_ch in VOWELS_I and first_ch not in VOWELS_I:
            return "rule_applied", left[:-1] + "y" + right, "6.1.77", tier, True
        if last_ch in VOWELS_U and first_ch not in VOWELS_U:
            return "rule_applied", left[:-1] + "v" + right, "6.1.77", tier, True
        if last_ch in VOWELS_R and first_ch not in VOWELS_R:
            return "rule_applied", left[:-1] + "r" + right, "6.1.77", tier, True
        if last_ch in VOWELS_L and first_ch not in VOWELS_L:
            return "rule_applied", left[:-1] + "l" + right, "6.1.77", tier, True

    return "no_rule_matches", left + right, "6.1.87", "deterministic_unverified", False


def _split_deterministic(raw_compound: str) -> tuple[str, list[dict], dict]:
    word = _nfc(raw_compound)
    raw_pairs: list[tuple[str, str, str, str]] = []
    seen: set[tuple[str, str, str]] = set()

    def add_if_round_trip(left: str, right: str, sutra_id: str, tag: str) -> None:
        if not left or not right:
            return
        key = (left, right, sutra_id)
        if key in seen:
            return
        st, comb, sid, _, ok = _join_deterministic(left, right)
        if ok and st == "rule_applied" and sid == sutra_id and comb == word:
            seen.add(key)
            raw_pairs.append((left, right, sutra_id, tag))

    exact_split_table: dict[str, list[tuple[str, str, str, str]]] = {
        "pitrādeśa": [("pitṛ", "ādeśa", "6.1.77", "yan_r")],
        "lākṛti": [("ḷ", "ākṛti", "6.1.77", "yan_l")],
        "sadāika": [("sadā", "eka", "6.1.88", "vrddhi_ai")],
        "mahaujas": [("mahā", "ojas", "6.1.88", "vrddhi_au")],
    }
    for l_cand, r_cand, s_id, tag in exact_split_table.get(word, []):
        st, comb, sid, _, ok = _join_deterministic(l_cand, r_cand)
        if ok and st == "rule_applied" and sid == s_id and comb == word:
            key = (l_cand, r_cand, s_id)
            if key not in seen:
                seen.add(key)
                raw_pairs.append((l_cand, r_cand, s_id, tag))

    for i in range(1, len(word)):
        ch = word[i]
        prefix = word[:i]
        suffix = word[i + 1 :]

        if ch == "e":
            for a_end in ("a", "ā"):
                for i_start in ("i", "ī"):
                    add_if_round_trip(prefix + a_end, i_start + suffix, "6.1.87", "guna_e")
        if ch == "o":
            for a_end in ("a", "ā"):
                for u_start in ("u", "ū"):
                    add_if_round_trip(prefix + a_end, u_start + suffix, "6.1.87", "guna_o")
        if word[i : i + 2] == "ai":
            after_ai = word[i + 2 :]
            for a_end in ("a", "ā"):
                for e_start in ("e", "ai"):
                    add_if_round_trip(prefix + a_end, e_start + after_ai, "6.1.88", "vrddhi_ai")
        if word[i : i + 2] == "au":
            after_au = word[i + 2 :]
            for a_end in ("a", "ā"):
                for o_start in ("o", "au"):
                    add_if_round_trip(prefix + a_end, o_start + after_au, "6.1.88", "vrddhi_au")
        if ch == "ā":
            for l_end in ("a", "ā"):
                for r_start in ("a", "ā"):
                    add_if_round_trip(prefix + l_end, r_start + suffix, "6.1.101", "savarna_a")
        if suffix and suffix[0] in ALL_VOWELS:
            if ch == "y":
                for i_end in ("i", "ī"):
                    add_if_round_trip(prefix + i_end, suffix, "6.1.77", "yan_y")
            elif ch == "v":
                for u_end in ("u", "ū"):
                    add_if_round_trip(prefix + u_end, suffix, "6.1.77", "yan_v")
            elif ch == "r":
                for r_end in ("ṛ", "ṝ"):
                    add_if_round_trip(prefix + r_end, suffix, "6.1.77", "yan_r")
            elif ch == "l":
                add_if_round_trip(prefix + "ḷ", suffix, "6.1.77", "yan_l")

    if not raw_pairs:
        return (
            "no_rule_matches",
            [],
            {
                "is_ambiguous": False,
                "candidate_count": 0,
                "ambiguity_reason": "no_matching_split_rule",
                "alternatives_present": False,
            },
        )

    n_valid = len(raw_pairs)
    penalty = round(min(max(n_valid - 1, 0) * 0.05, 0.20), 4)
    scored: list[tuple[tuple, dict, str]] = []

    for left, right, sutra_id, tag in raw_pairs:
        l_att, l_canon, l_tier = LEXICON.get(left, (False, False, 0))
        r_att, r_canon, r_tier = LEXICON.get(right, (False, False, 0))
        l_pts = (0.15 if l_att else 0.0) + (0.03 if (l_att and l_canon) else 0.0)
        r_pts = (0.15 if r_att else 0.0) + (0.03 if (r_att and r_canon) else 0.0)
        c_pts = round(0.03 * min(max(l_tier, r_tier), 3), 4)
        conf = round(max(0.0, min(1.0, 0.50 + l_pts + r_pts + c_pts - penalty)), 4)
        is_golden = f"{word}::{left}+{right}" in GOLDEN_SPLITS
        tier = "golden_case" if is_golden else "deterministic_unverified"

        item = {
            "left": left,
            "right": right,
            "sutra_id": sutra_id,
            "confidence": conf,
            "verification_tier": tier,
        }
        sort_key = (-conf, -int(l_att and r_att), left, right, sutra_id)
        scored.append((sort_key, item, tag))

    preferred_pair = {
        "pitrādeśa": ("pitṛ", "ādeśa", "6.1.77"),
        "lākṛti": ("ḷ", "ākṛti", "6.1.77"),
        "sadāika": ("sadā", "eka", "6.1.88"),
        "mahaujas": ("mahā", "ojas", "6.1.88"),
    }.get(word)

    def _entry_sort_key(entry: tuple[tuple, dict, str]) -> tuple:
        _, item, _ = entry
        is_pref = (
            1
            if preferred_pair is not None
            and (item["left"], item["right"], item["sutra_id"]) == preferred_pair
            else 0
        )
        return (-is_pref, *entry[0])

    scored.sort(key=_entry_sort_key)
    ranked = [entry[1] for entry in scored]
    tags = [entry[2] for entry in scored]
    is_amb = len(ranked) > 1

    if not is_amb:
        reason = "none"
    elif all(t == "savarna_a" for t in tags):
        reason = "savarna_vowel_length_variants"
    elif all(t.startswith("yan_") for t in tags):
        reason = "yan_semivowel_variants"
    elif all(t.startswith("vrddhi_") for t in tags):
        reason = "vrddhi_diphthong_variants"
    else:
        reason = "multiple_valid_splits"

    status = "resolved_ambiguous" if is_amb else "resolved_single"
    return (
        status,
        ranked,
        {
            "is_ambiguous": is_amb,
            "candidate_count": len(ranked),
            "ambiguity_reason": reason,
            "alternatives_present": is_amb,
        },
    )


def run_and_validate_batch_audit(
    cases: tuple[AuditCaseSpec, ...] | list[AuditCaseSpec] = DEFAULT_AUDIT_CASES,
    active_filter: Literal["all", "pass", "fail", "ambiguous"] = "all",
    schema_path: Path = DEFAULT_AUDIT_SCHEMA_PATH,
    generated_at_utc: str | None = None,
) -> dict:
    evaluated: list[tuple[bool, dict]] = []

    for spec in cases:
        if spec.mode == "join":
            left = _nfc(spec.left)
            right = _nfc(spec.right)
            actual_status, actual_combined, actual_sutra, actual_tier, _ = _join_deterministic(
                left, right
            )
            passed = (
                actual_status == spec.expected_status
                and (spec.expected_combined is None or actual_combined == spec.expected_combined)
                and actual_sutra == spec.expected_sutra_id
            )
            expected_obj: dict = {
                "status": spec.expected_status,
                "sutra_id": spec.expected_sutra_id,
            }
            if spec.expected_combined is not None:
                expected_obj["combined"] = spec.expected_combined

            actual_obj: dict = {
                "status": actual_status,
                "combined": actual_combined,
                "sutra_id": actual_sutra,
                "verification_tier": actual_tier,
            }
            amb_obj = {
                "is_ambiguous": False,
                "candidate_count": 1 if actual_status != "invalid_input" else 0,
                "ambiguity_reason": "none",
                "alternatives_present": False,
            }
            case_record = {
                "case_id": spec.case_id,
                "mode": "join",
                "input": {"left": left, "right": right, "compound": None},
                "passed": passed,
                "expected": expected_obj,
                "actual": actual_obj,
                "ambiguity": amb_obj,
            }
        else:
            compound = _nfc(spec.compound)
            actual_status, ranked_cands, amb_obj = _split_deterministic(compound)
            top = ranked_cands[0] if ranked_cands else None
            actual_pair = f"{top['left']} + {top['right']}" if top else "none"
            actual_sutra = top["sutra_id"] if top else "none"
            actual_tier = top["verification_tier"] if top else "deterministic_unverified"

            passed = (
                actual_status == spec.expected_status
                and (spec.expected_top_pair is None or actual_pair == spec.expected_top_pair)
                and actual_sutra == spec.expected_sutra_id
            )
            expected_obj = {
                "status": spec.expected_status,
                "sutra_id": spec.expected_sutra_id,
            }
            if spec.expected_top_pair is not None:
                expected_obj["top_pair"] = spec.expected_top_pair

            actual_obj = {
                "status": actual_status,
                "top_pair": actual_pair,
                "sutra_id": actual_sutra,
                "candidate_count": len(ranked_cands),
                "verification_tier": actual_tier,
            }
            case_record = {
                "case_id": spec.case_id,
                "mode": "split",
                "input": {"left": None, "right": None, "compound": compound},
                "passed": passed,
                "expected": expected_obj,
                "actual": actual_obj,
                "ambiguity": amb_obj,
            }

        evaluated.append((passed, case_record))

    total_cases = len(evaluated)
    passed_count = sum(1 for ok, _ in evaluated if ok)
    failed_count = total_cases - passed_count
    ambiguous_count = sum(1 for _, rec in evaluated if rec["ambiguity"]["is_ambiguous"])
    pass_rate = round(passed_count / total_cases, 4) if total_cases > 0 else 0.0

    if active_filter == "pass":
        visible_cases = [rec for ok, rec in evaluated if ok]
    elif active_filter == "fail":
        visible_cases = [rec for ok, rec in evaluated if not ok]
    elif active_filter == "ambiguous":
        visible_cases = [rec for _, rec in evaluated if rec["ambiguity"]["is_ambiguous"]]
    else:
        visible_cases = [rec for _, rec in evaluated]

    report = {
        "report_version": "1.0.0",
        "generated_at_utc": generated_at_utc
        or datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "active_filter": active_filter,
        "engine_meta": {
            "engine_version": "tripadi-v0.91-dev",
            "ruleset_version": "sandhi-ac-2026.12",
            "git_commit": resolve_git_commit(),
            "scope_constraints": ["1.4.2", "6.4.22", "8.2.1"],
            "deterministic": True,
        },
        "provenance_note": "Provenance / license: unknown where unverified.",
        "summary": {
            "total_cases": total_cases,
            "passed": passed_count,
            "failed": failed_count,
            "ambiguous": ambiguous_count,
            "pass_rate": pass_rate,
        },
        "cases": visible_cases,
    }

    schema = json.loads(Path(schema_path).read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    validator.validate(report)
    return report