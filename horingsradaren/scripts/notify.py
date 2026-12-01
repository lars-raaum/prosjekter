"""Sender e-post om nye høringer (data/new.json) via Mailjet.

Samme oppsett som felles/mailjet.js i prosjekter-repoet: leser
MAILJET_API_KEY, MAILJET_API_SECRET, EMAIL_FROM og EMAIL_TO fra miljøet.
Med DRY_RUN=1 eller --dry-run skrives e-posten til konsollen i stedet.
Mangler nøklene, hoppes varselet over uten at jobben feiler.
"""
import base64
import html
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = {"reg": "Regjeringen", "sto": "Stortinget", "ec": "EU-kommisjonen", "ep": "Europaparlamentet"}
DRY_RUN = os.environ.get("DRY_RUN") == "1" or "--dry-run" in sys.argv


def send_mail(subject, text, html_part=None, from_name="Høringsradaren"):
    if DRY_RUN:
        print(f"\n🧪 DRY RUN – e-post ikke sendt\nEmne: {subject}\n{'-' * 50}\n{text}\n{'-' * 50}")
        return
    env = {k: os.environ.get(k, "").strip() for k in ("MAILJET_API_KEY", "MAILJET_API_SECRET", "EMAIL_FROM", "EMAIL_TO")}
    if not all(env.values()):
        print("E-post er ikke satt opp (mangler MAILJET_API_KEY, MAILJET_API_SECRET, EMAIL_FROM eller EMAIL_TO). Hopper over varsel.")
        return
    msg = {
        "From": {"Email": env["EMAIL_FROM"], "Name": from_name},
        "To": [{"Email": a.strip()} for a in env["EMAIL_TO"].split(",") if a.strip()],
        "Subject": subject,
        "TextPart": text,
    }
    if html_part:
        msg["HTMLPart"] = html_part
    auth = base64.b64encode(f"{env['MAILJET_API_KEY']}:{env['MAILJET_API_SECRET']}".encode()).decode()
    req = urllib.request.Request(
        "https://api.mailjet.com/v3.1/send",
        data=json.dumps({"Messages": [msg]}).encode(),
        headers={"Authorization": f"Basic {auth}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            status, body = r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        status, body = e.code, e.read().decode(errors="replace")
    ok = isinstance(body, dict) and body.get("Messages", [{}])[0].get("Status") == "success"
    if not ok:
        raise RuntimeError(f"Mailjet feilet ({status}): {json.dumps(body, ensure_ascii=False)[:300]}")
    print(f"📧 E-post sendt: {subject}")


def build(new, site):
    e = lambda s: html.escape(str(s or ""))
    parts_html, parts_txt = [], []
    for k, name in SRC.items():
        rows = [x for x in new if x["src"] == k]
        if not rows:
            continue
        parts_html.append(f'<h2 style="font:700 18px sans-serif;margin:24px 0 8px">{name} ({len(rows)})</h2>')
        parts_txt.append(f"\n{name.upper()} ({len(rows)})")
        for x in rows:
            frist = ("Høring " if k == "ep" else "Frist ") + x["frist"] if x.get("frist") else ""
            meta = " · ".join(filter(None, [x.get("type"), x.get("dep"), frist]))
            parts_html.append(
                f'<p style="margin:0 0 14px;font:15px/1.4 sans-serif"><a href="{e(x["url"])}" style="font-weight:600;color:#1f3cff">{e(x["title"])}</a>'
                f'<br><span style="color:#5b6380;font-size:13px">{e(meta)}</span></p>')
            parts_txt.append(f"- {x['title']}\n  {meta}\n  {x['url']}")
    n = len(new)
    subject = f"Høringsradaren: {n} ny{'e' if n != 1 else ''} høring{'er' if n != 1 else ''}"
    footer_txt = f"\n\nSe alle åpne høringer: {site}" if site else ""
    footer_html = f'<p style="font:13px sans-serif;margin-top:24px"><a href="{e(site)}">Se alle åpne høringer</a></p>' if site else ""
    text = "Nye høringer siden forrige sjekk:\n" + "\n".join(parts_txt) + footer_txt
    return subject, text, "<div>" + "".join(parts_html) + footer_html + "</div>"


def main():
    new = json.loads((ROOT / "data" / "new.json").read_text())
    if not new:
        print("Ingen nye høringer, ingen e-post.")
        return
    subject, text, html_part = build(new, os.environ.get("SITE_URL", "").strip())
    send_mail(subject, text, html_part)


if __name__ == "__main__":
    main()
