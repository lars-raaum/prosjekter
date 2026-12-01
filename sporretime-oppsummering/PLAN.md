# Plan: Oppsummering av muntlig spørretime på Stortinget

Overlevering datert 29.11.2026. Kodingen startet 01.12.2026 (parser og tester).

## Mål

Hver onsdag Stortinget har muntlig spørretime: hent referatet, lag en oppsummering og send den på e-post.

- **Helheten:** temaer, hvilke statsråder som ble presset hardest, konfliktlinjer, de mest aktive partiene.
- **Per hovedspørsmål:** spørsmålsstiller og parti, statsråd, kjernen i spørsmålet og svaret, tilleggsspørsmålene (hvem, parti, poeng) og en kort vurdering.
- **Vinkel: nøytral + analyse.** Først referat av hva som ble sagt, deretter en tydelig adskilt vurdering: unnvikende svar, nye fakta eller løfter, hvem som fikk treff, konfliktlinjer.
- **Tidspunkt:** så fort som mulig etter at referatet for sak 1 er publisert.

## Beslutninger så langt

| Tema | Beslutning | Begrunnelse |
|---|---|---|
| Kilde | Ukorrigert referat på stortinget.no (HTML) | Godt strukturert, kommer samme dag. API-et henger uker eller måneder etter. |
| Livestream/transkribering | Ikke i v1 | Dyrere, mer komplekst og dårligere enn referatet. |
| E-post | Mailjet | `api.mailjet.com` testet. Gmail SMTP er sperret i Claude-skymiljøet. |
| Oppsummering | Anthropic API, ett kall per spørretime | Ca. 25 000 tokens inn. |
| Hosting | **GitHub Actions** (avgjort 01.12.2026) | Gratis, secrets, uavhengig av dropleten. |
| Repo | **`lars-raaum/sporretime-oppsummering`, privat** (avgjort 01.12.2026) | |
| Mail-lengde | **Utfyllende, ~3–4 skjermer** (avgjort 01.12.2026) | Full seksjon per hovedspørsmål med egen vurdering. |
| Planlagt oppgave i Claude | Forkastet | Mindre forutsigbart, ingen god plass til secrets. |
| Vercel | Passer dårlig | Cron- og kjøretidsbegrensninger. |
| DigitalOcean-droplet | Mulig, ikke anbefalt | Under vurdering for pensjonering. |

GitHub-konto: `lars-raaum`. Repoet er ikke opprettet på GitHub ennå.

## Kilder og URL-er (verifisert 28.–29.11.2026)

1. **Møtekalender:** `https://data.stortinget.no/eksport/moter?sesjonid=2026-2027&format=json`
   `moter_liste[]`: `id`, `mote_dato_tid` (`/Date(ms+0100)/`), `referat_id`, `ikke_motedag_tekst`. `id == -1` = ikke møte (f.eks. 2.12.2026). 25.11.2026 = `moteid 11682`.
2. **Dagsorden:** `https://data.stortinget.no/eksport/dagsorden?moteid=11682&format=json`
   `dagsordensak_liste[]`: `dagsordensak_nummer`, `dagsordensak_type` (7 = Muntlig spørretime), `dagsordensak_tekst`.
3. **Statsråder:** `https://data.stortinget.no/eksport/sporretime?moteid=11682&format=json` → `muntlig_sporretime.statsraader[]`.
4. **Referatet:** `https://www.stortinget.no/no/Saker-og-publikasjoner/Publikasjoner/Referater/Stortinget/{sesjon}/{referat_id}/?m=1` (`?all=true` gir hele møtet). Ukorrigert merkes «Referatet er ennå ikke korrekturlest». Publiseres fortløpende.
5. **RSS:** `https://www.stortinget.no/no/Stottemeny/RSS/Referater-fra-Stortinget/` — tittel ender med «(under arbeid)» eller « *» (publisert, ukorrigert).

## HTML-struktur i referatet (sak 1)

Innhold i `<div class='strtngt_sporretime' data-strtngt-sakskartnr='1'>`. Innlegg-klasser:
`strtngt_presinnlegg` (presidenten), `strtngt_hovedinnlegg` (hovedspørsmål og første svar), `strtngt_replikk`, `strtngt_merknad` (merknad, f.eks. bytte av president — ikke tale; i 25.11 var Sandviks svar en vanlig `hovedinnlegg`), `strtngt_handling`.

Taler i `span.strtngt_navn` («Navn (Parti)», «Statsråd Navn», «Presidenten»), person-ID i `data-strtngt-personid`, tid i `time[datetime]`, anker i `id` (`{hhmmss}-{sak}-{løpenr}`). Videolenker: `/no/Hva-skjer-pa-Stortinget/videoarkiv/Arkiv-TV-sendinger/?meid={moteid}&del=1&rtid=...`. Reserve: JSON i React-prop `menuItems`.

### Gruppering
1. Hopp over presidenten.
2. `hovedinnlegg` fra en representant starter nytt hovedspørsmål.
3. Første innlegg fra en statsråd etter det er hovedsvaret, uansett klasse.
4. Påfølgende `replikk` hører til samme hovedspørsmål.
5. Hovedspørsmål uten svar (tiden ute) merkes «ikke besvart».

### Fasit 25.11.2026
| # | Spørsmålsstiller | Statsråd | Tilleggsspørsmål (representantenes replikker) |
|---|---|---|---|
| 1 | Kristian August Eilertsen (FrP) | Vestre | 22: Eilertsen 7, Toppe 5, Aydar 3, Trøen 2, Bastholm 2, Sayed 2, Melby 1 |
| 2 | Erna Solberg (H) | Sandvik | Solberg 3, Moxnes 2 |
| 3 | Himanshu Gulati (FrP) | Sandvik | Gulati 1 |
| 4 | Kathy Lie (SV) | Vestre | Lie 3 |
| 5 | Une Bastholm (MDG) | Sandvik | Bastholm 1 |
| 6 | Une Bastholm (MDG) | – (tiden ute) | – |

## Arkitektur (GitHub Actions)

```
sporretime-oppsummering/
├── .github/workflows/sporretime.yml   # cron: onsdager, hvert 10. min ca. 11–17
├── src/ kalender.py hent.py parse.py oppsummer.py epost.py main.py
├── prompts/oppsummering.md
├── state/sendt/YYYY-MM-DD.json
└── tests/fixtures/refs-202627-11-25-m1.html
```

**Flyt:** (1) muntlig spørretime i dag? (2) allerede sendt? (3) hent `?m=1`, komplett når presidenten har avsluttet eller `?m=2` har innhold (4) parse og oppsummer (5) send via Mailjet, commit statusfil og JSON (6) reserve: forsinkelsesmail kl. 18, feilmail ved parserfeil.

**Secrets:** `ANTHROPIC_API_KEY`, `MAILJET_API_KEY`, `MAILJET_API_SECRET`, `EMAIL_FROM`, `EMAIL_TO` (felles for hele prosjekter-repoet).

**Mailen:** emne «Muntlig spørretime 25.11: Vestre (sykehus) og Sandvik (…)»; topp med statsråder, antall, «basert på ukorrigert referat»; helhet; én seksjon per hovedspørsmål med analysen visuelt adskilt; lenker til `#anker` og video.

## Status 01.12.2026
- `src/parse.py` ferdig (BeautifulSoup/lxml). `tests/test_parse.py` gjenskaper fasiten for 25.11, og alle 11 testene passerer.
- Funn: `strtngt_merknad` i 25.11 var en merknad om bytte av president, ikke Sandviks svar. Parseren tar uansett første statsråd-innlegg som svar.
- Ukorrigert-markøren står som `enn&aring;` i HTML-en, så den må dekodes før søk.
- Avslutning gjenkjennes på presidentens siste innlegg («ikkje meir taletid» / «spørretimen er omme»).
- Videolenker: `msid` = sekunder fra `rtid` til innleggets tidsstempel (verifisert mot sidens egne lenker).
- Hele kjeden er skrevet: kalender, hent, oppsummer (`claude-opus-5-5`, effort high, strømming, server-side fallback), epost (Mailjet v3.1), main og workflow. Kalender og henting er testet mot 25.11 og 2.12.
- Ikke testet ennå: Anthropic-kallet og Mailjet-sendingen. Lokalt finnes bare Python 3.9, mens SDK-en krever 3.10 eller nyere, så det testes i Actions.
- Mottaker og avsender er lagt inn som secrets i GitHub (01.12.2026).

## Testplan
1. ~~Fixture 25.11 → parseren gjenskaper fasit.~~ Ferdig.
2. Kjør på 2–3 tidligere onsdager for flere kantsaker.
3. Prøvemail, juster prompt.
4. Først `workflow_dispatch`, deretter cron.

## Åpne spørsmål
- Mottakeradresse og verifisert Mailjet-avsender (bruker de felles secrets `EMAIL_TO` og `EMAIL_FROM`).
- Senere: statistikk over hvem som spør hvem, transkribering som reserve.

## Kvalitetskontroll (01.12.2026)
Etter at utkast 2 la et standpunkt i feil munn («Stortingets vedtak» om fødestrukturen, mens Lie bare viste til statsrådens løfte), er det lagt inn tre lag:
1. **Prompt** (`prompts/oppsummering.md`): referatet er eneste kilde, alt skal tilskrives den som sa det, og påstander skal skilles fra fakta.
2. **Faktasjekk med Claude** (`prompts/kontroll.md`, `prompts/retting.md`): et eget kall sjekker hver påstand mot referatet og returnerer feil som JSON. Feilene rettes, og kontrollen kjøres på nytt, opptil 2 rettinger. Feil som blir stående, vises som et varsel øverst i mailen. Loggen lagres i `state/kontroll/`.
3. **Maskinell sitatsjekk** (`src/sitatsjekk.py`): hvert «sitat» skal stå ordrett i referatet og være sagt av en person som nevnes i samme setning, eller av noen som deltok i samme hovedspørsmål.

Referatet sendes som en bufret prefiks (prompt caching), så kontroll- og retterundene koster lite ekstra.
