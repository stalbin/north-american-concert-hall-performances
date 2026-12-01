"""Boston Philharmonic Orchestra och Boston Philharmonic Youth Orchestra (Symphony Hall) läses in för hand:
bostonphil.org har ingen maskinläsbar kalender, och biljetterna säljs i Salesforce.

Öppna säsongsöversikten i webbläsaren och spara den (Spara sida som, hela sidan) i Hämtade filer:
  https://www.bostonphil.org/2026/2027-season-announcement  -> "2026_2027 Season Announcement.html"
Kör sedan:  python3 scraper/manual/bostonphil_from_html.py ~/Downloads/2026_2027\\ Season\\ Announcement.html
Skriver scraper/manual/boston-philharmonic.json, som hämtningen läser (fetch_manual). Konserter som redan finns i filen
behålls om de inte finns på den nya sidan, och de som passerat faller bort.

Sidans text, en konsert i taget: rubrik ("BEETHOVEN / BRAHMS"), tonsättare och verk rad för rad, en avskiljare
("__" eller "—"), datum utan årtal ("Sunday, OCTOBER 11", ibland på två rader), klockslag, ibland "Guide to the Music
at 1:45pm" och salen. Årtalet räknas fram: det första som ger rätt veckodag, från i år och framåt.
"""
from __future__ import annotations

import html as _html
import json
import re
import sys
from datetime import date, datetime
from pathlib import Path

OUT = Path(__file__).resolve().parent / "boston-philharmonic.json"
URL = "https://www.bostonphil.org/2026/2027-season-announcement"
HALL = "Symphony Hall"
_SEP = {"__", "—", "–", "-"}
_DATE = re.compile(r"^(monday|tuesday|wednesday|thursday|friday|saturday|sunday),?\s*([a-z]+)\s+(\d{1,2})$", re.I)
_TIME = re.compile(r"^(\d{1,2}:\d\d)\s*([ap]m)$", re.I)
_SMALL = {"and", "of", "the", "in", "a", "da", "di", "de"}


def clean(s: str) -> str:
    return re.sub(r"[\s﻿]+", " ", s or "").strip()


def title_case(s: str) -> str:
    """"BRITTEN / mahler" -> "Britten / Mahler"."""
    return " ".join(w.lower() if i and w.lower() in _SMALL else w[:1].upper() + w[1:].lower()
                    for i, w in enumerate(s.split(" ")))


def lines_of(html: str) -> list[str]:
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", html, flags=re.S | re.I)
    t = _html.unescape(re.sub(r"<[^>]+>", "\n", t))
    return [x for x in (clean(y) for y in t.split("\n")) if x]


def year_for(weekday: str, month: str, day: int, today: date) -> int | None:
    for y in range(today.year - 1, today.year + 3):
        try:
            d = datetime.strptime(f"{month} {day} {y}", "%B %d %Y").date()
        except ValueError:
            return None
        if d.strftime("%A").lower() == weekday.lower() and d >= date(today.year - 1, 7, 1):
            return y
    return None


def parse(html: str, today: date) -> list[dict]:
    ls = lines_of(html)
    start = next((i for i, x in enumerate(ls) if x.startswith("Contact the box office")), 0) + 1
    end = next((i for i, x in enumerate(ls) if x.startswith("All dates, repertoire")), len(ls))
    ls = ls[start:end]
    out, ensemble, block = [], "", []
    i = 0
    while i < len(ls):
        x = ls[i]
        if x.startswith("Boston Philharmonic"):
            ensemble, block = x, []
            i += 1
            continue
        if x not in _SEP:
            block.append(x)
            i += 1
            continue
        # avskiljare: datum (ev. över två rader), klockslag, ev. föredrag, sal
        j = i + 1
        dl = ls[j] if j < len(ls) else ""
        if not _DATE.match(dl) and j + 1 < len(ls):
            dl, j = f"{dl} {ls[j + 1]}", j + 1
        m, tm = _DATE.match(clean(dl)), _TIME.match(ls[j + 1]) if j + 1 < len(ls) else None
        if not (m and tm and block):
            block = []
            i += 1
            continue
        j += 2
        lecture = ""
        if j < len(ls) and ls[j].lower().startswith("guide to the music"):
            lecture, j = ls[j], j + 1
        venue = ls[j] if j < len(ls) else ""
        y = year_for(m.group(1), m.group(2), int(m.group(3)), today)
        if y:
            d = datetime.strptime(f"{m.group(2)} {m.group(3)} {y}", "%B %d %Y").date().isoformat()
            t = datetime.strptime(tm.group(1) + tm.group(2).upper(), "%I:%M%p").strftime("%H:%M")
            head, works = block[0], block[1:]
            composers = {clean(c).lower() for c in head.split("/")}
            parts: list[list[str]] = []
            for w in works:  # en ny post för varje tonsättare ur rubriken; verkets namn kan stå på flera rader
                if w.lower() in composers or not parts:
                    parts.append([w, ""])
                else:
                    parts[-1][1] = clean(f"{parts[-1][1]} {w}")
            program = "; ".join(f"{c}: {w}" if w else c for c, w in parts)
            youth = "Youth" in ensemble
            title = f"{'BPYO' if youth else 'BPO'}: {title_case(head)}"
            out.append({"title": title, "date": d, "time": t, "genre": "Orkester",
                        "venue": "" if venue == HALL else venue, "url": URL, "ticketUrl": URL,
                        "note": clean(f"{ensemble}. {program}. {lecture}")[:300]})
        block = []
        i = j + 1
    return out


def main(paths: list[str]) -> None:
    today = date.today()
    rows: dict[tuple, dict] = {}
    if OUT.exists():
        for r in json.loads(OUT.read_text(encoding="utf-8")):
            if r["date"] >= today.isoformat():
                rows[(r["date"], r["time"])] = r
    n = 0
    for p in paths:
        for r in parse(Path(p).read_text(encoding="utf-8", errors="replace"), today):
            if r["date"] >= today.isoformat():
                rows[(r["date"], r["time"])] = r
                n += 1
    data = sorted(rows.values(), key=lambda r: (r["date"], r["time"], r["title"]))
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{n} föreställningar lästa ur {len(paths)} sidor; {len(data)} kommande i {OUT}")


if __name__ == "__main__":
    main(sys.argv[1:])
