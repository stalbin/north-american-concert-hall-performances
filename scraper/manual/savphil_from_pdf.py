"""Savannah Philharmonic (Lucas Theatre for the Arts) läses in för hand: savannahphilharmonic.org svarar 403 på
automatiska hämtningar (bot-skydd). Skyddet kringgås inte.

Ladda ner säsongsöversikten (pdf) från webbplatsen i webbläsaren till Hämtade filer, t.ex.
  "SAVPHIL-26-27-Season-at-a-Glance.pdf"
Kör sedan:  python3 scraper/manual/savphil_from_pdf.py ~/Downloads/SAVPHIL-26-27-Season-at-a-Glance.pdf
Kräver pdftotext (poppler-utils). Skriver scraper/manual/savannah-philharmonic.json, som hämtningen läser
(fetch_manual). Konserter som redan finns i filen behålls om de inte finns i den nya pdf:en, och de som passerat
faller bort.

Pdf:en (pdftotext -layout) har två spalter: till vänster rubrik (versaler), datumrad ("Saturday, December 5, 2026 .
7:30pm"), sal och medverkande; till höger programmet ("BRAHMS A German Requiem") eller en kort text.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from datetime import date, datetime
from pathlib import Path

OUT = Path(__file__).resolve().parent / "savannah-philharmonic.json"
URL = "https://savannahphilharmonic.org/"
HALL = "The Lucas Theatre for the Arts"
_DATE = re.compile(r"^[A-Z][a-z]+day,\s+([A-Z][a-z]+)\s+(\d{1,2}),\s+(\d{4})\s*[.·]\s*(\d{1,2}(?::\d\d)?)\s*([ap])m", re.I)
_SMALL = {"a", "an", "and", "the", "of", "to", "in", "on", "at", "by", "for", "from", "with"}
_SPLIT = 60  # högerspalten börjar ungefär här


def clean(s: str) -> str:
    return re.sub(r"\s+", " ", s or "").strip()


def title_case(s: str) -> str:
    out = []
    for i, w in enumerate(s.split(" ")):
        lw = w.lower()
        out.append(lw if i and lw in _SMALL else w[:1].upper() + w[1:].lower() if w.isupper() else w)
    return " ".join(out).replace("’S", "’s").replace("'S", "'s")


def parse(text: str) -> list[dict]:
    lines = text.split("\n")
    stop = next((i for i, ln in enumerate(lines) if "Easy Ways" in ln), len(lines))  # sedan beställningsformuläret
    rows = [(clean(ln[:_SPLIT]), clean(ln[_SPLIT:])) for ln in lines[:stop]]
    out = []
    idx = [i for i, (l, _) in enumerate(rows) if _DATE.match(l)]
    for k, i in enumerate(idx):
        j = i - 1
        while j >= 0 and not rows[j][0]:
            j -= 1
        title = title_case(rows[j][0]) if j >= 0 else ""
        start = j if j >= 0 else i
        end = idx[k + 1] - 1 if k + 1 < len(idx) else len(rows)
        while end > i and not (k + 1 < len(idx) and rows[end][0]) and k + 1 < len(idx):
            end -= 1  # nästa rubrik hör till nästa konsert
        left = [l for l, _ in rows[i + 1:end] if l]
        right = " ".join(r for _, r in rows[start:end] if r)
        m = _DATE.match(rows[i][0])
        d = datetime.strptime(f"{m.group(1)[:3]} {m.group(2)} {m.group(3)}", "%b %d %Y").date().isoformat()
        hm = m.group(4) if ":" in m.group(4) else m.group(4) + ":00"
        h, mi = (int(x) for x in hm.split(":"))
        tm = f"{h % 12 + (12 if m.group(5).lower() == 'p' else 0):02d}:{mi:02d}"
        venue = left[0] if left and re.search(r"theat|hall|church|center|centre", left[0], re.I) else ""
        people = [x for x in left if x != venue]
        choral = re.search(r"chorus|requiem|te deum|messiah", f"{title} {right} {' '.join(people)}", re.I)
        out.append({"title": title, "date": d, "time": tm, "genre": "Kör & vokal" if choral else "Orkester",
                    "venue": "" if venue == HALL else venue, "url": URL, "ticketUrl": URL,
                    "note": clean(f"{'; '.join(people)}. {right}")[:300]})
    return out


def main(paths: list[str]) -> None:
    today = date.today().isoformat()
    rows: dict[tuple, dict] = {}
    if OUT.exists():
        for r in json.loads(OUT.read_text(encoding="utf-8")):
            if r["date"] >= today:
                rows[(r["date"], r["time"])] = r
    n = 0
    for p in paths:
        text = subprocess.run(["pdftotext", "-layout", p, "-"], capture_output=True, text=True, check=True).stdout
        for r in parse(text):
            if r["date"] >= today:
                rows[(r["date"], r["time"])] = r
                n += 1
    data = sorted(rows.values(), key=lambda r: (r["date"], r["time"], r["title"]))
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{n} föreställningar lästa ur {len(paths)} filer; {len(data)} kommande i {OUT}")


if __name__ == "__main__":
    main(sys.argv[1:])
