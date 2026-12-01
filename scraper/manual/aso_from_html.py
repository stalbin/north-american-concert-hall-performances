"""Atlanta Symphony Orchestra (Atlanta Symphony Hall) läses in för hand: aso.org svarar 406 på automatiska hämtningar
efter några få anrop (bot-skydd). Skyddet kringgås inte.

Öppna konsertsidan i webbläsaren och spara den (Spara sida som, hela sidan) i Hämtade filer:
  https://www.aso.org/concerts-tickets  -> "Events _ Atlanta Symphony Orchestra.html"
Kör sedan:  python3 scraper/manual/aso_from_html.py ~/Downloads/Events\\ _\\ Atlanta\\ Symphony\\ Orchestra.html
Skriver scraper/manual/atlanta-symphony.json, som hämtningen läser (fetch_manual). Program som redan finns i filen
behålls om de inte finns på den nya sidan, och de som passerat faller bort.

Sidan listar hela säsongen som div.eventItem: datum (aria-label "December 3 to December 5 2026" eller "December 4 2026"),
sal, serie (div.event_label: "Delta Classical", "Coca-Cola Holiday", "Jazz Series" …), titel, undertitel och verk.
Klockslag saknas, så varje program visas en gång med spelperioden ("Runs Dec 3 – 5"). Bara orkesterns egna serier tas
med (salen hyrs också ut till popartister och föreställningar); ungdomsorkesterns konserter likaså.
"""
from __future__ import annotations

import json
import re
import sys
from datetime import date, datetime
from pathlib import Path

from bs4 import BeautifulSoup

OUT = Path(__file__).resolve().parent / "atlanta-symphony.json"
HALL = "Atlanta Symphony Hall"
_GENRE = {"delta classical": "Orkester", "delta classical premium": "Orkester", "coca-cola holiday": "Orkester",
          "special": "Orkester", "jazz series": "Jazz", "family": "Barn & familj"}
_KEEP_UNLABELLED = re.compile(r"youth orchestra|revealed up close", re.I)


def clean(s: str) -> str:
    return re.sub(r"[\s﻿]+", " ", s or "").strip()


def _d(s: str) -> date | None:
    try:
        return datetime.strptime(clean(s), "%B %d %Y").date()
    except ValueError:
        return None


def dates(label: str) -> tuple[date, date] | None:
    """"December 3 to December 5 2026", "December 3 2026 to May 13 2027", "December 4 2026"."""
    parts = [clean(x) for x in clean(label).split(" to ")]
    year = re.findall(r"\d{4}", parts[-1])
    if not year:
        return None
    a = _d(parts[0] if re.search(r"\d{4}$", parts[0]) else f"{parts[0]} {year[0]}")
    b = _d(parts[-1])
    if a and b and a > b:  # "December 30 to January 2 2027"
        a = a.replace(year=a.year - 1)
    return (a, b) if a and b else None


def span(a: date, b: date) -> str:
    if a == b:
        return ""
    if a.month == b.month:
        return f"{a.strftime('%b')} {a.day} – {b.day}"
    return f"{a.strftime('%b')} {a.day} – {b.strftime('%b')} {b.day}"


def parse(html: str, today: date) -> list[dict]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for it in soup.select("div.eventItem"):
        a, dl = it.select_one("h3.title a[href]"), it.select_one(".date[aria-label]")
        if not (a and dl):
            continue
        label = clean((it.select_one(".event_label") or soup.new_tag("i")).get_text(" "))
        title = clean(a.get_text(" "))
        if label.lower() == "chamber" and title.lower().startswith("pre-concert"):
            continue  # kort kammarmusik före orkesterkonserten
        if label.lower() not in _GENRE and not _KEEP_UNLABELLED.search(title):
            continue
        dd = dates(dl["aria-label"])
        if not dd or dd[1] < today or (dd[1] - dd[0]).days > 42:
            continue
        first = max(dd[0], today)
        tag = clean((it.select_one("h4.tagline") or soup.new_tag("i")).get_text(" "))
        works = "; ".join(clean(f"{(li.select_one('.composer_name') or soup.new_tag('i')).get_text(' ')}: "
                                f"{(li.select_one('.piece_name') or soup.new_tag('i')).get_text(' ')}").strip(": ")
                          for li in it.select(".audio_links li"))
        venue = clean((it.select_one(".location") or soup.new_tag("i")).get_text(" "))
        genre = _GENRE.get(label.lower(), "Orkester")
        if re.search(r"messiah|requiem|chorus|choral", f"{title} {tag}", re.I):
            genre = "Kör & vokal"
        s = span(dd[0], dd[1])
        out.append({"title": title, "date": first.isoformat(), "time": "", "genre": genre,
                    "venue": "" if venue == HALL else venue, "url": a["href"], "ticketUrl": a["href"],
                    "note": ((f"period:{s} | " if s else "") + ". ".join(x for x in (label, tag, works) if x))[:300]})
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
