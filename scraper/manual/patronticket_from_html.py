"""Hus som säljer biljetter i Salesforce (PatronTicket, adresser som <namn>.my.salesforce-sites.com/ticket/) läses in
för hand: evenemangslistan byggs med JavaScript och har inget öppet API.

Öppna biljettsidans evenemangslista i webbläsaren och spara den (Spara sida som, hela sidan) i Hämtade filer, t.ex.
  https://delawaresymphony.my.salesforce-sites.com/ticket/#/  -> "Events for Delaware Symphony Orchestra.html"
Kör sedan, med husets id ur houses.py:
  python3 scraper/manual/patronticket_from_html.py delaware-symphony ~/Downloads/Events\\ for\\ Delaware\\ Symphony\\ Orchestra.html
Skriver scraper/manual/<hus-id>.json, som hämtningen läser (fetch_manual). Konserter som redan finns i filen behålls om de
inte finns på den nya sidan, och de som passerat faller bort.

Listan: li.media med rubrik (h4 a, länk till evenemanget), och i husets egen text datumrader
("April 23, 2027 (Wilmington)", ibland "Friday, May 7, 2027 at 7:30 PM") och medverkande (h6). Står det bara ett datum
utan klockslag lämnas tiden tom.
"""
from __future__ import annotations

import json
import re
import sys
from datetime import date, datetime
from pathlib import Path

from bs4 import BeautifulSoup

DIR = Path(__file__).resolve().parent
_DATE = re.compile(r"^(?:[A-Z][a-z]+day,?\s+)?([A-Z][a-z]+)\.?\s+(\d{1,2}),?\s+(\d{4})"
                   r"(?:\s*(?:at|@|,|\||–|-)?\s*(\d{1,2}(?::\d\d)?\s*[ap]\.?m\.?))?\s*(?:\((.+?)\))?", re.I)


def clean(s: str) -> str:
    return re.sub(r"[\s﻿\xa0]+", " ", s or "").strip()


def _hm(t: str) -> str:
    m = re.match(r"(\d{1,2})(?::(\d\d))?\s*([ap])", t or "", re.I)
    if not m:
        return ""
    return f"{int(m.group(1)) % 12 + (12 if m.group(3).lower() == 'p' else 0):02d}:{m.group(2) or '00'}"


def parse(html: str) -> list[dict]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for li in soup.select("li.media"):
        a = li.select_one("h4 a[href], .media-heading a[href]")
        if not a:
            continue
        title = clean(a.get_text(" "))
        body = li.select_one(".pts-custom-content") or li
        lines = [clean(x) for x in body.get_text("\n").split("\n") if clean(x)]
        people = " • ".join(clean(h.get_text(" ")) for h in body.select("h5, h6") if clean(h.get_text(" ")))
        for ln in lines:
            m = _DATE.match(ln)
            if not m:
                continue
            try:
                d = datetime.strptime(f"{m.group(1)[:3]} {m.group(2)} {m.group(3)}", "%b %d %Y").date()
            except ValueError:
                continue
            out.append({"title": title, "date": d.isoformat(), "time": _hm(m.group(4) or ""), "genre": "",
                        "venue": clean(m.group(5) or ""), "url": a["href"], "ticketUrl": a["href"], "note": people[:300]})
    return out


def main(house: str, paths: list[str]) -> None:
    out_file = DIR / f"{house}.json"
    today = date.today().isoformat()
    rows: dict[tuple, dict] = {}
    if out_file.exists():
        for r in json.loads(out_file.read_text(encoding="utf-8")):
            if r["date"] >= today:
                rows[(r["url"], r["date"], r["time"])] = r
    n = 0
    for p in paths:
        for r in parse(Path(p).read_text(encoding="utf-8", errors="replace")):
            if r["date"] >= today:
                rows[(r["url"], r["date"], r["time"])] = r
                n += 1
    data = sorted(rows.values(), key=lambda r: (r["date"], r["time"], r["title"]))
    out_file.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{n} föreställningar lästa ur {len(paths)} sidor; {len(data)} kommande i {out_file}")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit("användning: patronticket_from_html.py <hus-id> <sparad sida.html> …")
    main(sys.argv[1], sys.argv[2:])
