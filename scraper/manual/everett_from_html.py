"""Everett Philharmonic läses in för hand: biljettsidan (patron.everettphil.org/ticketing/everettphil/catalog/events)
visar en reCAPTCHA-kontroll för automatiska hämtningar. Kontrollen kringgås inte.

Öppna evenemangslistan i webbläsaren och spara den (Spara sida som, hela sidan) i Hämtade filer:
  https://patron.everettphil.org/ticketing/everettphil/catalog/events  -> "Everett Philharmonic Orchestra.html"
Kör sedan:  python3 scraper/manual/everett_from_html.py ~/Downloads/Everett\\ Philharmonic\\ Orchestra.html
Skriver scraper/manual/everett-philharmonic.json, som hämtningen läser (fetch_manual). Konserter som redan finns i filen
behålls om de inte finns på den nya sidan, och de som passerat faller bort.

Varje evenemang är ett kort (div.custom-org-event-card) med titel (.custom-org-catalog-concert-title) och en rad per
föreställning: datum och tid (.custom-org-catalog-concert-date, "Sunday, Feb 21 2027 at 3:00 PM") och sal
(.custom-org-catalog-concert-venue). Insamlingsfester (gala, "Dance the Night Away") tas inte med.
"""
from __future__ import annotations

import json
import re
import sys
from datetime import date, datetime
from pathlib import Path

from bs4 import BeautifulSoup

OUT = Path(__file__).resolve().parent / "everett-philharmonic.json"
URL = "https://patron.everettphil.org/ticketing/everettphil/catalog/events"
_WHEN = re.compile(r"([A-Z][a-z]{2})[a-z]*\.?\s+(\d{1,2}),?\s+(\d{4})(?:\s+at\s+(\d{1,2}):(\d\d)\s*([AP])M)?", re.I)
_SKIP = re.compile(r"\bgala\b|dance the night away|auction|fundrais", re.I)


def clean(s: str) -> str:
    return re.sub(r"[\s﻿\xa0]+", " ", s or "").strip()


def parse(html: str, today: str) -> list[dict]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for card in soup.select("div.custom-org-event-card"):
        h = card.select_one(".custom-org-catalog-concert-title")
        if not h:
            continue
        title = clean(h.get_text(" "))
        if _SKIP.search(title):
            continue
        venues = [clean(v.get_text(" ")) for v in card.select(".custom-org-catalog-concert-venue")]
        a = card.select_one("a[href]")
        for i, dt in enumerate(card.select(".custom-org-catalog-concert-date")):
            m = _WHEN.search(clean(dt.get_text(" ")))
            if not m:
                continue
            d = datetime.strptime(f"{m.group(1)} {m.group(2)} {m.group(3)}", "%b %d %Y").date().isoformat()
            if d < today:
                continue
            tm = (f"{int(m.group(4)) % 12 + (12 if m.group(6).upper() == 'P' else 0):02d}:{m.group(5)}"
                  if m.group(4) else "")
            genre = ("Kör & vokal" if re.search(r"messiah|requiem|chor", title, re.I) else
                     "Barn & familj" if re.search(r"family|kids", title, re.I) else "Orkester")
            out.append({"title": title, "date": d, "time": tm, "genre": genre,
                        "venue": venues[i] if i < len(venues) else "", "url": URL,
                        "ticketUrl": a["href"] if a and a["href"].startswith("http") else URL, "note": ""})
    return out


def main(paths: list[str]) -> None:
    today = date.today().isoformat()
    rows: dict[tuple, dict] = {}
    if OUT.exists():
        for r in json.loads(OUT.read_text(encoding="utf-8")):
            if r["date"] >= today:
                rows[(r["title"], r["date"], r["time"])] = r
    n = 0
    for p in paths:
        for r in parse(Path(p).read_text(encoding="utf-8", errors="replace"), today):
            rows[(r["title"], r["date"], r["time"])] = r
            n += 1
    data = sorted(rows.values(), key=lambda r: (r["date"], r["time"], r["title"]))
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{n} föreställningar lästa ur {len(paths)} sidor; {len(data)} kommande i {OUT}")


if __name__ == "__main__":
    main(sys.argv[1:])
