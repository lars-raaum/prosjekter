"""Sender e-post via Mailjet Send API v3.1 (HTML og ren tekst)."""
from __future__ import annotations

import os
import re
from email.utils import parseaddr
from typing import List

import markdown as md_lib
import requests

MAILJET_URL = "https://api.mailjet.com/v3.1/send"

STIL = {
    "blockquote": "margin:12px 0;padding:10px 14px;background:#f3f6fa;border-left:4px solid #3b6ea5;color:#1d2b3a;",
    "h2": "margin:28px 0 8px;font-size:18px;border-top:1px solid #ddd;padding-top:16px;",
    "h3": "margin:20px 0 8px;font-size:16px;",
    "a": "color:#3b6ea5;",
}


def _adresser(verdi: str) -> List[dict]:
    ut = []
    for del_ in re.split(r"[,;]", verdi):
        navn, epost = parseaddr(del_.strip())
        if epost:
            ut.append({"Email": epost, **({"Name": navn} if navn else {})})
    return ut


def til_html(markdown_tekst: str) -> str:
    """Markdown → HTML med inline-stil (mange e-postklienter ignorerer <style>)."""
    html = md_lib.markdown(markdown_tekst, extensions=["sane_lists"])
    for tag, stil in STIL.items():
        html = re.sub(rf"<{tag}(?=[\s>])", f'<{tag} style="{stil}"', html)
    return (
        '<!DOCTYPE html>\n<html lang="no">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n</head>\n<body>\n'
        '<div style="font-family:-apple-system,Segoe UI,Helvetica,Arial,sans-serif;'
        'font-size:15px;line-height:1.5;max-width:720px;color:#222;">' + html + "</div>\n"
        "</body>\n</html>\n"
    )


def send(emne: str, markdown_tekst: str) -> dict:
    fra = _adresser(os.environ["EMAIL_FROM"])
    til = _adresser(os.environ["EMAIL_TO"])
    if not fra or not til:
        raise ValueError("EMAIL_FROM eller EMAIL_TO mangler en gyldig adresse")
    melding = {
        "From": {**{"Name": "Spørretimen"}, **fra[0]},
        "To": til,
        "Subject": emne,
        "TextPart": markdown_tekst,
        "HTMLPart": til_html(markdown_tekst),
    }
    r = requests.post(
        MAILJET_URL,
        json={"Messages": [melding]},
        auth=(os.environ["MAILJET_API_KEY"], os.environ["MAILJET_API_SECRET"]),
        timeout=30,
    )
    if r.status_code >= 300:
        raise RuntimeError(f"Mailjet svarte {r.status_code}: {r.text[:500]}")
    data = r.json()
    status = data["Messages"][0].get("Status")
    if status != "success":
        raise RuntimeError(f"Mailjet: {data}")
    return data
