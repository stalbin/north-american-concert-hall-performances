"""Seattle Symphony (Benaroya Hall) läses in för hand: seattlesymphony.org och benaroyahall.org skickar automatiska
hämtningar till en kö (queue-it, bot-skydd). Skyddet kringgås inte.

Öppna kalendern i webbläsaren, en sida per månad, och spara varje sida (Spara sida som, hela sidan) i Hämtade filer:
  https://benaroyahall.org/calendar/?month=2026-12-01  -> "1Calendar.html"
  https://benaroyahall.org/calendar/?month=2027-01-01  -> "2Calendar.html"   … och så vidare
Kör sedan:  python3 scraper/manual/seattle_from_html.py ~/Downloads/*Calendar.html
Skriver scraper/manual/seattle-symphony.json, som hämtningen läser (fetch_manual). Föreställningar som redan finns i
filen behålls om de inte finns på de nya sidorna, och de som passerat faller bort.

Kalendern är en FullCalendar-månadsvy: varje vecka (div.fc-week) har en rad med datum (td[data-date]) och en tabell
där varje kolumn är en dag; celler kan sträcka sig över flera rader (rowspan) eller dagar (colspan). Varje evenemang
har arrangör (p.fc-program-info: "Seattle Symphony" eller "Benaroya Hall"), titel (a.fc-title) och en knapp per
föreställning med klockslag och biljettlänk (a.calendar-event-time).

Seattle Symphonys egna konserter tas med utom filmvisningar med orkester, föredrag och provspelningar. Av andras
arrangemang i Benaroya Hall (uthyrning) tas bara klassiskt och jazz med.
"""
from __future__ import annotations

import json
import re
import sys
from datetime import date
from pathlib import Path

from bs4 import BeautifulSoup

OUT = Path(__file__).resolve().parent / "seattle-symphony.json"
_SKIP = re.compile(r"\bin concert\b|movie|national geographic|film festival|competition|audition|open rehearsal|"
                   r"donor|lecture|talk\b|guster|wailin' jennys|emmylou harris", re.I)  # band- och countrykonserter
_RENTAL_OK = re.compile(r"chamber music|recital|quartet|trio|orchestra|symphon|philharmon|chorale|choir|chorus|"
                        r"\bjazz\b|piano|violin|cello|baroque|early music|opera", re.I)


def clean(s: str) -> str:
    return re.sub(r"[\s﻿\xa0]+", " ", s or "").strip()


def _t(s: str) -> str:
    m = re.search(r"(\d{1,2}):(\d\d)\s*([AP])M", s or "", re.I)
    return f"{int(m.group(1)) % 12 + (12 if m.group(3).upper() == 'P' else 0):02d}:{m.group(2)}" if m else ""


def _genre(title: str) -> str:
    low = title.lower()
    if re.search(r"messiah|chorale|choir|chorus|requiem", low):
        return "Kör & vokal"
    if re.search(r"family|tiny tots|kids|nutcracker for", low):
        return "Barn & familj"
    if re.search(r"recital", low):
        return "Recital"
    if re.search(r"chamber|quartet|trio|octave 9", low):
        return "Kammarmusik"
    if re.search(r"\bjazz\b", low):
        return "Jazz"
    return "Orkester"


def _cells(week) -> list[tuple[str, object]]:
    """(datum, cell) för varje händelsecell i en vecka, med hänsyn till rowspan och colspan."""
    dates = [td.get("data-date") for td in week.select(".fc-content-skeleton thead td")]
    if not any(dates):
        dates = [td.get("data-date") for td in week.select(".fc-bg td")]
    out, taken = [], {}  # taken[kolumn] = antal rader till som kolumnen är upptagen
    body = week.select_one(".fc-content-skeleton tbody")
    for tr in body.find_all("tr", recursive=False) if body else []:
        col = 0
        for td in tr.find_all("td", recursive=False):
            while taken.get(col, 0) > 0:
                col += 1
            span, rows = int(td.get("colspan", 1)), int(td.get("rowspan", 1))
            if td.select_one("a.fc-title") and col < len(dates):
                out.append((dates[col], td))
            for c in range(col, col + span):
                taken[c] = rows
            col += span
        taken = {c: n - 1 for c, n in taken.items() if n > 1}
    return out


def parse(html: str, today: str) -> list[dict]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for week in soup.select("div.fc-week"):
        for d, td in _cells(week):
            if not d or d < today:
                continue
            a = td.select_one("a.fc-title")
            title = clean(a.get_text(" "))
            presenter = clean((td.select_one(".fc-program-info") or soup.new_tag("i")).get_text(" "))
            if _SKIP.search(title) or (presenter != "Seattle Symphony" and not _RENTAL_OK.search(title)):
                continue
            title = re.sub(r"\s+with the Seattle Symphony$", "", title)
            for b in td.select("a.calendar-event-time") or [None]:
                out.append({"title": title, "date": d, "time": _t(b.get_text(" ")) if b else "", "genre": _genre(title),
                            "venue": "", "url": a["href"], "ticketUrl": b["href"] if b else a["href"],
                            "note": "" if presenter == "Seattle Symphony" else f"Arrangör: {presenter}"})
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
        for r in parse(Path(p).read_text(encoding="utf-8", errors="replace"), today):
            rows[(r["url"], r["date"], r["time"])] = r
            n += 1
    data = sorted(rows.values(), key=lambda r: (r["date"], r["time"], r["title"]))
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{n} föreställningar lästa ur {len(paths)} sidor; {len(data)} kommande i {OUT}")


if __name__ == "__main__":
    main(sys.argv[1:])
