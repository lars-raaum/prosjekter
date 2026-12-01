# Prosjekter

Samlerepo for småprosjekter. Én mappe per prosjekt.

- Planlagte jobber kjører med GitHub Actions (`.github/workflows/<prosjekt>.yml`).
- Web publiseres med Vercel fra egen mappe.
- Hemmeligheter ligger i GitHub Secrets, aldri i koden.
- Jobber som lagrer tilstand, committer den tilbake til repoet, så andre prosjekter kan lese den.

| Prosjekt | Kjører | Hva |
|---|---|---|
| `weather-bot` | Daglig 05:00 UTC | Morgensammendrag: vær fra Yr, NOU-er og hytteledighet |
| `nou-podcast` | Når Mac-en finner ny NOU | KI leser NOU-sammendrag → Podbean. Se `nou-podcast/README.md` |
| `horingsradaren` | Hverdager 07/12/16 (Oslo) | Åpne høringer fra regjeringen, Stortinget og EU. E-post om nye. Se `horingsradaren/README.md` |
| `cabin-checkers` | Lågøya daglig, DNT søn/tir | Varsler på e-post når en hytte er ledig. Datoer i `cabin-checkers/config.json` |
| `sporretime-oppsummering` | Onsdager hvert 10. min 09–17 UTC | Oppsummering av muntlig spørretime fra Stortingets referat, laget med Claude. Se `sporretime-oppsummering/PLAN.md` |

Test en jobb uten å sende e-post: `cd weather-bot && npm ci && npm run dry-run`, eller trykk "Run workflow" i Actions med `dry_run` avkrysset.

Felles kode ligger i `felles/` (f.eks. `felles/mailjet.js` for e-post).
