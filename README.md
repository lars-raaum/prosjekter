# Prosjekter

Samlerepo for småprosjekter. Én mappe per prosjekt.

- Planlagte jobber kjører med GitHub Actions (`.github/workflows/<prosjekt>.yml`).
- **Tidspunktene styres av klokken**, ikke av GitHubs egen planlegger, som forsinker kjøringer med opptil et døgn. cron-job.org starter `klokke.yml` hver hele og halve time, og `felles/klokke.py` starter jobbene som står i timeplanen for det tidspunktet (norsk tid). Endre tider der. Sjekk en timeplan uten å starte noe: `python3 felles/klokke.py --tid "tir 06:30" --vis`.
- Web publiseres med Vercel fra egen mappe.
- Hemmeligheter ligger i GitHub Secrets, aldri i koden.
- Jobber som lagrer tilstand, committer den tilbake til repoet, så andre prosjekter kan lese den.

| Prosjekt | Kjører | Hva |
|---|---|---|
| `weather-bot` | Daglig 07:00 | Morgensammendrag: vær fra Yr, NOU-er og hytteledighet |
| `nou-podcast` | Når Mac-en finner ny NOU, og daglig 07:30 | KI leser NOU-sammendrag → Podbean. Se `nou-podcast/README.md` |
| `horingsradaren` | Hverdager 07/12/16 (Oslo) | Åpne høringer fra regjeringen, Stortinget og EU. E-post om nye. Se `horingsradaren/README.md` |
| `cabin-checkers` | DNT søn/tir 06:00 og tir 13:00, Lågøya daglig 06:30 | Varsler på e-post når en hytte er ledig. Datoer i `cabin-checkers/config.json` |
| `sporretime-oppsummering` | Onsdager hver halvtime 11–19.30, tar igjen tapte dager | Oppsummering av muntlig spørretime fra Stortingets referat, laget med Claude. Se `sporretime-oppsummering/PLAN.md` |
| `handlingsrom` | Kjøres for hånd | Analyse: nasjonalbudsjettenes anslag på handlingsrommet mot utfallet, 2002–2027. Se `handlingsrom/README.md` |
| `langtidsprogram` | Kjøres for hånd | Overlevering til ny analyse: fra langtidsprogram til perspektivmelding, og hva andre land gjør. Se `langtidsprogram/overlevering.md` |

Test en jobb uten å sende e-post: `cd weather-bot && npm ci && npm run dry-run`, eller trykk "Run workflow" i Actions med `dry_run` avkrysset.

Felles kode ligger i `felles/` (f.eks. `felles/mailjet.js` for e-post).
