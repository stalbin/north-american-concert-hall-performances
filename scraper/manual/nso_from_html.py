"""National Symphony Orchestra (Kennedy Center, Washington) läses in för hand: kennedy-center.org stänger ute automatiska
hämtningar (403, bot-skydd). Skyddet kringgås inte.

Öppna NSO:s konsertlista i webbläsaren och spara sidan (Spara sida som, hela sidan) i Hämtade filer:
  https://www.kennedy-center.org/nso/home/concerts-and-tickets/nso-classical-events/  -> "NSO Classical _ Kennedy Center.html"
Fler listor (t.ex. NSO Pops) kan sparas på samma sätt och läsas in samtidigt.
Kör sedan:  python3 scraper/manual/nso_from_html.py ~/Downloads/NSO*Kennedy\\ Center.html
Skriver scraper/manual/nso-kennedy-center.json, som hämtningen läser (fetch_manual). Program som redan finns i filen
behålls om de inte finns på de nya sidorna, och de som spelats klart faller bort.

Varje program är ett kort (article.card-simple) med titel, länk och spelperiod ("Dec. 16 - 20, 2026"). Listan har inte
föreställningarnas klockslag, så varje program visas en gång med spelperioden ("Runs Dec 16 – 20"), som för NY Phil.
"""
from __future__ import annotations

import json
import re
import sys
from datetime import date
from pathlib import Path

from bs4 import BeautifulSoup

OUT = Path(__file__).resolve().parent / "nso-kennedy-center.json"
_MON = {m: i for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}
_NAMES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
# "Dec. 16 - 20, 2026" | "Dec. 30, 2026 - Jan. 2, 2027" | "Jan. 30 - Feb. 1, 2027" | "Feb. 5, 2027"
_SPAN = re.compile(r"([A-Za-z]{3})[a-z]*\.?\s+(\d{1,2})(?:,\s*(\d{4}))?"
                   r"(?:\s*[-–—]\s*(?:([A-Za-z]{3})[a-z]*\.?\s+)?(\d{1,2}))?,?\s*(\d{4})")


def clean(s: str) -> str:
    return re.sub(r"\s+", " ", s or "").strip()


def span(text: str) -> tuple[str, str, str] | None:
    """(första dagen, sista dagen, "Dec 16 – 20") ur kortets datumrad."""
    m = _SPAN.search(text)
    if not m or m.group(1).lower() not in _MON:
        return None
    m1, d1, y1, m2, d2, y2 = m.groups()
    mo1 = _MON[m1.lower()]
    mo2 = _MON.get((m2 or m1).lower(), mo1)
    y1 = int(y1 or y2)
    first = date(y1, mo1, int(d1))
    last = date(int(y2), mo2, int(d2 or d1))
    if not d2:
        return first.isoformat(), last.isoformat(), ""
    label = f"{_NAMES[mo1 - 1]} {first.day} – " + (f"{last.day}" if mo2 == mo1 else f"{_NAMES[mo2 - 1]} {last.day}")
    return first.isoformat(), last.isoformat(), label


def parse(html: str) -> list[dict]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for card in soup.select("article.card-simple"):
        a = card.select_one(".card-simple-heading a[href]")
        when = card.select_one("p.h6-style")
        if not a or not when:
            continue
        sp = span(when.get_text(" "))
        if not sp:
            continue
        title = clean(a.get_text(" ")).replace(" | ", " – ")  # "Fate & Passion | Bronfman plays Mozart"
        title = re.sub(r"\s+([’',:;.!?])", r"\1", title)
        btn = card.select_one("footer a.btn[href]")
        desc = card.select_one(".rich-text-tertiary")
        note = (f"period:{sp[2]} | " if sp[2] else "") + clean(desc.get_text(" ")) if desc else ""
        out.append({
            "title": title, "date": sp[0], "lastDate": sp[1], "time": "",
            # Allt är orkesterkonserter; "Passion" i en titel får inte göra programmet till körmusik
            "genre": "Kör & vokal" if re.search(r"messiah|requiem|oratorio|chorus|choral", title, re.I) else "Orkester",
            "venue": "", "url": a["href"],
            "ticketUrl": btn["href"] if btn and btn["href"] != a["href"] else "",
            "note": note.strip(),
        })
    return out


def main(paths: list[str]) -> None:
    rows: dict[str, dict] = {}
    today = date.today().isoformat()
    if OUT.exists():
        for r in json.loads(OUT.read_text(encoding="utf-8")):
            rows[r["url"]] = r
    n = 0
    for p in paths:
        for r in parse(Path(p).read_text(encoding="utf-8", errors="replace")):
            rows[r["url"]] = r
            n += 1
    data = []
    for r in rows.values():
        if r.get("lastDate", r["date"]) < today:
            continue
        if r["date"] < today:  # pågående program: visas från idag
            r = {**r, "date": today}
        data.append(r)
    data.sort(key=lambda r: (r["date"], r["title"]))
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{n} program lästa ur {len(paths)} sidor; {len(data)} kommande i {OUT}")


if __name__ == "__main__":
    main(sys.argv[1:])
