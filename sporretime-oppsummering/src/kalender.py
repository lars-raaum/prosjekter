"""Stortingets møtekalender: er det muntlig spørretime på en gitt dato?"""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, datetime, timezone
from typing import List, Optional
from zoneinfo import ZoneInfo

import requests

OSLO = ZoneInfo("Europe/Oslo")
DATA = "https://data.stortinget.no/eksport"
UA = {"User-Agent": "sporretime-oppsummering/0.1"}
TYPE_MUNTLIG = 7


@dataclass
class Motedag:
    dato: date
    sesjon: str
    moteid: int
    referat_id: str
    sak_nr: int              # dagsordensaken som er muntlig spørretime
    statsrader: List[str]    # fra sporretime-API-et (kan være tom)


def sesjon_for(d: date) -> str:
    """Sesjonen starter 1. oktober."""
    start = d.year if d.month >= 10 else d.year - 1
    return f"{start}-{start + 1}"


def parse_ms_dato(s: str) -> datetime:
    """'/Date(1795597200000+0100)/' → aware datetime i Oslo-tid."""
    m = re.search(r"\((-?\d+)", s)
    return datetime.fromtimestamp(int(m.group(1)) / 1000, tz=timezone.utc).astimezone(OSLO)


def _hent_json(sti: str, **params) -> dict:
    r = requests.get(f"{DATA}/{sti}", params={**params, "format": "json"}, headers=UA, timeout=30)
    r.raise_for_status()
    return r.json()


def finn_mote(d: date) -> Optional[dict]:
    moter = _hent_json("moter", sesjonid=sesjon_for(d))["moter_liste"]
    for m in moter:
        if m["id"] != -1 and m.get("referat_id") and parse_ms_dato(m["mote_dato_tid"]).date() == d:
            return m
    return None


def muntlig_sak(moteid: int) -> Optional[int]:
    saker = _hent_json("dagsorden", moteid=moteid)["dagsordensak_liste"]
    for s in saker:
        if s["dagsordensak_type"] == TYPE_MUNTLIG:
            return int(s["dagsordensak_nummer"])
    return None


def statsrader(moteid: int) -> List[str]:
    try:
        st = _hent_json("sporretime", moteid=moteid).get("muntlig_sporretime") or {}
        return [f"{s['fornavn']} {s['etternavn']}" for s in st.get("statsraader") or []]
    except requests.RequestException:
        return []


def muntlig_sporretime(d: date) -> Optional[Motedag]:
    """Returnerer møtedata hvis det er muntlig spørretime på datoen, ellers None."""
    m = finn_mote(d)
    if m is None:
        return None
    sak = muntlig_sak(m["id"])
    if sak is None:
        return None
    return Motedag(d, sesjon_for(d), m["id"], m["referat_id"], sak, statsrader(m["id"]))


if __name__ == "__main__":
    import sys
    d = date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else datetime.now(OSLO).date()
    print(muntlig_sporretime(d))
