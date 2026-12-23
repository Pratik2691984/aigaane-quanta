from __future__ import annotations

import os
import subprocess
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional

from _prakriya import DerivationState, RuleApplication, RuleRejection, VisibilityContext
import _sandhi_gen

try:
    import _script as _script_mod
    _SCRIPT_OK = True
except Exception:
    _script_mod = None
    _SCRIPT_OK = False

ENGINE_VERSION = "tripadi-v0.91-dev"

# Test-covered pairs only (NOT expert-verified).
# Per docs/TRIPADI_ACCEPTANCE.md, "Verified" requires independent scholarly review.
try:
    from _golden_corpus import golden_sandhi_pairs as _load_golden_sandhi_pairs
    _GOLDEN_SANDHI_PAIRS: set[tuple[str, str, str]] = _load_golden_sandhi_pairs()
except Exception:
    _GOLDEN_SANDHI_PAIRS = {
        ("deva", "indrah", "6.1.87"),
        ("deva", "indraḥ", "6.1.87"),
        ("hima", "ālayaḥ", "6.1.101"),
        ("vidyā", "ālaya", "6.1.101"),
        ("eka", "ekam", "6.1.88"),
        ("iti", "api", "6.1.77"),
        ("tat", "ca", "8.4.40"),
        ("tat", "iti", "8.2.39"),
    }


def _resolve_git_commit() -> str:
    env_commit = os.environ.get("AIGAANE_GIT_COMMIT", "").strip()
    if env_commit:
        return env_commit[:7] if len(env_commit) > 7 else env_commit

    try:
        repo_root = Path(__file__).resolve().parents[2]
        out = subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=str(repo_root),
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=3,
        ).strip()
        if out:
            return out
    except Exception:
        pass

    return "unknown"


def _normalize_to_iast(text: str, script: str) -> str:
    cleaned = (text or "").strip()
    if not cleaned:
        return ""
    if not _SCRIPT_OK or _script_mod is None or not hasattr(_script_mod, "to_canonical_iast"):
        return cleaned
    try:
        res = _script_mod.to_canonical_iast(cleaned)
        if isinstance(res, tuple) and len(res) >= 2 and isinstance(res[1], str):
            return res[1]
        if isinstance(res, str):
            return res
    except Exception:
        pass
    return cleaned


@dataclass(frozen=True)
class DerivationRequest:
    left: str
    right: str
    visibility_context: VisibilityContext = "main"
    script: str = "IAST"


@dataclass(frozen=True)
class DerivationResponse:
    derived: Optional[Any]
    sutras_fired: list[str]
    applications: list[RuleApplication]
    rejections: list[RuleRejection]
    status: str  # "Golden case" | "Deterministic (unverified)" | "Phase-blocked (...)" | "No rule matches (coverage gap)"
    engine_version: str
    git_commit: str


class DerivationOrchestrator:
    """Minimal orchestrator: input normalization, single-step adjudicated derivation, trace, and status."""

    def __init__(
        self,
        engine_version: str = ENGINE_VERSION,
        git_commit: Optional[str] = None,
    ) -> None:
        self.engine_version = engine_version
        self.git_commit = git_commit if git_commit is not None else _resolve_git_commit()

    def derive(self, req: DerivationRequest) -> DerivationResponse:
        left_raw = (req.left or "").strip()
        right_raw = (req.right or "").strip()
        if not left_raw or not right_raw:
            raise ValueError("Empty input on one or both sides")

        allowed_contexts = {"main", "tripadi", "satva_tuk", "abhiya"}
        ctx: VisibilityContext = (
            req.visibility_context if req.visibility_context in allowed_contexts else "main"
        )

        left_iast = _normalize_to_iast(left_raw, req.script)
        right_iast = _normalize_to_iast(right_raw, req.script)

        state = DerivationState(
            derivation_id=f"drv-{uuid.uuid4().hex[:8]}",
            current_form=f"{left_iast} + {right_iast}",
            environment=f"{left_iast} + {right_iast}",
            active_visibility_context=ctx,
        )

        derived = _sandhi_gen.derive_sandhi(left_iast, right_iast, state)
        sutras_fired = state.applied_sutras()
        applications = list(state.applications)
        rejections = list(state.rejections)

        if derived is None:
            blocked = [r for r in rejections if r.reason == "blocked"]
            if blocked:
                b_ctx = blocked[0].visibility_context
                status = f"Phase-blocked ({b_ctx}) — rule correctly withheld"
            else:
                status = "No rule matches (coverage gap)"
        else:
            sutra_id = getattr(derived, "sutra", None)
            if sutra_id is None and isinstance(derived, (tuple, list)) and len(derived) >= 3:
                sutra_id = derived[2]
            is_golden = (
                (left_iast, right_iast, str(sutra_id or "")) in _GOLDEN_SANDHI_PAIRS
                or (left_raw, right_raw, str(sutra_id or "")) in _GOLDEN_SANDHI_PAIRS
            )
            status = "Golden case" if is_golden else "Deterministic (unverified)"

        return DerivationResponse(
            derived=derived,
            sutras_fired=sutras_fired,
            applications=applications,
            rejections=rejections,
            status=status,
            engine_version=self.engine_version,
            git_commit=self.git_commit,
        )