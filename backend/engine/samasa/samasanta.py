"""5.4.68-160 compound-final affixes (v1.0 minimal set)."""


def attach_samasanta(stem, samasa_type, subtype=None):
    """Return stem with samasanta affix attached (or unchanged)."""
    if samasa_type == "avyayibhava":
        # 5.4.107 tac -- but most avyayibhava are indeclinable already
        return stem
    if samasa_type == "dvigu":
        # Feminine dvigu: 5.4.29 -- ī added by inflection, not samasanta here
        return stem
    if samasa_type == "bahuvrihi":
        # 5.4.151 kap -- zero-form for a-stems; non-zero for others (v1.1)
        return stem
    return stem
