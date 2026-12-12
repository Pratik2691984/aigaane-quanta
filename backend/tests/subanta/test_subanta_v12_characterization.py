import pytest
from backend.engine.subanta.paradigm import paradigm


def test_hastin_possessive():
    p = paradigm("hastin", "pullinga")
    assert p["classification"] == "GENERATED"
    sources = {c["source"] for r in p["rows"] for c in r["cells"]}
    assert "unresolved" not in sources
    cell = next(
        c
        for r in p["rows"]
        if r["vibhakti"] == "prathama"
        for c in r["cells"]
        if c["vacana"] == "ekavacana"
    )
    assert cell["surface"] == "hastī"


def test_manas_neuter_s_stem():
    p = paradigm("manas", "napumsakalinga")
    cell = next(
        c
        for r in p["rows"]
        if r["vibhakti"] == "prathama"
        for c in r["cells"]
        if c["vacana"] == "ekavacana"
    )
    assert cell["surface"] == "manaḥ"


def test_nadi_feminine_ii():
    p = paradigm("nadī", "strilinga")
    du = next(
        c
        for r in p["rows"]
        if r["vibhakti"] == "prathama"
        for c in r["cells"]
        if c["vacana"] == "dvivacana"
    )
    assert du["surface"] == "nadyau"


def test_pitr_agent_noun():
    p = paradigm("pitṛ", "pullinga")
    assert p["classification"] in ("GENERATED", "TABLE_VERIFIED")
    sources = {c["source"] for r in p["rows"] for c in r["cells"]}
    assert "unresolved" not in sources
    du = next(
        c
        for r in p["rows"]
        if r["vibhakti"] == "prathama"
        for c in r["cells"]
        if c["vacana"] == "dvivacana"
    )
    assert du["surface"] in ("pitarau", "pitṛ")
