"""Springfield Symphony Orchestra (Symphony Hall, Springfield MA) läses in för hand: springfieldsymphony.org bryter
anslutningen för automatiska hämtningar som säger vad de är (bot-skydd). Skyddet kringgås inte.

Öppna evenemangskalendern i webbläsaren och spara sidan (Spara sida som, hela sidan) i Hämtade filer:
  https://www.springfieldsymphony.org/events/  -> "Events from … – Springfield Symphony Orchestra.html"
Fler sidor (bläddra framåt) kan sparas med en siffra först i namnet (1…, 2…).
Kör sedan:  python3 scraper/manual/springfield_from_html.py ~/Downloads/*Springfield\\ Symphony\\ Orchestra.html
Skriver scraper/manual/springfield-symphony.json, som hämtningen läser (fetch_manual). Konserter som redan finns i filen
behålls om de inte finns på de nya sidorna, och de som passerat faller bort.

Kalendern är The Events Calendar i bildvyn: varje konsert är ett li.tribe-events-pro-photo__event med titel och länk,
datum (time[datetime="2026-12-12"]) och klockslag (time[datetime="16:00"]). Serien står i länken
(/event/classical-3/, /event/pops-1/); övriga är kammarkonserter (kvartett, kvintett, trio).
"""
from __future__ import annotations

import json
import re
import sys
from datetime import date
from pathlib import Path

from bs4 import BeautifulSoup

OUT = Path(__file__).resolve().parent / "springfield-symphony.json"


def clean(s: str) -> str:
    return re.sub(r"[\s\ufeff]+", " ", s or "").strip()


def genre(title: str, url: str) -> str:
    if re.search(r"choral|chorus|requiem|messiah", title, re.I):
        return "Kör & vokal"
    if re.search(r"/event/(classical|pops)-", url):
        return "Orkester"
    if re.search(r"quartet|quintet|trio|duo|sextet|octet", f"{title} {url}", re.I):
        return "Kammarmusik"
    return ""


def parse(html: str) -> list[dict]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for li in soup.select("li.tribe-events-pro-photo__event"):
        a = li.select_one("a.tribe-events-pro-photo__event-title-link[href]")
        d = li.select_one("time.tribe-events-pro-photo__event-date-tag-datetime[datetime]")
        if not (a and d):
            continue
        times = [t["datetime"] for t in li.select(".tribe-events-pro-photo__event-datetime time[datetime]")
                 if re.match(r"^\d\d:\d\d$", t["datetime"])]
        title, url = clean(a.get_text(" ")), a["href"]
        out.append({"title": title, "date": d["datetime"][:10], "time": times[0] if times else "",
                    "genre": genre(title, url), "venue": "", "url": url, "ticketUrl": url, "note": ""})
    return out


def main(paths: list[str]) -> None:
    today = date.today().isoformat()
    rows: dict[tuple, dict] = {}
    if OUT.exists():
        for r in json.loads(OUT.read_text(encoding="utf-8")):
            if r["date"] >= today:
                rows[(r["url"], r["date"], r["time"])] = r
    n = 0
    for p in paths:
        for r in parse(Path(p).read_text(encoding="utf-8", errors="replace")):
            if r["date"] >= today:
                rows[(r["url"], r["date"], r["time"])] = r
                n += 1
    data = sorted(rows.values(), key=lambda r: (r["date"], r["time"], r["title"]))
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{n} föreställningar lästa ur {len(paths)} sidor; {len(data)} kommande i {OUT}")


if __name__ == "__main__":
    main(sys.argv[1:])
