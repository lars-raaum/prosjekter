"""Lager oppsummeringen med Anthropic API (ett kall per spørretime)."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional, Tuple

from .kalender import Motedag
from .parse import Innlegg, Sporretime
from .sitatsjekk import sjekk_sitater

MODELL = "claude-opus-5-5"
PROMPT = Path(__file__).resolve().parent.parent / "prompts" / "oppsummering.md"


@dataclass
class Oppsummering:
    emne: str
    markdown: str
    kontroll: List[dict] = field(default_factory=list)


def _taler(i: Innlegg) -> str:
    if i.rolle == "regjering":
        return f"Statsråd {i.navn}"
    return f"{i.navn} ({i.parti})" if i.parti else i.navn


def telling(st: Sporretime) -> List[str]:
    """Ferdig opptelte innlegg, så modellen ikke må telle selv."""
    hoved: dict = {}
    repl: dict = {}
    parti: dict = {}
    for h in st.hovedsporsmal:
        navn = f"{h.sporsmalsstiller} ({h.parti})"
        hoved[navn] = hoved.get(navn, 0) + 1
        parti[h.parti] = parti.get(h.parti, 0) + 1
        for r in h.replikker:
            if r.rolle == "representant":
                n = f"{r.navn} ({r.parti})"
                repl[n] = repl.get(n, 0) + 1
                parti[r.parti] = parti.get(r.parti, 0) + 1
    ut = ["FERDIG TELTE INNLEGG (bruk disse tallene, ikke tell selv):"]
    for n in sorted(set(hoved) | set(repl), key=lambda x: -(hoved.get(x, 0) + repl.get(x, 0))):
        ut.append(f"- {n}: {hoved.get(n, 0)} hovedspørsmål, {repl.get(n, 0)} replikker")
    ut.append("Per parti (hovedspørsmål + replikker): " + ", ".join(
        f"{p} {k}" for p, k in sorted(parti.items(), key=lambda x: -x[1])))
    for h in st.hovedsporsmal:
        per = h.tilleggsspørsmål_per_person()
        ut.append(f"Hovedspørsmål {h.nr}: {sum(per.values())} replikker fra representanter"
                  + (f" ({', '.join(f'{k} {v}' for k, v in per.items())})" if per else ""))
    return ut


def bygg_input(md: Motedag, st: Sporretime, url: str) -> str:
    """Komprimert, strukturert tekst av referatet: det modellen faktisk trenger."""
    linjer: List[str] = [
        f"Dato: {md.dato.strftime('%d.%m.%Y')}",
        f"Statsråder som møtte: {', '.join(md.statsrader or st.statsrader)}",
        f"Ukorrigert referat: {'ja' if st.ukorrigert else 'nei'}",
        f"Antall hovedspørsmål: {len(st.hovedsporsmal)}",
        "",
        *telling(st),
        "",
    ]
    for h in st.hovedsporsmal:
        linjer += [
            f"=== HOVEDSPØRSMÅL {h.nr}: {h.sporsmalsstiller} ({h.parti}) → "
            f"{'Statsråd ' + h.statsrad if h.statsrad else 'IKKE BESVART (tiden gikk ut)'} ===",
            f"Lenke til referat: {url}#{h.anker}" if h.anker else "",
            f"Lenke til video: {st.video_url(h.sporsmal) or '(ingen)'}",
            "",
        ]
        for etikett, i in [("SPØRSMÅL", h.sporsmal), ("SVAR", h.svar)] + [("REPLIKK", r) for r in h.replikker]:
            if i is not None:
                linjer += [f"[{etikett}] {_taler(i)} kl. {(i.tid or '')[11:16]}:", i.tekst, ""]
    return "\n".join(linjer)


SYSTEM = (
    "Du arbeider i en politisk redaksjon med Stortingets ukorrigerte referat fra den muntlige "
    "spørretimen. Referatet i første melding er den eneste kilden. Følg instruksen som kommer etter referatet."
)
PROMPTS = PROMPT.parent
MAKS_RETTERUNDER = 2

KONTROLL_SKJEMA = {
    "type": "object",
    "properties": {
        "feil": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "utdrag": {"type": "string"},
                    "type": {"type": "string", "enum": [
                        "ikke i referatet", "feil tilskrivning", "feil gjengivelse",
                        "feil tall eller antall", "feil sitat"]},
                    "forklaring": {"type": "string"},
                    "riktig": {"type": "string"},
                },
                "required": ["utdrag", "type", "forklaring", "riktig"],
                "additionalProperties": False,
            },
        }
    },
    "required": ["feil"],
    "additionalProperties": False,
}


def _kall(referat: str, instruks: str, format_: Optional[dict] = None) -> str:
    """Ett kall der referatet er en felles, bufret prefiks for alle stegene."""
    import anthropic  # importeres her, så resten av koden kan testes uten SDK-en

    output_config: dict = {"effort": "high"}
    if format_:
        output_config["format"] = format_
    client = anthropic.Anthropic()
    with client.beta.messages.stream(
        model=MODELL,
        max_tokens=32000,
        output_config=output_config,
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        system=SYSTEM,
        messages=[{"role": "user", "content": [
            {"type": "text", "text": "REFERAT\n\n" + referat, "cache_control": {"type": "ephemeral"}},
            {"type": "text", "text": instruks},
        ]}],
    ) as stream:
        svar = stream.get_final_message()

    if svar.stop_reason == "refusal":
        raise RuntimeError(f"Modellen avslo forespørselen: {svar.stop_details}")
    if svar.stop_reason == "max_tokens":
        raise RuntimeError("Svaret ble avkortet (max_tokens)")
    u = svar.usage
    print(f"  tokens: inn {u.input_tokens}, bufret {u.cache_read_input_tokens}, ut {u.output_tokens}")
    return "".join(b.text for b in svar.content if b.type == "text").strip()


def _les(navn: str) -> str:
    return (PROMPTS / navn).read_text(encoding="utf-8")


def skriv_utkast(referat: str) -> str:
    return _kall(referat, _les("oppsummering.md"))


def kontroller(referat: str, utkast: str) -> List[dict]:
    tekst = _kall(referat, _les("kontroll.md") + "\n\nUTKAST\n\n" + utkast,
                  {"type": "json_schema", "schema": KONTROLL_SKJEMA})
    return json.loads(tekst)["feil"]


def rett(referat: str, utkast: str, feil: List[dict]) -> str:
    return _kall(referat, _les("retting.md")
                 + "\n\nUTKAST\n\n" + utkast
                 + "\n\nFEIL SOM SKAL RETTES\n\n" + json.dumps(feil, ensure_ascii=False, indent=2))


def _del_opp(tekst: str, md: Motedag) -> Tuple[str, str]:
    forste, _, resten = tekst.strip().partition("\n")
    if forste.upper().startswith("EMNE:"):
        return forste[5:].strip(), resten.strip()
    return f"Muntlig spørretime {md.dato.strftime('%d.%m')}", tekst.strip()


def oppsummer(md: Motedag, st: Sporretime, url: str, alle_innlegg: List[Innlegg]) -> Oppsummering:
    """Skriv → kontroller (maskinell sitatsjekk + Claude) → rett, inntil feilfritt eller maks runder."""
    referat = bygg_input(md, st, url)
    print("Skriver utkast …")
    utkast = skriv_utkast(referat)
    logg: List[dict] = []

    feil: List[dict] = []
    for runde in range(MAKS_RETTERUNDER + 1):
        _, kropp = _del_opp(utkast, md)
        sitatfeil = [{"utdrag": f.sitat, "type": "feil sitat", "forklaring": f.problem,
                      "riktig": "Bruk ordrett tekst fra referatet fra riktig taler, eller parafraser."}
                     for f in sjekk_sitater(kropp, st, alle_innlegg)]
        print(f"Kontroll runde {runde + 1}: {len(sitatfeil)} sitatfeil fra maskinell sjekk, kjører faktasjekk …")
        feil = sitatfeil + kontroller(referat, utkast)
        logg.append({"runde": runde + 1, "feil": feil})
        print(f"  {len(feil)} feil funnet")
        if not feil or runde == MAKS_RETTERUNDER:
            break
        print("Retter …")
        utkast = rett(referat, utkast, feil)

    emne, kropp = _del_opp(utkast, md)
    if feil:
        varsel = ["> **Merk:** Den automatiske faktasjekken fant mulige feil som ikke ble rettet. "
                  "Les punktene nedenfor med forbehold:", ">"]
        varsel += [f"> - «{f['utdrag'][:160]}»: {f['forklaring']}" for f in feil]
        kropp = "\n".join(varsel) + "\n\n" + kropp
    return Oppsummering(emne, kropp, logg)
