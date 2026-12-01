"""Kravis Center for the Performing Arts (West Palm Beach) läses in för hand: kravis.org stänger ute automatiska
hämtningar (403, bot-skydd). Skyddet kringgås inte.

Öppna seriesidan i webbläsaren och spara den (Spara sida som, hela sidan) i Hämtade filer:
  https://www.kravis.org/performance-calendar/classicalconcerts/
      -> "Classical Concert Series _ Kravis Center for the Performing Arts.html"
Fler seriesidor (t.ex. jazz) kan sparas och läsas in samtidigt.
Kör sedan:  python3 scraper/manual/kravis_from_html.py ~/Downloads/*Kravis\\ Center\\ for\\ the\\ Performing\\ Arts.html
Skriver scraper/manual/kravis-center.json, som hämtningen läser (fetch_manual). Konserter som redan finns i filen
behålls om de inte finns på de nya sidorna, och de som passerat faller bort.

Varje konsert är en div.performance-listing med rubrik (förkortad på sidan; hela står i bildens alt-text), sal,
datum och tid ("January 11, 2027 - 7:30PM"), konsertsidan och biljettlänken.
"""
from __future__ import annotations

import json
import re
import sys
from datetime import date, datetime
from pathlib import Path

from bs4 import BeautifulSoup

OUT = Path(__file__).resolve().parent / "kravis-center.json"
HALL = "Alexander W. Dreyfoos Concert Hall"
_SMALL = {"of", "in", "and", "the", "with", "a", "an", "at", "for", "to", "on", "de", "la", "del"}
_KEEP = {"ST", "NSO", "II", "III", "IV", "BBC", "USA", "UK"}


def clean(s: str) -> str:
    return re.sub(r"\s+", " ", s or "").strip()


def title_case(s: str) -> str:
    """"ACADEMY OF ST MARTIN IN THE FIELDS" -> "Academy of St Martin in the Fields" (bara rubriker i versaler)."""
    if s != s.upper():
        return s
    words = s.split(" ")
    out = []
    for i, w in enumerate(words):
        if w in _KEEP:
            out.append(w if w != "ST" else "St")
        elif i and w.lower() in _SMALL:
            out.append(w.lower())
        else:
            out.append("-".join(p[:1] + p[1:].lower() for p in w.split("-")))
    return " ".join(out)


def parse(html: str) -> list[dict]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for perf in soup.select("div.performance-listing"):
        a = perf.select_one("h2 a[href]")
        img = perf.select_one("img[alt]")
        if not a:
            continue
        title = clean(img["alt"]) if img and clean(img["alt"]) else clean(a.get_text(" "))
        ps = [clean(p.get_text(" ")) for p in perf.select(".vc_col-md-6 p")]
        when = next((p for p in ps if re.search(r"\d{4}", p)), "")
        m = re.search(r"([A-Z][a-z]+ \d{1,2}, \d{4})(?:.*?(\d{1,2}:\d\d\s*[AP]M))?", when)
        if not m:
            continue
        d = datetime.strptime(m.group(1), "%B %d, %Y").date().isoformat()
        tm = ""
        if m.group(2):
            t = datetime.strptime(m.group(2).replace(" ", ""), "%I:%M%p")
            tm = t.strftime("%H:%M")
        venue = next((p for p in ps if p and p != when), "")
        buy = perf.select_one("a.buy-tickets[href]")
        out.append({
            "title": title_case(title), "date": d, "time": tm, "genre": "",
            "venue": "" if venue == HALL else venue, "url": a["href"],
            "ticketUrl": buy["href"] if buy else "", "note": "",
        })
    return out


def main(paths: list[str]) -> None:
    today = date.today().isoformat()
    rows: dict[tuple, dict] = {}
    if OUT.exists():
        for r in json.loads(OUT.read_text(encoding="utf-8")):
            if r["date"] >= today:
                rows[(r["url"], r["date"], r["time"])] = r
    n = 0
    for p in paths:
        for r in parse(Path(p).read_text(encoding="utf-8", errors="replace")):
            if r["date"] >= today:
                rows[(r["url"], r["date"], r["time"])] = r
                n += 1
    data = sorted(rows.values(), key=lambda r: (r["date"], r["time"], r["title"]))
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{n} konserter lästa ur {len(paths)} sidor; {len(data)} kommande i {OUT}")


if __name__ == "__main__":
    main(sys.argv[1:])
