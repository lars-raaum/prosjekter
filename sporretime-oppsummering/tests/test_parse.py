"""Fasit: muntlig spørretime 25.11.2026 (moteid 11682)."""
from pathlib import Path

import pytest

from src.parse import parse

FIXTURE = Path(__file__).parent / "fixtures" / "refs-202627-11-25-m1.html"

FASIT = [
    # (spørsmålsstiller, parti, statsråd, representantenes replikker)
    ("Kristian August Eilertsen", "FrP", "Jan Christian Vestre", {
        "Kristian August Eilertsen": 7, "Kjersti Toppe": 5, "Seher Aydar": 3,
        "Tone Wilhelmsen Trøen": 2, "Une Bastholm": 2, "Jonas Andersen Sayed": 2,
        "Guri Melby": 1}),
    ("Erna Solberg", "H", "Tore Onshuus Sandvik", {"Erna Solberg": 3, "Bjørnar Moxnes": 2}),
    ("Himanshu Gulati", "FrP", "Tore Onshuus Sandvik", {"Himanshu Gulati": 1}),
    ("Kathy Lie", "SV", "Jan Christian Vestre", {"Kathy Lie": 3}),
    ("Une Bastholm", "MDG", "Tore Onshuus Sandvik", {"Une Bastholm": 1}),
    ("Une Bastholm", "MDG", None, {}),
]


@pytest.fixture(scope="module")
def st():
    return parse(FIXTURE.read_text(encoding="utf-8"))


def test_antall(st):
    assert len(st.hovedsporsmal) == 6


@pytest.mark.parametrize("i", range(len(FASIT)))
def test_fasit(st, i):
    navn, parti, statsrad, replikker = FASIT[i]
    h = st.hovedsporsmal[i]
    assert (h.sporsmalsstiller, h.parti, h.statsrad) == (navn, parti, statsrad)
    assert h.tilleggsspørsmål_per_person() == replikker
    assert h.besvart == (statsrad is not None)


def test_sum_replikker_forste(st):
    assert sum(st.hovedsporsmal[0].tilleggsspørsmål_per_person().values()) == 22


def test_metadata(st):
    assert st.ukorrigert
    assert st.avsluttet
    assert st.statsrader == ["Jan Christian Vestre", "Tore Onshuus Sandvik"]


def test_anker_og_tekst(st):
    h = st.hovedsporsmal[0]
    assert h.anker == "100205-1-1"
    assert h.personid == "kei"
    assert h.sporsmal.tid == "2026-11-25T10:02:05"
    assert len(h.sporsmal.tekst) > 200
    assert "Eilertsen" not in h.sporsmal.tekst[:30]  # navnet er strippet


def test_video(st):
    # Fra sidens egne lenker: Eilertsen 10:02:05 har msid=185
    assert st.video_url(st.hovedsporsmal[0].sporsmal).endswith("meid=11682&del=1&rtid=095900&msid=185")
    assert st.video_url(st.hovedsporsmal[0].svar).endswith("msid=294")


def test_ikke_avsluttet_nar_avkortet():
    html = FIXTURE.read_text(encoding="utf-8")
    kutt = html.find('id="112808-1-75"')
    # Simuler referat under arbeid: alt etter Bastholms siste hovedinnlegg fjernes
    st = parse(html[:kutt] + '>x</div></div>')
    assert not st.avsluttet


def test_telling(st):
    from src.oppsummer import telling
    t = "\n".join(telling(st))
    assert "Une Bastholm (MDG): 2 hovedspørsmål, 3 replikker" in t
    assert "Kristian August Eilertsen (FrP): 1 hovedspørsmål, 7 replikker" in t
    assert "Hovedspørsmål 1: 22 replikker" in t


def test_html_tegnsett():
    from src.epost import til_html
    h = til_html("Spørsmål om æ, ø og å")
    assert '<meta charset="utf-8">' in h
    assert "æ, ø og å" in h


@pytest.mark.parametrize("tekst", [
    "Det er ikkje meir taletid igjen i den munnlege spørjetimen, så den munnlege spørjetimen er dessverre omme.",
    "Med det er den muntlige spørretimen omme.",
    "Den muntlige spørretimen er nå over.",
])
def test_avslutning_gjenkjennes(tekst):
    from src.parse import AVSLUTNING_RE
    assert AVSLUTNING_RE.search(tekst)


def test_avslutning_ikke_ved_overgang():
    from src.parse import AVSLUTNING_RE
    assert not AVSLUTNING_RE.search("Vi går videre til neste hovedspørsmål.")


def test_datoer_å_sjekke():
    from datetime import date
    from src.main import datoer_å_sjekke
    d = datoer_å_sjekke(date(2026, 12, 10))
    assert d[0] == date(2026, 12, 4) and d[-1] == date(2026, 12, 10) and len(d) == 7
