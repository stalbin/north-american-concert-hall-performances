"""Minnesota Orchestra (Orchestra Hall, Minneapolis) läses in för hand: minnesotaorchestra.org stänger ute automatiska
hämtningar (403, bot-skydd). Skyddet kringgås inte.

Öppna konsertlistan i webbläsaren och spara sidan (Spara sida som, hela sidan) i Hämtade filer:
  https://www.minnesotaorchestra.org/tickets/calendar/classical  -> "Classical - Minnesota Orchestra.html"
Kör sedan:  python3 scraper/manual/minnesota_from_html.py ~/Downloads/*Minnesota\\ Orchestra.html
Skriver scraper/manual/minnesota-orchestra.json, som hämtningen läser (fetch_manual). Program som redan finns i filen
behålls om de inte finns på de nya sidorna, och de som spelats klart faller bort.

Varje program är ett kort (div.event-item) med förled ("Nordic Soundscapes Festival"), titel och spelperiod
("Fri Sep 25 — Sat Sep 26, 2026"). Listan har inte klockslagen, så varje program visas en gång med spelperioden.
Filmkonserter ("Movies & Music") tas inte med.
"""
from __future__ import annotations

import json
import re
import sys
from datetime import date
from pathlib import Path

from bs4 import BeautifulSoup

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nso_from_html import span  # noqa: E402  samma datumformat när veckodagarna tagits bort

OUT = Path(__file__).resolve().parent / "minnesota-orchestra.json"
_DAYS = re.compile(r"\b(Mon|Tue|Wed|Thu|Fri|Sat|Sun)[a-z]*\.?\s+")
_SKIP_PREFIX = re.compile(r"movies|film", re.I)


def clean(s: str) -> str:
    return re.sub(r"\s+", " ", s or "").strip()


def parse(html: str) -> list[dict]:
    soup = BeautifulSoup(html, "lxml")
    out, seen = [], set()
    for body in soup.select(".event-item__body"):
        a = body.find_parent("a", href=True)
        t, d = body.select_one(".event-item__title"), body.select_one(".event-item__date")
        if not a or not t or not d or a["href"] in seen:
            continue
        seen.add(a["href"])
        pre = clean(body.select_one(".event-item__prefix").get_text(" ")) if body.select_one(".event-item__prefix") else ""
        if _SKIP_PREFIX.search(pre):
            continue
        sp = span(_DAYS.sub("", clean(d.get_text(" "))))
        if not sp:
            continue
        title = clean(t.get_text(" "))
        if pre:
            title = f"{pre.rstrip(':')}: {title}"
        out.append({
            "title": title, "date": sp[0], "lastDate": sp[1], "time": "",
            "genre": "Opera" if re.search(r"tosca|opera", title, re.I) else
                     "Kör & vokal" if re.search(r"messiah|requiem|oratorio|the bells", title, re.I) else "Orkester",
            "venue": "", "url": a["href"], "ticketUrl": "",
            "note": f"period:{sp[2]} |" if sp[2] else "",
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
