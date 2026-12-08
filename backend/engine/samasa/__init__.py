"""Public Samasa API surface (Phase 1: avyayibhava only)."""
from .compose import compose_samasa, ComposeResult
from .taxonomy import SAMASA_TYPES, TypeSpec, SamasaType, sutras_for

__all__ = [
    "compose_samasa", "ComposeResult",
    "SAMASA_TYPES", "TypeSpec", "SamasaType", "sutras_for",
]

from .analyze import analyze_samasa, AnalysisResult
from .classify import classify
__all__ = list(__all__) + ["analyze_samasa", "AnalysisResult", "classify"]
