# Prosjekter

Samlerepo for småprosjekter. Én mappe per prosjekt.

- Planlagte jobber kjører med GitHub Actions (`.github/workflows/<prosjekt>.yml`).
- Web publiseres med Vercel fra egen mappe.
- Hemmeligheter ligger i GitHub Secrets, aldri i koden.
- Jobber som lagrer tilstand, committer den tilbake til repoet, så andre prosjekter kan lese den.

| Prosjekt | Kjører | Hva |
|---|---|---|
| `weather-bot` | Daglig 05:00 UTC | Morgensammendrag: vær fra Yr, NOU-er og hytteledighet |

Test en jobb uten å sende e-post: `cd weather-bot && npm ci && npm run dry-run`, eller trykk "Run workflow" i Actions med `dry_run` avkrysset.
