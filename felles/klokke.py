"""Klokke for alle jobbene i repoet.

GitHubs egen planlegger (on: schedule) forsinker kjøringer med opptil et døgn.
Derfor starter cron-job.org workflowen «klokke» hver hele og halve time, og
dette skriptet starter jobbene som står i PLAN for akkurat det tidspunktet.

Tidene er norsk tid (Europe/Oslo), så sommertid håndteres automatisk.
Endre PLAN for å legge til, flytte eller fjerne jobber.

Bruk:  python3 felles/klokke.py            # starter jobbene for nåværende halvtime
       python3 felles/klokke.py --vis      # viser hva som ville blitt startet, uten å starte
       python3 felles/klokke.py --tid "tir 12:30" --vis
"""
from __future__ import annotations

import subprocess
import sys
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

OSLO = ZoneInfo("Europe/Oslo")
DAGER = ["man", "tir", "ons", "tor", "fre", "lør", "søn"]
ALLE = DAGER
UTENOM_TIR = [d for d in DAGER if d != "tir"]

# (dager, klokkeslett, workflow-fil, inputs)
PLAN = [
    # Hytter: DNT søndag og tirsdag, Lågøya hver dag (tirsdag bare avbestillingsvinduet)
    (["søn", "tir"], "06:00", "cabin-checkers.yml", {"site": "dnt"}),
    (["tir"], "13:00", "cabin-checkers.yml", {"site": "dnt"}),
    (UTENOM_TIR, "06:30", "cabin-checkers.yml", {"site": "lagoya"}),
    (["tir"], "06:30", "cabin-checkers.yml", {"site": "lagoya", "cancellation_window": "true"}),
    (["tir"], "12:30", "cabin-checkers.yml", {"site": "lagoya", "cancellation_window": "true"}),
    # Morgenvarsel etter hyttesjekkene, så det får med ferske resultater
    (ALLE, "07:00", "weather-bot.yml", {"kilde": "klokke"}),
    # NOU-podcast: plukker opp ventende NOU-er (maks én per kjøring)
    (ALLE, "07:30", "nou-podcast.yml", {}),
    # Muntlig spørretime: hver halvtime onsdag ettermiddag (jobben sender bare én gang)
    *[(["ons"], f"{t:02d}:{m:02d}", "sporretime-oppsummering.yml", {})
      for t in range(11, 20) for m in (0, 30)],
]


def halvtime(nå: datetime) -> datetime:
    """Rund av til nærmeste hele eller halve time, så noen minutters forsinkelse ikke gjør noe."""
    nå = nå.replace(second=0, microsecond=0)
    rest = nå.minute % 30
    return nå - timedelta(minutes=rest) if rest < 15 else nå + timedelta(minutes=30 - rest)


def jobber_for(tid: datetime) -> list:
    dag, kl = DAGER[tid.weekday()], tid.strftime("%H:%M")
    return [(wf, inp) for dager, t, wf, inp in PLAN if dag in dager and t == kl]


def main() -> int:
    vis = "--vis" in sys.argv
    if "--tid" in sys.argv:
        dag, kl = sys.argv[sys.argv.index("--tid") + 1].split()
        i_dag = datetime.now(OSLO)
        mål = i_dag + timedelta(days=(DAGER.index(dag) - i_dag.weekday()) % 7)
        h, m = map(int, kl.split(":"))
        tid = mål.replace(hour=h, minute=m, second=0, microsecond=0)
    else:
        tid = halvtime(datetime.now(OSLO))

    jobber = jobber_for(tid)
    print(f"Klokka er {DAGER[tid.weekday()]} {tid:%H:%M} (Oslo). {len(jobber)} jobb(er).")
    feil = 0
    for wf, inp in jobber:
        cmd = ["gh", "workflow", "run", wf, "--ref", "main"]
        for k, v in inp.items():
            cmd += ["-f", f"{k}={v}"]
        print("  →", " ".join(cmd[3:]))
        if not vis:
            r = subprocess.run(cmd, capture_output=True, text=True)
            if r.returncode != 0:
                feil += 1
                print(f"    FEIL: {r.stderr.strip()}", file=sys.stderr)
    return 1 if feil else 0


if __name__ == "__main__":
    sys.exit(main())
