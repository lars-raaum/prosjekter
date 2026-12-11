"""Én kjøring: sjekk kalender → hent referat → oppsummer → send → lagre status.

Bruk:
  python -m src.main                     # i dag og de 6 foregående dagene (Oslo-tid), slik cron kjører
  python -m src.main --dato 2026-11-25   # en bestemt dato (ignorerer tidsvinduet)
  python -m src.main --dato 2026-11-25 --tving   # send selv om den allerede er sendt
  python -m src.main --dato 2026-11-25 --tørrkjøring  # skriv mailen til fil, ikke send
"""
from __future__ import annotations

import argparse
import json
import sys
import traceback
from datetime import date, datetime, time, timedelta
from pathlib import Path

from . import epost
from .hent import hent_sporretime, referat_url
from .kalender import OSLO, muntlig_sporretime

ROT = Path(__file__).resolve().parent.parent
SENDT = ROT / "state" / "sendt"
FORSINKET = ROT / "state" / "forsinket"
FEIL = ROT / "state" / "feil"
DATA = ROT / "state" / "data"
KONTROLL = ROT / "state" / "kontroll"
FRIST = time(18, 0)
TILBAKE_DAGER = 6  # GitHub forsinker og hopper over planlagte kjøringer, så vi tar igjen det som mangler


def _skriv(sti: Path, innhold: dict) -> None:
    sti.parent.mkdir(parents=True, exist_ok=True)
    sti.write_text(json.dumps(innhold, ensure_ascii=False, indent=2), encoding="utf-8")


def kjør(dato: date, nå: datetime, tving: bool, tørr: bool, cron: bool) -> int:
    nøkkel = dato.isoformat()
    if (SENDT / f"{nøkkel}.json").exists() and not tving:
        print(f"Allerede sendt for {nøkkel}.")
        return 0

    md = muntlig_sporretime(dato)
    if md is None:
        print(f"Ingen muntlig spørretime {nøkkel}.")
        return 0
    print(f"Muntlig spørretime {nøkkel}: møte {md.moteid}, sak {md.sak_nr}, statsråder {md.statsrader}")

    url = referat_url(md)
    h = hent_sporretime(md)
    print(f"Komplett: {h.komplett} ({h.grunn})")

    if not h.komplett:
        if cron and dato == nå.date() and nå.time() >= FRIST and not (FORSINKET / f"{nøkkel}.json").exists():
            tekst = (f"Referatet fra den muntlige spørretimen {dato.strftime('%d.%m')} var ikke ferdig "
                     f"klokken {FRIST.strftime('%H.%M')} ({h.grunn}).\n\nJobben prøver igjen neste gang "
                     f"den kjører. Referatet: {url}")
            if not tørr:
                epost.send(f"Spørretimen {dato.strftime('%d.%m')}: referatet er forsinket", tekst)
            _skriv(FORSINKET / f"{nøkkel}.json", {"tid": nå.isoformat(), "grunn": h.grunn})
        return 0

    from .oppsummer import bygg_input, oppsummer
    from .parse import finn_innlegg

    st = h.sporretime
    if not md.statsrader:
        md.statsrader = st.statsrader
    _skriv(DATA / f"{nøkkel}.json", {"moteid": md.moteid, "url": url, **st.til_dict()})

    if tørr and "--uten-api" in sys.argv:
        (ROT / "utkast.txt").write_text(bygg_input(md, st, url), encoding="utf-8")
        print("Skrev modellinput til utkast.txt")
        return 0

    o = oppsummer(md, st, url, finn_innlegg(h.html))
    if not tørr:
        _skriv(KONTROLL / f"{nøkkel}.json", {"runder": o.kontroll})
    if tørr:
        (ROT / "utkast.md").write_text(f"EMNE: {o.emne}\n\n{o.markdown}", encoding="utf-8")
        (ROT / "utkast.html").write_text(epost.til_html(o.markdown), encoding="utf-8")
        (ROT / "utkast-kontroll.json").write_text(
            json.dumps({"runder": o.kontroll}, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Tørrkjøring: skrev utkast.md og utkast.html ({o.emne})")
        return 0

    if cron and dato < nå.date():
        o.emne += " (forsinket utsending)"
    epost.send(o.emne, o.markdown)
    _skriv(SENDT / f"{nøkkel}.json", {
        "tid": datetime.now(OSLO).isoformat(), "emne": o.emne, "moteid": md.moteid,
        "hovedsporsmal": len(st.hovedsporsmal), "ukorrigert": st.ukorrigert,
    })
    print(f"Sendt: {o.emne}")
    return 0


def _kjør_trygt(dato: date, nå: datetime, tving: bool, tørr: bool, cron: bool) -> int:
    try:
        return kjør(dato, nå, tving, tørr, cron)
    except Exception as e:  # noqa: BLE001 — feil skal gi mail, ikke stillhet
        spor = traceback.format_exc()
        print(spor, file=sys.stderr)
        nøkkel = dato.isoformat()
        if not tørr and not (FEIL / f"{nøkkel}.json").exists():
            try:
                epost.send(f"Spørretimen {dato.strftime('%d.%m')}: feil i jobben",
                           f"Jobben feilet:\n\n```\n{spor[-3000:]}\n```")
                _skriv(FEIL / f"{nøkkel}.json", {"tid": nå.isoformat(), "feil": repr(e)})
            except Exception:  # noqa: BLE001
                traceback.print_exc()
        return 1


def datoer_å_sjekke(i_dag: date) -> list:
    """Eldste først, så en etterslept spørretime sendes før dagens."""
    return [i_dag - timedelta(days=k) for k in range(TILBAKE_DAGER, -1, -1)]


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--dato", type=date.fromisoformat)
    p.add_argument("--tving", action="store_true")
    p.add_argument("--tørrkjøring", dest="tørr", action="store_true")
    p.add_argument("--uten-api", action="store_true")
    a = p.parse_args()

    nå = datetime.now(OSLO)
    if a.dato:
        return _kjør_trygt(a.dato, nå, a.tving, a.tørr, cron=False)
    status = 0
    for d in datoer_å_sjekke(nå.date()):
        status |= _kjør_trygt(d, nå, False, a.tørr, cron=True)
    return status


if __name__ == "__main__":
    sys.exit(main())
