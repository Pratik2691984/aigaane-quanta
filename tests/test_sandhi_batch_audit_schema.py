import copy
import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator, FormatChecker

AUDIT_SCHEMA_PATH = Path(__file__).resolve().parents[1] / "schemas" / "sandhi-batch-audit-report.schema.json"


@pytest.fixture(scope="module")
def audit_validator() -> Draft202012Validator:
    schema = json.loads(AUDIT_SCHEMA_PATH.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, format_checker=FormatChecker())


def _sample_report() -> dict:
    return {
        "report_version": "1.0.0",
        "generated_at_utc": "2026-12-24T17:04:00Z",
        "active_filter": "all",
        "engine_meta": {
            "engine_version": "tripadi-v0.91-dev",
            "ruleset_version": "sandhi-ac-2026.12",
            "git_commit": "21215f9",
            "scope_constraints": ["1.4.2", "6.4.22", "8.2.1"],
            "deterministic": True,
        },
        "provenance_note": "Provenance / license: unknown where unverified.",
        "summary": {
            "total_cases": 2,
            "passed": 2,
            "failed": 0,
            "ambiguous": 1,
            "pass_rate": 1.0,
        },
        "cases": [
            {
                "case_id": 1,
                "mode": "join",
                "input": {"left": "rāma", "right": "iva", "compound": None},
                "passed": True,
                "expected": {"status": "rule_applied", "combined": "rāmeva", "sutra_id": "6.1.87"},
                "actual": {"status": "rule_applied", "combined": "rāmeva", "sutra_id": "6.1.87", "verification_tier": "golden_case"},
                "ambiguity": {
                    "is_ambiguous": False,
                    "candidate_count": 1,
                    "ambiguity_reason": "none",
                    "alternatives_present": False,
                },
            },
            {
                "case_id": 10,
                "mode": "split",
                "input": {"left": None, "right": None, "compound": "vidyālaya"},
                "passed": True,
                "expected": {"status": "resolved_ambiguous", "top_pair": "vidyā + ālaya", "sutra_id": "6.1.101"},
                "actual": {
                    "status": "resolved_ambiguous",
                    "top_pair": "vidyā + ālaya",
                    "sutra_id": "6.1.101",
                    "candidate_count": 3,
                    "verification_tier": "golden_case",
                },
                "ambiguity": {
                    "is_ambiguous": True,
                    "candidate_count": 3,
                    "ambiguity_reason": "savarna_vowel_length_variants",
                    "alternatives_present": True,
                },
            },
        ],
    }


def test_valid_batch_audit_report_passes_schema(audit_validator: Draft202012Validator) -> None:
    assert list(audit_validator.iter_errors(_sample_report())) == []


def test_rejects_extra_fields_and_bad_filter(audit_validator: Draft202012Validator) -> None:
    bad_top = _sample_report()
    bad_top["export_source"] = "cli"
    assert audit_validator.is_valid(bad_top) is False

    bad_summary = copy.deepcopy(_sample_report())
    bad_summary["summary"]["skipped"] = 0
    assert audit_validator.is_valid(bad_summary) is False

    bad_filter = _sample_report()
    bad_filter["active_filter"] = "passing"
    assert audit_validator.is_valid(bad_filter) is False