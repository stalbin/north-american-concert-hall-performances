"""Chattanooga Symphony & Opera läses in för hand: orkesterns programsida och biljettsystemet CueBox
(chattanoogasymphony.app.getcuebox.com) laddar konserterna med JavaScript, och CueBox har ingen öppen kalender.

Öppna biljettsidan i webbläsaren och spara den (Spara sida som, hela sidan) i Hämtade filer:
  https://chattanoogasymphony.app.getcuebox.com/o/31KKD414/shows  -> "Shows _ Chattanooga Symphony.html"
(Klicka på "Show More" tills alla konserter syns innan du sparar.)
Kör sedan:  python3 scraper/manual/chattanooga_from_html.py ~/Downloads/Shows\\ _\\ Chattanooga\\ Symphony.html
Skriver scraper/manual/chattanooga-symphony.json, som hämtningen läser (fetch_manual). Konserter som redan finns i
filen behålls om de inte finns på den nya sidan, och de som passerat faller bort.

Listan har titel (h2 i en länk till /shows/<kod>), datum utan årtal och klockslag ("Thu, Feb 18" eller
"Sat, Dec 5 - Sun, Dec 6") och sal. En konsert över flera dagar visas en gång med perioden som anteckning.
Avsnittet "Past Shows" läses inte.
"""
from __future__ import annotations

import json
import re
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

from bs4 import BeautifulSoup

OUT = Path(__file__).resolve().parent / "chattanooga-symphony.json"
_D = re.compile(r"(?:[A-Z][a-z]{2}),\s*([A-Z][a-z]{2})[a-z]*\.?\s+(\d{1,2})")


def clean(s: str) -> str:
    return re.sub(r"[\s﻿\xa0]+", " ", s or "").strip()


def _day(mon: str, day: str, today: date) -> date:
    d = datetime.strptime(f"{mon} {day} {today.year}", "%b %d %Y").date()
    return d if d >= today - timedelta(days=60) else d.replace(year=today.year + 1)


def _genre(title: str) -> str:
    low = title.lower()
    if re.search(r"\bopera\b", low):
        return "Opera"
    if re.search(r"family|sensory", low):
        return "Barn & familj"
    if re.search(r"messiah|chorus|choir|requiem", low):
        return "Kör & vokal"
    if re.search(r"nutcracker", low):
        return "Dans"
    return "Orkester"


def parse(html: str, today: date) -> list[dict]:
    soup = BeautifulSoup(html, "lxml")
    past = soup.find(string=re.compile(r"^\s*Past Shows\s*$"))
    out = []
    for a in soup.select("a[href*='/shows/']"):
        h = a.select_one("h2")
        if not h:
            continue
        if past and a.find_previous(string=re.compile(r"^\s*Past Shows\s*$")):
            break  # passerade konserter
        title = clean(h.get_text(" "))
        box = a.find_parent(class_=re.compile(r"chakra-stack")) or a.parent.parent
        texts = [clean(p.get_text(" ")) for p in box.select("p")]
        when = next((t for t in texts if _D.search(t)), "")
        days = _D.findall(when)
        if not days:
            continue
        first = _day(*days[0], today)
        last = _day(*days[-1], first)
        if last < today:
            continue
        venue = next((t for t in texts if t and t != when), "")
        period = ""
        if len(days) > 1:
            period = (f"{first.strftime('%b')} {first.day} – {last.day}" if first.month == last.month
                      else f"{first.strftime('%b')} {first.day} – {last.strftime('%b')} {last.day}")
        out.append({"title": title, "date": max(first, today).isoformat(), "time": "", "genre": _genre(title),
                    "venue": "" if venue == "Multiple Locations" else venue, "url": a["href"], "ticketUrl": a["href"],
                    "note": f"period:{period}" if period else ""})
    return out


def main(paths: list[str]) -> None:
    today = date.today()
    rows: dict[str, dict] = {}
    if OUT.exists():
        for r in json.loads(OUT.read_text(encoding="utf-8")):
            if r["date"] >= today.isoformat():
                rows[r["url"]] = r
    n = 0
    for p in paths:
        for r in parse(Path(p).read_text(encoding="utf-8", errors="replace"), today):
            rows[r["url"]] = r
            n += 1
    data = sorted(rows.values(), key=lambda r: (r["date"], r["time"], r["title"]))
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{n} konserter lästa ur {len(paths)} sidor; {len(data)} kommande i {OUT}")


if __name__ == "__main__":
    main(sys.argv[1:])
