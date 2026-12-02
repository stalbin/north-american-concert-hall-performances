"""Egna hämtare för nordamerikanska hus där den generella hämtaren och TNEW inte räcker.
Alla läser samma öppna sidor eller JSON-flöden som husens egna kalendrar, utan inloggning eller nycklar."""
from __future__ import annotations

import html as _html
import re
from datetime import datetime, timedelta, timezone
from urllib.parse import urljoin
from zoneinfo import ZoneInfo

from bs4 import BeautifulSoup

from common import Performance, get_text, get_json, clean, iso_to_local
from generic import guess_genre
from shared import _future

_SKIP = re.compile(r"\btours?\b|dinner|reception|\bball\b|auction|open house|talk|lecture|workshop|class\b|"
                   r"subscri|gift|donat|live in hd|camp\b", re.I)


# ---------------------------------------------------------------- San Francisco Opera
# Kalendern på sfopera.com läser /ace-api/events?startDate=…&endDate=… (JSON, en rad per föreställning).
SFO = "https://www.sfopera.com"


def parse_sf(rows: list[dict]) -> list[Performance]:
    tz = ZoneInfo("America/Los_Angeles")
    out = []
    for e in rows:
        name = clean(e.get("name"))
        if not name or e.get("hideFromCalendar") or _SKIP.search(name):
            continue
        ed = e.get("eventDate") or ""
        if not re.search(r"[+-]\d\d:\d\d$|Z$", ed):
            continue  # poster utan tidszon är gamla arkivposter
        d, t = iso_to_local(ed, tz)
        etype = (e.get("eventType") or "").lower()
        status = "utsalt" if (e.get("soldOut") or e.get("isSoldOut")) else (
            "fa-biljetter" if "limited" in (e.get("performanceNote") or "").lower() else "")
        detail = urljoin(SFO, e.get("viewDetailCtaUrl") or "/calendar/")
        out.append(Performance(
            house_id="sf-opera", title=name, date=d, time=t,
            genre="Konsert" if etype == "concert" else guess_genre({"title": name}, "Opera"),
            venue=clean(e.get("location") or ""), url=detail,
            ticket_url=urljoin(SFO, e["buyTicketCtaUrl"]) if e.get("buyTicketCtaUrl") else "", status=status,
        ))
    return out


def fetch_sf() -> list[Performance]:
    start = datetime.now(timezone.utc).date()
    rows = get_json(f"{SFO}/ace-api/events?startDate={start - timedelta(days=1)}&endDate={start + timedelta(days=550)}")
    return _future(parse_sf(rows), "America/Los_Angeles")


# ---------------------------------------------------------------- Canadian Opera Company, Toronto
# coc.ca hämtar sina föreställningar från ett öppet JSON-flöde (samma som webbplatsens kalender använder).
COC = "https://www.coc.ca"
COC_FEED = "https://d1ndd0kfyiplr2.cloudfront.net/Prod/events/18/40/Live"


def parse_coc(events: list[dict]) -> list[Performance]:
    tz = ZoneInfo("America/Toronto")
    out = []
    for e in events:
        title = clean(e.get("Title") or "")  # Prefix är serienamnet ("Free Concert Series / Lunchtime")
        if not title or e.get("IsDuplicate") or _SKIP.search(title):
            continue
        venue = clean((e.get("Venue") or {}).get("Title") or "")
        link = urljoin(COC, e.get("Link") or "/")
        for p in e.get("Performances") or []:
            d, t = iso_to_local(p.get("PerformanceDate") or "", tz)
            types = " ".join(x.get("Title", "") for x in (p.get("ProductionTypes") or []) + (p.get("Keywords") or []))
            g = guess_genre({"title": title}, "")
            if g == "Övrigt":
                g = "Konsert" if re.search(r"concert|recital", types, re.I) else "Opera"
            out.append(Performance(
                house_id="canadian-opera-company", title=title, date=d, time=t, genre=g, venue=venue, url=link,
                ticket_url=f"https://my.coc.ca/{e.get('ProductionSeasonNumber')}/{p.get('PerformanceNumber')}"
                if e.get("ProductionSeasonNumber") and p.get("PerformanceNumber") else "",
                status="utsalt" if p.get("Availability") == 0 and p.get("IsOnSale") else "",
            ))
    return out


def fetch_coc() -> list[Performance]:
    return _future(parse_coc(get_json(COC_FEED)), "America/Toronto")


# ---------------------------------------------------------------- Franska datum (Montréal, Québec)
_FR_MONTHS = {m: i + 1 for i, m in enumerate(["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
                                                "septembre", "octobre", "novembre", "décembre"])}
_FR_DT = re.compile(r"(\d{1,2})(?:er)?\s+(janvier|février|mars|avril|mai|juin|juillet|août|septembre|octobre|novembre|"
                    r"décembre)\s+(\d{4})\s*(?:-|–|à)\s*(\d{1,2})\s*h\s*(\d{2})?", re.I)


def _page_text(html: str) -> str:
    t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", html, flags=re.S)
    return _html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " | ", t)))


def fr_datetimes(text: str) -> list[tuple[str, str]]:
    """'1 mai 2027 - 19h30', '22 mai 2027 à 14 h 00' -> [('2027-05-01', '19:30'), …] (utan dubbletter)"""
    out = []
    for m in _FR_DT.finditer(text):
        v = (f"{m.group(3)}-{_FR_MONTHS[m.group(2).lower()]:02d}-{int(m.group(1)):02d}",
             f"{int(m.group(4)):02d}:{m.group(5) or '00'}")
        if v not in out:
            out.append(v)
    return out


def _h1(soup: BeautifulSoup) -> str:
    h = soup.find("h1")
    t = clean(h.get_text(" ")) if h else ""
    if not t:
        og = soup.find("meta", property="og:title")
        t = clean((og.get("content") or "").split(" – ")[0].split(" - ")[0]) if og else ""
    return t


def _label_value(text: str, label: str) -> str:
    m = re.search(label + r"\s*:?\s*(?:\|\s*)+([^|]{3,80})", text)
    return clean(m.group(1)) if m else ""


# ---------------------------------------------------------------- Opéra de Montréal
# /programmes listar produktionerna; varje produktionssida har föreställningarna ("1 mai 2027 - 19h30").
# Den engelska sidan (/en/…) ger den engelska titeln (Le Chevalier à la rose → Der Rosenkavalier).
ODM = "https://operademontreal.com"


def parse_odm_page(html: str, url: str) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    title = _h1(soup)
    text = _page_text(html)
    venue = _label_value(text, "Lieu")
    kind = _label_value(text, "Style d'opéra")
    g = "Konsert" if re.search(r"concert|récital", kind + " " + title, re.I) else guess_genre({"title": title}, "Opera")
    if "scolaire" in url or "scolaire" in kind.lower():
        g = "Barn & unga"
    return [Performance(house_id="opera-de-montreal", title=title, date=d, time=t, genre=g, venue=venue, url=url, ticket_url="")
            for d, t in fr_datetimes(text)]


def fetch_odm() -> list[Performance]:
    soup = BeautifulSoup(get_text(f"{ODM}/programmes"), "lxml")
    links = []
    for a in soup.find_all("a", href=True):
        u = urljoin(ODM, a["href"].strip()).split("#")[0].rstrip("/")
        if re.match(re.escape(ODM) + r"/programmes/[^/]+$", u) and u not in links:
            links.append(u)
    out = []
    for u in links[:25]:
        try:
            h = get_text(u)
        except Exception:
            continue
        rows = parse_odm_page(h, u)
        en = BeautifulSoup(h, "lxml").find("link", rel="alternate", hreflang=re.compile("^en"))
        en_url = en["href"] if en and en.get("href") else ""
        if not en_url:
            a = BeautifulSoup(h, "lxml").find("a", href=re.compile(r"operademontreal\.com/en/"))
            en_url = a["href"] if a else ""
        if rows and en_url and en_url.rstrip("/") != f"{ODM}/en":
            try:
                en_title = _h1(BeautifulSoup(get_text(en_url), "lxml"))
            except Exception:
                en_title = ""
            for p in rows:
                if en_title and en_title.lower() != p.title.lower():
                    p.titles = {"fr": p.title, "en": en_title}
                p.urls = {"fr": u, "en": en_url}
        out += rows
    return _future(out, "America/Toronto")


# ---------------------------------------------------------------- Opéra de Québec
# Startsidan länkar till produktionerna (/quoi-faire/<namn>/); där står varje föreställning ("15 mai 2027 à 19 h 30").
OQ = "https://operadequebec.com"


def parse_oq_page(html: str, url: str) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    title = _h1(soup)
    title = title.title() if title.isupper() else title
    text = _page_text(html)
    venue = _label_value(text, "Lieu")
    return [Performance(house_id="opera-de-quebec", title=title, date=d, time=t,
                        genre=guess_genre({"title": title}, "Opera"), venue=venue, url=url,
                        ticket_url="https://am.ticketmaster.com/operadequebec/fr-ca/buy")
            for d, t in fr_datetimes(text)]


def fetch_oq() -> list[Performance]:
    soup = BeautifulSoup(get_text(OQ + "/"), "lxml")
    links = []
    for a in soup.find_all("a", href=True):
        u = urljoin(OQ, a["href"].strip()).split("#")[0]
        if re.match(re.escape(OQ) + r"/quoi-faire/[^/]+/?$", u) and u not in links:
            links.append(u)
    out = []
    for u in links[:15]:
        try:
            out += parse_oq_page(get_text(u), u)
        except Exception:
            continue
    return _future(out, "America/Toronto")


# ---------------------------------------------------------------- Manuellt inlästa säsonger
# Hus vars webbplats inte går att läsa automatiskt (t.ex. Metropolitan Opera, som har väntekö och robotkontroll)
# kan läggas in för hand i scraper/manual/<hus-id>.json. Filen läses av en människa från husets egen kalender
# och uppdateras några gånger per säsong. Format:
#   {"source": "…", "updated": "2026-11-29", "performances": [
#       {"title": "Jenůfa", "date": "2026-12-04", "time": "19:30", "venue": "", "url": "…", "genre": "Opera"}, …]}
import json as _json
from pathlib import Path as _Path

MANUAL_DIR = _Path(__file__).resolve().parent.parent / "manual"


def fetch_manual(house_id: str, tz: str) -> list[Performance]:
    path = MANUAL_DIR / f"{house_id}.json"
    data = _json.loads(path.read_text(encoding="utf-8"))
    out = []
    for r in data.get("performances", []):
        out.append(Performance(
            house_id=house_id, title=r["title"], date=r["date"], time=r.get("time", ""),
            genre=r.get("genre") or guess_genre({"title": r["title"]}, "Opera"), venue=r.get("venue", ""),
            url=r.get("url") or data.get("source", ""), ticket_url=r.get("ticket_url", ""),
            status=r.get("status", ""), note=r.get("note", ""),
        ))
    return _future(out, tz)


CUSTOM = {
    "met-opera": lambda: fetch_manual("met-opera", "America/New_York"),
    "sf-opera": fetch_sf,
    "canadian-opera-company": fetch_coc,
    "opera-de-montreal": fetch_odm,
    "opera-de-quebec": fetch_oq,
}
