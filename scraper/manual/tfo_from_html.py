"""The Florida Orchestra (Tampa, St. Petersburg, Clearwater) läses in för hand: floridaorchestra.org bryter anslutningen
för automatiska hämtningar som säger vad de är (bot-skydd). Skyddet kringgås inte.

Öppna evenemangslistan i webbläsaren, bläddra framåt och spara varje sida (Spara sida som, hela sidan) i Hämtade filer.
Numrera filerna så att de inte skriver över varandra:
  https://floridaorchestra.org/events/list/  -> "1Events from December 5 – January 29, 2027 – The Florida Orchestra.html"
  (nästa sida)                               -> "2Events from … – The Florida Orchestra.html"  osv.
Kör sedan:  python3 scraper/manual/tfo_from_html.py ~/Downloads/*The\\ Florida\\ Orchestra.html
Skriver scraper/manual/florida-orchestra.json, som hämtningen läser (fetch_manual). Program som redan finns i filen
behålls om de inte finns på de nya sidorna, och de som spelats klart faller bort.

Listan är The Events Calendar: varje program är en article.tribe-events-calendar-list__event med serie (cat_…-klass och
span.st-sub), titel, start (time[datetime]) och slut. Program som spelas flera dagar (ofta i Tampa, St. Petersburg och
Clearwater) visas en gång med spelperioden ("Runs Feb 19 – 21"). Filmkonserter (kategorin Live Orchestra with Film) tas inte med; konsertanta operor ("Fidelio in Concert") tas med.
"""
from __future__ import annotations

import json
import re
import sys
from datetime import date, datetime
from pathlib import Path

from bs4 import BeautifulSoup

OUT = Path(__file__).resolve().parent / "florida-orchestra.json"
_SKIP_CATS = {"live-orchestra-with-film"}
_GENRE = {"soundwaves-chamber-orchestra-series": "Kammarmusik", "family-concert": "Barn & familj",
          "hough-family-foundation-masterworks": "Orkester", "morning-matinee": "Orkester", "inside-the-music": "Orkester"}


def clean(s: str) -> str:
    return re.sub(r"\s+", " ", s or "").strip()


def hhmm(t: str) -> str:
    m = re.search(r"@\s*(\d{1,2}):(\d\d)\s*([ap])m", t, re.I)
    return f"{int(m.group(1)) % 12 + (12 if m.group(3).lower() == 'p' else 0):02d}:{m.group(2)}" if m else ""


def genre(cats: list[str], title: str) -> str:
    if re.search(r"requiem|\bmass\b|chorale|choir", title, re.I):
        return "Kör & vokal"
    if re.search(r"fidelio|\bopera\b", title, re.I):
        return "Opera"
    return next((_GENRE[c] for c in cats if c in _GENRE), "")


def end_date(text: str, start: date) -> date:
    m = re.search(r"([A-Z][a-z]+) (\d{1,2})(?:, (\d{4}))?", text)
    if not m:
        return start
    y = int(m.group(3)) if m.group(3) else start.year
    d = datetime.strptime(f"{m.group(1)} {m.group(2)} {y}", "%B %d %Y").date()
    return d if d >= start else d.replace(year=d.year + 1)


def parse(html: str) -> list[dict]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for art in soup.select("article.tribe-events-calendar-list__event"):
        cats = [c[4:] for c in art.get("class", []) if c.startswith("cat_")]
        if _SKIP_CATS & set(cats):
            continue
        a = art.select_one("a.tribe-events-calendar-list__event-title-link[href]")
        tm = art.select_one("time.tribe-events-calendar-list__event-datetime[datetime]")
        if not a or not tm:
            continue
        series = " ".join(clean(s.get_text(" ")) for s in a.select(".st-sub"))
        for s in a.select(".st-sub"):
            s.decompose()
        for br in a.find_all("br"):
            br.replace_with(" | ")
        for sub in a.find_all(["h3", "h4", "span"]):  # undertitel: "Holiday Pops<h3>Tampa Bay’s …</h3>"
            sub.insert_before(" | ")
        parts = [clean(p) for p in a.get_text(" ").split("|") if clean(p)]
        title = " – ".join(parts)
        start = date.fromisoformat(tm["datetime"][:10])
        st = clean(art.select_one(".tribe-event-date-start").get_text(" ")) if art.select_one(".tribe-event-date-start") else ""
        en = art.select_one(".tribe-event-date-end")
        last = end_date(clean(en.get_text(" ")), start) if en else start
        span = ""
        if last != start:
            span = f"{start:%b} {start.day} – " + (f"{last.day}" if last.month == start.month else f"{last:%b} {last.day}")
        v = art.select_one(".tribe-events-calendar-list__event-venue-title")
        venue = clean(v.get_text(" ")).split("|")[0].strip() if v else ""
        out.append({
            "title": title, "date": start.isoformat(), "lastDate": last.isoformat(),
            "time": hhmm(st) if not span else "",
            "genre": genre(cats, title),
            "venue": venue, "url": a["href"], "ticketUrl": "",
            # Sponsorernas namn ("Hough Family Foundation") säger inget om genren
            "note": (f"period:{span} | " if span else "") + re.sub(
                r"(hough family foundation|helen torres foundation|raymond james|cassaly foundation)", " ",
                " ".join([series, *[c.replace("-", " ") for c in cats]]), flags=re.I).strip(),
        })
    return out


def main(paths: list[str]) -> None:
    today = date.today().isoformat()
    rows: dict[str, dict] = {}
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
