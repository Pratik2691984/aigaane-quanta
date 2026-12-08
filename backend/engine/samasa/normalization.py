"""Script-agnostic input canonicalization."""
import unicodedata

try:
    import _script  # type: ignore
    _HAS_SCRIPT = True
except Exception:
    _HAS_SCRIPT = False


def normalize(text):
    """Return canonical IAST form. Falls back to NFC of input."""
    s = (text or "").strip()
    if _HAS_SCRIPT and hasattr(_script, "to_canonical_iast"):
        try:
            result = _script.to_canonical_iast(s)
            if isinstance(result, tuple):
                return result[1] if len(result) > 1 else s
            return str(result)
        except Exception:
            pass
    return unicodedata.normalize("NFC", s)
