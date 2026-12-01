"""Henter åpne høringer fra regjeringen.no, Stortinget, EU-kommisjonen og
Europaparlamentet, finner nye siden forrige kjøring og bygger docs/index.html.

Kjøres av GitHub Actions. Ingen eksterne avhengigheter, unntatt Playwright
for Europaparlamentet (valgfritt: mangler den, beholdes forrige EP-data).
"""
import datetime as dt
import html
import json
import re
import sys
import urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OSLO = ZoneInfo("Europe/Oslo")
NOW = dt.datetime.now(OSLO)
TODAY = NOW.date()
UA = "Horingsradaren/1.0 (+https://github.com)"
STATUS = {}  # kilde -> "ok" / feilmelding
STATUS_NOTE = {}  # kilde -> ekstra info, f.eks. at data kom fra Macen


def get(url, accept="text/html"):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read().decode("utf-8")


def ddmmyyyy(d):
    return d.strftime("%d.%m.%Y")


# ---------- Regjeringen ----------
class RegPages:
    """Henter høringslistesider. Prøver vanlig HTTP først; avviser
    regjeringen.no forespørselen (f.eks. 403 fra GitHubs servere), brukes
    en hodeløs nettleser for resten av kjøringen."""

    def __init__(self):
        self.pw = self.browser = self.page = None

    def get(self, url):
        if self.page is None:
            try:
                return get(url)
            except Exception as e:
                print(f"reg: vanlig henting feilet ({e}), bytter til nettleser", file=sys.stderr)
                from playwright.sync_api import sync_playwright
                self.pw = sync_playwright().start()
                self.browser = self.pw.chromium.launch()
                self.page = self.browser.new_page()
        resp = self.page.goto(url, wait_until="domcontentloaded", timeout=60000)
        if resp is not None and resp.status >= 400:
            raise RuntimeError(f"regjeringen.no svarte {resp.status} også i nettleser")
        return self.page.content()

    def close(self):
        if self.browser:
            self.browser.close()
        if self.pw:
            self.pw.stop()


def fetch_reg_live():
    pages = RegPages()
    try:
        return _fetch_reg(pages)
    finally:
        pages.close()


REG_FILE = DATA / "reg.json"   # skrives av Macen (scripts/fetch_reg_local.py)
REG_MAX_AGE_H = 30


def fetch_reg():
    """Regjeringen.no blokkerer GitHubs servere. Derfor henter en jobb på
    Macen dataene og legger dem i data/reg.json. Vi prøver likevel direkte
    først, og bruker filen fra Macen hvis det feiler og filen er fersk."""
    try:
        return fetch_reg_live()
    except Exception as live_err:
        if not REG_FILE.exists():
            raise
        d = json.loads(REG_FILE.read_text())
        made = dt.datetime.fromisoformat(d["generated"])
        age_h = (NOW - made).total_seconds() / 3600
        if age_h > REG_MAX_AGE_H:
            raise RuntimeError(f"direkte henting feilet ({live_err}) og data/reg.json er {age_h:.0f} timer gammel")
        print(f"reg: bruker data/reg.json fra Macen ({age_h:.1f} t gammel)", file=sys.stderr)
        STATUS_NOTE["reg"] = {"via": "mac", "updated": d["generated"]}
        return d["items"]


def _fetch_reg(pages):
    out, empty_pages = [], 0
    for page in range(1, 31):
        h = pages.get(f"https://www.regjeringen.no/no/dokument/hoyringar/id1763/?sortby=1&page={page}")
        items = re.findall(r'<li class="listItem">(.*?)</li>', h, re.S)
        if not items:
            break
        found = 0
        for li in items:
            def g(p):
                m = re.search(p, li, re.S)
                return html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip() if m else ""
            if "På høring" not in html.unescape(li):
                continue
            a = re.search(r'<a href="([^"]+)"[^>]*>\s*(.*?)\s*</a>', li, re.S)
            if not a:
                continue
            found += 1
            href = a.group(1)
            rid = re.search(r"/id(\d+)/", href)
            out.append(dict(
                id="reg-" + (rid.group(1) if rid else href),
                src="reg", type="Høring",
                title=html.unescape(a.group(2).strip()),
                url="https://www.regjeringen.no" + href,
                dep=g(r'class="department">(.*?)</span>'),
                desc=g(r'class="excerpts">(.*?)</p>'),
                frist=g(r"Høringsfrist: ([\d.]+)"),
            ))
        # Listen er sortert på publiseringsdato. Lange høringer kan være
        # publisert lenge før, så vi stopper først etter tre tomme sider.
        empty_pages = empty_pages + 1 if found == 0 else 0
        if empty_pages >= 3:
            break
    return out


# ---------- Stortinget ----------
def ms_date(s):
    m = re.search(r"\((-?\d+)", s or "")
    if not m or int(m.group(1)) < 0:
        return None
    return dt.datetime.fromtimestamp(int(m.group(1)) / 1000, OSLO).date()


def fetch_sto():
    y = TODAY.year
    cur = f"{y}-{y+1}" if TODAY.month >= 10 else f"{y-1}-{y}"
    a, b = map(int, cur.split("-"))
    out, seen = [], set()
    for ses in (cur, f"{a-1}-{b-1}"):
        d = json.loads(get(f"https://data.stortinget.no/eksport/horinger?sesjonid={ses}&format=json", "application/json"))
        for h in d.get("horinger_liste", []):
            if h.get("horing_status") == "Avholdt" or h["id"] in seen:
                continue
            seen.add(h["id"])
            s = (h.get("horing_sak_info_liste") or [{}])[0]
            tider = [dict(sted=t["sted"], tid=ddmmyyyy(ms_date(t["tidspunkt"])))
                     for t in h.get("horingstidspunkt_liste", []) if ms_date(t["tidspunkt"])]
            frist = ms_date(h.get("innspillsfrist"))
            muntlig = any(t["sted"] != "skriftlig" for t in tider)
            out.append(dict(
                id=f"sto-{h['id']}", src="sto",
                type="Muntlig høring" if muntlig else "Skriftlig høring",
                title=s.get("sak_tittel", ""), ref=s.get("sak_henvisning", ""),
                url=f"https://www.stortinget.no/no/Saker-og-publikasjoner/Saker/Sak/?p={s.get('sak_id', '')}",
                dep=h["komite"]["navn"], frist=ddmmyyyy(frist) if frist else "",
                skriftlig=h.get("skriftlig", False), tider=tider,
            ))
    return out


# ---------- EU-kommisjonen ----------
EC_STAGE = {
    "PLANNING_WORKFLOW": "Innspill til initiativ",
    "OPC_LAUNCHED": "Offentlig konsultasjon",
    "ISC_WORKFLOW": "Utkast til rettsakt",
    "ADOPTION_WORKFLOW": "Kommisjonens forslag",
}


def fetch_ec():
    out, page = [], 0
    while True:
        d = json.loads(get(
            "https://ec.europa.eu/info/law/better-regulation/brpapi/searchInitiatives"
            f"?page={page}&size=100&feedbackStatus=OPEN&language=EN", "application/json"))
        pg = d["initiativeResultDtoPage"]
        for x in pg["content"]:
            cur = [s for s in x["currentStatuses"] if s.get("isCurrent") and s.get("receivingFeedbackStatus") == "OPEN"]
            if not cur:
                continue
            s = cur[0]
            y, m, dd = s["feedbackEndDate"][:10].split("/")
            iid = int(x["id"])
            out.append(dict(
                id=f"ec-{iid}", src="ec", type=EC_STAGE.get(s["frontEndStage"], "Tilbakemelding"),
                title=x["shortTitle"], ref=x.get("reference", ""),
                url=f"https://ec.europa.eu/info/law/better-regulation/have-your-say/initiatives/{iid}_en",
                dep=", ".join(t["label"] for t in x.get("topics") or []) or "EU-kommisjonen",
                frist=f"{dd}.{m}.{y}",
            ))
        page += 1
        if page >= pg.get("totalPages", 1):
            break
    return out


# ---------- Europaparlamentet ----------
EP_JS = """() => [...document.querySelectorAll('.es_product[data-product-reference]')].map(p => {
  const a = p.querySelector('a[href*="product-details"]');
  return {ref: p.dataset.productReference, url: a ? a.href : '',
          name: (p.querySelector('[itemprop=name]') || {}).textContent || '',
          text: p.innerText};
})"""


def fetch_ep():
    from playwright.sync_api import sync_playwright  # noqa: import inni funksjonen er bevisst
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page()
        pg.goto("https://www.europarl.europa.eu/committees/en/events/events-hearings", wait_until="domcontentloaded", timeout=60000)
        pg.wait_for_selector(".es_product", timeout=30000)
        rows = pg.evaluate(EP_JS)
        b.close()
    out = []
    for r in rows:
        m = re.search(r"(\d\d)-(\d\d)-(\d{4})\s+(\d\d:\d\d)", r["text"])
        if not m or not r["url"].startswith("https://"):
            continue
        d = dt.date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
        if d < TODAY:
            continue
        lines = [l.strip() for l in r["text"].splitlines() if l.strip()]
        codes_line = next((l for l in lines if re.fullmatch(r"(Hearings\s+)?([A-Z]{4}\s*)+", l)), "")
        codes = codes_line.replace("Hearings", "").strip()
        name = r["name"].strip() or lines[1]
        # Beskrivelsen er linjen etter komitékodene (den kan godt nevne tittelen)
        after = lines[lines.index(codes_line) + 1:] if codes_line in lines else lines[2:]
        desc = next((l for l in after if len(l) > 40 and l != name), "")
        out.append(dict(
            id=f"ep-{r['ref']}", src="ep", type="Komitéhøring", title=name, url=r["url"],
            dep=("Komité " + codes) if codes else "Europaparlamentet", desc=desc,
            frist=ddmmyyyy(d), tider=[dict(sted="Brussel", tid=f"{ddmmyyyy(d)} kl. {m.group(4)}")],
        ))
    return out


def parse_d(s):
    m = re.fullmatch(r"(\d\d)\.(\d\d)\.(\d{4})", s or "")
    return dt.date(int(m.group(3)), int(m.group(2)), int(m.group(1))) if m and m.group(3) != "0001" else None


def main():
    prev_path = DATA / "horinger.json"
    prev = json.loads(prev_path.read_text()) if prev_path.exists() else {"items": [], "status": {}}
    seen_path = DATA / "seen.json"
    first_run = not seen_path.exists()
    seen = json.loads(seen_path.read_text()) if seen_path.exists() else {}

    items = []
    for src, fn in (("reg", fetch_reg), ("sto", fetch_sto), ("ec", fetch_ec), ("ep", fetch_ep)):
        try:
            got = fn()
            items += got
            STATUS[src] = {"ok": True, "updated": NOW.isoformat(timespec="minutes"), "count": len(got)}
            STATUS[src].update(STATUS_NOTE.get(src, {}))
            print(f"{src}: {len(got)}")
        except Exception as e:  # én kilde som feiler skal ikke stoppe de andre
            old = [x for x in prev["items"] if x["src"] == src]
            items += old
            last = prev.get("status", {}).get(src, {}).get("updated")
            STATUS[src] = {"ok": False, "updated": last, "error": f"{type(e).__name__}: {e}"[:200]}
            print(f"{src}: FEIL, beholder {len(old)} fra forrige kjøring ({e})", file=sys.stderr)

    # Fjern utløpte, og merk når hver høring ble sett første gang.
    # Første gang en kilde gir data, regnes ingenting som nytt ("start"),
    # så det ikke kommer en e-post med alt som allerede var åpent.
    items = [x for x in items if (parse_d(x.get("frist")) or TODAY) >= TODAY]
    known_src = {k.split("-")[0] for k in seen}
    new = []
    for x in items:
        if x["id"] not in seen:
            quiet = first_run or x["src"] not in known_src
            seen[x["id"]] = "start" if quiet else TODAY.isoformat()
            if not quiet:
                new.append(x)
        x["firstSeen"] = seen[x["id"]]

    DATA.mkdir(exist_ok=True)
    prev_path.write_text(json.dumps({"generated": NOW.isoformat(timespec="minutes"), "status": STATUS, "items": items}, ensure_ascii=False, indent=1))
    seen_path.write_text(json.dumps(seen, ensure_ascii=False, indent=0, sort_keys=True))
    (DATA / "new.json").write_text(json.dumps(new, ensure_ascii=False, indent=1))

    (ROOT / "docs").mkdir(exist_ok=True)
    tpl = (ROOT / "template.html").read_text()
    payload = json.dumps({"generated": NOW.isoformat(timespec="minutes"), "status": STATUS, "items": items}, ensure_ascii=False).replace("<", "\\u003c")
    (ROOT / "docs" / "index.html").write_text(tpl.replace("/*__DATA__*/null", payload))
    print(f"Totalt {len(items)} åpne, {len(new)} nye" + (" (første kjøring: ingen varsel)" if first_run else ""))


if __name__ == "__main__":
    main()
