"""Forward composition pipeline (Phase 1: avyayibhava only)."""
from dataclasses import dataclass, field

from .internal_sandhi import JoinResult, join_with_sandhi
from .morphology import parse_pada
from .taxonomy import SAMASA_TYPES, sutras_for


@dataclass
class ComposeResult:
    surface: str
    samasa_type: str
    vigraha_laukika: str
    vigraha_alaukika: str
    sandhi_trace: list = field(default_factory=list)
    sutras_applied: list = field(default_factory=list)
    confidence: float = 0.0
    errors: list = field(default_factory=list)


def compose_samasa(tokens, samasa_type, *, subtype=None,
                   input_mode="inflected", output_mode="inflected"):
    """Forward composition. Dispatches by type."""
    if samasa_type not in SAMASA_TYPES:
        return ComposeResult(
            surface="", samasa_type=samasa_type,
            vigraha_laukika="", vigraha_alaukika="",
            errors=["unknown samasa_type: " + str(samasa_type)],
        )

    if samasa_type == "avyayibhava":
        return _compose_avyayibhava(tokens, subtype)

    return ComposeResult(
        surface="", samasa_type=samasa_type,
        vigraha_laukika="", vigraha_alaukika="",
        errors=["compose_samasa: type '" + samasa_type + "' not yet implemented (Phase 2+)"],
    )


def _hrasva_final(stem: str) -> str:
    if stem.endswith("ī"):
        return stem[:-1] + "i"
    if stem.endswith("ū"):
        return stem[:-1] + "u"
    if stem.endswith("ā"):
        return stem[:-1] + "a"
    return stem


def _compose_avyayibhava(tokens, subtype):
    """Avyayibhava: avyaya + noun -> neuter sg, hrasva final (1.2.47)."""
    if not tokens or len(tokens) < 2:
        return ComposeResult(
            surface="", samasa_type="avyayibhava",
            vigraha_laukika="", vigraha_alaukika="",
            errors=["avyayibhava requires >=2 tokens"],
        )

    padas = [parse_pada(t) for t in tokens]

    parts = []
    for i, p in enumerate(padas):
        base = p.surface if p.is_avyaya else p.stem
        if i == len(padas) - 1 and not p.is_avyaya:
            base = _hrasva_final(base)
        parts.append(base)

    traces = []
    current = parts[0]
    for nxt in parts[1:]:
        jr = join_with_sandhi(current, nxt)
        traces.append(jr)
        current = jr.surface

    return ComposeResult(
        surface=current,
        samasa_type="avyayibhava",
        vigraha_laukika=" ".join(tokens),
        vigraha_alaukika=" + ".join(tokens),
        sandhi_trace=traces,
        sutras_applied=sutras_for("avyayibhava"),
        confidence=0.92,
    )
