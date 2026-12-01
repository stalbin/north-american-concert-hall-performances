"""Orquesta Sinfónica de Minería läses in för hand: mineria.org.mx stänger anslutningen för automatiska hämtningar.

Öppna konsertsidan i webbläsaren och spara den (Spara sida som, hela sidan) i Hämtade filer:
  https://mineria.org.mx/conciertos/  -> "Conciertos _ Sinfónica de Minería.html"
Kör sedan:  python3 scraper/manual/mineria_from_html.py ~/Downloads/Conciertos\\ _\\ Sinfónica\\ de\\ Minería.html
Skriver scraper/manual/sinfonica-mineria.json, som hämtningen läser (fetch_manual). Konserter som redan finns i filen
behålls om de inte finns på den nya sidan, och de som passerat faller bort.

Sidan (WordPress med JetEngine) listar ett kort per konsert (div.jet-listing-grid__item) med veckodag, dag och månad på
spanska utan årtal ("martes 1 diciembre 8:00 pm"), titel (h2), kategori, sal, "Ver detalles" (konsertsidan) och
"Comprar Boletos" (UNAM:s biljettsystem). Året blir det närmaste kommande.
"""
from __future__ import annotations

import json
import re
import sys
from datetime import date, timedelta
from pathlib import Path

from bs4 import BeautifulSoup

OUT = Path(__file__).resolve().parent / "sinfonica-mineria.json"
_MONTHS = {m: i for i, m in enumerate(["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
                                        "septiembre", "octubre", "noviembre", "diciembre"], 1)}
_WHEN = re.compile(r"(?:lunes|martes|mi[eé]rcoles|jueves|viernes|s[aá]bado|domingo)\s+(\d{1,2})\s+("
                   + "|".join(_MONTHS) + r")\s+(\d{1,2}):(\d\d)\s*([ap])\.?\s*m", re.I)


def clean(s: str) -> str:
    return re.sub(r"[\s﻿\xa0]+", " ", s or "").strip()


def parse(html: str, today: date) -> list[dict]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for item in soup.select("div.jet-listing-grid__item"):
        h = item.select_one("h2")
        m = _WHEN.search(clean(item.get_text(" ")))
        if not (h and m):
            continue
        d = date(today.year, _MONTHS[m.group(2).lower()], int(m.group(1)))
        if d < today - timedelta(days=60):
            d = d.replace(year=today.year + 1)
        if d < today:
            continue
        title = clean(h.get_text(" "))
        terms = [clean(t.get_text(" ")) for t in item.select(".jet-listing-dynamic-terms__link")]
        venue = next((t for t in terms if re.search(r"sala|teatro|auditorio|palacio|plaza|iglesia", t, re.I)), "")
        more = next((a["href"] for a in item.select("a[href]") if "detalle" in a.get_text().lower()), "")
        buy = next((a["href"] for a in item.select("a[href]") if "boleto" in a.get_text().lower()), more)
        tm = f"{int(m.group(3)) % 12 + (12 if m.group(5).lower() == 'p' else 0):02d}:{m.group(4)}"
        genre = "Kör & vokal" if re.search(r"coro|réquiem|requiem|mes[ií]as", title, re.I) else "Orkester"
        out.append({"title": title, "date": d.isoformat(), "time": tm, "genre": genre,
                    "venue": "" if venue == "Sala Nezahualcóyotl" else venue,
                    "url": more or "https://mineria.org.mx/conciertos/", "ticketUrl": buy or more, "note": ""})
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
            rows[(r["url"], r["date"], r["time"])] = r
            n += 1
    data = sorted(rows.values(), key=lambda r: (r["date"], r["time"], r["title"]))
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{n} föreställningar lästa ur {len(paths)} sidor; {len(data)} kommande i {OUT}")


if __name__ == "__main__":
    main(sys.argv[1:])
