"""Six-type dispatch -- reaches karmadharaya and bahuvrihi generatively."""
from .morphology import _MODIFIER_STEMS

_NON_MODIFIER_GENITIVE_STEMS = {"raja", "rāja"}


def classify(left, right, *, external_ref=False):
    """Priority-ordered dispatch. Returns one of the six canonical types."""
    if external_ref:
        return "bahuvrihi"
    if left.is_avyaya:
        return "avyayibhava"
    if left.is_samkhya and (right.number in ("sg", None)):
        return "dvigu"
    norm_left = left.stem[:-1] + "a" if left.stem.endswith("ā") else left.stem
    if left.stem not in _NON_MODIFIER_GENITIVE_STEMS and (
        left.stem in _MODIFIER_STEMS or norm_left in _MODIFIER_STEMS
    ):
        return "karmadharaya"
    if left.case and right.case and left.case == right.case == "prathama":
        if right.surface.endswith("au") or right.number in ("du", "pl"):
            return "dvandva"
    return "tatpurusha"
