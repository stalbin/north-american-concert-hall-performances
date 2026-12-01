"""Lincoln's Symphony Orchestra (Lied Center for Performing Arts, Lincoln NE) läses in för hand: lincolnsymphony.com
svarar inte på automatiska hämtningar härifrån.

Öppna sidan i webbläsaren och spara den (Spara sida som, hela sidan) i Hämtade filer:
  https://lincolnsymphony.com/events-and-single-tickets/  -> "Events and Single Tickets _ Lincoln's Symphony Orchestra.html"
Kör sedan:
  python3 scraper/manual/lincoln_from_html.py ~/Downloads/"Events and Single Tickets _ Lincoln's Symphony Orchestra.html"
Skriver scraper/manual/lincoln-symphony.json, som hämtningen läser (fetch_manual). Konserter som redan finns i filen
behålls om de inte finns på den nya sidan, och de som passerat faller bort.

Sidan listar titel, en eller flera datumrader och salen. Datumraderna ser olika ut:
  "Sunday, December 6, 2026, 2:00PM & 6:00PM"            (två föreställningar)
  "Friday, April 30 & Saturday, May 1, 2027, 7:30PM"      (två dagar, samma tid)
  "Saturday, February 27, 11:00am, 2:00pm, & 3:30pm"      (utan årtal: närmaste kommande)
"""
from __future__ import annotations

import json
import re
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

from bs4 import BeautifulSoup

OUT = Path(__file__).resolve().parent / "lincoln-symphony.json"
URL = "https://lincolnsymphony.com/events-and-single-tickets/"
HALL = "Lied Center for Performing Arts"
_DAY = re.compile(r"(?:Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day,\s+([A-Z][a-z]+)\s+(\d{1,2})(?:,\s*(\d{4}))?")
_TIME = re.compile(r"(\d{1,2})(?::(\d\d))?\s*([ap])\.?m\b", re.I)
_LINE = re.compile(r"^(?:Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day,\s+[A-Z][a-z]+\s+\d")
_VENUE = re.compile(r"center|hall|church|theat|auditorium|museum|musicbox|school|college|university", re.I)
_SKIP = re.compile(r"jurassic park|in concert$", re.I)  # filmvisning med orkester


def clean(s: str) -> str:
    return re.sub(r"[\s﻿\xa0]+", " ", s or "").strip()


def _year(mon: str, day: str, year: str | None, today: date) -> date:
    if year:
        return datetime.strptime(f"{mon[:3]} {day} {year}", "%b %d %Y").date()
    d = datetime.strptime(f"{mon[:3]} {day} {today.year}", "%b %d %Y").date()
    return d if d >= today - timedelta(days=60) else d.replace(year=today.year + 1)


def parse(html: str, today: date) -> list[dict]:
    soup = BeautifulSoup(html, "lxml")
    for t in soup(["script", "style", "nav", "header", "footer"]):
        t.decompose()
    ls = [clean(x) for x in soup.get_text("\n").split("\n") if clean(x)]
    out = []
    for i, line in enumerate(ls):
        if not _LINE.match(line):
            continue
        j = i - 1
        while j >= 0 and _LINE.match(ls[j]):
            j -= 1
        title = ls[j] if j >= 0 else ""
        if not title or _SKIP.search(title):
            continue
        k = i + 1
        while k < len(ls) and _LINE.match(ls[k]):
            k += 1
        venue = ls[k] if k < len(ls) and _VENUE.search(ls[k]) and ls[k] != title else ""
        days = _DAY.findall(line)
        year = next((y for _, _, y in reversed(days) if y), None)  # "April 30 & Saturday, May 1, 2027"
        times = [f"{int(h) % 12 + (12 if ap.lower() == 'p' else 0):02d}:{mi or '00'}" for h, mi, ap in _TIME.findall(line)]
        for mon, day, y in days:
            try:
                d = _year(mon, day, y or year, today)
            except ValueError:
                continue
            if d < today:
                continue
            for tm in times or [""]:
                low = title.lower()
                genre = ("Kör & vokal" if re.search(r"ninth|messiah|requiem|choral", low) else
                         "Barn & familj" if re.search(r"nutcracker|famil|kids", low) else "Orkester")
                out.append({"title": title, "date": d.isoformat(), "time": tm, "genre": genre,
                            "venue": "" if venue == HALL else venue, "url": URL, "ticketUrl": URL, "note": ""})
    return out


def main(paths: list[str]) -> None:
    today = date.today()
    rows: dict[tuple, dict] = {}
    if OUT.exists():
        for r in json.loads(OUT.read_text(encoding="utf-8")):
            if r["date"] >= today.isoformat():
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
