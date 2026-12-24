from pathlib import Path

from jsonschema import ValidationError
import pytest

from backend.audit_runner import AuditCaseSpec, resolve_git_commit, run_and_validate_batch_audit

AUDIT_SCHEMA_PATH = Path(__file__).resolve().parents[1] / "schemas" / "sandhi-batch-audit-report.schema.json"


def test_resolve_git_commit_prefers_env_and_handles_missing(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("AIGAANE_GIT_COMMIT", "abcdef1234567890")
    assert resolve_git_commit(tmp_path) == "abcdef1234567890"

    monkeypatch.delenv("AIGAANE_GIT_COMMIT", raising=False)
    assert resolve_git_commit(tmp_path) is None


def test_run_and_validate_default_batch_audit_report() -> None:
    report = run_and_validate_batch_audit(
        schema_path=AUDIT_SCHEMA_PATH,
        generated_at_utc="2026-12-24T17:06:00Z",
    )
    assert report["report_version"] == "1.0.0"
    assert report["summary"]["total_cases"] == 11
    assert report["summary"]["passed"] == 11
    assert report["summary"]["failed"] == 0
    assert report["summary"]["ambiguous"] >= 1
    assert len(report["cases"]) == 11


def test_run_and_validate_filtered_ambiguous_report() -> None:
    report = run_and_validate_batch_audit(
        active_filter="ambiguous",
        schema_path=AUDIT_SCHEMA_PATH,
        generated_at_utc="2026-12-24T17:06:00Z",
    )
    assert report["active_filter"] == "ambiguous"
    assert all(case["ambiguity"]["is_ambiguous"] is True for case in report["cases"])


def test_invalid_schema_raises_validation_error(tmp_path: Path) -> None:
    bad_schema = tmp_path / "bad.json"
    bad_schema.write_text('{"$schema": "https://json-schema.org/draft/2020-12/schema", "type": "object", "required": ["missing_key"]}', encoding="utf-8")
    with pytest.raises(ValidationError):
        run_and_validate_batch_audit(schema_path=bad_schema)