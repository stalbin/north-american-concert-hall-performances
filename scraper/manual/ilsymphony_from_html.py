"""Illinois Symphony Orchestra (Springfield och Bloomington-Normal) läses in för hand: ilsymphony.org stänger ute
automatiska hämtningar (403, bot-skydd). Skyddet kringgås inte.

Öppna evenemangslistan i webbläsaren (vyn "List") och spara sidan (Spara sida som, hela sidan) i Hämtade filer:
  https://www.ilsymphony.org/concerts-events  -> "Events & Tickets _ Illinois Symphony Orchestra.html"
Kör sedan:  python3 scraper/manual/ilsymphony_from_html.py ~/Downloads/*Illinois\\ Symphony\\ Orchestra.html
Skriver scraper/manual/illinois-symphony.json, som hämtningen läser (fetch_manual). Konserter som redan finns i filen
behålls om de inte finns på de nya sidorna, och de som passerat faller bort.

Varje program är ett kort (div.card.showTimeList) med rubrik, ingress, konsertsidan och en rad per föreställning
(div.showTime): "Saturday, December 5, 2026 7:30PM", sal och biljettlänk. Tidszonen i time[datetime] stämmer inte
(östkusttid), så datum och klockslag läses ur texten.
"""
from __future__ import annotations

import json
import re
import sys
from datetime import date, datetime
from pathlib import Path

from bs4 import BeautifulSoup

OUT = Path(__file__).resolve().parent / "illinois-symphony.json"
HALL = "UIS Performing Arts Center - Springfield"


def clean(s: str) -> str:
    return re.sub(r"\s+", " ", s or "").strip()


def parse(html: str) -> list[dict]:
    soup = BeautifulSoup(html, "lxml")
    out, seen = [], set()
    for card in soup.select("div.card.showTimeList"):
        head = card.find("header")
        if not head:
            continue
        title = clean(head.get_text(" "))
        intro = clean(card.select_one(".copy > p").get_text(" ")) if card.select_one(".copy > p") else ""
        more = card.select_one("a.learnMore[href]")
        for st in card.select(".showTime"):
            t = st.find("time")
            m = re.search(r"([A-Z][a-z]+ \d{1,2}, \d{4})\s+(\d{1,2}:\d\d\s*[AP]M)", clean(t.get_text(" ")) if t else "")
            if not m:
                continue
            d = datetime.strptime(m.group(1), "%B %d, %Y").date().isoformat()
            tm = datetime.strptime(m.group(2).replace(" ", ""), "%I:%M%p").strftime("%H:%M")
            if (title, d, tm) in seen:
                continue
            seen.add((title, d, tm))
            venue = clean(st.select_one(".venue").get_text(" ")) if st.select_one(".venue") else ""
            buy = st.select_one("a.reusserButton[href]")
            out.append({"title": title, "date": d, "time": tm, "genre": "",
                        "venue": "" if venue == HALL else venue,
                        "url": more["href"] if more else "https://www.ilsymphony.org/concerts-events",
                        "ticketUrl": buy["href"] if buy else "", "note": intro})
    return out


def main(paths: list[str]) -> None:
    today = date.today().isoformat()
    rows: dict[tuple, dict] = {}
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
    print(f"{n} föreställningar lästa ur {len(paths)} sidor; {len(data)} kommande i {OUT}")


if __name__ == "__main__":
    main(sys.argv[1:])
