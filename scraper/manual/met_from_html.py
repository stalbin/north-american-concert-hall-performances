"""Gör om sparade månadssidor från Metropolitan Operas kalender till scraper/manual/met-opera.json.

Mets webbplats har väntekö och robotkontroll, så den läses inte automatiskt. I stället öppnar en människa
https://www.metopera.org/calendar/ i sin vanliga webbläsare, sparar varje månad (Ctrl+S) och kör:

    python3 scraper/manual/met_from_html.py ~/Downloads/"Calendar _ Metropolitan Opera"*.html

Alla tider är östamerikansk tid (ET), som är Mets lokala tid. Gör om när Met lägger ut nästa säsong.
"""
import json
import re
import sys
from datetime import date
from pathlib import Path

from bs4 import BeautifulSoup

MONTHS = {m: i + 1 for i, m in enumerate(["january", "february", "march", "april", "may", "june", "july", "august",
                                            "september", "october", "november", "december"])}
# Radio, bio och visningar räknas inte som föreställningar på scen (om sidan sparades med filtret "All Events")
SKIP = re.compile(r"\btours?\b|backstage|gala dinner|in cinemas|on radio|siriusxm|broadcast|live in hd", re.I)


def to_24h(t: str) -> str:
    m = re.match(r"(\d{1,2}):(\d{2})\s*([AP])M", t.strip(), re.I)
    if not m:
        return ""
    h = int(m.group(1)) % 12 + (12 if m.group(3).upper() == "P" else 0)
    return f"{h:02d}:{m.group(2)}"


def parse(html: str) -> list[dict]:
    soup = BeautifulSoup(html, "lxml")
    text = soup.get_text(" ")
    m = re.search(r"\b(January|February|March|April|May|June|July|August|September|October|November|December)\s+(20\d\d)\b", text)
    if not m:
        return []
    year, month = int(m.group(2)), MONTHS[m.group(1).lower()]
    out = []
    for day in soup.select("li.ace-cal-grid-day"):
        if "ace-cal-grid-day-inactive" in (day.get("class") or []):
            continue  # dagar från grannmånaderna
        d = day.select_one(".ace-cal-grid-day-date")
        if not d or not d.get_text(strip=True).isdigit():
            continue
        iso = date(year, month, int(d.get_text(strip=True))).isoformat()
        for group in day.select(".ace-cal-grid-time-group"):
            hdr = group.select_one(".ace-cal-grid-time-header")
            tm = to_24h(hdr.get_text(" ", strip=True)) if hdr else ""
            for ev in group.select(".ace-cal-grid-event"):
                a = ev.select_one("a.ace-cal-grid-event-name")
                if not a:
                    continue
                title = re.sub(r"\s+", " ", a.get_text(" ", strip=True))
                if SKIP.search(title):
                    continue
                buy = ev.select_one(".ace-cal-grid-event-cta a[href]")
                cls = " ".join(ev.get("class") or []) + " " + ev.get_text(" ", strip=True)
                status = "utsalt" if re.search(r"sold.?out", cls, re.I) else ("installt" if re.search(r"cancel", cls, re.I) else "")
                # American Ballet Theatre gästar Met på våren/sommaren ("Swan Lake - ABT", "Manon - ABT")
                genre = "Balett/dans" if re.search(r"\bABT\b", title) else (
                    "Konsert" if re.search(r"symphony|concert|jubilee|recital", title, re.I) else "")
                out.append({"title": title, "date": iso, "time": tm, "venue": "Metropolitan Opera House", "genre": genre,
                            "url": a.get("href", ""), "ticket_url": buy["href"] if buy else "", "status": status})
    return out


def main(paths: list[str]) -> None:
    rows, seen = [], set()
    for p in paths:
        for r in parse(Path(p).read_text(encoding="utf-8", errors="replace")):
            k = (r["title"], r["date"], r["time"])
            if k not in seen:
                seen.add(k)
                rows.append(r)
    rows.sort(key=lambda r: (r["date"], r["time"]))
    out = Path(__file__).with_name("met-opera.json")
    out.write_text(json.dumps({"source": "https://www.metopera.org/calendar/", "updated": date.today().isoformat(),
                               "note": "Inläst för hand från Mets kalender (met_from_html.py). Tider i ET.",
                               "performances": rows}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(len(rows), "föreställningar", rows[0]["date"] if rows else "", "–", rows[-1]["date"] if rows else "", "->", out)


if __name__ == "__main__":
    main(sys.argv[1:])
