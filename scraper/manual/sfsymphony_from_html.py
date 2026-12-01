"""San Francisco Symphony (Davies Symphony Hall) läses in för hand: webbplatsen skickar automatiska besökare till en kö
("waiting room"), så den vanliga hämtningen kommer inte åt kalendern. Kön kringgås inte.

Öppna kalendern i webbläsaren, välj en månad i taget och spara sidan (Spara sida som, hela sidan) i Hämtade filer.
Numrera filerna så att de inte skriver över varandra:
  https://www.sfsymphony.org/calendar  (januari)  -> "1San Francisco Symphony - Calendar.html"
  https://www.sfsymphony.org/calendar  (februari) -> "2San Francisco Symphony - Calendar.html"  osv.
Kör sedan:  python3 scraper/manual/sfsymphony_from_html.py ~/Downloads/*San\\ Francisco\\ Symphony\\ -\\ Calendar.html
Skriver scraper/manual/sf-symphony.json, som hämtningen läser (fetch_manual). Kommande konserter som redan finns i filen
behålls om de inte finns på de nya sidorna, så det går att spara om några månader i taget när säsongen går vidare.

Varje dag i månadsvyn är en div.calendarDay med data-datekey="ÅÅÅÅ M D"; varje konsert är ett kort (div.perfContainer)
med salen i data-venue, titeln, tiden ("7:30 pm"), länken till konsertsidan och biljettlänken.
"""
from __future__ import annotations

import json
import re
import sys
from datetime import date
from pathlib import Path

from bs4 import BeautifulSoup

OUT = Path(__file__).resolve().parent / "sf-symphony.json"
HALL = "Davies Symphony Hall"


def clean(s: str) -> str:
    return re.sub(r"\s+", " ", s or "").strip()


def hhmm(t: str) -> str:
    m = re.search(r"(\d{1,2})(?::(\d\d))?\s*([ap])\.?m", t, re.I)
    if not m:
        return ""
    h = int(m.group(1)) % 12 + (12 if m.group(3).lower() == "p" else 0)
    return f"{h:02d}:{m.group(2) or '00'}"


def parse(html: str) -> list[dict]:
    soup = BeautifulSoup(html, "lxml")
    out, seen = [], set()
    for day in soup.select("div.calendarDay[data-datekey]"):
        m = re.fullmatch(r"(\d{4}) (\d{1,2}) (\d{1,2})", day["data-datekey"].strip())
        if not m:
            continue
        d = f"{m.group(1)}-{int(m.group(2)):02d}-{int(m.group(3)):02d}"
        for card in day.select("div.perfContainer"):
            title_el = card.select_one(".title-text")
            if not title_el:
                continue
            title = clean(title_el.get_text(" "))
            tm = hhmm(card.select_one(".date-range").get_text(" ") if card.select_one(".date-range") else "")
            key = card.get("data-id") or (title, d, tm)
            if key in seen:
                continue
            seen.add(key)
            link = card.select_one("a.contentlink[href]")
            buy = card.select_one("a.buy-tickets[href]")
            msg = clean(" ".join(x.get_text(" ") for x in card.select(".event-webContent-text, .btn-message")))
            venue = clean(card.get("data-venue", ""))
            if venue.lower() in ("undefined", "null", "youth orchestra"):  # inte salar
                venue = ""
            status = ""
            if re.search(r"sold out", msg, re.I):
                status = "utsalt"
            elif re.search(r"cancel", msg, re.I):
                status = "installt"
            elif re.search(r"limited|few", msg, re.I):
                status = "fa-biljetter"
            out.append({
                "title": title, "date": d, "time": tm, "genre": "",
                "venue": "" if venue == HALL else venue,
                "url": link["href"] if link else "https://www.sfsymphony.org/calendar",
                "ticketUrl": buy["href"] if buy else "",
                "status": status,
            })
    return out


def main(paths: list[str]) -> None:
    rows: dict[tuple, dict] = {}
    today = date.today().isoformat()
    if OUT.exists():
        for r in json.loads(OUT.read_text(encoding="utf-8")):
            if r["date"] >= today:
                rows[(r["title"], r["date"], r["time"])] = r
    n = 0
    for p in paths:
        for r in parse(Path(p).read_text(encoding="utf-8", errors="replace")):
            if r["date"] >= today:
                rows[(r["title"], r["date"], r["time"])] = r
                n += 1
    data = sorted(rows.values(), key=lambda r: (r["date"], r["time"], r["title"]))
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{n} konserter lästa ur {len(paths)} sidor; {len(data)} kommande i {OUT}")


if __name__ == "__main__":
    main(sys.argv[1:])
