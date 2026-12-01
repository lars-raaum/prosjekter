# Høringsradaren

Oversikt over åpne høringer fra regjeringen.no, Stortinget, EU-kommisjonen
(«Have your say») og Europaparlamentets komitéhøringer. Siden oppdateres
automatisk kl. 07, 12 og 16 på hverdager. Når det dukker opp nye
høringer, sendes det en e-post.

## Slik virker det

| Fil | Hva den gjør |
|---|---|
| `scripts/fetch.py` | Henter alle kildene, finner nye høringer og bygger `docs/index.html` |
| `scripts/notify.py` | Sender e-post om nye høringer via Mailjet |
| `template.html` | Utseendet på siden (data settes inn av `fetch.py`) |
| `../.github/workflows/horingsradaren.yml` | Kjører de to skriptene på GitHub tre ganger daglig |
| `scripts/fetch_reg_local.py`, `scripts/mac/` | Henter regjeringen.no fra Macen |
| `data/` | Siste data og liste over høringer som er sett før |

Hvis en kilde ikke svarer, vises dataene fra forrige vellykkede henting,
og nederst på siden står det hvilken kilde som feilet. Første gang en
kilde gir data, sendes det ikke e-post, slik at du ikke får en lang liste
med høringer som allerede var åpne.

## Oppsett

Alt ligger i prosjekter-repoet, så Mailjet-nøklene (`MAILJET_API_KEY`,
`MAILJET_API_SECRET`, `EMAIL_FROM`, `EMAIL_TO`) i GitHub Secrets brukes
direkte. Jobben ligger i `.github/workflows/horingsradaren.yml`.
Test uten å sende e-post: «Run workflow» med `dry_run` avkrysset.

Under Settings → Secrets and variables → Actions → **Variables** kan du
legge inn `HORINGSRADAREN_URL` med adressen til siden, så får e-posten en
lenke dit.

### Publisere siden (Vercel)
Nytt Vercel-prosjekt fra prosjekter-repoet:
- Root Directory: `horingsradaren`
- Framework Preset: **Other**, ingen byggekommando
- Output Directory: `docs`
- Ignored Build Step: `git diff --quiet HEAD^ HEAD -- .` (bygger bare når denne mappen endres)

Siden er statisk HTML. Vercel trenger ingen nøkler: e-posten sendes fra
GitHub Actions, ikke fra siden.

### regjeringen.no fra Macen
regjeringen.no blokkerer GitHubs servere. Derfor henter Macen den kilden
og pusher `data/reg.json` rett før hver GitHub-kjøring. GitHub-jobben bruker
filen hvis den er under 30 timer gammel.

```bash
bash horingsradaren/scripts/mac/installer-mac.sh          # installer
bash horingsradaren/scripts/mac/installer-mac.sh --fjern  # fjern
```

Logg: `~/Library/Logs/horingsradaren.log`.

## Kjøre lokalt

```bash
python3 scripts/fetch.py
```

Europaparlamentet krever Playwright (`pip install playwright` og
`python -m playwright install chromium`). Uten Playwright hoppes den kilden over.

## Merknader
- Klokkeslettene gjelder norsk vintertid. Om sommeren kjører jobben en time
  senere (08, 13 og 17), fordi GitHub bruker UTC.
- Planlagte kjøringer på GitHub kan bli forsinket med noen minutter.
- Regjeringen.no har ikke noe API. Skriptet leser høringslisten på nettsiden
  og må kanskje justeres hvis regjeringen.no endrer utformingen.
