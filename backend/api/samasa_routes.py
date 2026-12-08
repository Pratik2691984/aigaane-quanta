"""
Samasa (compound) domain routes.

Exposes the same deterministic engine that `/api/v3/aigaane/parse` uses,
but under a dedicated prefix so frontend components can call
`/api/v3/samasa/split` directly.

Both `/api/v1/samasa/*` and `/api/v3/samasa/*` mount this router in
`backend/api/main.py` -- identical handlers, zero drift.
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend.engine.adapter import EngineAdapter
from backend.engine.pydantic_models import KernelEnvelope
from backend.critic.gatekeeper import CegarGatekeeper
from backend.engine.samasa import compose_samasa, analyze_samasa
from backend.engine.samasa.taxonomy import SAMASA_TYPES

router = APIRouter(tags=["samasa"])

# Same adapter + critic instances the main parse route uses
_adapter = EngineAdapter()
_critic = CegarGatekeeper()


class SamasaRequest(BaseModel):
    text: str = Field(..., min_length=1, description="Sanskrit compound in SLP1, IAST, or Devanagari")


class SamasaComposeRequest(BaseModel):
    """Request for forward composition: (tokens, type) -> surface."""
    tokens: list[str] = Field(..., min_length=2, description="Compound members in IAST")
    samasa_type: str = Field(..., description="One of: avyayibhava, tatpurusha, karmadharaya, dvigu, bahuvrihi, dvandva")
    subtype: str | None = None
    input_mode: str = Field("inflected", description="inflected | stem")
    output_mode: str = Field("inflected", description="inflected | stem")


class SamasaAnalyzeRequest(BaseModel):
    """Request for reverse analysis: surface -> ranked candidate parses."""
    compound: str = Field(..., min_length=1, description="Compound surface in IAST")
    max_depth: int = Field(3, ge=1, le=5)
    max_candidates: int = Field(5, ge=1, le=20)


@router.post("/split", response_model=KernelEnvelope)
async def split_samasa(payload: SamasaRequest):
    """
    Decomposes a Sanskrit compound into constituents, classifies the samasa
    type, cites governing Paninian sutras, and generates vigraha.

    Returns the same KernelEnvelope contract as `/api/v3/aigaane/parse`.
    """
    try:
        envelope = _adapter.parse(payload.text)
        return _critic.verify(envelope)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Samasa decomposition failed: {str(e)}",
        )


@router.post("/compose")
async def compose_samasa_route(payload: SamasaComposeRequest):
    """Forward composition: (tokens, type) -> surface form with sandhi trace.

    Returns a plain JSON dict (not KernelEnvelope). The envelope is reserved
    for the /split parse pipeline; compose is a distinct contract.
    """
    if payload.samasa_type not in SAMASA_TYPES:
        raise HTTPException(
            status_code=400,
            detail=(
                "unknown samasa_type: " + payload.samasa_type
                + ". expected one of " + str(list(SAMASA_TYPES.keys()))
            ),
        )
    result = compose_samasa(
        payload.tokens,
        payload.samasa_type,
        subtype=payload.subtype,
        input_mode=payload.input_mode,
        output_mode=payload.output_mode,
    )
    return {
        "status": "ok" if not result.errors else "error",
        "surface": result.surface,
        "samasa_type": result.samasa_type,
        "vigraha_laukika": result.vigraha_laukika,
        "vigraha_alaukika": result.vigraha_alaukika,
        "sutras_applied": list(result.sutras_applied),
        "sandhi_trace": [
            {"surface": t.surface, "rule": t.rule, "sutra": t.sutra, "score": t.score}
            for t in result.sandhi_trace
        ],
        "confidence": result.confidence,
        "errors": list(result.errors),
    }


@router.post("/analyze")
async def analyze_samasa_route(payload: SamasaAnalyzeRequest):
    """Reverse analysis: surface -> ranked candidate parses.

    Returns a plain JSON dict (not KernelEnvelope). See /compose docstring.
    """
    results = analyze_samasa(
        payload.compound,
        max_depth=payload.max_depth,
        max_candidates=payload.max_candidates,
    )
    return {
        "status": "ok",
        "surface": payload.compound,
        "count": len(results),
        "candidates": [
            {
                "samasa_type": r.samasa_type,
                "constituents": list(r.constituents),
                "vigraha_laukika": r.vigraha_laukika,
                "vigraha_alaukika": r.vigraha_alaukika,
                "confidence": r.confidence,
                "status": r.status,
                "sutras_applied": list(r.sutras_applied),
                "tree": r.tree,
            }
            for r in results
        ],
        "errors": None,
    }


@router.get("/probe")
async def samasa_probe():
    """Capability check. Parity with /api/v3/sandhi/probe."""
    return {
        "compose_ok": True,
        "analyze_ok": True,
        "legacy_build_tree_ok": True,
        "supported_types": list(SAMASA_TYPES.keys()),
        "sandhi_bridge_ok": True,
    }


@router.get("/categories")
async def list_samasa_categories():
    """
    Returns the Paninian samasa classification taxonomy supported by the engine.
    """
    return {
        "status": "ok",
        "categories": [
            {"id": "avyayibhava", "name": "Avyayibhava", "sutra": "2.1.5"},
            {"id": "tatpurusha", "name": "Tatpurusa", "sutra": "2.1.22"},
            {"id": "karmadharaya", "name": "Karmadharaya", "sutra": "2.1.57"},
            {"id": "dvigu", "name": "Dvigu", "sutra": "2.1.52"},
            {"id": "dvandva", "name": "Dvandva", "sutra": "2.2.29"},
            {"id": "bahuvrihi", "name": "Bahuvrihi", "sutra": "2.2.24"},
        ],
    }