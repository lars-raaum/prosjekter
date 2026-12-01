"""Maskinell sjekk av sitater i utkastet (lag 3).

For hvert sitat «…» i utkastet sjekkes det at
  1. teksten står ordrett i referatet, og
  2. den som sa det, er en av personene som nevnes i samme punkt eller avsnitt.
     Nevnes ingen personer der, må taleren delta i det samme hovedspørsmålet.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Dict, List, Set

from .parse import Innlegg, Sporretime

SITAT_RE = re.compile(r"«([^«»]+)»")
SEKSJON_RE = re.compile(r"^##\s+(\d+)\.", re.M)


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.replace("­", "").replace("​", "")).strip()


@dataclass
class Sitatfeil:
    sitat: str
    problem: str
    kontekst: str

    def som_tekst(self) -> str:
        return f"Sitatet «{self.sitat}»: {self.problem} (i: «{self.kontekst[:200]}»)"


def _etternavn(navn: str) -> str:
    return navn.split()[-1]


def _setning_rundt(linje: str, start: int, slutt: int) -> str:
    """Setningen som inneholder linje[start:slutt]. Punktum inne i «» teller ikke."""
    grenser = [0]
    dybde = 0
    for i, c in enumerate(linje):
        if c == "«":
            dybde += 1
        elif c == "»":
            dybde = max(0, dybde - 1)
        elif c in ".!?" and dybde == 0 and i + 1 < len(linje) and linje[i + 1] == " ":
            grenser.append(i + 1)
    grenser.append(len(linje))
    for a, b in zip(grenser, grenser[1:]):
        if a <= start < b or (a < slutt <= b):
            return linje[a:b]
    return linje


def sjekk_sitater(markdown: str, st: Sporretime, alle_innlegg: List[Innlegg]) -> List[Sitatfeil]:
    talere = [i for i in alle_innlegg if i.rolle in ("representant", "regjering")]
    etternavn: Set[str] = {_etternavn(i.navn) for i in talere}

    # Hvem deltok i hvert hovedspørsmål?
    deltakere: Dict[int, Set[str]] = {}
    for h in st.hovedsporsmal:
        d = {h.sporsmalsstiller}
        d |= {i.navn for i in [h.svar, *h.replikker] if i is not None and i.rolle != "president"}
        deltakere[h.nr] = d

    # Finn hvilket hovedspørsmål hver linje hører til (0 = helheten)
    seksjon_for_linje = []
    gjeldende = 0
    for linje in markdown.splitlines():
        m = SEKSJON_RE.match(linje)
        if m:
            gjeldende = int(m.group(1))
        seksjon_for_linje.append((gjeldende, linje))

    feil: List[Sitatfeil] = []
    for nr, linje in seksjon_for_linje:
        for m in SITAT_RE.finditer(linje):
            sitat = _norm(m.group(1)).rstrip()
            # Stor/liten forbokstav og punktum til slutt er vanlig journalistisk tilpasning
            kjerne = sitat.rstrip(".,;:").lower()
            sagt_av = {i.navn for i in alle_innlegg if kjerne and kjerne in _norm(i.tekst).lower()}
            if not sagt_av:
                feil.append(Sitatfeil(sitat, "står ikke ordrett i referatet", linje))
                continue
            setning = _setning_rundt(linje, m.start(), m.end())
            nevnt = {n for n in etternavn if re.search(rf"\b{re.escape(n)}\b", setning)}
            if nevnt:
                if not any(_etternavn(s) in nevnt for s in sagt_av):
                    feil.append(Sitatfeil(
                        sitat, f"tilskrives {', '.join(sorted(nevnt))}, men ble sagt av "
                               f"{', '.join(sorted(sagt_av))}", linje))
            elif nr and not (sagt_av & deltakere.get(nr, set())):
                feil.append(Sitatfeil(
                    sitat, f"ble sagt av {', '.join(sorted(sagt_av))}, som ikke deltok i "
                           f"hovedspørsmål {nr}", linje))
    return feil
