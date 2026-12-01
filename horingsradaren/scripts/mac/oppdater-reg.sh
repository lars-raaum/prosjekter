#!/bin/bash
# Henter regjeringen.no fra Macen og pusher horingsradaren/data/reg.json.
# Kjøres av launchd (no.prosjekter.horingsradaren) kl. 06:45, 11:45 og 15:45
# på hverdager, rett før GitHub-jobben kl. 07, 12 og 16.
# regjeringen.no blokkerer GitHubs servere, derfor gjøres dette lokalt.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../../.." && pwd)"
cd "$REPO"
echo "=== $(date '+%Y-%m-%d %H:%M') ==="
git pull --rebase -q
/usr/bin/python3 horingsradaren/scripts/fetch_reg_local.py
git add horingsradaren/data/reg.json
if git diff --cached --quiet; then
  echo "Ingen endring i data/reg.json"
else
  git commit -q -m "horingsradaren: regjeringen.no fra Macen $(date '+%F %H:%M')"
  git push -q
  echo "Pushet data/reg.json"
fi
