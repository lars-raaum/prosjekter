#!/usr/bin/env python3
"""
Kjører på Mac-en (via launchd, hver time mens maskinen er våken).

regjeringen.no blokkerer skytjenester med Cloudflare, men slipper inn vanlige
hjemmenett. Dette skriptet gjør derfor bare én ting: finner nyeste NOU i RSS-feeden,
laster ned Word-filen og pusher den til nou-podcast/inbox/ i repoet.
GitHub Actions tar det derfra.

Bare Python-standardbiblioteket og git brukes.
"""
import email.utils
import json
import re
import subprocess
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

FEED = "https://www.regjeringen.no/no/rss/Rss/2581966/?documentType=dokumenter/nouer"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
MAX_AGE_DAYS = 7

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent            # nou-podcast/
REPO = PROJECT.parent            # repo-roten
INBOX = PROJECT / "inbox"
STATE = PROJECT / "state.json"


def log(msg):
    print(f"{datetime.now():%Y-%m-%d %H:%M:%S} {msg}", flush=True)


def get(url, binary=False):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "nb-NO,nb;q=0.9"})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
    return data if binary else data.decode("utf-8", errors="replace")


def git(*args):
    return subprocess.run(["git", "-C", str(REPO), *args], check=True, capture_output=True, text=True).stdout


def parse_feed(xml):
    items = []
    for raw in re.findall(r"<item>(.*?)</item>", xml, re.S):
        title = re.search(r"<title>(.*?)</title>", raw, re.S)
        link = re.search(r"<link>(.*?)</link>", raw, re.S)
        date = re.search(r"<pubDate>(.*?)</pubDate>", raw, re.S)
        desc = re.search(r"<description>(.*?)</description>", raw, re.S)
        if not (title and link and date):
            continue
        url = link.group(1).replace("&amp;", "&").split("?")[0]
        m = re.search(r"/(nou-\d{4}-\d+)/", url)
        if not m:
            continue
        items.append({
            "id": m.group(1),
            "title": title.group(1).strip(),
            "link": url,
            "pubDate": email.utils.parsedate_to_datetime(date.group(1)).isoformat(),
            "description": (desc.group(1).strip() if desc else ""),
        })
    return sorted(items, key=lambda i: i["pubDate"], reverse=True)


def find_docx(page_html, page_url):
    links = re.findall(r'href="([^"]+?\.docx)"', page_html, re.I)
    if not links:
        return None
    href = links[0].replace("&amp;", "&")
    return href if href.startswith("http") else "https://www.regjeringen.no" + href


def main():
    git("pull", "--rebase", "--quiet")
    state = json.loads(STATE.read_text()) if STATE.exists() else {"processed": {}}
    known = set(state.get("processed", {})) | {p.stem for p in INBOX.glob("*.json")}

    now = datetime.now(timezone.utc)
    for item in parse_feed(get(FEED)):
        age = (now - datetime.fromisoformat(item["pubDate"])).days
        if age > MAX_AGE_DAYS:
            break
        if item["id"] in known:
            continue

        log(f"Ny NOU: {item['title']}")
        INBOX.mkdir(exist_ok=True)
        try:
            docx_url = find_docx(get(item["link"]), item["link"])
            if not docx_url:
                raise RuntimeError("fant ingen Word-lenke på siden")
            data = get(docx_url, binary=True)
            if not data.startswith(b"PK"):
                raise RuntimeError("nedlastingen var ikke en Word-fil (Cloudflare?)")
            (INBOX / f"{item['id']}.docx").write_bytes(data)
            item["docxUrl"] = docx_url
            log(f"Lastet ned {len(data) // 1024} kB")
        except Exception as e:  # noqa: BLE001 – meldes videre til Actions, som sender e-post
            item["error"] = str(e)
            log(f"Feil: {e}")

        (INBOX / f"{item['id']}.json").write_text(json.dumps(item, ensure_ascii=False, indent=2) + "\n")
        git("add", str(INBOX))
        git("commit", "--quiet", "-m", f"nou-podcast: {item['title']}")
        git("push", "--quiet")
        log("Pushet til GitHub")
        return  # én per kjøring – resten tas neste time

    log("Ingen nye NOU-er.")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # noqa: BLE001
        log(f"Feilet: {e}")
        sys.exit(1)
