"""Lag 2 og 3: sitatsjekk og flyten skriv → kontroller → rett (modellkallet er byttet ut)."""
import json
from datetime import date
from pathlib import Path

import pytest

from src import oppsummer as o
from src.kalender import Motedag
from src.parse import finn_innlegg, parse
from src.sitatsjekk import sjekk_sitater

F = Path(__file__).parent / "fixtures"
HTML = (F / "refs-202627-11-25-m1.html").read_text(encoding="utf-8")
V1 = (F / "utkast-2026-11-25-v1.md").read_text(encoding="utf-8")  # har ett feilsitat
V2 = (F / "utkast-2026-11-25.md").read_text(encoding="utf-8")     # rent
MD = Motedag(date(2026, 11, 25), "2026-2027", 11682, "refs-202627-11-25", 1, [])


@pytest.fixture(scope="module")
def st():
    return parse(HTML)


@pytest.fixture(scope="module")
def alle():
    return finn_innlegg(HTML)


def test_sitatsjekk_rent_utkast(st, alle):
    assert sjekk_sitater(V2, st, alle) == []


def test_sitatsjekk_finner_feilsitat(st, alle):
    feil = sjekk_sitater(V1, st, alle)
    assert [f.sitat for f in feil] == ["vi også må levere på den før alle endelige beslutninger tas"]


def test_sitatsjekk_feil_taler(st, alle):
    t = "## 1. X\n- **Kjersti Toppe (Sp)** sa: «Jeg mener ikke at de økonomiske rammene er for dårlige.»"
    (f,) = sjekk_sitater(t, st, alle)
    assert "Vestre" in f.problem


def _falsk(svar):
    kall = []

    def kall_(referat, instruks, format_=None):
        kall.append("kontroll" if format_ else ("rett" if "FEIL SOM SKAL RETTES" in instruks else "skriv"))
        return svar[len(kall) - 1]
    return kall_, kall


def test_retter_til_rent(monkeypatch, st, alle):
    f, kall = _falsk([V1, json.dumps({"feil": []}), V2, json.dumps({"feil": []})])
    monkeypatch.setattr(o, "_kall", f)
    res = o.oppsummer(MD, st, "URL", alle)
    assert kall == ["skriv", "kontroll", "rett", "kontroll"]
    assert len(res.kontroll[0]["feil"]) == 1 and res.kontroll[1]["feil"] == []
    assert "Merk:" not in res.markdown
    assert res.emne.startswith("Muntlig spørretime 25.11")


def test_varsler_når_feil_blir_stående(monkeypatch, st, alle):
    feil = {"feil": [{"utdrag": "Stortingets vedtak", "type": "feil tilskrivning",
                      "forklaring": "Lie sa at statsråden har lovet dette", "riktig": "…"}]}
    f, kall = _falsk([V2, json.dumps(feil), V2, json.dumps(feil), V2, json.dumps(feil)])
    monkeypatch.setattr(o, "_kall", f)
    res = o.oppsummer(MD, st, "URL", alle)
    assert kall == ["skriv", "kontroll", "rett", "kontroll", "rett", "kontroll"]
    assert res.markdown.startswith("> **Merk:**")
    assert "Stortingets vedtak" in res.markdown
