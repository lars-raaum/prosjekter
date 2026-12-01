"""Lager oppsummeringen med Anthropic API (ett kall per spørretime)."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List

from .kalender import Motedag
from .parse import Innlegg, Sporretime

MODELL = "claude-opus-5-5"
PROMPT = Path(__file__).resolve().parent.parent / "prompts" / "oppsummering.md"


@dataclass
class Oppsummering:
    emne: str
    markdown: str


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


def oppsummer(md: Motedag, st: Sporretime, url: str) -> Oppsummering:
    import anthropic  # importeres her, så resten av koden kan testes uten SDK-en

    client = anthropic.Anthropic()
    with client.beta.messages.stream(
        model=MODELL,
        max_tokens=32000,
        output_config={"effort": "high"},
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        system=PROMPT.read_text(encoding="utf-8"),
        messages=[{"role": "user", "content": bygg_input(md, st, url)}],
    ) as stream:
        svar = stream.get_final_message()

    if svar.stop_reason == "refusal":
        raise RuntimeError(f"Modellen avslo forespørselen: {svar.stop_details}")
    if svar.stop_reason == "max_tokens":
        raise RuntimeError("Oppsummeringen ble avkortet (max_tokens)")

    tekst = "".join(b.text for b in svar.content if b.type == "text").strip()
    forste, _, resten = tekst.partition("\n")
    if forste.upper().startswith("EMNE:"):
        emne, kropp = forste[5:].strip(), resten.strip()
    else:
        emne, kropp = f"Muntlig spørretime {md.dato.strftime('%d.%m')}", tekst
    return Oppsummering(emne, kropp)
