"""Samasa taxonomy -- single source of truth for type + sutra references.

No other module may hardcode a "2.x.y" sutra string.
"""
from dataclasses import dataclass
from typing import Literal

SamasaType = Literal[
    "avyayibhava", "tatpurusha", "karmadharaya",
    "dvigu", "bahuvrihi", "dvandva",
]


@dataclass(frozen=True)
class TypeSpec:
    name: str
    adhikara: str
    head_position: Literal["first", "second", "external", "both"]
    samasanta_sutras: tuple
    stem_rule_sutras: tuple
    inflection_sutras: tuple
    example_canonical: str


SAMASA_TYPES = {
    "avyayibhava": TypeSpec(
        name="avyayibhava", adhikara="2.1.5", head_position="first",
        samasanta_sutras=("5.4.107",), stem_rule_sutras=("1.2.47",),
        inflection_sutras=("2.4.18",), example_canonical="upanadi",
    ),
    "tatpurusha": TypeSpec(
        name="tatpurusha", adhikara="2.1.22", head_position="second",
        samasanta_sutras=(), stem_rule_sutras=("6.3.46", "6.3.34"),
        inflection_sutras=("2.4.1",), example_canonical="rajapurusah",
    ),
    "karmadharaya": TypeSpec(
        name="karmadharaya", adhikara="2.1.49", head_position="second",
        samasanta_sutras=(), stem_rule_sutras=("6.3.46",),
        inflection_sutras=("2.4.1",), example_canonical="nilotpalam",
    ),
    "dvigu": TypeSpec(
        name="dvigu", adhikara="2.1.52", head_position="second",
        samasanta_sutras=("5.4.29",), stem_rule_sutras=(),
        inflection_sutras=("2.4.1", "2.4.17"), example_canonical="pancavati",
    ),
    "bahuvrihi": TypeSpec(
        name="bahuvrihi", adhikara="2.2.24", head_position="external",
        samasanta_sutras=("5.4.151", "5.4.154"), stem_rule_sutras=("6.3.34",),
        inflection_sutras=("2.4.1",), example_canonical="pitambarah",
    ),
    "dvandva": TypeSpec(
        name="dvandva", adhikara="2.2.29", head_position="both",
        samasanta_sutras=(), stem_rule_sutras=(),
        inflection_sutras=("2.4.1", "2.4.17"), example_canonical="ramalaksmanau",
    ),
}


def sutras_for(type_name):
    """Ordered sutra chain: supo-lopa -> stem rules -> samasanta -> inflection."""
    spec = SAMASA_TYPES[type_name]
    return [
        "2.4.71",
        *spec.stem_rule_sutras,
        *spec.samasanta_sutras,
        *spec.inflection_sutras,
    ]
