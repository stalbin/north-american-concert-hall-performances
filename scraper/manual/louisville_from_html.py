"""Louisville Orchestra läses in för hand: louisvilleorchestra.org och biljettsystemet (my.louisvilleorchestra.org)
svarar 406/403 på automatiska hämtningar (bot-skydd). Skyddet kringgås inte.

Öppna evenemangssidan i webbläsaren och spara den (Spara sida som, hela sidan) i Hämtade filer:
  https://www.louisvilleorchestra.org/events  -> "Events _ Louisville Orchestra.html"
(Listan laddar fler konserter när man rullar ner; rulla till slutet innan du sparar om du vill ha hela säsongen.)
Kör sedan:  python3 scraper/manual/louisville_from_html.py ~/Downloads/Events\\ _\\ Louisville\\ Orchestra.html
Skriver scraper/manual/louisville-orchestra.json, som hämtningen läser (fetch_manual). Program som redan finns i filen
behålls om de inte finns på den nya sidan, och de som passerat faller bort.

Sidan (samma plattform som Atlanta Symphony) listar div.eventItem med datum, serie (div.presented-by), titel och
tagline. En enstaka föreställning har klockslag ("Saturday, Jan. 16, 2027 at 7:30 PM"); en serie över flera kvällar
har bara spelperioden ("Dec. 03 - 05, 2026") och visas en gång med den som anteckning.
"""
from __future__ import annotations

import json
import re
import sys
from datetime import date, datetime
from pathlib import Path

from bs4 import BeautifulSoup

OUT = Path(__file__).resolve().parent / "louisville-orchestra.json"
_SKIP = re.compile(r"\bgala\b", re.I)
_ONE = re.compile(r"([A-Z][a-z]{2})[a-z]*\s*\.?\s*(\d{1,2})\s*,\s*(\d{4})(?:\s*at\s*(\d{1,2}):(\d\d)\s*([AP])M)?", re.I)
_RANGE = re.compile(r"([A-Z][a-z]{2})[a-z]*\s*\.?\s*(\d{1,2})\s*-\s*(?:([A-Z][a-z]{2})[a-z]*\s*\.?\s*)?(\d{1,2})\s*,\s*(\d{4})")


def clean(s: str) -> str:
    return re.sub(r"[\s﻿\xa0]+", " ", s or "").strip()


def _d(mon: str, day: str, year: str | int) -> date:
    return datetime.strptime(f"{mon} {day} {year}", "%b %d %Y").date()


def parse(html: str, today: date) -> list[dict]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for it in soup.select("div.eventItem"):
        a, dt = it.select_one("h3.title a[href]"), it.select_one(".date")
        if not (a and dt):
            continue
        title = re.sub(r"^SOLD OUT\s*-\s*", "", clean(a.get_text(" ")), flags=re.I)
        series = clean((it.select_one(".presented-by") or soup.new_tag("i")).get_text(" "))
        tag = clean((it.select_one("h4.tagline") or soup.new_tag("i")).get_text(" "))
        if _SKIP.search(f"{title} {series} {tag}"):
            continue
        text = clean(dt.get_text(" "))
        tm, period = "", ""
        r = _RANGE.search(text)
        if r:
            a0 = _d(r.group(1), r.group(2), r.group(5))
            b0 = _d(r.group(3) or r.group(1), r.group(4), r.group(5))
            if a0 > b0:  # "Dec. 31 - Jan. 02, 2027"
                a0 = a0.replace(year=a0.year - 1)
            if b0 < today:
                continue
            first = max(a0, today)
            period = (f"{a0.strftime('%b')} {a0.day} – {b0.day}" if a0.month == b0.month
                      else f"{a0.strftime('%b')} {a0.day} – {b0.strftime('%b')} {b0.day}")
        else:
            m = _ONE.search(text)
            if not m:
                continue
            first = _d(m.group(1), m.group(2), m.group(3))
            if first < today:
                continue
            if m.group(4):
                tm = f"{int(m.group(4)) % 12 + (12 if m.group(6).upper() == 'P' else 0):02d}:{m.group(5)}"
        low = f"{title} {series} {tag}".lower()
        genre = ("Opera" if re.search(r"\bopera\b|salome", low) else "Kör & vokal" if re.search(r"messiah|requiem|chor", low)
                 else "Barn & familj" if "family" in low else "Orkester")
        ticket = it.select_one("a.tickets[href]")
        out.append({"title": title, "date": first.isoformat(), "time": tm, "genre": genre, "venue": "",
                    "url": a["href"], "ticketUrl": ticket["href"] if ticket else a["href"],
                    "note": ((f"period:{period} | " if period else "") + ". ".join(x for x in (series, tag) if x))[:300]})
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
    print(f"{n} program lästa ur {len(paths)} sidor; {len(data)} kommande i {OUT}")


if __name__ == "__main__":
    main(sys.argv[1:])
