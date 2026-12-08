"""Forward composition pipeline -- all six samasa types."""
from dataclasses import dataclass, field

from .internal_sandhi import join_with_sandhi
from .morphology import parse_pada
from .taxonomy import SAMASA_TYPES, sutras_for
from .supo_lopa import strip_sup
from .stem_rules import apply_stem_rules
from .samasanta import attach_samasanta
from .inflection import inflect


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


def _join_chain(stems):
    """Join all stems left-to-right via sandhi. Returns (surface, traces)."""
    traces = []
    current = stems[0]
    for nxt in stems[1:]:
        jr = join_with_sandhi(current, nxt)
        traces.append(jr)
        current = jr.surface
    return current, traces


def compose_samasa(tokens, samasa_type, *, subtype=None,
                   input_mode="inflected", output_mode="inflected"):
    if samasa_type not in SAMASA_TYPES:
        return ComposeResult(
            surface="", samasa_type=samasa_type,
            vigraha_laukika="", vigraha_alaukika="",
            errors=["unknown samasa_type: " + str(samasa_type)],
        )
    dispatch = {
        "avyayibhava": _compose_avyayibhava,
        "tatpurusha": _compose_tatpurusha,
        "karmadharaya": _compose_karmadharaya,
        "dvigu": _compose_dvigu,
        "bahuvrihi": _compose_bahuvrihi,
        "dvandva": _compose_dvandva,
    }
    return dispatch[samasa_type](tokens, subtype)


def _hrasva(stem):
    if stem.endswith("\u012b"): return stem[:-1] + "i"
    if stem.endswith("\u016b"): return stem[:-1] + "u"
    if stem.endswith("\u0101"): return stem[:-1] + "a"
    return stem


def _compose_avyayibhava(tokens, subtype):
    if len(tokens) < 2:
        return ComposeResult(surface="", samasa_type="avyayibhava",
                            vigraha_laukika="", vigraha_alaukika="",
                            errors=["avyayibhava requires >=2 tokens"])
    padas = [parse_pada(t) for t in tokens]
    parts = []
    for i, p in enumerate(padas):
        base = p.surface if p.is_avyaya else p.stem
        if i == len(padas) - 1 and not p.is_avyaya:
            base = _hrasva(base)
        parts.append(base)
    surface, traces = _join_chain(parts)
    return ComposeResult(surface=surface, samasa_type="avyayibhava",
                        vigraha_laukika=" ".join(tokens),
                        vigraha_alaukika=" + ".join(tokens),
                        sandhi_trace=traces,
                        sutras_applied=sutras_for("avyayibhava"),
                        confidence=0.92)


def _compose_tatpurusha(tokens, subtype):
    if len(tokens) < 2:
        return ComposeResult(surface="", samasa_type="tatpurusha",
                            vigraha_laukika="", vigraha_alaukika="",
                            errors=["tatpurusha requires >=2 tokens"])
    padas = [parse_pada(t) for t in tokens]
    stems = []
    for i, p in enumerate(padas):
        s = strip_sup(p)
        if i < len(padas) - 1:
            s = apply_stem_rules(s, position="purva", samasa_type="tatpurusha")
        stems.append(s)
    surface, traces = _join_chain(stems)
    surface = attach_samasanta(surface, "tatpurusha", subtype)
    vigraha_gen = stems[0] + "ḥ " + stems[-1] + "ḥ" if len(stems) == 2 else " ".join(stems)
    surface_final = inflect(surface, gender="m", number="sg", case="prathama")
    return ComposeResult(surface=surface_final, samasa_type="tatpurusha",
                        vigraha_laukika=vigraha_gen,
                        vigraha_alaukika=" + ".join(tokens),
                        sandhi_trace=traces,
                        sutras_applied=sutras_for("tatpurusha"),
                        confidence=0.90)


def _compose_karmadharaya(tokens, subtype):
    if len(tokens) < 2:
        return ComposeResult(surface="", samasa_type="karmadharaya",
                            vigraha_laukika="", vigraha_alaukika="",
                            errors=["karmadharaya requires >=2 tokens"])
    padas = [parse_pada(t) for t in tokens]
    stems = []
    for i, p in enumerate(padas):
        s = strip_sup(p)
        if i < len(padas) - 1:
            s = apply_stem_rules(s, position="purva", samasa_type="karmadharaya")
        stems.append(s)
    surface, traces = _join_chain(stems)
    surface = attach_samasanta(surface, "karmadharaya", subtype)
    surface_final = inflect(surface, gender="n", number="sg", case="prathama")
    return ComposeResult(surface=surface_final, samasa_type="karmadharaya",
                        vigraha_laukika=" ".join(s + "m" for s in stems),
                        vigraha_alaukika=" + ".join(tokens),
                        sandhi_trace=traces,
                        sutras_applied=sutras_for("karmadharaya"),
                        confidence=0.92)


def _compose_dvigu(tokens, subtype):
    if len(tokens) < 2:
        return ComposeResult(surface="", samasa_type="dvigu",
                            vigraha_laukika="", vigraha_alaukika="",
                            errors=["dvigu requires >=2 tokens"])
    padas = [parse_pada(t) for t in tokens]
    left = padas[0].stem
    if left.endswith("an") and len(left) > 2:
        left = left[:-2] + "a"
    stems = [left] + [strip_sup(p) for p in padas[1:]]
    surface, traces = _join_chain(stems)
    surface = attach_samasanta(surface, "dvigu", subtype)
    if stems[-1].endswith("\u012b"):
        surface_final = surface
    else:
        surface_final = inflect(surface, gender="n", number="sg", case="prathama")
    return ComposeResult(surface=surface_final, samasa_type="dvigu",
                        vigraha_laukika=" ".join(stems),
                        vigraha_alaukika=" + ".join(tokens),
                        sandhi_trace=traces,
                        sutras_applied=sutras_for("dvigu"),
                        confidence=0.88)


def _compose_bahuvrihi(tokens, subtype):
    if len(tokens) < 2:
        return ComposeResult(surface="", samasa_type="bahuvrihi",
                            vigraha_laukika="", vigraha_alaukika="",
                            errors=["bahuvrihi requires >=2 tokens"])
    padas = [parse_pada(t) for t in tokens]
    stems = [strip_sup(p) for p in padas]
    surface, traces = _join_chain(stems)
    surface = attach_samasanta(surface, "bahuvrihi", subtype)
    surface_final = inflect(surface, gender="m", number="sg", case="prathama")
    return ComposeResult(surface=surface_final, samasa_type="bahuvrihi",
                        vigraha_laukika=" ".join(s + "m" for s in stems) + " yasya",
                        vigraha_alaukika=" + ".join(tokens),
                        sandhi_trace=traces,
                        sutras_applied=sutras_for("bahuvrihi"),
                        confidence=0.85)


def _compose_dvandva(tokens, subtype):
    if len(tokens) < 2:
        return ComposeResult(surface="", samasa_type="dvandva",
                            vigraha_laukika="", vigraha_alaukika="",
                            errors=["dvandva requires >=2 tokens"])
    padas = [parse_pada(t) for t in tokens]
    stems = [strip_sup(p) for p in padas]
    surface, traces = _join_chain(stems)
    surface = attach_samasanta(surface, "dvandva", subtype)
    number = "du" if len(tokens) == 2 else "pl"
    surface_final = inflect(surface, gender="m", number=number, case="prathama")
    return ComposeResult(surface=surface_final, samasa_type="dvandva",
                        vigraha_laukika=" ca ".join(stems),
                        vigraha_alaukika=" + ".join(tokens),
                        sandhi_trace=traces,
                        sutras_applied=sutras_for("dvandva"),
                        confidence=0.90)
