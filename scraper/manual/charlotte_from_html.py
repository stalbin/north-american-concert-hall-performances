"""Charlotte Symphony Orchestra läses in för hand: charlottesymphony.org skickar automatiska hämtningar i en
omdirigeringsslinga (bot-skydd). Skyddet kringgås inte.

Öppna programsidan i webbläsaren och spara varje sida i listan (Spara sida som, hela sidan) i Hämtade filer:
  https://www.charlottesymphony.org/whats-on                  -> "1Agenda _ Charlotte Symphony Orchestra.html"
  https://www.charlottesymphony.org/whats-on?p54_page=2       -> "2Agenda _ Charlotte Symphony Orchestra.html"
Kör sedan:  python3 scraper/manual/charlotte_from_html.py ~/Downloads/*Agenda\\ _\\ Charlotte\\ Symphony\\ Orchestra.html
Skriver scraper/manual/charlotte-symphony.json, som hämtningen läser (fetch_manual). Föreställningar som redan finns i
filen behålls om de inte finns på de nya sidorna, och de som passerat faller bort.

Sidan (plattformen Peppered) listar li.eventCard: titel (h3.title), undertitel, kategorier (Classical, Popular, Movie,
Family, Brewery …) och antingen en föreställning (div.top-date) eller en lista li.subshow med en rad per föreställning
(datum, tid, sal och biljettlänk). Filmvisningar med orkester (kategorin Movie) tas inte med.
"""
from __future__ import annotations

import json
import re
import sys
from datetime import date, datetime
from pathlib import Path

from bs4 import BeautifulSoup

OUT = Path(__file__).resolve().parent / "charlotte-symphony.json"
_GENRE = {"classical": "Orkester", "popular": "Orkester", "family": "Barn & familj", "brewery": "Kammarmusik"}


def clean(s: str) -> str:
    return re.sub(r"[\s﻿\xa0]+", " ", s or "").strip()


def _d(s: str) -> str:
    return datetime.strptime(clean(s), "%a, %b %d, %Y").date().isoformat()


def _t(s: str) -> str:
    m = re.search(r"(\d{1,2}):(\d\d)\s*([AP])M", s or "", re.I)
    return f"{int(m.group(1)) % 12 + (12 if m.group(3).upper() == 'P' else 0):02d}:{m.group(2)}" if m else ""


def _venue(el) -> str:
    v = clean(el.get_text(" ")) if el else ""
    return re.sub(r",\s*Charlotte$", "", v)


def parse(html: str, today: str) -> list[dict]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for card in soup.select("li.eventCard"):
        h = card.select_one("h3.title")
        a = card.select_one("a.desc[href]")
        if not (h and a):
            continue
        title = clean(h.get_text(" "))
        cats = [clean(x.get_text(" ")).lower() for x in card.select(".genres__link")]
        if "movie" in cats:
            continue
        genre = next((_GENRE[c] for c in cats if c in _GENRE), "Orkester")
        if re.search(r"messiah|requiem|beethoven.{0,20}(?:ninth|no\. 9)|chor", title, re.I):
            genre = "Kör & vokal"
        sub = clean((card.select_one(".subtitle") or soup.new_tag("i")).get_text(" "))
        rows = []
        for s in card.select("li.subshow"):
            d, tm = s.select_one(".date .start"), s.select_one(".time .start")
            btn = s.select_one("a.btn-order[href]")
            rows.append((d, tm, s.select_one(".location"), btn))
        if not rows:  # en enda föreställning
            top = card.select_one(".top-date")
            btn = card.select_one("a.btn-order[href]")
            rows = [(top.select_one(".start") if top else None, top.select_one(".time") if top else None,
                     card.select_one("a.desc .location"), btn)]
        for d, tm, loc, btn in rows:
            if not d:
                continue
            try:
                day = _d(d.get_text(" "))
            except ValueError:
                continue
            if day < today:
                continue
            out.append({"title": title, "date": day, "time": _t(tm.get_text(" ") if tm else ""), "genre": genre,
                        "venue": _venue(loc), "url": a["href"], "ticketUrl": btn["href"] if btn else a["href"],
                        "note": sub[:300]})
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
