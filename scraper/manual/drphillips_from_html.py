"""Dr. Phillips Center for the Performing Arts (Orlando) läses in för hand: drphillipscenter.org stänger ute automatiska
hämtningar (403, bot-skydd). Skyddet kringgås inte.

Öppna kalendern i webbläsaren, filtrera på genren Classical (och gärna Jazz) och spara sidan (Spara sida som, hela sidan)
i Hämtade filer:
  https://www.drphillipscenter.org/calendar/classical  -> "Agenda _ Dr. Phillips Center for the Performing Arts.html"
Kör sedan:  python3 scraper/manual/drphillips_from_html.py ~/Downloads/Agenda*Dr.\\ Phillips\\ Center*.html
Skriver scraper/manual/dr-phillips-center.json, som hämtningen läser (fetch_manual). Konserter som redan finns i filen
behålls om de inte finns på de nya sidorna, och de som passerat faller bort.

Varje föreställning är ett kort (li.eventCard) med rubrik, arrangör ("… Presents"), datum utan årtal ("Sun | Dec 13"),
tid, sal och genrer; flera föreställningar står som li.subshow. Året räknas fram (månader före innevarande hör till
nästa år). Dans tas inte med, och Orlando Philharmonics egna konserter hämtas från orkesterns webbplats.
"""
from __future__ import annotations

import json
import re
import sys
from datetime import date, datetime
from pathlib import Path

from bs4 import BeautifulSoup

OUT = Path(__file__).resolve().parent / "dr-phillips-center.json"
_MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def clean(s: str) -> str:
    return re.sub(r"\s+", " ", s or "").strip()


def day(text: str, today: date) -> str:
    m = re.search(r"\b([A-Z][a-z]{2})\s+(\d{1,2})\b", text)
    if not m or m.group(1) not in _MON:
        return ""
    mo = _MON.index(m.group(1)) + 1
    return date(today.year if mo >= today.month else today.year + 1, mo, int(m.group(2))).isoformat()


def hhmm(t: str) -> list[str]:
    return [datetime.strptime(x.replace(" ", "").upper(), "%I:%M%p").strftime("%H:%M")
            for x in re.findall(r"\d{1,2}:\d\d\s*[APap]M", t)]


def parse(html: str, today: date) -> list[dict]:
    soup = BeautifulSoup(html, "lxml")
    out, seen = [], set()
    for card in soup.select("li.eventCard"):
        a = card.select_one("a.desc[href]")
        h3 = card.select_one("h3.title")
        if not a or not h3:
            continue
        presenter = clean(card.select_one(".supertitle").get_text(" ")) if card.select_one(".supertitle") else ""
        genres = [clean(g.get_text(" ")) for g in card.select(".genres__link")]
        if "Dance" in genres or re.search(r"orlando philharmonic", presenter, re.I):
            continue
        title = clean(h3.get_text(" "))
        sub = clean(card.select_one(".subtitle").get_text(" ")) if card.select_one(".subtitle") else ""
        shows = []
        for ss in card.select("li.subshow"):
            d = day(clean(ss.select_one(".date").get_text(" ")) if ss.select_one(".date") else "", today)
            tms = hhmm(ss.select_one(".time").get_text(" ")) if ss.select_one(".time") else []
            loc = clean(ss.select_one(".location").get_text(" ")) if ss.select_one(".location") else ""
            buy = ss.select_one("a.btn-order[href]")
            shows.append((d, tms[0] if tms else "", loc, buy["href"] if buy else ""))
        if not shows:
            top = card.select_one(".top-date")
            d = day(clean(top.select_one(".start").get_text(" ")) if top and top.select_one(".start") else "", today)
            tms = hhmm(top.select_one(".time").get_text(" ")) if top and top.select_one(".time") else []
            loc = clean(card.select_one(".location").get_text(" ")) if card.select_one(".location") else ""
            buy = card.select_one("a.btn-order[href]")
            shows = [(d, t, loc, buy["href"] if buy else "") for t in (tms or [""])]
        for d, tm, loc, buy in shows:
            if not d or (a["href"], d, tm) in seen:
                continue
            seen.add((a["href"], d, tm))
            out.append({"title": title, "date": d, "time": tm, "genre": "", "venue": "" if loc == "Steinmetz Hall" else loc, "url": a["href"],
                        "ticketUrl": buy, "note": " ".join([sub, presenter, *genres]).strip()})
    return out


def main(paths: list[str]) -> None:
    today = date.today()
    rows: dict[tuple, dict] = {}
    if OUT.exists():
        for r in json.loads(OUT.read_text(encoding="utf-8")):
            if r["date"] >= today.isoformat():
                rows[(r["url"], r["date"], r["time"])] = r
    n = 0
    for p in paths:
        for r in parse(Path(p).read_text(encoding="utf-8", errors="replace"), today):
            if r["date"] >= today.isoformat():
                rows[(r["url"], r["date"], r["time"])] = r
                n += 1
    data = sorted(rows.values(), key=lambda r: (r["date"], r["time"], r["title"]))
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{n} föreställningar lästa ur {len(paths)} sidor; {len(data)} kommande i {OUT}")


if __name__ == "__main__":
    main(sys.argv[1:])
