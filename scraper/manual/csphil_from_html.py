"""Colorado Springs Philharmonic (Pikes Peak Center) läses in för hand: csphilharmonic.org och Pikes Peak Centers kalender
stänger ute automatiska hämtningar (403/406, bot-skydd). Skyddet kringgås inte.

Öppna konsertlistan i webbläsaren och spara sidan (Spara sida som, hela sidan) i Hämtade filer:
  https://csphilharmonic.org/events/  -> "Events - Colorado Springs Philharmonic.html"
Kör sedan:  python3 scraper/manual/csphil_from_html.py ~/Downloads/Events\\ -\\ Colorado\\ Springs\\ Philharmonic.html
Skriver scraper/manual/colorado-springs-philharmonic.json, som hämtningen läser (fetch_manual). Program som redan finns
i filen behålls om de inte finns på de nya sidorna, och de som spelats klart faller bort.

Varje program är ett kort (div.card) med serie (data-categories), datum utan årtal ("December 19-20" eller
"February 5" och "7:30pm"), sal och rubrik (h2). Året räknas fram: månader före innevarande månad hör till nästa år.
Spelperioder visas som för NY Phil ("Runs Dec 19 – 20"). Filmkonserter och galan tas inte med.
"""
from __future__ import annotations

import json
import re
import sys
from datetime import date
from pathlib import Path

from bs4 import BeautifulSoup

OUT = Path(__file__).resolve().parent / "colorado-springs-philharmonic.json"
HALL = "Pikes Peak Center for the Performing Arts"
_MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october",
           "november", "december"]
_FILM = re.compile(r"\bthe film\b|high definition|on the big screen|\bin concert\b|return of the jedi|star wars", re.I)
_SKIP = re.compile(r"\bgala\b|fundrais", re.I)


def clean(s: str) -> str:
    return re.sub(r"\s+", " ", s or "").strip()


def hhmm(t: str) -> str:
    m = re.search(r"(\d{1,2})(?::(\d\d))?\s*([ap])\.?m", t, re.I)
    return f"{int(m.group(1)) % 12 + (12 if m.group(3).lower() == 'p' else 0):02d}:{m.group(2) or '00'}" if m else ""


def dates(text: str, today: date) -> tuple[str, str, str] | None:
    """"December 19-20" | "December 30 - January 2" | "February 5" -> (första, sista, "Dec 19 – 20")."""
    m = re.search(r"([A-Za-z]+)\s+(\d{1,2})(?:\s*[-–]\s*(?:([A-Za-z]+)\s+)?(\d{1,2}))?", text)
    if not m or m.group(1).lower() not in _MONTHS:
        return None
    mo1 = _MONTHS.index(m.group(1).lower()) + 1
    mo2 = _MONTHS.index(m.group(3).lower()) + 1 if m.group(3) and m.group(3).lower() in _MONTHS else mo1
    y1 = today.year if mo1 >= today.month else today.year + 1
    first = date(y1, mo1, int(m.group(2)))
    last = date(y1 + (1 if mo2 < mo1 else 0), mo2, int(m.group(4) or m.group(2)))
    if not m.group(4):
        return first.isoformat(), last.isoformat(), ""
    a = first.strftime("%b") + f" {first.day} – "
    return first.isoformat(), last.isoformat(), a + (f"{last.day}" if mo2 == mo1 else last.strftime("%b") + f" {last.day}")


def parse(html: str, today: date) -> list[dict]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for card in soup.select("div.card[data-url]"):
        h2 = card.find("h2")
        when = card.select_one(".event-date-wrapper")
        if not h2 or not when:
            continue
        title = clean(re.sub(r"\bTM\b", "", h2.get_text(" ")))
        desc = clean(card.select_one(".card-text").get_text(" ")) if card.select_one(".card-text") else ""
        # "Black Friday Sale,Masterworks,Free For Kids": försäljningstaggar (barn går gratis) är ingen serie
        series = ", ".join(c for c in (clean(x) for x in card.get("data-categories", "").split(","))
                           if c and not re.search(r"sale|free for kids|discount|offer", c, re.I))
        if _SKIP.search(title) or _FILM.search(f"{title} {desc}"):
            continue
        wt = clean(when.get_text(" "))
        sp = dates(wt, today)
        if not sp:
            continue
        venue = clean(card.select_one(".event-venue").get_text(" ")) if card.select_one(".event-venue") else ""
        out.append({
            "title": title, "date": sp[0], "lastDate": sp[1], "time": hhmm(wt) if not sp[2] else "",
            "genre": "Kammarmusik" if "Counterpoint" in series else "",
            "venue": "" if venue == HALL else venue, "url": card["data-url"], "ticketUrl": "",
            "note": (f"period:{sp[2]} | " if sp[2] else "") + f"{series} {desc}".strip(),
        })
    return out


def main(paths: list[str]) -> None:
    today = date.today()
    rows: dict[str, dict] = {}
    if OUT.exists():
        for r in json.loads(OUT.read_text(encoding="utf-8")):
            rows[r["url"]] = r
    n = 0
    for p in paths:
        for r in parse(Path(p).read_text(encoding="utf-8", errors="replace"), today):
            rows[r["url"]] = r
            n += 1
    data = []
    for r in rows.values():
        if r.get("lastDate", r["date"]) < today.isoformat():
            continue
        if r["date"] < today.isoformat():
            r = {**r, "date": today.isoformat()}
        data.append(r)
    data.sort(key=lambda r: (r["date"], r["title"]))
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{n} program lästa ur {len(paths)} sidor; {len(data)} kommande i {OUT}")


if __name__ == "__main__":
    main(sys.argv[1:])
