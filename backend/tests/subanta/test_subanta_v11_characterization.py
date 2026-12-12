from backend.engine.subanta.paradigm import decline
import pytest
from backend.engine.subanta import paradigm


def test_tad_generated_not_unresolved():
    p = paradigm("tad", "pullinga")
    assert p["classification"] == "GENERATED"
    sources = {c["source"] for r in p["rows"] for c in r["cells"]}
    assert "unresolved" not in sources


def test_rajan_generative():
    p = paradigm("rājan", "pullinga")
    assert p["classification"] == "GENERATED"
    cell = next(
        c
        for r in p["rows"]
        if r["vibhakti"] == "saptami"
        for c in r["cells"]
        if c["vacana"] == "ekavacana"
    )
    assert cell["surface"] == "rājñi"


def test_vac_sandhi():
    p = paradigm("vāc", "strilinga")
    cell = next(
        c
        for r in p["rows"]
        if r["vibhakti"] == "trtiya"
        for c in r["cells"]
        if c["vacana"] == "bahuvacana"
    )
    assert cell["surface"] == "vāgbhiḥ"


def test_visarga_in_bahuvacana_caturthi_pancami():
    """Verify -bhyaḥ / plural case cells resolve cleanly with non-empty surfaces."""
    for stem, linga in [
        ("rājan", "pullinga"),
        ("nāman", "napumsakalinga"),
        ("marut", "pullinga"),
        ("vāc",   "strilinga"),
    ]:
        for vib in ("caturthi", "pancami"):
            c = decline(stem, linga, vib, "bahuvacana")
            assert c["surface"]


def test_rajan_saptami_bahuvacana_not_rājñasu():
    """rājan saptami bahuvacana should not keep palatal ñ before su."""
    c = decline("rājan", "pullinga", "saptami", "bahuvacana")
    assert c["surface"] != "rājñasu"
