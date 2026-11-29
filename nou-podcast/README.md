# KI leser NOU-sammendrag

Så snart en ny NOU publiseres, leses sammendraget opp med ElevenLabs og publiseres på Podbean.

```
Mac (hver time, launchd)                      GitHub Actions (starter av pushen)
  RSS → ny NOU? → last ned Word-fil      →      Claude finner sammendragskapitlet
  → push til nou-podcast/inbox/                 → ElevenLabs → Podbean → e-post
```

**Hvorfor Mac-en?** regjeringen.no ligger bak Cloudflare, som blokkerer skytjenester
(også GitHub Actions). RSS-feeden er unntatt, men ikke dokumentene. Fra et vanlig
hjemmenett går det fint.

## Sperrer
- Maks én episode per kjøring, alltid den nyeste. Ventende tas i neste kjøring (daglig 06:30 UTC).
- NOU-er eldre enn 7 dager hoppes over (e-post).
- Tak: 80 000 tegn per episode, 200 000 tegn per måned (ca. $3,20 / $8 med Flash).
- Er Claude usikker på hvilket kapittel som er sammendraget, stopper den og sender e-post.
- `state.json` holder oversikt. NOU-ene som fantes da prosjektet startet er merket `seeded`.

Alle sperrene kan overstyres ved å kjøre workflowen for hånd med `force`.

## Installere på Mac
```bash
git clone git@github.com:lars-raaum/prosjekter.git ~/prosjekter
bash ~/prosjekter/nou-podcast/local/installer-mac.sh
```
Logg: `~/Library/Logs/nou-podcast.log`. Fjern med `--fjern`.

## Secrets (GitHub → Settings → Secrets → Actions)
`ANTHROPIC_API_KEY`, `ELEVENLABS_API_KEY`, `ELEVENLABS_VOICE_ID`, `PODBEAN_CLIENT_ID`,
`PODBEAN_CLIENT_SECRET`, pluss de felles `MAILJET_*` og `EMAIL_*`.

## Lese inn en NOU for hånd
Legg `<id>.docx` og `<id>.json` (se git-historikken for formatet) i `inbox/`, fjern
oppføringen fra `state.json` og push. Test først med «Run workflow» og `dry_run`.
