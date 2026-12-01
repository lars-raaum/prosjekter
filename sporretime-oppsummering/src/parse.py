"""Parser referatet fra muntlig spørretime (sak 1) til strukturerte data.

Bruk:  python -m src.parse tests/fixtures/refs-202627-11-25-m1.html
"""
from __future__ import annotations

import json
import re
import sys
from dataclasses import asdict, dataclass, field
from typing import List, Optional

from bs4 import BeautifulSoup, Tag

INNLEGG_KLASSER = {
    "strtngt_presinnlegg",
    "strtngt_hovedinnlegg",
    "strtngt_replikk",
    "strtngt_merknad",
    "strtngt_handling",
}

# «Navn (Parti)» eller «Statsråd Navn» / «Statsminister Navn»
REPR_RE = re.compile(r"^(?P<navn>.+?)\s*\((?P<parti>[^)]+)\)$")
REGJ_RE = re.compile(r"^(?P<tittel>Statsråd|Statsminister)\s+(?P<navn>.+)$")

# Presidentens avslutning av spørretimen (bokmål og nynorsk)
AVSLUTNING_RE = re.compile(
    r"(ikk(?:j)?e\s+(?:meir|mer)\s+taletid)"
    r"|(sp(?:ø|ø)r(?:re|je)time[n]?\s+(?:er\s+)?(?:omme|slutt|avslutt\w*|ferdig))"
    r"|((?:munnlege|muntlige)\s+sp(?:ø)r(?:re|je)timen\s+er\s+(?:omme|slutt|avslutt\w*|ferdig))",
    re.I,
)

UKORRIGERT_MARKOR = "Referatet er ennå ikke korrekturlest"


@dataclass
class Innlegg:
    klasse: str          # hovedinnlegg | replikk | merknad | ...
    rolle: str           # representant | regjering | president | annet
    navn: str
    parti: Optional[str]
    personid: Optional[str]
    tid: Optional[str]   # ISO-tidspunkt
    anker: Optional[str]
    tekst: str


@dataclass
class Hovedsporsmal:
    nr: int
    sporsmalsstiller: str
    parti: Optional[str]
    personid: Optional[str]
    statsrad: Optional[str] = None
    statsrad_personid: Optional[str] = None
    besvart: bool = False
    anker: Optional[str] = None
    sporsmal: Optional[Innlegg] = None
    svar: Optional[Innlegg] = None
    replikker: List[Innlegg] = field(default_factory=list)

    def tilleggsspørsmål_per_person(self) -> dict:
        """Representantenes replikker (ikke statsrådens svar), i rekkefølge."""
        teller: dict = {}
        for r in self.replikker:
            if r.rolle == "representant":
                teller[r.navn] = teller.get(r.navn, 0) + 1
        return teller


VIDEO_RE = re.compile(r"videoarkiv/Arkiv-TV-sendinger/\?meid=(\d+)&(?:amp;)?del=(\d+)&(?:amp;)?rtid=(\d{6})")
VIDEO_BASE = "https://www.stortinget.no/no/Hva-skjer-pa-Stortinget/videoarkiv/Arkiv-TV-sendinger/"


@dataclass
class Sporretime:
    ukorrigert: bool
    avsluttet: bool
    hovedsporsmal: List[Hovedsporsmal]
    statsrader: List[str]
    video: Optional[dict] = None  # {"meid", "del", "rtid"} fra sidens videolenker

    def video_url(self, i: Optional[Innlegg]) -> Optional[str]:
        """msid = sekunder fra rtid til innleggets tidsstempel (verifisert 25.11)."""
        if not (self.video and i and i.tid):
            return None
        r = self.video["rtid"]
        start = int(r[:2]) * 3600 + int(r[2:4]) * 60 + int(r[4:])
        hh, mm, ss = (int(x) for x in i.tid[11:19].split(":"))
        msid = hh * 3600 + mm * 60 + ss - start
        if msid < 0:
            return None
        v = self.video
        return f"{VIDEO_BASE}?meid={v['meid']}&del={v['del']}&rtid={r}&msid={msid}"

    def til_dict(self) -> dict:
        d = asdict(self)
        for hs, obj in zip(d["hovedsporsmal"], self.hovedsporsmal):
            hs["tilleggsspørsmål_per_person"] = obj.tilleggsspørsmål_per_person()
        return d


def _tekst(el: Tag) -> str:
    return re.sub(r"\s+", " ", el.get_text(" ", strip=True)).strip()


def _les_innlegg(div: Tag) -> Innlegg:
    klasse = div["class"][0].replace("strtngt_", "")
    span = div.select_one("span.strtngt_navn")
    navn_raw, personid, tid = "", None, None
    if span is not None:
        personid = span.get("data-strtngt-personid")
        t = span.find("time")
        tid = t.get("datetime") if t else None
        # Navnet er teksten før lenken/tidsstempelet
        deler = []
        for c in span.children:
            if isinstance(c, Tag) and c.name in ("a", "time"):
                break
            deler.append(c.get_text() if isinstance(c, Tag) else str(c))
        navn_raw = re.sub(r"\s+", " ", "".join(deler)).strip().rstrip(":").strip()
        navn_raw = re.sub(r"\s*\[.*$", "", navn_raw)

    # Talens tekst: alle avsnitt, uten navnespennet
    kopi = BeautifulSoup(str(div), "lxml").find("div")
    for s in kopi.select("span.strtngt_navn"):
        s.decompose()
    tekst = _tekst(kopi)

    rolle, navn, parti = "annet", navn_raw, None
    if navn_raw.startswith("Presidenten"):
        rolle, navn = "president", "Presidenten"
    elif (m := REGJ_RE.match(navn_raw)):
        rolle, navn = "regjering", m.group("navn").strip()
    elif (m := REPR_RE.match(navn_raw)):
        rolle, navn, parti = "representant", m.group("navn").strip(), m.group("parti").strip()
    elif klasse == "presinnlegg":
        rolle = "president"

    return Innlegg(klasse, rolle, navn, parti, personid, tid, div.get("id"), tekst)


def finn_innlegg(html: str, sak: int = 1) -> List[Innlegg]:
    soup = BeautifulSoup(html, "lxml")
    rot = soup.select_one(f"div.strtngt_sporretime[data-strtngt-sakskartnr='{sak}']") \
        or soup.select_one("div.strtngt_sporretime")
    if rot is None:
        raise ValueError("Fant ikke <div class='strtngt_sporretime'> i referatet")
    ut = []
    for div in rot.find_all("div", recursive=False):
        klasser = set(div.get("class", []))
        if klasser & INNLEGG_KLASSER:
            ut.append(_les_innlegg(div))
    return ut


def grupper(innlegg: List[Innlegg]) -> List[Hovedsporsmal]:
    sporsmal: List[Hovedsporsmal] = []
    gjeldende: Optional[Hovedsporsmal] = None
    for i in innlegg:
        if i.rolle in ("president", "annet"):
            continue
        if i.klasse == "hovedinnlegg" and i.rolle == "representant":
            gjeldende = Hovedsporsmal(
                nr=len(sporsmal) + 1, sporsmalsstiller=i.navn, parti=i.parti,
                personid=i.personid, anker=i.anker, sporsmal=i,
            )
            sporsmal.append(gjeldende)
            continue
        if gjeldende is None:
            continue
        if i.rolle == "regjering" and gjeldende.svar is None:
            # Første innlegg fra en statsråd er hovedsvaret, uansett klasse
            gjeldende.svar = i
            gjeldende.statsrad = i.navn
            gjeldende.statsrad_personid = i.personid
            gjeldende.besvart = True
            continue
        gjeldende.replikker.append(i)
    return sporsmal


def er_avsluttet(innlegg: List[Innlegg]) -> bool:
    """Har presidenten avsluttet den muntlige spørretimen?"""
    pres = [i for i in innlegg if i.rolle == "president"]
    return bool(pres) and bool(AVSLUTNING_RE.search(pres[-1].tekst))


def parse(html: str) -> Sporretime:
    innlegg = finn_innlegg(html)
    hs = grupper(innlegg)
    statsrader = []
    for h in hs:
        if h.statsrad and h.statsrad not in statsrader:
            statsrader.append(h.statsrad)
    v = VIDEO_RE.search(html)
    return Sporretime(
        ukorrigert=UKORRIGERT_MARKOR in html.replace("&aring;", "å"),
        avsluttet=er_avsluttet(innlegg),
        hovedsporsmal=hs,
        statsrader=statsrader,
        video={"meid": v.group(1), "del": v.group(2), "rtid": v.group(3)} if v else None,
    )


if __name__ == "__main__":
    html = open(sys.argv[1], encoding="utf-8").read()
    st = parse(html)
    if "--json" in sys.argv:
        print(json.dumps(st.til_dict(), ensure_ascii=False, indent=2))
    else:
        print(f"ukorrigert={st.ukorrigert} avsluttet={st.avsluttet} statsråder={st.statsrader}")
        for h in st.hovedsporsmal:
            print(f"{h.nr}. {h.sporsmalsstiller} ({h.parti}) → {h.statsrad or '– (ikke besvart)'}"
                  f" | replikker: {h.tilleggsspørsmål_per_person()}")
