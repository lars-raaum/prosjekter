"""Henter høringer fra regjeringen.no og lagrer dem i data/reg.json.

Kjøres på Macen (se scripts/mac/), fordi regjeringen.no blokkerer
GitHubs servere. GitHub-jobben leser filen når direkte henting feiler.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetch  # noqa: E402

items = fetch.fetch_reg_live()
if not items:
    sys.exit("Fant ingen åpne høringer på regjeringen.no. Lagrer ikke, for sikkerhets skyld.")
out = {"generated": fetch.NOW.isoformat(timespec="minutes"), "items": items}
fetch.DATA.mkdir(exist_ok=True)
fetch.REG_FILE.write_text(json.dumps(out, ensure_ascii=False, indent=1))
print(f"Lagret {len(items)} høringer fra regjeringen.no i data/reg.json")
