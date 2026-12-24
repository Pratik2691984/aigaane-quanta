import copy
import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator, FormatChecker

SCHEMA_PATH = Path(__file__).resolve().parents[1] / "schemas" / "sandhi-response.schema.json"


@pytest.fixture(scope="module")
def sandhi_validator() -> Draft202012Validator:
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, format_checker=FormatChecker())


def _base_engine_meta() -> dict:
    return {
        "engine_version": "tripadi-v0.91-dev",
        "ruleset_version": "sandhi-ac-2026.12",
        "git_commit": "21215f9",
        "scope_constraints": ["1.4.2", "6.4.22", "8.2.1"],
        "deterministic": True,
    }


def _valid_join_payload() -> dict:
    return {
        "schema_version": "1.0.0",
        "mode": "join",
        "input": {"script": "iast", "normalization": "NFC", "left": "rāma", "right": "iva", "compound": None},
        "status": "rule_applied",
        "engine_meta": _base_engine_meta(),
        "ambiguity": {
            "is_ambiguous": False,
            "candidate_count": 1,
            "ambiguity_reason": "none",
            "alternatives_present": False,
        },
        "join_result": {
            "combined": "rāmeva",
            "iast": "rāmeva",
            "devanagari": "रामेव",
            "slp1": "rAmeva",
            "sutra": {
                "sutra_id": "6.1.87",
                "sutra_name": "ād guṇaḥ",
                "operation": "guna",
                "verification_tier": "golden_case",
                "provenance_note": "Golden audit fixture; provenance/license: unknown where unverified.",
                "round_trip_verified": True,
            },
        },
        "split_candidates": [],
        "trace": {
            "summary": 'Join trace: NFC("rāma") + NFC("iva") -> guna (6.1.87) [RULE_APPLIED] -> "rāmeva"',
            "steps": ['Join trace: NFC("rāma") + NFC("iva") -> guna (6.1.87) [RULE_APPLIED] -> "rāmeva"'],
        },
    }


def _valid_split_payload() -> dict:
    return {
        "schema_version": "1.0.0",
        "mode": "split",
        "input": {"script": "iast", "normalization": "NFC", "left": None, "right": None, "compound": "vidyālaya"},
        "status": "resolved_ambiguous",
        "engine_meta": _base_engine_meta(),
        "ambiguity": {
            "is_ambiguous": True,
            "candidate_count": 3,
            "ambiguity_reason": "savarna_vowel_length_variants",
            "alternatives_present": True,
        },
        "join_result": None,
        "split_candidates": [
            {
                "rank": 1,
                "left": "vidyā",
                "right": "ālaya",
                "confidence": 0.86,
                "sutra": {
                    "sutra_id": "6.1.101",
                    "sutra_name": "akaḥ savarṇe dīrghaḥ",
                    "operation": "savarna_dirgha",
                    "verification_tier": "golden_case",
                    "provenance_note": "Golden audit fixture; provenance/license: unknown where unverified.",
                    "round_trip_verified": True,
                },
                "lexicon": {
                    "left_attested": True,
                    "right_attested": True,
                    "left_canonical": True,
                    "right_canonical": True,
                    "corpus_frequency_tier": 3,
                },
                "score_breakdown": {
                    "base_round_trip": 0.5,
                    "left_attestation": 0.18,
                    "right_attestation": 0.18,
                    "corpus_tier_bonus": 0.09,
                    "ambiguity_penalty": -0.1,
                },
            }
        ],
        "trace": {
            "summary": 'Split trace: "vidyālaya" -> rank #1 "vidyā + ālaya" (6.1.101) [RESOLVED_AMBIGUOUS]',
            "steps": ['Split trace: "vidyālaya" -> rank #1 "vidyā + ālaya" (6.1.101) [RESOLVED_AMBIGUOUS]'],
        },
    }


def test_valid_join_and_split_payloads_pass_schema(sandhi_validator: Draft202012Validator) -> None:
    assert list(sandhi_validator.iter_errors(_valid_join_payload())) == []
    assert list(sandhi_validator.iter_errors(_valid_split_payload())) == []


def test_mode_locks_and_extra_fields_rejected(sandhi_validator: Draft202012Validator) -> None:
    bad_join = _valid_join_payload()
    bad_join["split_candidates"] = [_valid_split_payload()["split_candidates"][0]]
    assert sandhi_validator.is_valid(bad_join) is False

    bad_split = copy.deepcopy(_valid_split_payload())
    bad_split["join_result"] = _valid_join_payload()["join_result"]
    assert sandhi_validator.is_valid(bad_split) is False

    extra_top = _valid_join_payload()
    extra_top["extra"] = True
    assert sandhi_validator.is_valid(extra_top) is False


@pytest.mark.parametrize("bad_tier", ["verified", "approved", "unknown"])
def test_unapproved_verification_tier_rejected(sandhi_validator: Draft202012Validator, bad_tier: str) -> None:
    payload = _valid_join_payload()
    payload["join_result"]["sutra"]["verification_tier"] = bad_tier
    assert sandhi_validator.is_valid(payload) is False