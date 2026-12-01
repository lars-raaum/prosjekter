"""Henter referatet fra stortinget.no og avgjør om spørretimen er ferdig skrevet."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional

import requests

from .kalender import Motedag
from .parse import Sporretime, parse

UA = {"User-Agent": "sporretime-oppsummering/0.1"}
BASE = "https://www.stortinget.no/no/Saker-og-publikasjoner/Publikasjoner/Referater/Stortinget"
INNLEGG_RE = re.compile(r"class='strtngt_(?:hovedinnlegg|replikk|presinnlegg)'")


def referat_url(md: Motedag, sak: Optional[int] = None) -> str:
    return f"{BASE}/{md.sesjon}/{md.referat_id}/?m={sak or md.sak_nr}"


def hent_html(url: str) -> Optional[str]:
    r = requests.get(url, headers=UA, timeout=60)
    if r.status_code == 404:
        return None
    r.raise_for_status()
    return r.text


@dataclass
class Henting:
    html: Optional[str]
    sporretime: Optional[Sporretime]
    komplett: bool
    grunn: str


def hent_sporretime(md: Motedag) -> Henting:
    html = hent_html(referat_url(md))
    if not html or "strtngt_sporretime" not in html:
        return Henting(html, None, False, "referatet for spørretimen er ikke publisert ennå")
    st = parse(html)
    if not st.hovedsporsmal:
        return Henting(html, st, False, "ingen hovedspørsmål i referatet ennå")
    if st.avsluttet:
        return Henting(html, st, True, "presidenten har avsluttet spørretimen")
    neste = hent_html(referat_url(md, md.sak_nr + 1))
    if neste and INNLEGG_RE.search(neste):
        return Henting(html, st, True, f"sak {md.sak_nr + 1} har innhold")
    return Henting(html, st, False, "spørretimen er ikke ferdig skrevet")
