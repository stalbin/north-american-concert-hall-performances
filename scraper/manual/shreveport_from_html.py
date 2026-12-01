"""Shreveport Symphony Orchestra (RiverView Theater) läses in för hand: shreveportsymphony.com bygger
konsertlistorna med JavaScript, och biljettsystemet (CueBox) har ingen öppen kalender.

Öppna serie-sidorna i webbläsaren och spara dem (Spara sida som, hela sidan) i Hämtade filer:
  https://www.shreveportsymphony.com/willis-knighton-health-signature-series
      -> "Willis Knighton Health Signature Series _ Shreveport Symphony Orchestra.html"  (hela säsongen, även kammarserien)
  Noel Foundation Chamber Music Series-sidan går också att läsa (samma format).
Kör sedan:  python3 scraper/manual/shreveport_from_html.py ~/Downloads/*Shreveport\\ Symphony\\ Orchestra.html
Skriver scraper/manual/shreveport-symphony.json, som hämtningen läser (fetch_manual). Konserter som redan finns i filen
behålls om de inte finns på de nya sidorna, och de som passerat faller bort.

Sidans text: rubrik (gemener, versaler görs med CSS), en rad "February 21, 2027 3:00 PM", ibland "@ Sal" på samma eller
nästa rad, sedan en ingress. Listan "Past Events" hoppas över.
"""
from __future__ import annotations

import html as _html
import json
import re
import sys
from datetime import date, datetime
from pathlib import Path

OUT = Path(__file__).resolve().parent / "shreveport-symphony.json"
URL = "https://www.shreveportsymphony.com/willis-knighton-health-signature-series"
CHAMBER = "https://www.shreveportsymphony.com/noel-foundation-chamber-music-series853f0605"
_DATE = re.compile(r"^([A-Z][a-z]+ \d{1,2}, \d{4})\s+(\d{1,2}:\d\d\s*[AP]M)\s*(?:@\s*(.*))?$")
_SMALL = {"a", "an", "and", "the", "of", "to", "in", "on", "at", "by", "for", "from", "with", "à"}
_UPPER = {"sso", "ii", "iii"}


def clean(s: str) -> str:
    return re.sub(r"[\s﻿]+", " ", s or "").strip()


def title_case(s: str) -> str:
    """"Eternal echoes: verdi requiem" -> "Eternal Echoes: Verdi Requiem"; "JOhn-Henry+++" -> "John-Henry+++"."""
    out = []
    for i, w in enumerate(s.split(" ")):
        lw = w.lower()
        if lw.strip(":") in _UPPER:
            out.append(w.upper())
        elif i and lw in _SMALL and not out[-1].endswith(":"):
            out.append(lw)
        else:
            out.append("-".join(p[:1].upper() + p[1:].lower() for p in w.split("-")))
    return " ".join(out)


def lines_of(html: str) -> list[str]:
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", html, flags=re.S | re.I)
    t = _html.unescape(re.sub(r"<[^>]+>", "\n", t))
    return [x for x in (clean(y) for y in t.split("\n")) if x]


def parse(html: str) -> list[dict]:
    ls = lines_of(html)
    end = next((i for i, x in enumerate(ls) if x == "Past Events"), len(ls))
    out = []
    for i in range(1, end):
        m = _DATE.match(ls[i])
        if not m:
            continue
        title = title_case(ls[i - 1])
        d = datetime.strptime(m.group(1), "%B %d, %Y").date().isoformat()
        tm = datetime.strptime(m.group(2).replace(" ", ""), "%I:%M%p").strftime("%H:%M")
        j = i + 1
        venue = clean(m.group(3) or "")
        if m.group(3) is not None and not venue and j < end:  # "3:00 PM @" och salen på nästa rad
            venue, j = ls[j], j + 1
        elif j < end and ls[j].startswith("@"):
            venue, j = clean(ls[j][1:]), j + 1
        note = []
        while j < end and not (j + 1 < end and _DATE.match(ls[j + 1])) and len(" ".join(note)) < 300:
            note.append(ls[j])
            j += 1
        chamber = bool(venue)  # kammarserien spelas i Anderson Auditorium m.fl.; orkesterkonserterna i RiverView Theater
        choral = re.search(r"requiem|messiah|oratorio|\bchoirs?\b|chorale", f"{title} {' '.join(note)}", re.I)
        genre = "Kammarmusik" if chamber else "Kör & vokal" if choral else "Orkester"
        out.append({"title": title, "date": d, "time": tm, "genre": genre,
                    "venue": venue, "url": CHAMBER if chamber else URL,
                    "ticketUrl": "https://shreveportsymphony.app.getcuebox.com/o/ZMGVC75K/shows",
                    "note": clean(" ".join(note))[:300]})
    return out


def main(paths: list[str]) -> None:
    today = date.today().isoformat()
    rows: dict[tuple, dict] = {}
    if OUT.exists():
        for r in json.loads(OUT.read_text(encoding="utf-8")):
            if r["date"] >= today:
                rows[(r["date"], r["time"])] = r
    n = 0
    for p in paths:
        for r in parse(Path(p).read_text(encoding="utf-8", errors="replace")):
            if r["date"] >= today:
                rows[(r["date"], r["time"])] = r  # samma konsert på båda sidorna: datum och tid räcker
                n += 1
    data = sorted(rows.values(), key=lambda r: (r["date"], r["time"], r["title"]))
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{n} föreställningar lästa ur {len(paths)} sidor; {len(data)} kommande i {OUT}")


if __name__ == "__main__":
    main(sys.argv[1:])
