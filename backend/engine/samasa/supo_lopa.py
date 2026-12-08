"""2.4.71 supo dhatu-pratipadikayoh -- strip sup from internal compound members."""
from .morphology import Pada


# Aluk samasa (6.3.1-6.3.24): internal sup retained. Minimal v1.0 set.
ALUK_COMPOUNDS = {
    "yudhiṣṭhira", "yudhisthira",
    "manasāgupta", "manasagupta",
    "parasmaipada", "ātmanepada",
    "divākara", "sakṛt",
}


def is_aluk(surface):
    return surface in ALUK_COMPOUNDS


def strip_sup(pada, aluk=False):
    """Return the pada's stem for internal sandhi. Aluk returns surface."""
    if aluk:
        return pada.surface
    return pada.stem
