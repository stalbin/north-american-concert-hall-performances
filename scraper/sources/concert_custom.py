"""Egna hämtare för konserthus där de gemensamma hämtarna inte räcker (North American Concert Halls).

Varje hämtare tar (house, cfg) och returnerar Performance-objekt. Kategorier från huset läggs i genre och kortets
övriga text (medverkande, program) i note; cards.finish gör sedan om det till appens genrer och tar bort pop m.m.

Bara öppna sidor och webbplatskartor som husens egna webbplatser publicerar läses. Bot-skydd, köer och captchas
kringgås inte, och inga API-nycklar läses ut ur webbplatsernas kod.
"""
from __future__ import annotations

import html as _html
import json
import re
import time as _time
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.parse import urljoin
from zoneinfo import ZoneInfo

from bs4 import BeautifulSoup

from common import Performance, get_text, get_json, clean, today_in, iso_to_local, _session
from generic import events_from_jsonld, jsonld_objects, _walk, parse_start

_DELAY = 0.3
MANUAL_DIR = Path(__file__).resolve().parent.parent / "manual"


def _j(url: str, **kw):
    d = get_json(url, **kw)
    _time.sleep(_DELAY)
    return d


def _soup(url: str) -> BeautifulSoup:
    return BeautifulSoup(get_text(url), "lxml")


def _de_perf(house, title, d, tm="", genre="", venue="", url="", note="", status=""):
    return Performance(house_id=house["id"], title=clean(title), date=d, time=tm, genre=genre, venue=clean(venue),
                       url=url, note=clean(note)[:300], status=status)


def fetch_manual(house: dict, cfg: dict) -> list[Performance]:
    """scraper/manual/<hus-id>.json: en lista med {title, date, time, genre, venue, url}. För hus som stänger ute
    automatiska hämtningar: sidan sparas för hand i webbläsaren och läses om till JSON."""
    f = MANUAL_DIR / f"{house['id']}.json"
    rows = json.loads(f.read_text(encoding="utf-8"))
    return [Performance(house_id=house["id"], title=r["title"], date=r["date"], time=r.get("time", ""),
                        genre=r.get("genre", ""), venue=r.get("venue", ""), url=r.get("url", house["web"]),
                        ticket_url=r.get("ticketUrl", ""), status=r.get("status", ""), note=r.get("note", ""))
            for r in rows]


# ---------------------------------------------------------------- webbplatskartor

def sitemap_urls(url: str, depth: int = 2) -> list[tuple[str, str]]:
    """(adress, lastmod) för alla sidor i en webbplatskarta; sitemap-index följs ett par nivåer ned."""
    x = get_text(url)
    _time.sleep(_DELAY)
    out = []
    for block in re.findall(r"<(?:url|sitemap)>(.*?)</(?:url|sitemap)>", x, re.S):
        loc = re.search(r"<loc>\s*(?:<!\[CDATA\[)?([^<\]\s]+)", block)
        if not loc:
            continue
        lm = re.search(r"<lastmod>\s*([^<\s]+)", block)
        u = _html.unescape(loc.group(1))
        if "<sitemap>" in x and depth > 0 and (u.endswith(".xml") or "sitemap" in u.rsplit("/", 1)[-1]):
            out += sitemap_urls(u, depth - 1)
        else:
            out.append((u, lm.group(1) if lm else ""))
    return out


def fetch_spektrix(house: dict, cfg: dict) -> list[Performance]:
    domain, client = cfg["spektrix"]
    base = f"https://{domain}/{client}/api/v3"
    today = today_in(house["tz"]).isoformat()
    events = {e["id"]: e for e in _j(f"{base}/events") if (e.get("lastInstanceDateTime") or "")[:10] >= today}
    out = []
    for inst in _j(f"{base}/instances"):
        start = inst.get("start") or ""
        ev = events.get((inst.get("event") or {}).get("id"))
        if not ev or start[:10] < today or str(inst.get("cancelled")) == "True":
            continue
        cats = " ".join(str(v) for k, v in ev.items()
                        if k.startswith("attribute_") and re.search(r"Code|Genre|Type|Segment|Categor|Series", k) and v
                        and not re.search(r"Finance|ADUK|Offer|Trigger", k))
        venue = clean(ev.get("attribute_Venue") or "")
        url = ev.get("webUrl") or ev.get("attribute_EventPageURL") or house["web"]
        out.append(Performance(
            house_id=house["id"], title=clean(ev.get("name")), date=start[:10], time=start[11:16], genre=cats,
            venue="" if not venue or house["name"].split()[0] in venue else venue, url=url, ticket_url="",
            note=" ".join([cats, clean(ev.get("description") or "")[:300], clean(ev.get("attribute_TicketTextTopTagLine") or "")]),
        ))
    return out


def fetch_tribe(house: dict, cfg: dict) -> list[Performance]:
    url = f"{cfg['tribe']}/wp-json/tribe/events/v1/events?per_page=50&start_date={today_in(house['tz']).isoformat()}"
    if cfg.get("tribe_cats"):
        url += "&categories=" + cfg["tribe_cats"]
    skip = re.compile(cfg.get("tribe_skip") or r"(?!x)x", re.I)
    out, seen = [], set()
    for _ in range(40):
        d = _j(url)
        for e in d.get("events") or []:
            cats = [clean(c.get("name")) for c in e.get("categories") or []]
            # "Subscription"/"Featured" är seriemärken, inte innehåll ("subscription" stoppas annars som säsongskort)
            cats = [c for c in cats if not re.fullmatch(r"(?:subscription|featured)(?: series| concerts?)?", c, re.I)]
            raw = clean(e.get("title"))
            m = re.match(r"(.*?)\s*/\s*([A-ZÆØÅ ]{4,})$", raw)  # "… / VENTELISTE": biljettläget, inte titeln
            title, flag = (m.group(1), m.group(2)) if m else (raw, "")
            m = re.match(r"(.*?)\s+(Loppuunmyyty|Utsåld)$", title, re.I)  # Kymi Sinfonietta: "JOULUKONSERTTI Loppuunmyyty"
            if m:
                title, flag = m.group(1), "udsolgt"
            if skip.search(raw + " " + " ".join(cats)):
                continue
            start = e.get("start_date") or ""
            key = (title, start)
            if key in seen or not start:
                continue
            seen.add(key)
            v = e.get("venue") if isinstance(e.get("venue"), dict) else {}
            venue = clean(re.sub(r"\(.*?\)", "", v.get("venue") or ""))
            if cfg.get("tribe_venue") and not re.search(cfg["tribe_venue"], venue, re.I):
                continue
            flag = flag.lower()
            times = [start[11:16]]
            if e.get("all_day"):  # heldagshändelse: klockslaget saknas i kalendern
                times = [""]
                if cfg.get("tribe_page_times"):  # Pasadena: "Event_Time 2:00pm & 8:00pm" på konsertsidan
                    try:
                        pg = BeautifulSoup(get_text(e["url"]), "lxml").get_text(" ")
                        _time.sleep(_DELAY)
                        mt = re.search(r"Event_Time\s+(.{0,60}?)(?:[A-Z][a-z]+_|$)", clean(pg))
                        found = [_hm12(x) for x in re.findall(r"\d{1,2}:\d\d\s*[ap]m", mt.group(1), re.I)] if mt else []
                        times = found or [""]
                    except Exception:  # noqa: BLE001
                        pass
            dates = [start[:10]]
            if cfg.get("tribe_and_dates"):  # El Paso: en händelse per program, "- January 22 and 23, 2027" i texten
                md = re.search(r"\b([A-Z][a-z]+)\s+(\d{1,2})((?:\s*(?:,|and|&)\s*\d{1,2})+),?\s+(\d{4})",
                               BeautifulSoup(e.get("description") or "", "html.parser").get_text(" "))
                if md:
                    for dd in re.findall(r"\d{1,2}", md.group(3)):
                        try:
                            x = datetime.strptime(f"{md.group(1)[:3]} {dd} {md.group(4)}", "%b %d %Y").date().isoformat()
                        except ValueError:
                            continue
                        if x > dates[0] and (title, x) not in seen:
                            dates.append(x)
                            seen.add((title, x))
            for dt, tm in ((dt, tm) for dt in dates for tm in times):
              out.append(Performance(
                house_id=house["id"], title=title, date=dt, time=tm,
                genre=" ".join([cfg.get("tribe_genre", "")] + cats).strip(), venue=venue, url=e.get("url") or house["web"],
                status="utsalt" if "venteliste" in flag or "udsolgt" in flag else ("fa-biljetter" if "få billetter" in flag else ""),
                note=" ".join(cats + [clean(e.get("description"))[:300]]),
              ))
        url = d.get("next_rest_url")
        if not url:
            break
        if cfg.get("tribe_cats") and "categories=" not in url:  # nästa-länken tappar kategorifiltret
            url += "&categories=" + cfg["tribe_cats"]
    return out


def fetch_tribe_list(house: dict, cfg: dict) -> list[Performance]:
    """The Events Calendar som HTML-lista (/events/lista/): article.tribe-events-calendar-list__event med
    time[datetime] och "dec 1 @ 19:00", rubrik h3 a; nästa sida via a.tribe-events-c-nav__next."""
    url, out = cfg["tribe_list"], []
    for _ in range(10):
        soup = _soup(url)
        for art in soup.select("article.tribe-events-calendar-list__event"):
            tm, a = art.select_one("time[datetime]"), art.select_one("h3 a[href]") or art.select_one("a[href]")
            if not tm or not a:
                continue
            hm = re.search(r"@\s*(\d{1,2}:\d\d)", clean(art.get_text(" ")))
            ven = art.select_one(".tribe-events-calendar-list__event-venue-title")
            out.append(_de_perf(house, a.get_text(" "), tm["datetime"][:10], hm.group(1) if hm else "", "",
                                clean(ven.get_text(" ")) if ven else "", a["href"]))
        nxt = soup.select_one("a.tribe-events-c-nav__next[href]")
        if not nxt:
            break
        url = nxt["href"]
        _time.sleep(_DELAY)
    return out





# ================================================================ Nordamerika

def _season_codes(tz: str) -> list[int]:
    """Startåren för innevarande och nästa säsong (säsongerna börjar på hösten): [2026, 2027] i december 2026."""
    t = today_in(tz)
    y = t.year if t.month >= 7 else t.year - 1
    return [y, y + 1]


_INSTR = (r"Piano|Pianist|Violin|Viola|Cello|Double Bass|Bass|Guitar|Harp|Harpsichord|Organ|Flute|Clarinet|Oboe|Bassoon|"
          r"Horn|Trumpet|Trombone|Percussion|Soprano|Mezzo-Soprano|Mezzo|Alto|Contralto|Countertenor|Tenor|Baritone|"
          r"Bass-Baritone|Conductor|Voice")


def _slug_title(slug: str) -> str:
    """"Yunchan-Lim-Piano" -> "Yunchan Lim, Piano" (Carnegie Halls adresser har titeln utan skiljetecken)."""
    t = clean(slug.replace("-", " "))
    m = re.match(rf"(.+?) ((?:{_INSTR})(?: and (?:{_INSTR}))?)$", t)
    if m and len(m.group(1).split()) >= 2:
        t = f"{m.group(1)}, {m.group(2)}"
    return t


# ---------------------------------------------------------------- Carnegie Hall, New York
# Programsidan byggs med JavaScript ur en söktjänst och konsertsidorna har bot-skydd, men webbplatskartan (som robots.txt
# pekar på) listar varje konsert som /Calendar/ÅÅÅÅ/MM/DD/<Titel>-<HHMM><AM|PM>. Datum, tid och titel tas därifrån.

_CH_RX = re.compile(r"https://www\.carnegiehall\.org/Calendar/(\d{4})/(\d\d)/(\d\d)/([^/?#]+?)-(\d{4})(AM|PM)(?=/|$)", re.I)


def fetch_carnegie(house: dict, cfg: dict) -> list[Performance]:
    today = today_in(house["tz"]).isoformat()
    seen, out = set(), []
    for u, _ in sitemap_urls("https://www.carnegiehall.org/sitemap.xml", 0):
        m = _CH_RX.match(u)
        if not m:
            continue
        d = f"{m.group(1)}-{m.group(2)}-{m.group(3)}"
        base = m.group(0)
        if d < today or base.lower() in seen:
            continue
        seen.add(base.lower())
        hh = int(m.group(5)[:2]) % 12 + (12 if m.group(6).upper() == "PM" else 0)
        out.append(Performance(house_id=house["id"], title=_slug_title(m.group(4)), date=d,
                               time=f"{hh:02d}:{m.group(5)[2:]}", url=base))
    return out


# ---------------------------------------------------------------- LA Phil, Hollywood Bowl, The Cleveland Orchestra
# Samma webbplattform: webbplatskartan event-instances listar varje konserttillfälle som
# /events/instances/<id>/<ÅÅÅÅ-MM-DD>/<titel>, och varje sådan sida har konserten som schema.org-Event (med tid i UTC
# och salen som Place). Bara kommande tillfällen hämtas.

_INST_RX = re.compile(r"/events/instances/[^/]+/(\d{4}-\d\d-\d\d)/")


def fetch_instances(house: dict, cfg: dict) -> list[Performance]:
    tz = ZoneInfo(house["tz"])
    today = today_in(tz)
    last = (today + timedelta(days=cfg.get("days", 420))).isoformat()
    urls = sorted({u for u, _ in sitemap_urls(cfg["instances"], 0)
                   if (m := _INST_RX.search(u)) and today.isoformat() <= m.group(1) <= last},
                  key=lambda u: _INST_RX.search(u).group(1))
    out, errors = [], 0
    for u in urls[:cfg.get("max_pages", 400)]:
        try:
            h = get_text(u)
        except Exception:  # noqa: BLE001
            errors += 1
            if errors > 10 and not out:
                raise
            continue
        _time.sleep(_DELAY)
        objs = [x for o in jsonld_objects(h) for x in _walk(o) if isinstance(x, dict)]
        places = {x.get("@id"): clean(x.get("name") or "") for x in objs if "Place" in str(x.get("@type"))}
        for x in objs:
            if "Event" not in str(x.get("@type")) or not x.get("startDate") or x.get("url", "").split("#")[0] != u:
                continue
            when = parse_start(x["startDate"], tz)
            if not when:
                continue
            loc = x.get("location") or {}
            venue = places.get(loc.get("@id"), "") if isinstance(loc, dict) else ""
            sup = x.get("superEvent") or {}
            page = (sup.get("@id") or "").split("#")[0] if isinstance(sup, dict) else ""
            status = "installt" if "cancel" in str(x.get("eventStatus") or "").lower() else ""
            out.append(Performance(house_id=house["id"], title=clean(_html.unescape(x.get("name") or "")),
                                   date=when[0], time=when[1], venue=venue, url=page or u, ticket_url=u,
                                   status=status, note=clean(_html.unescape(x.get("description") or ""))[:300]))
            break
    return out


# ---------------------------------------------------------------- New York Philharmonic, The Philadelphia Orchestra
# Samma webbplattform (Silverstripe): programsidorna i webbplatskartan har programmets första och sista föreställning
# i metataggarna start_date/end_date och datumen i text ("September 16 – 19"). Föreställningarna inom perioden laddas
# med JavaScript, så programmet visas en gång, på första dagen (eller idag om det redan har börjat), med perioden.

def _meta(h: str, name: str) -> str:
    m = re.search(rf'<meta[^>]+name="{name}"[^>]*content="([^"]*)"', h) or \
        re.search(rf'<meta[^>]+property="{name}"[^>]*content="([^"]*)"', h)
    return clean(_html.unescape(m.group(1))) if m else ""


def fetch_made(house: dict, cfg: dict) -> list[Performance]:
    tz = ZoneInfo(house["tz"])
    today = today_in(tz).isoformat()
    rx = re.compile(cfg["made_match"].format(*[f"{y % 100:02d}{(y + 1) % 100:02d}" for y in _season_codes(house["tz"])],
                                             *[f"{y}-{(y + 1) % 100:02d}" for y in _season_codes(house["tz"])]))
    skip = re.compile(cfg["made_skip"], re.I) if cfg.get("made_skip") else None
    urls = list(dict.fromkeys(u for u, _ in sitemap_urls(cfg["sitemap"], 1) if rx.search(u) and not (skip and skip.search(u))))
    out = []
    for u in urls[:cfg.get("max_pages", 250)]:
        try:
            h = get_text(u)
        except Exception:  # noqa: BLE001
            continue
        _time.sleep(_DELAY)
        start, end = _meta(h, "start_date"), _meta(h, "end_date")
        s, e = parse_start(start, tz), parse_start(end, tz)
        if not s:
            continue
        e = e or s
        if e[0] < today:
            continue
        title = _meta(h, "og:title") or _meta(h, "internal_title")
        title = re.sub(r"\s+-\s+[^-]*\d[^-]*-\s+NY Phil$", "", title)
        title = re.sub(r"\s+-\s+(NY Phil|The Philadelphia Orchestra)$", "", title)
        span = _meta(h, "date_description")
        d, t = (s[0], s[1]) if s[0] >= today else (today, "")
        note = f"period:{span} |" if e[0] != s[0] and span else ""
        out.append(Performance(house_id=house["id"], title=title, date=d, time=t, url=u,
                               note=" ".join([note, _meta(h, "description")]).strip()))
    return out


# ---------------------------------------------------------------- Boston Symphony Orchestra (Symphony Hall och Tanglewood)
# Webbplatskartan listar konsertsidorna (nyast ändrade först). Varje konsertsida har föreställningarna i
# biljettväljarens data (datum, tid och Unix-tid). Salen står på sidan; Tanglewood-konserterna visas under Tanglewood.

_BSO_CACHE: dict[str, list[dict]] = {}
_BSO_LOCK = __import__("threading").Lock()


def _polite_get(url: str, delay: float) -> str:
    """Hämtar långsamt; svarar servern 429 (för många anrop) väntar hämtaren och försöker igen några gånger."""
    for attempt in range(4):
        _time.sleep(delay)
        r = _session.get(url, timeout=30)
        if r.status_code == 429:
            wait = r.headers.get("Retry-After", "")
            _time.sleep(min(int(wait) if wait.isdigit() else 20 * (attempt + 1), 90))
            continue
        r.raise_for_status()
        r.encoding = r.encoding or "utf-8"
        return r.text
    r.raise_for_status()
    return ""


def _bso_rows(tz: ZoneInfo) -> list[dict]:
    with _BSO_LOCK:  # Symphony Hall och Tanglewood delar samma hämtning
        if "rows" not in _BSO_CACHE:
            _BSO_CACHE["rows"] = _bso_fetch(tz)
        return _BSO_CACHE["rows"]


def _bso_sitemap(url: str) -> list[tuple[str, str]]:
    x = _polite_get(url, 2)
    out = []
    for block in re.findall(r"<(?:url|sitemap)>(.*?)</(?:url|sitemap)>", x, re.S):
        loc = re.search(r"<loc>\s*([^<\s]+)", block)
        lm = re.search(r"<lastmod>\s*([^<\s]+)", block)
        if loc:
            out.append((_html.unescape(loc.group(1)), lm.group(1) if lm else ""))
    return out


def _bso_fetch(tz: ZoneInfo) -> list[dict]:
    since = (today_in(tz) - timedelta(days=400)).isoformat()
    subs = [u for u, _ in _bso_sitemap("https://www.bso.org/sitemaps-1-sitemap.xml") if "section-events-" in u]
    urls = []
    for sm in subs:
        page = [(u, lm) for u, lm in _bso_sitemap(sm) if "/events/" in u and u.startswith("https://www.bso.org/")]
        urls += [u for u, lm in page if lm[:10] >= since]
        if page and all(lm[:10] < since for _, lm in page):
            break  # nyast ändrade först: resten är äldre
    rows = []
    for u in list(dict.fromkeys(urls))[:300]:
        try:
            h = _polite_get(u, 1.5)
        except Exception:  # noqa: BLE001
            continue
        m = re.search(r':options="(\[.*?\])"', h, re.S)
        if not m:
            continue
        try:
            opts = json.loads(_html.unescape(m.group(1)))
        except ValueError:
            continue
        soup = BeautifulSoup(h, "lxml")
        title = _meta(h, "og:title") or (clean(soup.h1.get_text(" ")) if soup.h1 else "")
        title = re.sub(r"\s*\|\s*(BSO|Boston Symphony Orchestra|Tanglewood|Boston Pops)$", "", title)
        txt = clean(soup.get_text(" "))
        venue = next((v for v in ("Koussevitzky Music Shed", "Seiji Ozawa Hall", "Symphony Hall", "Tanglewood Learning Institute",
                                  "Linde Center", "Tanglewood") if v in txt), "")
        for o in opts:
            try:
                dt = datetime.fromtimestamp(int(o.get("utc")), tz)
            except (TypeError, ValueError):
                continue
            rows.append(dict(title=title, date=dt.date().isoformat(), time=dt.strftime("%H:%M"), url=u, venue=venue,
                             note=_meta(h, "description")))
    return rows


def fetch_bso(house: dict, cfg: dict) -> list[Performance]:
    tw = bool(cfg.get("tanglewood"))
    out = []
    for r in _bso_rows(ZoneInfo(house["tz"])):
        at_tw = bool(re.search(r"Tanglewood|Koussevitzky|Ozawa|Linde", r["venue"])) or "tanglewood" in r["url"]
        if at_tw == tw:
            out.append(Performance(house_id=house["id"], title=r["title"], date=r["date"], time=r["time"],
                                   venue="" if r["venue"] in ("Tanglewood", "Symphony Hall") else r["venue"],
                                   url=r["url"], note=r["note"]))
    return out


# ---------------------------------------------------------------- sidor ur webbplatskartan med schema.org-Event
# För WordPress-hus vars konsertsidor har JSON-LD men vars kalender byggs med JavaScript (t.ex. Vancouver Symphony).

def fetch_sitemap_jsonld(house: dict, cfg: dict) -> list[Performance]:
    tz = ZoneInfo(house["tz"])
    today = today_in(tz).isoformat()
    rx = re.compile(cfg["sm_match"])
    since = (today_in(tz) - timedelta(days=cfg.get("since_days", 3650))).isoformat()
    if cfg.get("links_from"):  # NAC Orchestra: konsertsidorna länkas från en översiktssida
        froms = cfg["links_from"] if isinstance(cfg["links_from"], list) else [cfg["links_from"]]
        urls = [urljoin(f, a["href"]).split("#")[0] for f in froms for a in _soup(f).select("a[href]")]
        urls = [u for u in urls if rx.search(u)]
    else:
        urls = [u for u, lm in sitemap_urls(cfg["sitemap"], 1) if rx.search(u) and (not lm or lm[:10] >= since)]
    out, seen = [], set()
    for u in list(dict.fromkeys(urls))[:cfg.get("max_pages", 250)]:
        try:
            h = get_text(u)
        except Exception:  # noqa: BLE001
            continue
        _time.sleep(_DELAY)
        # Radbrytningar inne i JSON-LD-strängarna (SF Performances) gör JSON:en ogiltig; utanför strängar är de bara mellanrum
        h = re.sub(r'(<script[^>]*ld\+json[^>]*>)(.*?)(</script>)',
                   lambda m: m.group(1) + re.sub(r"[\r\n\t]+", " ", m.group(2)) + m.group(3), h, flags=re.S)
        if cfg.get("local_times"):  # tiden är husets lokala tid men märkt som UTC ("19:30:00+0000" för en konsert kl. 19.30)
            h = re.sub(r'("startDate"\s*:\s*"[^"]+?)(?:\+00:?00|Z)"', r'\1"', h)
        for e in events_from_jsonld(h, u, tz):
            if e["date"] >= today and (e["title"], e["date"], e["time"]) not in seen:
                seen.add((e["title"], e["date"], e["time"]))
                out.append(Performance(house_id=house["id"], title=_html.unescape(e["title"]), date=e["date"], time=e["time"],
                                       venue=e["venue"][:80], url=e["url"] or u, ticket_url=e["ticket"], status=e["status"],
                                       genre=e.get("genre", ""), note=e.get("desc", "")))
    return out


# ---------------------------------------------------------------- WordPress-inläggstyper med JSON-LD på varje sida
# Jazz at Lincoln Center: /wp-json/wp/v2/concert ger konsertsidorna; varje sida har föreställningarna som schema.org-Event.

def fetch_wp_pages(house: dict, cfg: dict) -> list[Performance]:
    tz = ZoneInfo(house["tz"])
    today = today_in(tz).isoformat()
    links = []
    for t in cfg["wp_types"]:
        for page in range(1, 6):
            try:
                rows = _j(f"{cfg['wp']}/wp-json/wp/v2/{t}?per_page=100&page={page}&_fields=link,modified")
            except Exception:  # noqa: BLE001
                break
            links += [r["link"] for r in rows]
            if len(rows) < 100:
                break
    out = []
    for u in list(dict.fromkeys(links))[:cfg.get("max_pages", 200)]:
        try:
            h = get_text(u)
        except Exception:  # noqa: BLE001
            continue
        _time.sleep(_DELAY)
        if cfg.get("local_times"):  # tiden är husets lokala tid men märkt som UTC ("19:30:00+0000" för en konsert kl. 19.30)
            h = re.sub(r'("startDate"\s*:\s*"[^"]+?)(?:\+00:?00|Z)"', r'\1"', h)
        for e in events_from_jsonld(h, u, tz):
            if e["date"] >= today:
                out.append(Performance(house_id=house["id"], title=_html.unescape(e["title"]), date=e["date"], time=e["time"],
                                       venue=e["venue"][:80], url=e["url"] or u, ticket_url=e["ticket"], status=e["status"],
                                       genre=e.get("genre", ""), note=e.get("desc", "")))
    return out


# ---------------------------------------------------------------- The Cleveland Orchestra (samma plattform, utan tillfällen i kartan)
# Webbplatskartan events-1.xml listar konsertsidorna; varje sida har alla föreställningar som schema.org-Event med tid
# i UTC och salen som Place.

def fetch_event_pages(house: dict, cfg: dict) -> list[Performance]:
    tz = ZoneInfo(house["tz"])
    today = today_in(tz).isoformat()
    since = (today_in(tz) - timedelta(days=cfg.get("since_days", 500))).isoformat()
    urls = [u for u, lm in sitemap_urls(cfg["events"], 0) if "/events/" in u and (not lm or lm[:10] >= since)]
    out, seen = [], set()
    for u in list(dict.fromkeys(urls))[:cfg.get("max_pages", 250)]:
        try:
            h = get_text(u)
        except Exception:  # noqa: BLE001
            continue
        _time.sleep(_DELAY)
        objs = [x for o in jsonld_objects(h) for x in _walk(o) if isinstance(x, dict)]
        places = {x.get("@id"): clean(x.get("name") or "") for x in objs if "Place" in str(x.get("@type"))}
        main = next((x for x in objs if "Event" in str(x.get("@type")) and x.get("name")), None)
        if not main:
            continue
        title = clean(_html.unescape(main.get("name") or ""))
        for x in objs:
            if "Event" not in str(x.get("@type")) or not x.get("startDate"):
                continue
            when = parse_start(x["startDate"], tz)
            if not when or when[0] < today or (u, when) in seen:
                continue
            seen.add((u, when))
            loc = x.get("location") or main.get("location") or {}
            venue = places.get(loc.get("@id"), clean(loc.get("name") or "")) if isinstance(loc, dict) else ""
            out.append(Performance(house_id=house["id"], title=clean(_html.unescape(x.get("name") or "")) or title,
                                   date=when[0], time=when[1], venue=venue, url=u,
                                   status="installt" if "cancel" in str(x.get("eventStatus") or "").lower() else "",
                                   note=clean(_html.unescape(main.get("description") or ""))[:300]))
    return out


# ---------------------------------------------------------------- Música UNAM (Sala Nezahualcóyotl, OFUNAM), Ciudad de México
# Kalendersidan listar kommande konserter under datumrubriker ("jue 3 dic 2026"); varje konsert har tid ("8:00 p. m."),
# sal, titel och biljettlänk.

_ES_MON = {"ene": 1, "feb": 2, "mar": 3, "abr": 4, "may": 5, "jun": 6, "jul": 7, "ago": 8, "sep": 9, "sept": 9, "oct": 10,
           "nov": 11, "dic": 12}
_ES_DATE = re.compile(r"\b(?:lun|mar|mi[eé]|jue|vie|s[aá]b|dom)\.?\s+(\d{1,2})\s+(ene|feb|mar|abr|may|jun|jul|ago|sept?|oct|nov|dic)\.?\s+(\d{4})\b", re.I)


def _es_time(t: str) -> str:
    m = re.search(r"(\d{1,2})(?::(\d\d))?\s*([ap])\.?\s*m\.?", t, re.I)
    if m:
        hh = int(m.group(1)) % 12 + (12 if m.group(3).lower() == "p" else 0)
        return f"{hh:02d}:{m.group(2) or '00'}"
    m = re.search(r"\b(\d{1,2}):(\d\d)\s*h", t)
    return f"{int(m.group(1)):02d}:{m.group(2)}" if m else ""


def fetch_unam(house: dict, cfg: dict) -> list[Performance]:
    soup = _soup("https://musica.unam.mx/calendario/")
    out, day = [], ""
    for el in soup.find_all(True):
        if el.name in ("script", "style", "svg"):
            continue
        # datumrubriken: "jue" / "3" / "dic 2026" i tre egna rader
        own = clean(el.get_text(" ")) if "md:w-16" in (el.get("class") or []) else ""
        m = _ES_DATE.search(own) if own else None
        if m:
            day = f"{m.group(3)}-{_ES_MON[m.group(2).lower()]:02d}-{int(m.group(1)):02d}"
            continue
        if el.name == "div" and el.get("x-data", "").replace(" ", "") == "{show:false}" and day:
            meta = [clean(x.get_text(" ")) for x in el.select("div.lg\\:mb-2")]
            title_el = el.select_one("div.text-h4")
            if not title_el:
                continue
            raw = clean(title_el.get_text(" "))
            if re.search(r"charla|conferencia|clase magistral|taller", raw, re.I):
                continue  # charla previa: samtalet före konserten, som har en egen rad
            # "OFUNAM 90 años | Novena sinfonía de Beethoven | Tercera temporada 2026": säsong och serie bort
            parts = [p for p in raw.split(" | ") if not re.search(r"temporada|programa universitario|ciclo|serie\b", p, re.I)]
            title = " – ".join(parts) or raw
            a = el.select_one("a[href*='boletos'], a[href*='ordertickets']")
            out.append(Performance(house_id=house["id"], title=title, date=day, time=_es_time(meta[0]) if meta else "",
                                   genre="Orkester" if re.search(r"OFUNAM|Orquesta|Sinfónica", raw) else "",
                                   venue=meta[1] if len(meta) > 1 else "", url="https://musica.unam.mx/calendario/",
                                   ticket_url=a["href"] if a else "", note=clean(el.get_text(" "))[:300]))
    return out


# ---------------------------------------------------------------- Blue Note, New York
# Programsidans kalendervy (en månad i taget: ?calendar_view&month=M&yr=ÅÅÅÅ) har varje kväll med artist och set-tider.

def fetch_bluenote(house: dict, cfg: dict) -> list[Performance]:
    base = cfg["bluenote"]
    t = today_in(house["tz"])
    out = []
    for i in range(cfg.get("months", 6)):
        y, mth = t.year + (t.month - 1 + i) // 12, (t.month - 1 + i) % 12 + 1
        try:
            soup = _soup(f"{base}?calendar_view&month={mth}&yr={y}")
        except Exception:  # noqa: BLE001
            break
        _time.sleep(_DELAY)
        for td in soup.select("div.mini_calendar td"):
            dnum = td.select_one(".day")
            if not dnum or not dnum.get_text(strip=True).isdigit():
                continue
            d = f"{y}-{mth:02d}-{int(dnum.get_text(strip=True)):02d}"
            for show in td.select(".day-wrap"):
                a = show.select_one("h3 a[href]")
                if not a:
                    continue
                times = [_es_time(x.get_text(" ").replace("AM", "a.m.").replace("PM", "p.m.")) for x in show.select("time")]
                venue = clean(show.select_one(".venue").get_text(" ")) if show.select_one(".venue") else ""
                for tm in (times or [""]):
                    out.append(Performance(house_id=house["id"], title=clean(a.get_text(" ")), date=d, time=tm,
                                           venue="" if venue == "Blue Note Jazz Club" else venue, url=a["href"]))
    return out


# ---------------------------------------------------------------- Orquesta Filarmónica de Jalisco (Teatro Degollado, Guadalajara)
# Startsidan listar kommande program som article.concert: datum ("Domingo 06 de Diciembre del 2026"), tid ("12:30 h"),
# sal och medverkande i concert_info. Titeln är ofta bara "-", så programmets namn och dirigenten/solisterna används.

_ES_MONTHS = {"enero": 1, "febrero": 2, "marzo": 3, "abril": 4, "mayo": 5, "junio": 6, "julio": 7, "agosto": 8,
              "septiembre": 9, "setiembre": 9, "octubre": 10, "noviembre": 11, "diciembre": 12}


def fetch_ofj(house: dict, cfg: dict) -> list[Performance]:
    soup = _soup("https://ofj.com.mx/")  # startsidan: kommande program (programlistan visar en gammal säsong)
    out = []
    for art in soup.select("article.concert"):
        g = lambda sel: clean(art.select_one(sel).get_text(" ")) if art.select_one(sel) else ""  # noqa: E731
        m = re.search(r"(\d{1,2}) de (\w+) del? (\d{4})", g(".concert_date"), re.I)
        if not m or m.group(2).lower() not in _ES_MONTHS:
            continue
        d = f"{m.group(3)}-{_ES_MONTHS[m.group(2).lower()]:02d}-{int(m.group(1)):02d}"
        info = art.select_one(".concert_info")
        lines = [clean(p.get_text(" ")) for p in info.select("p")] if info else []
        lines = [x for x in lines if x]
        tm = next((_es_time(x) for x in lines if _es_time(x)), "")
        vm = next((m for x in lines if (m := re.search(r"\b((?:Teatro|Auditorio|Conjunto|Sala|Foro|Plaza|Templo|Catedral)\b.*?)"
                                                         r"(?:\s+Entrada\b|\s*\||$)", x))), None)
        venue = clean(vm.group(1)) if vm else ""
        people = [x for x in lines if re.search(r"\b(director|directora|piano|violín|violonchelo|soprano|tenor|barítono|"
                                                   r"mezzosoprano|fagot|flauta|clarinete|oboe|corno|trompeta|guitarra|arpa)\b", x, re.I)]
        title = g(".concert_title").strip(" -")
        prog = g(".concert_program")
        if not title:
            title = ", ".join(re.sub(r"\s+(director|directora)( titular| invitad[oa])?$", "", p, flags=re.I) for p in people[:2])
            title = f"{prog}: {title}" if prog and title else (prog or "Filarmónica de Jalisco")
        a = art.select_one("a[href]")
        out.append(Performance(house_id=house["id"], title=title, date=d, time=tm, genre="Orkester",
                               venue="" if "Degollado" in venue else venue,
                               url=urljoin("https://ofj.com.mx/conciertos-eventos/", a["href"]) if a else house["web"],
                               note=" ".join(lines)[:300]))
    return out


# ---------------------------------------------------------------- Chicago Symphony Orchestra (Symphony Center)
# Kalendern byggs med JavaScript, men serie-sidorna länkar till konsertsidorna (/performances/<säsong>/<serie>/<namn>/),
# och varje konsertsida har alla föreställningar som schema.org-MusicEvent. Tiden är Chicagos lokala tid men märkt som
# UTC ("19:30:00+00:00" för en konsert kl. 19.30), så märkningen tas bort.

_CSO_EVENT = re.compile(r'\{"name":\s*"((?:[^"\\]|\\.)*)",\s*"@type":\s*"MusicEvent",\s*"startDate":\s*"([^"]+)"'
                        r'(?:.*?"location":\s*\{"@type":\s*"Place",\s*"name":\s*"((?:[^"\\]|\\.)*)")?'
                        r'(?:.*?"offers":\s*\{[^}]*?"url":\s*"([^"]+)")?', re.S)


_CSO_SERIES = {"cso": "Orkester", "civic": "Orkester", "family": "Barn & familj", "chamber-music": "Kammarmusik",
               "piano-recital": "Recital", "jazz": "Jazz", "vocal": "Kör & vokal", "choral": "Kör & vokal"}


def fetch_cso(house: dict, cfg: dict) -> list[Performance]:
    tz = ZoneInfo(house["tz"])
    today = today_in(tz).isoformat()
    base = "https://chicagosymphony.org"
    links: list[str] = []
    for page in cfg["cso_pages"]:
        try:
            soup = _soup(base + page)
        except Exception:  # noqa: BLE001
            continue
        _time.sleep(_DELAY)
        links += [urljoin(base, a["href"]) for a in soup.select("a[href*='/performances/']")
                  if re.search(r"/performances/\d\d-\d\d/[^/]+/[^/]+/?$", a["href"])]
    out, seen = [], set()
    for u in list(dict.fromkeys(links))[:cfg.get("max_pages", 200)]:
        try:
            h = _html.unescape(get_text(u))
        except Exception:  # noqa: BLE001
            continue
        _time.sleep(_DELAY)
        for m in _CSO_EVENT.finditer(h):
            start = re.sub(r"(\+00:?00|Z)$", "", m.group(2))
            when = parse_start(start, tz)
            if not when or when[0] < today or (u, when) in seen:
                continue
            seen.add((u, when))
            venue = json.loads(f'"{m.group(3)}"') if m.group(3) else ""
            out.append(Performance(house_id=house["id"], title=json.loads(f'"{m.group(1)}"'), date=when[0], time=when[1],
                                   venue="" if venue == "Chicago Symphony Center" else venue, url=u,
                                   ticket_url=m.group(4) or "", genre=_CSO_SERIES.get(u.rstrip("/").split("/")[-2], "")))
    return out


# ---------------------------------------------------------------- The Phoenix Symphony (Symphony Hall)
# WordPress: alla konsertprogram finns i REST-API:t (/wp-json/wp/v2/shows, med serien i show_cat). Varje programsida
# har ett schema ("Schedule") med en rad per föreställning: "Saturday, April 17, 2027 7:30 PM" och biljettlänken.

_PHX_SERIES = {"chamber-series": "Kammarmusik", "classics-series": "Orkester", "jeanne-l-herberger-classical-series": "Orkester",
               "coffee-conversations-classics": "Orkester", "friday-coffee-classics": "Orkester",
               "conversations-classics": "Orkester", "coffee": "Orkester"}
_PHX_SKIP = {"films-series", "movies", "family-series"}  # pops-serien tas med (pop med symfoniorkester)
_PHX_ROW = re.compile(r"(?:Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day,\s+([A-Z][a-z]+ \d{1,2}, \d{4})(?:\s*-\s*([^<]*?))?\s+"
                      r"(\d{1,2}:\d\d\s*[AP]M)(.{0,600}?href=\"([^\"]+)\")?", re.S)


def _hm12(t: str) -> str:
    m = re.match(r"(\d{1,2}):(\d\d)\s*([AP])", t, re.I)
    return f"{int(m.group(1)) % 12 + (12 if m.group(3).upper() == 'P' else 0):02d}:{m.group(2)}" if m else ""


def fetch_phoenix(house: dict, cfg: dict) -> list[Performance]:
    base = cfg["wp"]
    today = today_in(house["tz"]).isoformat()
    cats = {c["id"]: c["slug"] for c in _j(f"{base}/wp-json/wp/v2/show_cat?per_page=100")}
    out, seen = [], set()
    for page in range(1, 6):
        try:
            shows = _j(f"{base}/wp-json/wp/v2/shows?per_page=100&page={page}&_fields=link,title,show_cat")
        except Exception:  # noqa: BLE001
            break
        for s in shows:
            slugs = {cats.get(i, "") for i in s.get("show_cat") or []}
            if slugs & _PHX_SKIP:
                continue
            genre = next((_PHX_SERIES[x] for x in slugs if x in _PHX_SERIES), "")
            try:
                h = get_text(s["link"])
            except Exception:  # noqa: BLE001
                continue
            _time.sleep(_DELAY)
            i = h.find('id="schedule"')
            if i < 0:
                continue
            seg = h[i:i + 20000]
            seg = seg[:seg.find('id="program"')] if 'id="program"' in seg else seg
            text = re.sub(r"<(?!a\s)[^>]+>", " ", seg)
            for m in _PHX_ROW.finditer(text):
                try:
                    d = datetime.strptime(m.group(1), "%B %d, %Y").date().isoformat()
                except ValueError:
                    continue
                tm = _hm12(m.group(3))
                if d < today or (s["link"], d, tm) in seen:
                    continue
                seen.add((s["link"], d, tm))
                title = clean(_html.unescape(s["title"]["rendered"]))
                p = _de_perf(house, title, d, tm, genre, "", s["link"],
                             " ".join(sorted(x.replace("-", " ") for x in slugs)) + " " + clean(m.group(2) or ""))
                p.ticket_url = _html.unescape(m.group(5) or "")
                out.append(p)
        if len(shows) < 100:
            break
    return out


# ---------------------------------------------------------------- The Nash (jazzklubb, Phoenix)
# WordPress med egen evenemangstyp: /wp-json/wp/v2/nash_event har start ("2026-12-06 19:00:00", lokal tid) i meta.
# Nyast publicerade först; sidorna läses tills en hel sida bara har passerade evenemang.

def fetch_nash(house: dict, cfg: dict) -> list[Performance]:
    base = cfg["wp"]
    today = today_in(house["tz"]).isoformat()
    out, seen = [], set()
    for page in range(1, 9):
        try:
            evs = _j(f"{base}/wp-json/wp/v2/nash_event?per_page=100&page={page}&_fields=link,title,meta,excerpt")
        except Exception:  # noqa: BLE001
            break
        upcoming = 0
        for e in evs:
            start = (e.get("meta") or {}).get("nash_event_start") or ""
            m = re.match(r"(\d{4}-\d\d-\d\d)[ T](\d\d:\d\d)", start)
            if not m or m.group(1) < today or e["link"] in seen:
                continue
            upcoming += 1
            seen.add(e["link"])
            note = BeautifulSoup((e.get("excerpt") or {}).get("rendered") or "", "lxml").get_text(" ")
            out.append(_de_perf(house, _html.unescape(e["title"]["rendered"]), m.group(1), m.group(2), "Jazz", "",
                                e["link"], note))
        if not evs or len(evs) < 100 or not upcoming:
            break
    return out


# ---------------------------------------------------------------- San Diego Symphony (Jacobs Music Center, Rady Shell)
# Konsertlistan (/performances/list/) har alla föreställningar som JavaScript-objekt i sidan: titel, sal, datum med
# tidszon, typ ("Jacobs Masterworks", "Jazz @ The Jacobs", "… RENTAL Events") och beskrivning. Hyresevenemangen har
# "+00:00" fast tiden är lokal. Operaföreställningarna (San Diego Opera) hör till opera-appen.

_SDSO = re.compile(r'\{performanceId:(\d+),productionSeasonId:\d+,title:"((?:[^"\\]|\\.)*)",.*?location:"((?:[^"\\]|\\.)*)"'
                   r'.*?moreDetailsUrl:"([^"]*)",performanceDate:"([^"]+)",performanceType:"((?:[^"\\]|\\.)*)"'
                   r'(?:.*?seasonDescription:(["\'])((?:(?!\7).|\\.)*?)\7)?', re.S)


def fetch_sdso(house: dict, cfg: dict) -> list[Performance]:
    tz = ZoneInfo(house["tz"])
    today = today_in(tz).isoformat()
    skip = re.compile(cfg.get("sdso_skip") or r"(?!x)x", re.I)
    out, seen = [], set()
    for list_url in cfg["sdso"]:
        try:
            h = get_text(list_url)
        except Exception:  # noqa: BLE001
            continue
        _time.sleep(_DELAY)
        for m in _SDSO.finditer(h):
            pid, title, loc, more, when, kind, _q, desc = m.groups()
            if pid in seen or skip.search(kind):
                continue
            seen.add(pid)
            dt = parse_start(re.sub(r"(\+00:?00|Z)$", "", when), tz) if when.endswith(("+00:00", "Z")) else iso_to_local(when, tz)
            if not dt or dt[0] < today:
                continue
            title = re.sub(r"\s*\((Rady Shell|La Jolla Music Society|San Diego Opera)\)\s*$", "", re.sub(r"\\(.)", r"\1", title).strip())
            desc_txt = BeautifulSoup(re.sub(r"\\(.)", r"\1", desc or ""), "lxml").get_text(" ")
            if re.search(r"does not appear", desc_txt, re.I):  # inhyrt/gästspel utan orkestern: bara titel och typ
                desc_txt = "rental"
            loc = re.sub(r"\\(.)", r"\1", loc)
            out.append(_de_perf(house, title, dt[0], dt[1], "", "" if loc == "Jacobs Music Center" else loc,
                                urljoin(list_url, more), f"{kind} {desc_txt}"))
    return out


# ---------------------------------------------------------------- Long Beach Symphony (Terrace Theater, Long Beach Arena)
# Kalendersidan listar konserterna i text: "Learn More about <titel>", "<titel>", "Feb 06, 2027 7:30 PM", sedan
# salen. Klassiska serien spelas i Terrace Theater, pops i Long Beach Arena.

def fetch_lbso(house: dict, cfg: dict) -> list[Performance]:
    today = today_in(house["tz"]).isoformat()
    h = get_text(cfg["lbso"])
    soup = BeautifulSoup(h, "lxml")
    links = {clean(a.get_text(" ")).removeprefix("Learn More about ").strip(): a["href"]
             for a in soup.select('a[href*="/concerts-events/"]')}
    for s in soup(["script", "style"]):
        s.decompose()
    lines = [clean(x) for x in soup.get_text("\n").split("\n") if clean(x)]
    out, seen = [], set()
    for i, line in enumerate(lines):
        if not line.startswith("Learn More about "):
            continue
        title = line.removeprefix("Learn More about ").strip()
        for j in range(i + 1, min(i + 5, len(lines))):
            m = re.match(r"([A-Z][a-z]{2}) (\d{1,2}), (\d{4})\s+(\d{1,2}:\d\d\s*[AP]M)", lines[j])
            if m:
                break
        else:
            continue
        try:
            d = datetime.strptime(f"{m.group(1)} {m.group(2)} {m.group(3)}", "%b %d %Y").date().isoformat()
        except ValueError:
            continue
        tm = _hm12(m.group(4))
        if d < today or (title, d, tm) in seen:
            continue
        seen.add((title, d, tm))
        venue = next((x for x in lines[j + 1:j + 8] if re.search(r"Theat(er|re)|Arena|Hall|Church|Center", x)), "")
        pops = re.search(r"\bpops\b", title, re.I)
        clean_title = re.sub(r"\s*[|–-]\s*Long Beach Symphony( Pops)?\s*$", "", _html.unescape(title))
        out.append(_de_perf(house, clean_title, d, tm, "" if pops else "Orkester",
                            "" if venue == "Long Beach Terrace Theater" else venue, links.get(title, cfg["lbso"]),
                            "Long Beach Symphony Pops" if pops else "Classical Series"))
    return out


# ---------------------------------------------------------------- Orlando Philharmonic Orchestra
# Kalendersidan länkar till konsertsidorna (/event/<namn>/). Varje konsertsida har varje föreställning som ett
# schema.org-Event, men JSON:en är ogiltig (bildfältet innehåller rå HTML), så namn, start och sal läses med mönster.

_ORL_EVENT = re.compile(r'"@type":\s*"Event",\s*"name":\s*"((?:[^"\\]|\\.)*)",\s*"startDate":\s*"([^"]+)"'
                        r'(?:.{0,300}?"location":\s*\{\s*"@type":\s*"Place",\s*"name":\s*"((?:[^"\\]|\\.)*)")?', re.S)


def fetch_orlando(house: dict, cfg: dict) -> list[Performance]:
    tz = ZoneInfo(house["tz"])
    today = today_in(tz).isoformat()
    soup = _soup(cfg["orlando"])
    links = [urljoin(cfg["orlando"], a["href"]) for a in soup.select('a[href*="/event/"]')
             if re.search(r"/event/[^/]+/?$", a["href"])]
    # Webbplatskartan har alla konsertsidor; bara de som ändrats senaste året läses (äldre är tidigare säsonger)
    since = (today_in(tz) - timedelta(days=365)).isoformat()
    links += [u for u, lm in sitemap_urls(cfg["orlando_sitemap"], 0) if not lm or lm[:10] >= since]
    links = list(dict.fromkeys(links))
    out, seen = [], set()
    for u in links[:cfg.get("max_pages", 150)]:
        try:
            h = get_text(u)
        except Exception:  # noqa: BLE001
            continue
        _time.sleep(_DELAY)
        for m in _ORL_EVENT.finditer(h):
            when = iso_to_local(m.group(2), tz)
            if not when or when[0] < today or (u, when) in seen:
                continue
            seen.add((u, when))
            venue = _html.unescape(m.group(3) or "")
            out.append(_de_perf(house, _html.unescape(m.group(1)), when[0], when[1], "",
                                "" if "Steinmetz Hall" in venue else venue, u))
    return out


# ---------------------------------------------------------------- Krannert Center (University of Illinois, Urbana)
# Kalendern visas månad för månad (/calendar?date=2027-01) med länkar till evenemangssidorna. Varje evenemangssida har
# föreställningarna som "Fr Dec 04, 2026 - 7:30pm CT", salen och kategorin ("Music—Classical", "Music—Jazz", "Dance").

_KRANNERT_PERF = re.compile(r"\b[A-Z][a-z] ([A-Z][a-z]{2}) (\d{1,2}), (\d{4}) - (\d{1,2}:\d\d\s*[ap]m)")


def fetch_krannert(house: dict, cfg: dict) -> list[Performance]:
    base = cfg["krannert"]
    t0 = today_in(house["tz"])
    today = t0.isoformat()
    links: list[str] = []
    for k in range(cfg.get("months", 10)):
        y, m = t0.year + (t0.month - 1 + k) // 12, (t0.month - 1 + k) % 12 + 1
        try:
            soup = _soup(f"{base}/calendar?date={y}-{m:02d}")
        except Exception:  # noqa: BLE001
            continue
        _time.sleep(_DELAY)
        links += [urljoin(base, a["href"]) for a in soup.select("a[href^='/events/']")
                  if not re.search(r"/events/(faqs|gift-cards|how-buy-tickets|covid|ellnora$)", a["href"])]
    out, seen = [], set()
    for u in list(dict.fromkeys(links))[:cfg.get("max_pages", 300)]:
        try:
            soup = _soup(u)
        except Exception:  # noqa: BLE001
            continue
        _time.sleep(_DELAY)
        h1 = soup.find("h1")
        title = clean(h1.get_text(" ")) if h1 else ""
        venue_el = soup.select_one(".field--name-field-display-venue")
        venue = clean(venue_el.get_text(" ")) if venue_el else ""
        # Kategorierna ("Music—Classical", "Dance") och serien står i evenemangets taggar (span.types, span.series)
        types = [clean(x.get_text(" ")) for x in soup.select("span.types a")]
        if types and not any(t.startswith("Music") for t in types):  # dans, teater, film
            continue
        cat = " ".join(dict.fromkeys(types + [clean(x.get_text(" ")) for x in soup.select("span.series a")]))
        for side in soup.select(".view-content, .views-row"):  # kalenderlistan i sidans meny
            side.decompose()
        text = clean(soup.get_text(" "))
        for m in _KRANNERT_PERF.finditer(text):
            try:
                d = datetime.strptime(f"{m.group(1)} {m.group(2)} {m.group(3)}", "%b %d %Y").date().isoformat()
            except ValueError:
                continue
            tm = _hm12(m.group(4))
            if not title or d < today or (u, d, tm) in seen:
                continue
            seen.add((u, d, tm))
            out.append(_de_perf(house, title, d, tm, cat, venue, u, cat))
    return out


# ---------------------------------------------------------------- Peoria Symphony Orchestra (Peoria Civic Center)
# Kalendersidan länkar till konsertsidorna (/events/<namn>/); varje sida har "Friday, February 12, 2027 at 7:30 pm"
# och salen på raden efter.

def fetch_peoria(house: dict, cfg: dict) -> list[Performance]:
    today = today_in(house["tz"]).isoformat()
    soup = _soup(cfg["peoria"])
    links = list(dict.fromkeys(a["href"] for a in soup.select('a[href*="/events/"]')
                               if re.search(r"/events/[^/]+/?$", a["href"])))
    out, seen = [], set()
    for u in links:
        try:
            s = _soup(u)
        except Exception:  # noqa: BLE001
            continue
        _time.sleep(_DELAY)
        og = s.find("meta", property="og:title")
        title = re.sub(r"\s*[-–|]\s*Peoria Symphony Orchestra\s*$", "", _html.unescape(og["content"])) if og else ""
        lines = [clean(x) for x in s.get_text("\n").split("\n") if clean(x)]
        for i, line in enumerate(lines):
            m = re.match(r"(?:[A-Z][a-z]+day), ([A-Z][a-z]+ \d{1,2}, \d{4}) at (\d{1,2}:\d\d\s*[ap]m)", line)
            if not m:
                continue
            d = datetime.strptime(m.group(1), "%B %d, %Y").date().isoformat()
            tm = _hm12(m.group(2))
            if not title or d < today or (u, d, tm) in seen:
                continue
            seen.add((u, d, tm))
            venue = lines[i + 1] if i + 1 < len(lines) and re.search(r"Theat|Hall|Center|Church|Auditorium", lines[i + 1]) else ""
            out.append(_de_perf(house, title, d, tm, "", "" if "Peoria Civic Center" in venue else venue, u,
                                " ".join(lines[i + 2:i + 12])))
    return out


# ---------------------------------------------------------------- Squarespace-evenemang (kalendervyn som JSON, månad för månad)
# Louisiana Philharmonic, Baton Rouge Symphony: <samling>?month=april-2027&view=calendar&format=json; startDate i ms (UTC).

def fetch_squarespace(house: dict, cfg: dict) -> list[Performance]:
    tz = ZoneInfo(house["tz"])
    t0 = today_in(tz)
    today = t0.isoformat()
    base = cfg["squarespace"].split("?")[0]
    root = re.match(r"https?://[^/]+", base).group(0)
    skip = re.compile(cfg.get("sq_skip") or r"(?!x)x", re.I)
    out, seen = [], set()
    y, mo = t0.year, t0.month
    for _ in range(cfg.get("months", 10)):
        name = date(y, mo, 1).strftime("%B").lower()
        try:
            d = get_json(f"{base}?month={name}-{y}&view=calendar&format=json")
        except Exception:  # noqa: BLE001
            d = {}
        _time.sleep(_DELAY)
        # Klockslaget är skrivet i webbplatsens tidszon (Louisiana Philharmonic: felaktigt Stillahavstid)
        site_tz = ZoneInfo((d.get("website") or {}).get("timeZone") or house["tz"])
        for it in d.get("items") or []:
            start = datetime.fromtimestamp(it["startDate"] / 1000, site_tz)
            dd, tm = start.date().isoformat(), start.strftime("%H:%M")
            title = _html.unescape(it.get("title") or "").strip()
            cats = ", ".join(it.get("categories") or [])
            if dd < today or not title or skip.search(f"{title} {cats}") or (it.get("id"), dd) in seen:
                continue
            seen.add((it.get("id"), dd))
            venue = _html.unescape((it.get("location") or {}).get("addressTitle") or "")
            desc = BeautifulSoup(it.get("excerpt") or "", "html.parser").get_text(" ")
            out.append(_de_perf(house, title, dd, tm, "", venue, urljoin(root, it.get("fullUrl") or ""), f"{cats} {desc}"))
        mo += 1
        if mo == 13:
            y, mo = y + 1, 1
    return out


# ---------------------------------------------------------------- Detroit Symphony Orchestra (Orchestra Hall)
# Evenemangslistan (/events-and-tickets/list) länkar till programsidorna; varje programsida har schema.org-Event med
# första föreställningens start och sista föreställningens slut. Föreställningarna däremellan laddas med JavaScript,
# så varje program visas en gång med spelperioden ("Runs Dec 4 – 5").

def _span(a: date, b: date) -> str:
    if a == b:
        return ""
    if a.month == b.month:
        return f"{a.strftime('%b')} {a.day} – {b.day}"
    return f"{a.strftime('%b')} {a.day} – {b.strftime('%b')} {b.day}"


def fetch_dso(house: dict, cfg: dict) -> list[Performance]:
    tz = ZoneInfo(house["tz"])
    today = today_in(tz).isoformat()
    soup = _soup(cfg["dso"])
    sel = 'a[href*="%s"]' % cfg.get("dso_links", "/events-and-tickets/events/")  # Las Vegas Philharmonic: "/events/"
    links = list(dict.fromkeys(urljoin(cfg["dso"], a["href"]) for a in soup.select(sel)))
    out = []
    for u in links[:cfg.get("max_pages", 150)]:
        try:
            h = get_text(u)
        except Exception:  # noqa: BLE001
            continue
        _time.sleep(_DELAY)
        for o in jsonld_objects(h):
            if not isinstance(o, dict) or "Event" not in str(o.get("@type", "")):
                continue
            s, e = parse_start(o.get("startDate", ""), tz), parse_start(o.get("endDate", ""), tz)
            if not s:
                continue
            e = e if e and e[0] >= s[0] else s
            if e[0] < today or (date.fromisoformat(e[0]) - date.fromisoformat(s[0])).days > 42:
                continue  # serier som pågår hela säsongen (workshops, minnescaféer) är inga konserter
            span = _span(date.fromisoformat(s[0]), date.fromisoformat(e[0]))
            d, t = (s[0], s[1]) if s[0] >= today else (today, "")
            loc = o.get("location") or {}
            venue = loc.get("name", "") if isinstance(loc, dict) else ""
            tt = re.search(r"<title>([^<]*)", h)  # Las Vegas Philharmonic: tomt namn och tom og:title, men <title> stämmer
            sx = cfg.get("title_suffix") or r"(?!x)x"
            name = next((n for n in (re.sub(sx, "", _html.unescape(x or "")).strip()
                                     for x in (o.get("name"), _meta(h, "og:title"), tt.group(1) if tt else "")) if n), "")
            out.append(_de_perf(house, name, d, t, "",
                                "" if venue == cfg.get("hall", "Orchestra Hall") else venue, u,
                                (f"period:{span} | " if span else "") + _html.unescape(o.get("description", ""))))
            break
    return out


# ---------------------------------------------------------------- Grand Rapids Symphony (DeVos Performance Hall)
# WordPress-API (/wp-json/wp/v2/concert) ger konsertsidorna med första datum (meta.concert_date); varje konsertsida
# listar föreställningarna: "Friday, January 8, 2027" följt av "7:30 PM · …".

def fetch_grs(house: dict, cfg: dict) -> list[Performance]:
    tz = ZoneInfo(house["tz"])
    today = today_in(tz)
    since = (today - timedelta(days=30)).strftime("%Y%m%d")
    rows = []
    for page in range(1, 5):
        try:
            r = _j(f"{cfg['wp']}/wp-json/wp/v2/concert?per_page=100&page={page}&_fields=link,title,meta")
        except Exception:  # noqa: BLE001
            break
        rows += r
        if len(r) < 100:
            break
    out, seen = [], set()
    for r in rows:
        meta = r.get("meta") or {}
        if (meta.get("concert_date") or "0") < since:
            continue
        u = r["link"]
        title = _html.unescape(r["title"]["rendered"])
        venue = meta.get("venue") or ""
        try:
            lines = [clean(x) for x in _soup(u).get_text("\n").split("\n") if clean(x)]
        except Exception:  # noqa: BLE001
            continue
        _time.sleep(_DELAY)
        found = False
        for i, line in enumerate(lines[:-1]):
            m = re.match(r"^(?:[A-Z][a-z]+day), ([A-Z][a-z]+ \d{1,2}, \d{4})$", line)
            tm = re.match(r"^(\d{1,2}:\d\d\s*[AP]M)\b", lines[i + 1])
            if not (m and tm):
                continue
            d = datetime.strptime(m.group(1), "%B %d, %Y").date().isoformat()
            t = _hm12(tm.group(1))
            found = True
            if d < today.isoformat() or (u, d, t) in seen:
                continue
            seen.add((u, d, t))
            out.append(_de_perf(house, title, d, t, "", "" if venue == "DeVos Performance Hall" else venue, u,
                                BeautifulSoup(meta.get("description") or "", "html.parser").get_text(" ")))
        cd = meta.get("concert_date") or ""
        if not found and re.match(r"^\d{8}$", cd):
            d = f"{cd[:4]}-{cd[4:6]}-{cd[6:]}"
            t = _hm12(meta.get("curtain_time") or "") if meta.get("curtain_time") else ""
            if d >= today.isoformat():
                out.append(_de_perf(house, title, d, t, "", "" if venue == "DeVos Performance Hall" else venue, u,
                                    BeautifulSoup(meta.get("description") or "", "html.parser").get_text(" ")))
    return out


# ---------------------------------------------------------------- Modern Events Calendar (WordPress-tillägg)
# Saginaw Bay Symphony: /wp-json/wp/v2/mec-events ger evenemangssidorna; varje sida har datum
# (.mec-start-date-label "Dec 08 2026"), klockslag (.mec-single-event-time "7:30 pm - 10:00 pm") och sal.

def fetch_mec(house: dict, cfg: dict) -> list[Performance]:
    tz = ZoneInfo(house["tz"])
    today = today_in(tz).isoformat()
    skip = re.compile(cfg.get("mec_skip") or r"(?!x)x", re.I)
    rows = []
    for page in range(1, 4):
        try:
            r = _j(f"{cfg['wp']}/wp-json/wp/v2/mec-events?per_page=100&page={page}&_fields=link,title,modified")
        except Exception:  # noqa: BLE001
            break
        rows += r
        if len(r) < 100:
            break
    out = []
    for r in rows:
        title = _html.unescape(r["title"]["rendered"])
        if skip.search(title):
            continue
        try:
            s = _soup(r["link"])
        except Exception:  # noqa: BLE001
            continue
        _time.sleep(_DELAY)
        dl = s.select_one(".mec-start-date-label")
        m = re.search(r"([A-Z][a-z]{2}) (\d{1,2}) (\d{4})", clean(dl.get_text(" ")) if dl else "")
        if not m:
            continue
        d = datetime.strptime(" ".join(m.groups()), "%b %d %Y").date().isoformat()
        if d < today:
            continue
        te = s.select_one(".mec-single-event-time")
        tm = re.search(r"(\d{1,2}:\d\d\s*[ap]m)", clean(te.get_text(" ")) if te else "", re.I)
        loc = s.select_one(".mec-single-event-location h6, .mec-single-event-location .author")
        desc = s.select_one(".mec-single-event-description, .mec-events-content")
        out.append(_de_perf(house, title, d, _hm12(tm.group(1)) if tm else "", "",
                            clean(loc.get_text(" ")) if loc else "", r["link"],
                            clean(desc.get_text(" ")) if desc else ""))
    return out


# ---------------------------------------------------------------- The Saint Paul Chamber Orchestra
# Månadskalendern /events/calendar/2027/1/: varje dag (td.filled) har konserterna som li med titel (länk),
# klockslag ("7 p.m.", "11 a.m.", "7:30 p.m.") och sal.

def _ampm(t: str) -> str:
    m = re.search(r"(\d{1,2})(?::(\d\d))?\s*([ap])\.?\s*m", t, re.I)
    if not m:
        return ""
    h = int(m.group(1)) % 12 + (12 if m.group(3).lower() == "p" else 0)
    return f"{h:02d}:{m.group(2) or '00'}"


def fetch_spco(house: dict, cfg: dict) -> list[Performance]:
    tz = ZoneInfo(house["tz"])
    t0 = today_in(tz)
    today = t0.isoformat()
    base = cfg["spco"].rstrip("/")
    skip = re.compile(cfg.get("spco_skip") or r"(?!x)x", re.I)
    out = []
    y, mo = t0.year, t0.month
    for _ in range(cfg.get("months", 10)):
        try:
            soup = _soup(f"{base}/{y}/{mo}/")
        except Exception:  # noqa: BLE001
            soup = None
        _time.sleep(_DELAY)
        for td in (soup.select("td.filled") if soup else []):
            m = re.match(r"\s*(\d{1,2})", td.get_text(" "))
            if not m:
                continue
            d = date(y, mo, int(m.group(1))).isoformat()
            if d < today:
                continue
            for li in td.select("li"):
                a = li.select_one(".event-title a[href]")
                if not a:
                    continue
                title = clean(a.get_text(" "))
                rest = [clean(x) for x in li.get_text("\n").split("\n") if clean(x)]
                tm = next((_ampm(x) for x in rest if _ampm(x)), "")
                venue = next((x for x in reversed(rest) if not _ampm(x) and x not in title), "")
                if skip.search(title):
                    continue
                out.append(_de_perf(house, title, d, tm, "", "" if venue == "Ordway Concert Hall" else venue,
                                    urljoin(base, a["href"])))
        mo += 1
        if mo == 13:
            y, mo = y + 1, 1
    return out


# ---------------------------------------------------------------- Duluth Superior Symphony Orchestra
# Säsongssidan (/2026-27-concerts/) har en bild per konsert med länk och bildtext "Pops 2 • April 3 & 4, 2027".
# Konsertsidan har titeln efter "< This Season" och föreställningarna mellan "When" och "Where":
# månad, dag och klockslag på egna rader ("January", "23", "7PM").

def fetch_dsso(house: dict, cfg: dict) -> list[Performance]:
    tz = ZoneInfo(house["tz"])
    today = today_in(tz).isoformat()
    soup = _soup(cfg["dsso"])
    items = []
    for fig in soup.select("figure"):
        a, cap = fig.select_one('a[href*="/concert/"]'), fig.select_one("figcaption")
        if not (a and cap):
            continue
        cap = clean(cap.get_text(" "))
        y = re.search(r"(20\d\d)\s*$", cap)
        if y:
            items.append((a["href"], cap, int(y.group(1))))
    out, seen = [], set()
    for u, cap, year in dict.fromkeys(items):
        try:
            lines = [clean(x) for x in _soup(u).get_text("\n").split("\n") if clean(x)]
        except Exception:  # noqa: BLE001
            continue
        _time.sleep(_DELAY)
        i = next((k for k, x in enumerate(lines) if x.startswith("< This Season")), -1)
        if i < 0 or i + 1 >= len(lines):
            continue
        title = lines[i + 1]
        w = next((k for k in range(i, len(lines)) if lines[k] == "When"), -1)
        e = next((k for k in range(max(w, 0), len(lines)) if lines[k] == "Where"), -1)
        if w < 0 or e < 0:
            continue
        venue = lines[e + 1] if e + 1 < len(lines) else ""
        desc = " ".join(lines[i + 2:w])
        month = day = None
        for x in lines[w + 1:e]:
            if re.fullmatch(r"[A-Z][a-z]+", x):
                try:
                    month = datetime.strptime(x, "%B").month
                except ValueError:
                    pass
            elif re.fullmatch(r"\d{1,2}", x):
                day = int(x)
            elif month and day and re.fullmatch(r"(\d{1,2}(:\d\d)?\s*[AP]\.?M\.?[\s,&]*)+", x, re.I):
                d = date(year, month, day).isoformat()
                for tx in re.split(r"\s*[,&]\s*", x):  # "2PM, 7PM": två föreställningar samma dag
                    tm = _ampm(tx)
                    if not tm or d < today or (u, d, tm) in seen:
                        continue
                    seen.add((u, d, tm))
                    out.append(_de_perf(house, title, d, tm, "", "" if venue == "DECC Symphony Hall" else venue, u,
                                        f"{cap.split('•')[0].strip()}. {desc}"))
    return out


# ---------------------------------------------------------------- Konsertsidor ur webbplatskartan, föreställningarna som textrader
# St. Louis Symphony: /event-sitemap.xml; varje konsertsida har en rad per föreställning:
# "Friday, Dec 4, 2026, 10:30am". Titeln tas ur og:title (utan "- St. Louis Symphony Orchestra").

# Även Princeton University Concerts: "Wednesday, December 9, 2026 | 6PM & 8:30PM" (två föreställningar),
# Lancaster Symphony: "Friday, March 12, 2027: 7:30 PM", och Fort Worth Symphony: "Fri, Jan 29, 2027, 7:30 PM".
_DATELINE = re.compile(r"^(?:[A-Z][a-z]+day|Mon|Tues?|Wed|Thu(?:rs)?|Fri|Sat|Sun)\.?,?\s+([A-Z][a-z]{2,8})\.?\s+(\d{1,2})(?:st|nd|rd|th)?,\s+(\d{4})[,:]?\s*(?:[|@•·–]\s*)?(?:at\s+)?"
                       r"((?:\d{1,2}(?::\d\d)?\s*[ap]\.?m\.?(?:\s*[A-Z]{3}\b)?\s*(?:&|and|,)?\s*)+)", re.I)

# Knoxville Symphony: "November 22 at 2:30 pm", RI Philharmonic: "Saturday, January 23, 7:30PM" (utan årtal, year_less=True)
_DATELINE_NOYEAR = re.compile(r"^(?:[A-Z][a-z]+day,?\s+)?([A-Z][a-z]{2,8})\.?\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(?:at\s+)?"
                              r"((?:\d{1,2}(?::\d\d)?\s*[ap]\.?m\.?\s*(?:&|and|,)?\s*)+)$", re.I)

# Milwaukee Symphony: "2:30p on Saturday, December 12" (tiden först, utan årtal)
_TIMEFIRST_NOYEAR = re.compile(r"^(\d{1,2}(?::\d\d)?\s*[ap])\.?m?\.?\s+on\s+[A-Z][a-z]+day,?\s+([A-Z][a-z]{2,8})\.?\s+(\d{1,2})$", re.I)

# Alabama Symphony: "December 18, 2026 7:00 pm" utan veckodag (no_weekday=True)
_DATELINE_ANY = re.compile(_DATELINE.pattern.replace("^(?:[A-Z][a-z]+day|", "^(?:(?:[A-Z][a-z]+day|", 1)
                           .replace(")\\.?,?\\s+(", ")\\.?,?\\s+)?(", 1), re.I)


def fetch_datelines(house: dict, cfg: dict) -> list[Performance]:
    tz = ZoneInfo(house["tz"])
    t0 = today_in(tz)
    today = t0.isoformat()
    rx = re.compile(cfg["sm_match"])
    since = (t0 - timedelta(days=cfg.get("since_days", 400))).isoformat()
    if cfg.get("links_from"):  # Lancaster Symphony: konsertsidorna länkas från en översiktssida (menyn)
        froms = cfg["links_from"] if isinstance(cfg["links_from"], list) else [cfg["links_from"]]  # Fort Worth: en sida per serie
        if cfg.get("links_months"):  # Milwaukee Symphony: en kalendersida per månad, ".../calendar/{year}/{month}/"
            yy, mo = t0.year, t0.month
            for _ in range(cfg.get("months", 10)):
                froms.append(cfg["links_months"].format(year=yy, month=date(yy, mo, 1).strftime("%B").lower()))
                yy, mo = (yy + 1, 1) if mo == 12 else (yy, mo + 1)
        urls = []
        for f in froms:
            try:
                urls += [urljoin(f, a["href"]) for a in _soup(f).select("a[href]")]
            except Exception:  # noqa: BLE001  (en saknad månadssida)
                continue
        urls = [u for u in urls if rx.search(u)]
    else:
        urls = [u for u, lm in sitemap_urls(cfg["sitemap"], 1) if rx.search(u) and (not lm or lm[:10] >= since)]
    suffix = re.compile(cfg.get("title_suffix") or r"(?!x)x")
    out, seen = [], set()
    for u in list(dict.fromkeys(urls))[:cfg.get("max_pages", 250)]:
        try:
            s = _soup(u)
        except Exception:  # noqa: BLE001
            continue
        _time.sleep(_DELAY)
        og = s.find("meta", property="og:title")
        raw = og["content"] if og and og.get("content") else (s.title.get_text() if s.title else "")  # Lied Center: bara <title>
        title = suffix.sub("", _html.unescape(raw)).strip()
        title = re.sub(r"\s*\((?:[A-Z][a-z]{2}\.?|[A-Z][a-z]+) \d{1,2}(?:[-–]\d{1,2})?\)\s*$", "", title)  # "(Jan. 28)"
        desc = s.find("meta", attrs={"name": "description"}) or s.find("meta", property="og:description")
        note = _html.unescape(desc["content"]) if desc and desc.get("content") else ""
        lines = [x for x in (clean(y) for y in s.get_text("\n").split("\n")) if x]
        if cfg.get("join_next"):  # NOVA Chamber Music Series: "Sunday, January 31, 2027" och "3:00PM" på nästa rad
            k = int(cfg["join_next"])  # Spivey Hall: tre rader, "Friday" / "Dec 4, 2026" / "7:30PM" (join_next=2)
            lines = [" ".join(lines[i:i + k + 1]) for i in range(len(lines))]
        grp = list(range(len(lines)))
        if cfg.get("split_dates"):  # SDSO: "December 4 & 5, 2026 | 7:00 PM", "December 12, 2026 | 7:30 PM - December 13, …"
            el, grp = [], []
            for gi, x in enumerate(lines):
                for part in re.split(r"\s+[-–]\s+(?=[A-Z][a-z]+\.? \d)", x):
                    mm = re.match(r"^([A-Z][a-z]+\.?) (\d{1,2}) (?:&|and) (\d{1,2}),? (\d{4})(.*)$", part)
                    for q in ([f"{mm.group(1)} {mm.group(2)}, {mm.group(4)}{mm.group(5)}",
                               f"{mm.group(1)} {mm.group(3)}, {mm.group(4)}{mm.group(5)}"] if mm else [part]):
                        el.append(q)
                        grp.append(gi)
            lines = el
        first_grp = None
        if cfg.get("title_after"):  # RI Philharmonic: og:title är "Dec26", titeln står efter "2026-27 SEASON"
            k = next((i for i, x in enumerate(lines) if re.search(cfg["title_after"], x, re.I)), None)
            title = lines[k + 1] if k is not None and k + 1 < len(lines) else ""
            if title.endswith("-") and k + 2 < len(lines):  # "NORTHERN LIGHTS -" / "NIELSEN & SIBELIUS"
                title, k = f"{title} {lines[k + 2]}", k + 1
            yh = re.search(r"\b(20\d\d)\b", lines[k + 2]) if k is not None and k + 2 < len(lines) else None
            title = _fix_case(title.lower())[:1].upper() + _fix_case(title.lower())[1:] if title.isupper() else title
        elif cfg.get("year_less"):
            yh = None
        dl = _DATELINE_ANY if cfg.get("no_weekday") else _DATELINE
        for i, line in enumerate(lines):
            if first_grp is not None and grp[i] != first_grp:
                break
            m = dl.match(line)
            y = cfg.get("year_less") and not m and _DATELINE_NOYEAR.match(line)
            if cfg.get("year_less") and not m and not y:
                tf = _TIMEFIRST_NOYEAR.match(line)
                if tf:  # gör om till samma grupper som _DATELINE_NOYEAR: månad, dag, tid
                    y = _DATELINE_NOYEAR.match(f"{tf.group(2)} {tf.group(3)} {tf.group(1)}m")
            if y and title and not re.search(r"rehears", f"{lines[i - 1] if i else ''} {line}", re.I):
                try:
                    dd = datetime.strptime(f"{y.group(1)[:3]} {y.group(2)} {yh.group(1) if yh else t0.year}",
                                           "%b %d %Y").date()
                except ValueError:
                    continue
                if not yh and dd < t0 - timedelta(days=60):
                    dd = dd.replace(year=t0.year + 1)
                for tx in re.findall(r"\d{1,2}(?::\d\d)?\s*[ap]\.?m", y.group(3), re.I):
                    tm = _ampm(tx)
                    if dd.isoformat() >= today and (u, dd.isoformat(), tm) not in seen:
                        seen.add((u, dd.isoformat(), tm))
                        out.append(_de_perf(house, title, dd.isoformat(), tm, "", "", u, note))
                continue
            if not (m and title) or re.search(r"rehears", line, re.I):  # Billings: "10:30AM (Dress Rehearsal)"
                continue
            try:
                d = datetime.strptime(f"{m.group(1)[:3]} {m.group(2)} {m.group(3)}", "%b %d %Y").date().isoformat()
            except ValueError:
                continue
            for tx in re.findall(r"\d{1,2}(?::\d\d)?\s*[ap]\.?m", m.group(4), re.I):
                tm = _ampm(tx)
                if d < today or (u, d, tm) in seen:
                    continue
                seen.add((u, d, tm))
                out.append(_de_perf(house, title, d, tm, "", "", u, note))
            if cfg.get("first_dateline"):  # sidan listar andra konserter längre ner (Princeton University Concerts)
                first_grp = grp[i]
    return out


# ---------------------------------------------------------------- Offentlig kalender i iCal-format (.ics)
# Reno Philharmonic publicerar en offentlig Google-kalender (länken "Public Calendar" på /calendar).
# Varje VEVENT: DTSTART (UTC "…Z", eller lokal tid med TZID), SUMMARY, LOCATION, URL/DESCRIPTION.
# Titlarna har ofta orkesterns namn först och föreställningen sist: "Reno Phil Classix: … (Saturday)".

def _ics_unescape(s: str) -> str:
    return re.sub(r"\\([,;\\])", r"\1", s).replace("\\n", " ").replace("\\N", " ").strip()


def fetch_ics(house: dict, cfg: dict) -> list[Performance]:
    tz = ZoneInfo(house["tz"])
    today = today_in(tz).isoformat()
    text = get_text(cfg["ics"]).replace("\r\n", "\n").replace("\n ", "").replace("\n\t", "")
    prefix = re.compile(cfg.get("ics_prefix") or r"(?!x)x", re.I)
    out = []
    for block in text.split("BEGIN:VEVENT")[1:]:
        def g(key: str) -> tuple[str, str]:
            m = re.search(rf"^{key}((?:;[^:\n]*)?):(.*)$", block, re.M)
            return (m.group(1), m.group(2).strip()) if m else ("", "")
        params, start = g("DTSTART")
        if re.search(r"^RRULE", block, re.M) or not start:
            continue  # återkommande poster (kontorstider o.d.) är inga konserter
        if start.endswith("Z"):
            dt = datetime.strptime(start, "%Y%m%dT%H%M%SZ").replace(tzinfo=ZoneInfo("UTC")).astimezone(tz)
        elif "T" in start:
            ptz = re.search(r"TZID=([^;:]+)", params)
            dt = datetime.strptime(start[:15], "%Y%m%dT%H%M%S").replace(tzinfo=ZoneInfo(ptz.group(1)) if ptz else tz).astimezone(tz)
        else:
            continue  # heldagsposter
        d, tm = dt.date().isoformat(), dt.strftime("%H:%M")
        title = _ics_unescape(g("SUMMARY")[1])
        title = prefix.sub("", title)
        title = re.sub(r"\s*\((?:[^()]*\b(?:mon|tues?|wed|thur?s?|fri|sat|sun)[a-z]*\b[^()]*|[^()]*\d\s*[ap]m[^()]*)\)\s*$", "",
                       title, flags=re.I).strip()
        if d < today or not title:
            continue
        venue = _ics_unescape(g("LOCATION")[1]).split(",")[0].strip()
        url = g("URL")[1]
        desc = _ics_unescape(g("DESCRIPTION")[1])
        if not url:
            mu = re.search(r"https?://[^\s<>\"]+", desc)
            url = mu.group(0) if mu else house["web"]
        out.append(_de_perf(house, title, d, tm, "", "" if venue == cfg.get("hall", "") else venue, url,
                            re.sub(r"<[^>]+>", " ", desc)))
    return out


# ---------------------------------------------------------------- Bismarck-Mandan Symphony Orchestra
# Evenemangssidan länkar till programsidorna (/events/HeroesandLegends/). Programsidan har titeln efter
# brödsmulorna ("Home » Events » Heroes and Legends") och en rad "January 15 & 16, 2027, 7:30 pm at the Belle Mehus
# Auditorium" (flera dagar med samma klockslag).

_DAYS_LINE = re.compile(r"^([A-Z][a-z]+) (\d{1,2}(?:\s*(?:&|and|,)\s*\d{1,2})*),\s*(\d{4}),?\s*(\d{1,2}(?::\d\d)?\s*[ap]\.?m\.?)"
                        r"(?:\s+at\s+(?:the\s+)?(.+))?$", re.I)


def fetch_daysline(house: dict, cfg: dict) -> list[Performance]:
    tz = ZoneInfo(house["tz"])
    today = today_in(tz).isoformat()
    soup = _soup(cfg["daysline"])
    links = list(dict.fromkeys(urljoin(cfg["daysline"], a["href"]) for a in soup.select("a[href]")
                               if re.search(cfg["link_match"], a["href"])))
    out = []
    for u in links:
        try:
            lines = [clean(x) for x in _soup(u).get_text("\n").split("\n") if clean(x)]
        except Exception:  # noqa: BLE001
            continue
        _time.sleep(_DELAY)
        for i, x in enumerate(lines):
            m = _DAYS_LINE.match(x)
            if not m:
                continue
            title = lines[i - 1] if i else ""
            venue = clean(m.group(5) or "")
            tm = _ampm(m.group(4))
            desc = " ".join(lines[i + 1:i + 6])
            for dd in re.findall(r"\d{1,2}", m.group(2)):
                try:
                    d = datetime.strptime(f"{m.group(1)} {dd} {m.group(3)}", "%B %d %Y").date().isoformat()
                except ValueError:
                    continue
                if d >= today and title:
                    out.append(_de_perf(house, title, d, tm, "", "" if venue == cfg.get("hall") else venue, u, desc))
            break
    return out


# ---------------------------------------------------------------- Toledo Symphony (Live Arts Toledo)
# Listan /events/toledo-symphony/ har ett kort per föreställning: titel (h4.lister-title), klockslag (.lister-time)
# och länken /events/2027/03/19/toledo-symphony/joshua-bell-plays-beethoven/382/ med datumet.

def fetch_toledo(house: dict, cfg: dict) -> list[Performance]:
    tz = ZoneInfo(house["tz"])
    today = today_in(tz).isoformat()
    out, seen = [], set()
    url = cfg["toledo"]
    for _ in range(cfg.get("max_pages", 6)):
        soup = _soup(url)
        for card in soup.select(".card-section"):
            a = card.select_one('a[href*="/20"]') or card.select_one("a[href]")
            h = card.select_one(".lister-title")
            if not (a and h):
                continue
            m = re.search(r"/(20\d\d)/(\d\d)/(\d\d)/", a["href"])
            if not m:
                continue
            d = f"{m.group(1)}-{m.group(2)}-{m.group(3)}"
            tm = card.select_one(".lister-time")
            t = _ampm(tm.get_text(" ")) if tm else ""
            u = urljoin(cfg["toledo"], a["href"].split("#")[0])
            if d < today or (u, t) in seen:
                continue
            seen.add((u, t))
            out.append(_de_perf(house, clean(h.get_text(" ")), d, t, "", "", u))
        nxt = soup.select_one('a[rel="next"], a.next, li.pagination-next a')
        if not nxt or not nxt.get("href"):
            break
        url = urljoin(url, nxt["href"])
        _time.sleep(_DELAY)
    return out


# ---------------------------------------------------------------- Pittsburgh Symphony Orchestra (Heinz Hall)
# Kalendern (/calendar?page=1…) listar produktionerna som article.event: titel, datum eller spann
# ("Fri, Jan 8 - Sun, Jan 10, 2027"), sal och arrangör. Produktionssidorna har bot-skydd (captcha) och läses inte,
# så klockslag saknas; varje program visas en gång med spelperioden.

def _pso_date(s: str, year: str) -> date | None:
    m = re.search(r"([A-Z][a-z]{2})\w*\.?\s+(\d{1,2})(?:,\s*(\d{4}))?", s)
    if not m:
        return None
    try:
        return datetime.strptime(f"{m.group(1)} {m.group(2)} {m.group(3) or year}", "%b %d %Y").date()
    except ValueError:
        return None


def fetch_pso(house: dict, cfg: dict) -> list[Performance]:
    tz = ZoneInfo(house["tz"])
    t0 = today_in(tz)
    org = re.compile(cfg.get("pso_org") or r".", re.I)
    out, seen = [], set()
    for page in range(1, cfg.get("pages", 12)):
        try:
            soup = _soup(f"{cfg['pso']}?page={page}")
        except Exception:  # noqa: BLE001
            break
        _time.sleep(_DELAY)
        arts = soup.select("article.event")
        if not arts:
            break
        for a in arts:
            link, tt = a.select_one("h3.title a[href]"), a.select_one("time[datetime]")
            if not (link and tt):
                continue
            o = clean((a.select_one(".organization") or a).get_text(" ")) if a.select_one(".organization") else ""
            if not org.search(o):
                continue
            rng = tt["datetime"]
            year = (re.findall(r"\d{4}", rng) or [str(t0.year)])[-1]
            parts = [x for x in re.split(r"\s+-\s+", rng) if x.strip()]
            s, e = _pso_date(parts[0], year), _pso_date(parts[-1], year)
            if not s:
                continue
            if e is None or e < s:
                e = s
            if s.month > e.month and s.year == e.year:  # "Dec 30 - Jan 2, 2027"
                s = s.replace(year=s.year - 1)
            if e < t0:
                continue
            u = urljoin(cfg["pso"], link["href"])
            if u in seen:
                continue
            seen.add(u)
            venue = clean((a.select_one(".venue") or soup.new_tag("i")).get_text(" "))
            cats = ", ".join(clean(c.get_text(" ")) for c in a.select(".category"))
            span = _span(s, e)
            d = max(s, t0)
            out.append(_de_perf(house, _html.unescape(clean(link.get_text(" "))), d.isoformat(), "", "",
                                "" if venue == cfg.get("hall", "Heinz Hall") else venue, u,
                                (f"period:{span} | " if span else "") + cats))
    return out


# ---------------------------------------------------------------- Curtis Institute of Music (Field Concert Hall m.fl.)
# Webbplatsens öppna evenemangs-API (/wp-json/curtis/v1/events, som kalendersidan läser) ger alla evenemang med
# datum, klockslag, sal och kategori. Turnéer (curtis-on-tour), galor och strömmade konserter hoppas över.

_CURTIS_GENRE = {"curtis-symphony-orchestra": "Orkester", "curtis-opera-theatre": "Opera",
                 "curtis-new-music-ensemble": "Kammarmusik"}


def fetch_curtis(house: dict, cfg: dict) -> list[Performance]:
    tz = ZoneInfo(house["tz"])
    today = today_in(tz).isoformat()
    root = re.match(r"https?://[^/]+", cfg["curtis"]).group(0)
    skip_cat = set(cfg.get("curtis_skip", ["curtis-on-tour", "gala"]))
    out = []
    for e in get_json(cfg["curtis"]).get("data") or []:
        dt = e.get("datetime") or ""
        venue = clean(e.get("venue") or "")
        if dt[:10] < today or e.get("primaryCategory") in skip_cat or re.search(r"youtube|livestream|online", venue, re.I):
            continue
        out.append(_de_perf(house, _html.unescape(e.get("title") or ""), dt[:10], dt[11:16],
                            _CURTIS_GENRE.get(e.get("primaryCategory"), ""),
                            "" if venue == cfg.get("hall", "Curtis Institute of Music, Field Concert Hall") else venue,
                            urljoin(root, e.get("url") or ""), (e.get("primaryCategory") or "").replace("-", " ")))
    return out


# ---------------------------------------------------------------- Säsongssida med en rad per föreställning under titeln
# Lubbock Symphony: "Home for the holidays" / "Tuesday, Dec. 1, 2026 | 7:30 pm | The Buddy Holly Hall";
# Dallas Chamber Music: "ESCHER QUARTET" / "September 28, 2026 | 7:30pm". Titeln är raden närmast ovanför
# (versaler och gemener görs med CSS, så den skrivs om: VERSALORD och "sentence case" får stor bokstav).

_PAGELINE = re.compile(r"^(?:(?:[A-Z][a-z]+day|Mon|Tues?|Wed|Thu(?:rs)?|Fri|Sat|Sun)\.?,?\s*\|?\s+)?([A-Z][a-z]{2,8})\.?\s+(\d{1,2}),?\s+(\d{4})"
                       r"\s*[|,@–-]?\s*(?:at\s+)?((?:\d{1,2}(?::\d\d)?\s*[ap]\.?m\.?\s*(?:&|and|,)?\s*)+)(?:[|,]\s*(.*))?$", re.I)
_SMALLW = {"a", "an", "and", "the", "of", "to", "in", "on", "at", "by", "for", "from", "with", "or"}


def _fix_case(t: str) -> str:
    words = t.split(" ")
    out = []
    for i, w in enumerate(words):
        if w.isupper() and len(w) > 1 and not re.fullmatch(r"[IVX]+|[A-Z]{2,3}\.?", w) or (w[:1].islower() and w.lower() not in _SMALLW):
            w = "-".join(p[:1].upper() + p[1:].lower() for p in w.split("-"))
        elif i and w.lower() in _SMALLW and not out[-1].endswith(":"):
            w = w.lower()
        out.append(w)
    return " ".join(out)


def fetch_pagelines(house: dict, cfg: dict) -> list[Performance]:
    tz = ZoneInfo(house["tz"])
    today = today_in(tz).isoformat()
    out, seen = [], set()
    for u in cfg["pagelines"] if isinstance(cfg["pagelines"], list) else [cfg["pagelines"]]:
        s = _soup(u)
        ls = [x for x in (clean(y) for y in s.get_text("\n").split("\n")) if x]
        for i, line in enumerate(ls):
            m = _PAGELINE.match(line)
            if not m and cfg.get("join_next") and i + 1 < len(ls):  # Wyoming Symphony: "December 5, 2026" / "2:00 pm + 7:30 pm"
                m = _PAGELINE.match(f"{line} {ls[i + 1].replace('+', '&')}")
            if not (m and i):
                continue
            try:
                d = datetime.strptime(f"{m.group(1)[:3]} {m.group(2)} {m.group(3)}", "%b %d %Y").date().isoformat()
            except ValueError:
                continue
            j = i - 1  # titeln: närmaste rad ovanför som inte själv är en datumrad
            while j > 0 and _PAGELINE.match(ls[j]):
                j -= 1
            vup = ""
            if cfg.get("venue_up") and j > 0 and re.search(cfg["venue_up"], ls[j], re.I):  # Jackson: titel / sal / datum
                vup, j = ls[j], j - 1
            head = ls[j - 1] + ls[j] if j and len(ls[j - 1]) == 1 and ls[j - 1].isupper() else ls[j]
            if cfg.get("title_up") and j and not re.search(cfg["title_up"], ls[j - 1], re.I):
                # Wilmington Symphony: serie / titel / undertitel eller verk / datumrad; serieraden (title_up) hoppas över
                up = ls[j - 1]
                head = (f"{up}{head}" if head.startswith(":") else f"{up} {head}" if head[:1].islower() or up.endswith(":")
                        else f"{up}: {head}")
            if cfg.get("title_below") and i + 1 < len(ls):  # Koerner Hall: datumraden står ovanför titeln
                head = ls[i + 1]
            title = _fix_case(head)
            venue = clean(re.sub(r"\s+[A-Z]{4,}(?:\s+[A-Z]{4,})*$", "", m.group(5) or ""))  # "… Hall CRICKETS THEATER"
            venue = venue or vup
            for tx in re.findall(r"\d{1,2}(?::\d\d)?\s*[ap]\.?m", m.group(4), re.I):
                tm = _ampm(tx)
                if d < today or (title, d, tm) in seen:
                    continue
                seen.add((title, d, tm))
                note = " ".join(ls[i + 1:i + 4])
                out.append(_de_perf(house, title, d, tm, "", "" if venue == cfg.get("hall") else venue, u, note))
    return out


# ---------------------------------------------------------------- Säsongssida i block: titel, sedan datum / sal / tid
# Lexington Philharmonic (Squarespace, /events): varje konsert är ett block med titel (ibland två rader: "Of the People:" /
# "Bartók, Fernández, & Tchaikovsky"), en eller flera grupper "Friday, December 18, 2026" / sal / "8:00PM", verk och
# medverkande, och knapparna "Buy Tickets" / "Subscribe" / "Learn More" sist.

_BLOCK_DATE = re.compile(r"^[A-Z][a-z]+day,\s+([A-Z][a-z]+)\s+(\d{1,2}),\s+(\d{4})$")
_BLOCK_TIME = re.compile(r"^\d{1,2}(?::\d\d)?\s*[AP]\.?M\.?$", re.I)
_BLOCK_END = re.compile(r"^(?:buy tickets|subscribe|learn more|more info|get tickets)$", re.I)


def fetch_blocks(house: dict, cfg: dict) -> list[Performance]:
    tz = ZoneInfo(house["tz"])
    today = today_in(tz).isoformat()
    u = cfg["blocks"]
    ls = [x for x in (clean(y) for y in _soup(u).get_text("\n").split("\n")) if x and x != "\u200d"]
    out, start = [], 0
    for i, line in enumerate(ls):
        if _BLOCK_END.match(line) or len(line) > 150:  # knappar och löptext avslutar ett block
            start = i + 1
            continue
        m = _BLOCK_DATE.match(line)
        if not m or i + 2 >= len(ls):
            continue
        first = next((j for j in range(start, i + 1) if _BLOCK_DATE.match(ls[j])), i)
        title = _fix_case(" ".join(ls[start:first]))
        venue, tm = ls[i + 1], ls[i + 2] if _BLOCK_TIME.match(ls[i + 2]) else ""
        if _BLOCK_TIME.match(venue):
            venue, tm = "", venue
        try:
            d = datetime.strptime(f"{m.group(1)[:3]} {m.group(2)} {m.group(3)}", "%b %d %Y").date().isoformat()
        except ValueError:
            continue
        if d < today or not title:
            continue
        end = next((j for j in range(i, len(ls)) if _BLOCK_END.match(ls[j])), len(ls))
        rest = [x for j, x in enumerate(ls[i + 3:end], i + 3)
                if not (_BLOCK_DATE.match(x) or _BLOCK_TIME.match(x) or _BLOCK_DATE.match(ls[j - 1]))]  # salen efter ett datum
        note = re.sub(r"\s+([,.])", r"\1", " ".join(rest).replace("\u200d", ""))
        out.append(_de_perf(house, title, d, _ampm(tm), "", "" if venue == cfg.get("hall") else venue, u, note))
    return out


# ---------------------------------------------------------------- Arts People (Neon One), öppen biljettsida
# Topeka Symphony: app.arts-people.com/index.php?ticketing=tso listar säsongen: titel, "7:30 pm Wednesday, December 16,
# 2026", sal, beskrivning och "Buy Tickets" (länk /?show=<nr>).

_AP_DATE = re.compile(r"^(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun)[a-z]*\.?,?\s+([A-Z][a-z]+)\.?\s+(\d{1,2}),\s+(\d{4})$")
_AP_TLINE = re.compile(r"^\d{1,2}(?::\d\d)?\s*[ap]\.?m\b", re.I)
_AP_WHEN = re.compile(r"^(\d{1,2}(?::\d\d)?\s*[ap]\.?m\.?)\s+[A-Z][a-z]+day,\s+([A-Z][a-z]+)\s+(\d{1,2}),\s+(\d{4})", re.I)


def fetch_artspeople(house: dict, cfg: dict) -> list[Performance]:
    tz = ZoneInfo(house["tz"])
    today = today_in(tz).isoformat()
    u = f"https://app.arts-people.com/index.php?ticketing={cfg['artspeople']}"
    soup = _soup(u)
    shows = [urljoin(u, a["href"]) for a in soup.select("a[href*='?show=']")]
    ls = [x for x in (clean(y) for y in soup.get_text("\n").split("\n")) if x]
    out, k = [], 0
    for i, line in enumerate(ls):
        if re.fullmatch(r"(?:buy )?tickets", line, re.I):
            k += 1
            continue
        m = _AP_WHEN.match(line)
        m2 = None if m else _AP_DATE.match(line)
        if not ((m or m2) and i):
            continue
        g = (m.group(2), m.group(3), m.group(4)) if m else m2.groups()
        try:
            d = datetime.strptime(f"{g[0][:3]} {g[1]} {g[2]}", "%b %d %Y").date().isoformat()
        except ValueError:
            continue
        end = next((j for j in range(i, len(ls)) if re.fullmatch(r"(?:buy )?tickets", ls[j], re.I)), len(ls))
        j = i + 1
        tm_line = m.group(1) if m else ""
        while m2 and j < end and _AP_TLINE.match(ls[j]):  # Great Falls: tiderna på egna rader, konserten först
            if not tm_line and not re.search(r"talk|lecture|reception|doors", ls[j], re.I):
                tm_line = ls[j]
            j += 1
        venue = ls[j] if j < end else ""
        if d < today:
            continue
        p = _de_perf(house, ls[i - 1], d, _ampm(tm_line), "", "" if venue == cfg.get("hall") else venue, u,
                     " ".join(ls[j + 1:end]))
        p.ticket_url = shows[k] if k < len(shows) else u
        out.append(p)
    return out


# ---------------------------------------------------------------- Månadskalender hos clickgobuynow.com (InstantSeats)
# Keystone Korner Baltimore: clickgobuynow.com/keystonekorner/calendar/?thismonth=1&thisyear=2027 är en månadstabell; varje
# dag (td.hasEvent, dagnumret i span) har a.linkContainer med "7:00 pm  - Titel" och biljettlänk till InstantSeats.

def fetch_ecal(house: dict, cfg: dict) -> list[Performance]:
    tz = ZoneInfo(house["tz"])
    t0 = today_in(tz)
    today = t0.isoformat()
    skip = re.compile(cfg.get("ecal_skip") or r"(?!x)x", re.I)
    out = []
    for k in range(cfg.get("months", 6)):
        y, mo = t0.year + (t0.month - 1 + k) // 12, (t0.month - 1 + k) % 12 + 1
        u = f"{cfg['ecal']}?thismonth={mo}&thisyear={y}"
        try:
            soup = _soup(u)
        except Exception:  # noqa: BLE001
            break
        _time.sleep(_DELAY)
        for td in soup.select("td.hasEvent"):
            day = td.find("span")
            if not (day and day.get_text(strip=True).isdigit()):
                continue
            d = date(y, mo, int(day.get_text(strip=True))).isoformat()
            if d < today:
                continue
            for a in td.select("a.linkContainer"):
                b = a.select_one("b.ec-eventTitle")
                head = clean((a.select_one("p.ec-eventTitle") or a).get_text(" "))
                title = clean(b.get_text(" ")) if b else re.sub(r"^.*?\s-\s", "", head)
                if not title or skip.search(title):
                    continue
                desc = clean((a.select_one(".ec-dcRight") or soup.new_tag("i")).get_text(" "))
                p = _de_perf(house, title, d, _ampm(head.split(" - ")[0]), "", "", a.get("href") or u, desc)
                p.ticket_url = a.get("href") or ""
                out.append(p)
    return out


# ---------------------------------------------------------------- Konsertsidor med biljettruta (Annapolis Symphony)
# annapolissymphony.org/events/ länkar till en sida per program. Överst står datum ("March 5-6, 2027" eller
# "December 18, 2026"), därunder tider ("7:30 PM", ibland "Reception 6:30 PM" / "Concert 7:30 PM"). Program med flera
# kvällar har en biljettruta med en rad per föreställning: "Mar" / "5" / "7:30pm" / "Buy". Finns rutan används den,
# annars datumet överst och konsertens tid (raden med "concert", annars den sista tiden).

_MC_HEAD = re.compile(r"^([A-Z][a-z]+)\s+(\d{1,2})(?:\s*[-–]\s*\d{1,2})?,\s+(\d{4})$")
_MC_TIME = re.compile(r"\d{1,2}(?::\d\d)?\s*[ap]\.?m\b", re.I)  # "7:30 PM", "3PM"
_MONTHS3 = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def fetch_mcpages(house: dict, cfg: dict) -> list[Performance]:
    tz = ZoneInfo(house["tz"])
    today = today_in(tz).isoformat()
    rx = re.compile(cfg["sm_match"])
    suffix = re.compile(cfg.get("title_suffix") or r"(?!x)x")
    urls = [urljoin(cfg["mcpages"], a["href"]) for a in _soup(cfg["mcpages"]).select("a[href]")]
    out = []
    for u in dict.fromkeys(x for x in urls if rx.search(x)):
        try:
            s = _soup(u)
        except Exception:  # noqa: BLE001
            continue
        _time.sleep(_DELAY)
        og = s.find("meta", property="og:title")
        title = suffix.sub("", _html.unescape(og["content"] if og and og.get("content") else "")).strip()
        ls = [x for x in (clean(y) for y in s.get_text("\n").split("\n")) if x]
        if title.isupper():  # "THE CALL OF THE WILD"
            title = _fix_case(title.lower())
            title = title[:1].upper() + title[1:]
        heads = [(i, m) for i, m in ((i, _MC_HEAD.match(x)) for i, x in enumerate(ls)) if m]
        if not (title and heads):
            continue  # överst i sidan står datumet en gång utan tid; ta helst den förekomst som följs av tider
        i0, hm = next(((i, m) for i, m in heads if any(_MC_TIME.search(x) for x in ls[i + 1:i + 4])), heads[0])
        try:
            hd = datetime.strptime(f"{hm.group(1)[:3]} {hm.group(2)} {hm.group(3)}", "%b %d %Y").date()
        except ValueError:
            continue
        found = []
        for i in range(len(ls) - 2):  # biljettrutan
            if ls[i] in _MONTHS3 and ls[i + 1].isdigit() and _MC_TIME.fullmatch(ls[i + 2]):
                mo = _MONTHS3.index(ls[i]) + 1
                y = hd.year + (1 if mo < hd.month else 0)
                try:
                    found.append((date(y, mo, int(ls[i + 1])).isoformat(), _ampm(ls[i + 2])))
                except ValueError:
                    pass
        if not found:
            near = [x for x in ls[i0 + 1:i0 + 4] if _MC_TIME.search(x)]
            pick = next((x for x in near if re.search(r"concert", x, re.I)), near[-1] if near else "")
            tm = _MC_TIME.findall(pick)
            found = [(hd.isoformat(), _ampm(tm[-1]) if tm else "")]
        for d, tm in dict.fromkeys(found):
            if d >= today:
                out.append(_de_perf(house, title, d, tm, "", "", u, ""))
    return out


# ---------------------------------------------------------------- FullCalendar-flöde i JSON (Omaha Symphony)
# Kalendersidan (/calendar) hämtar sajtens egna öppna /concerts.json: {"data": [[{title, start "2027-01-15 19:30",
# url, description}, …], …]} med en post per föreställning och lokal tid.

def fetch_fullcal(house: dict, cfg: dict) -> list[Performance]:
    tz = ZoneInfo(house["tz"])
    today = today_in(tz).isoformat()
    data = get_json(cfg["fullcal"]).get("data") or []
    out = []
    for e in (x for g in data for x in (g if isinstance(g, list) else [g])):
        m = re.match(r"(\d{4}-\d\d-\d\d)(?:[ T](\d\d:\d\d))?", e.get("start") or "")
        title = _html.unescape(clean(e.get("fullTitle") or e.get("title") or ""))
        if not (m and title) or m.group(1) < today:
            continue
        desc = clean(BeautifulSoup(e.get("description") or "", "lxml").get_text(" "))
        out.append(_de_perf(house, title, m.group(1), m.group(2) or "", "", "", e.get("url") or house["web"], desc))
    return out


# ---------------------------------------------------------------- Next.js-sida med konsertlistan inbäddad (Charleston Symphony)
# /concerts/ byggs i webbläsaren, men sidans eget dataflöde (React Server Components) står i HTML:en: objekt
# {"id":"7789","title":"…","url":"/concerts/messiah2026/2026-12-03", …, "time":"2026-06-26T19:30:00-04:00", venue {title}}.
# Datumet tas ur adressen; i "time" gäller bara klockslaget (datumdelen är när posten skapades).

def fetch_nextconcerts(house: dict, cfg: dict) -> list[Performance]:
    tz = ZoneInfo(house["tz"])
    today = today_in(tz).isoformat()
    raw = get_text(cfg["nextconcerts"]).replace('\\"', '"')
    rx = re.compile(r'\{"id":"\d+","title":"((?:[^"\\]|\\.)*)","url":"(/[a-z0-9/-]+?/(\d{4}-\d\d-\d\d))/?"')
    hits = list(rx.finditer(raw))
    out, seen = [], set()
    for i, m in enumerate(hits):
        if m.group(3) < today or m.group(2) in seen:
            continue
        seen.add(m.group(2))
        blk = raw[m.end():hits[i + 1].start() if i + 1 < len(hits) else len(raw)]
        tm = re.search(r'"time":"(?:\d{4}-\d\d-\d\dT)?(\d\d:\d\d)', blk)
        tm12 = None if tm else re.search(r'"time":"(\d{1,2}:\d\d\s*[AP]M)"', blk)
        ven = re.search(r'"venue[A-Za-z]*":\[?\{[^{}]{0,300}?"title":"((?:[^"\\]|\\.)*)"', blk)
        try:
            title = json.loads(f'"{m.group(1)}"')
            venue = json.loads(f'"{ven.group(1)}"') if ven else ""
        except ValueError:
            continue
        time_s = tm.group(1) if tm else _ampm(tm12.group(1)) if tm12 else ""
        out.append(_de_perf(house, _html.unescape(title), m.group(3), time_s, "",
                            "" if venue == cfg.get("hall") else venue, urljoin(cfg["nextconcerts"], m.group(2)), ""))
    return out


# ---------------------------------------------------------------- Orchestra of Southern Utah (Heritage Center Theater, Cedar City)
# Säsongssidan byggs med JavaScript ur webbplatsens öppna API (/api/concerts): titel, datum ("December 13, 2026"),
# tid ("7:30 PM", ibland "Activities at 12 noon, Concert 2:00 pm" – då gäller sista klockslaget), sal och biljettlänk.

def fetch_osu(house: dict, cfg: dict) -> list[Performance]:
    tz = ZoneInfo(house["tz"])
    today = today_in(tz).isoformat()
    out = []
    for c in get_json(cfg["osu"]):
        title = re.sub(cfg.get("title_suffix") or r"(?!x)x", "", clean(c.get("title") or ""), flags=re.I).strip()
        try:
            d = datetime.strptime(clean(c.get("date") or ""), "%B %d, %Y").date().isoformat()
        except ValueError:
            continue  # "October 1 to April 15" (säsongskort) o.d.
        if d < today or not title:
            continue
        times = re.findall(r"\d{1,2}(?::\d\d)?\s*[ap]\.?m", c.get("time") or "", re.I)
        venue = clean(c.get("venue") or "")
        p = _de_perf(house, title, d, _ampm(times[-1]) if times else "", "",
                     "" if venue == cfg.get("hall") else venue, cfg.get("page") or house["web"], c.get("description") or "")
        p.ticket_url = c.get("ticketLink") or ""
        out.append(p)
    return out


# ---------------------------------------------------------------- Konsertsidor med bara datum eller datumspann
# Arkansas Symphony: /event-sitemap.xml; varje konsertsida har "Jan 30, 2027 - Jan 31, 2027" under rubriken och
# "See Tickets area for concert times". Klockslag saknas, så varje program visas en gång med spelperioden.

_RANGE = re.compile(r"^([A-Z][a-z]{2,8})\.?\s+(\d{1,2}),\s+(\d{4})(?:\s*[-–]\s*([A-Z][a-z]{2,8})\.?\s+(\d{1,2}),\s+(\d{4}))?$")


def fetch_rangepages(house: dict, cfg: dict) -> list[Performance]:
    tz = ZoneInfo(house["tz"])
    t0 = today_in(tz)
    rx = re.compile(cfg["sm_match"])
    since = (t0 - timedelta(days=cfg.get("since_days", 400))).isoformat()
    urls = [u for u, lm in sitemap_urls(cfg["sitemap"], 1) if rx.search(u) and (not lm or lm[:10] >= since)]
    suffix = re.compile(cfg.get("title_suffix") or r"(?!x)x")
    out = []
    for u in list(dict.fromkeys(urls))[:cfg.get("max_pages", 200)]:
        try:
            s = _soup(u)
        except Exception:  # noqa: BLE001
            continue
        _time.sleep(_DELAY)
        og = s.find("meta", property="og:title")
        title = suffix.sub("", _html.unescape(og["content"])).strip() if og and og.get("content") else ""
        lines = [x for x in (clean(y) for y in s.get_text("\n").split("\n")) if x]
        for i, line in enumerate(lines):
            m = _RANGE.match(line)
            if not (m and title):
                continue
            try:
                a = datetime.strptime(f"{m.group(1)[:3]} {m.group(2)} {m.group(3)}", "%b %d %Y").date()
                b = datetime.strptime(f"{m.group(4)[:3]} {m.group(5)} {m.group(6)}", "%b %d %Y").date() if m.group(4) else a
            except ValueError:
                break
            if b < t0 or (b - a).days > 42:
                break
            span = _span(a, b)
            note = " ".join(lines[i + 1:i + 12])
            out.append(_de_perf(house, title, max(a, t0).isoformat(), "", "", "", u,
                                (f"period:{span} | " if span else "") + note))
            break  # första datumraden är konsertens (längre ner kan andra konserter nämnas)
    return out


# ---------------------------------------------------------------- Rockhouse Partners-kalender (rhp-events, biljetter i Etix)
# Augusta Symphony: /calendar/ listar konserterna som div.rhpSingleEvent under månadsrubriker
# (span.rhp-events-list-separator-month "January 2027"); varje konsert har "Thu, Jan 14", titel (a.url[title]),
# "Show: 7:30 pm" och biljettlänk. Listan kan förekomma två gånger på sidan (olika vyer); dubbletter tas bort.

def fetch_rhp(house: dict, cfg: dict) -> list[Performance]:
    tz = ZoneInfo(house["tz"])
    t0 = today_in(tz)
    soup = _soup(cfg["rhp"])
    out, seen, year = [], set(), t0.year
    for el in soup.select("span.rhp-events-list-separator-month, div.rhpSingleEvent"):
        if "rhp-events-list-separator-month" in (el.get("class") or []):
            m = re.search(r"\d{4}", el.get_text(" "))
            year = int(m.group(0)) if m else year
            continue
        a, dd = el.select_one("a.url[href]"), el.select_one(".singleEventDate, .eventMonth")
        if not (a and dd):
            continue
        m = re.search(r"([A-Z][a-z]{2})\w*\s+(\d{1,2})", clean(dd.get_text(" ")))
        if not m:
            continue
        try:
            d = datetime.strptime(f"{m.group(1)} {m.group(2)} {year}", "%b %d %Y").date()
        except ValueError:
            continue
        txt = clean(el.get_text(" "))
        tm = re.search(r"(?:Show|Starts?)\s*:\s*(\d{1,2}(?::\d\d)?\s*[ap]\.?m)", txt, re.I)
        title = _html.unescape(a.get("title") or clean(a.get_text(" ")))
        if d < t0 or (title, d) in seen:
            continue
        seen.add((title, d))
        tk = el.select_one('a[href*="etix.com"], .rhp-event-cta a[href]')
        venue = el.select_one(".rhp-event__venue--list")
        p = _de_perf(house, title, d.isoformat(), _ampm(tm.group(1)) if tm else "", "",
                     clean(venue.get_text(" ")) if venue else "", a["href"], txt)
        p.ticket_url = tk["href"] if tk else ""
        out.append(p)
    return out


# ---------------------------------------------------------------- Hawaiʻi Symphony Orchestra (Blaisdell Concert Hall, Honolulu)
# Säsongssidan (/concerts) har en ruta per program: serie, titel, ingress, "⌖  Blaisdell Concert Hall · Honolulu, HI"
# och föreställningarna som "Wed, Dec 16 · 7:30 PM", eller "Sat, Dec 19" med klockslaget på nästa rad. Årtal saknas på
# raderna; det första som lägger datumet inom ett år framåt används.

def fetch_hsoh(house: dict, cfg: dict) -> list[Performance]:
    tz = ZoneInfo(house["tz"])
    t0 = today_in(tz)
    s = _soup(cfg["hsoh"])
    ls = [x for x in (clean(y) for y in s.get_text("\n").split("\n")) if x]
    rx = re.compile(r"^(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun)[a-z]*,\s+([A-Z][a-z]{2})[a-z]*\.?\s+(\d{1,2})(?:\s*·\s*(\d{1,2}:\d\d\s*[AP]M))?$")
    out, seen = [], set()
    for i, x in enumerate(ls):
        if not x.startswith("⌖") or i < 2:
            continue
        title, desc = ls[i - 2], ls[i - 1]
        venue = clean(x.lstrip("⌖").split("·")[0])
        j = i + 1
        while j < len(ls) and not ls[j].upper().startswith("MORE DETAILS") and not ls[j].startswith("⌖"):
            m = rx.match(ls[j])
            if m:
                tm = m.group(3) or (ls[j + 1] if j + 1 < len(ls) and re.match(r"^\d{1,2}:\d\d\s*[AP]M$", ls[j + 1]) else "")
                d = None
                for y in (t0.year, t0.year + 1):
                    try:
                        c = datetime.strptime(f"{m.group(1)} {m.group(2)} {y}", "%b %d %Y").date()
                    except ValueError:
                        continue
                    if c >= t0 - timedelta(days=60):
                        d = c
                        break
                if d and d >= t0 and (title, d, tm) not in seen:
                    seen.add((title, d, tm))
                    out.append(_de_perf(house, title, d.isoformat(), _ampm(tm) if tm else "", "",
                                        "" if venue == cfg.get("hall") else venue, cfg["hsoh"], f"{ls[i - 3]}. {desc}"))
            j += 1
    return out


# ---------------------------------------------------------------- Idaho Falls Symphony (Frontier Center for the Performing Arts)
# Kalendern (/calendar/) listar div.event-item: datum "2/13/2027" (strong), titel (h3 a) och sal; klockslaget står på
# konsertsidan på raden efter datumet ("7:30pm").

def fetch_eventitems(house: dict, cfg: dict) -> list[Performance]:
    tz = ZoneInfo(house["tz"])
    today = today_in(tz).isoformat()
    soup = _soup(cfg["eventitems"])
    out = []
    for it in soup.select("div.event-item"):
        a, st = it.select_one("h3 a[href]"), it.select_one(".event-info strong")
        m = re.match(r"(\d{1,2})/(\d{1,2})/(\d{4})", clean(st.get_text(" ")) if st else "")
        if not (a and m):
            continue
        d = date(int(m.group(3)), int(m.group(1)), int(m.group(2))).isoformat()
        if d < today:
            continue
        u = urljoin(cfg["eventitems"], a["href"])
        ps = [clean(p.get_text(" ")) for p in it.select(".event-info p")]
        venue = next((p for p in ps if p and not re.match(r"\d{1,2}/\d{1,2}/\d{4}", p)), "")
        tm = ""
        try:
            lines = [x for x in (clean(y) for y in _soup(u).get_text("\n").split("\n")) if x]
            _time.sleep(_DELAY)
            for i, x in enumerate(lines[:-1]):
                if x == clean(st.get_text(" ")):
                    mt = re.match(r"^(\d{1,2}(?::\d\d)?\s*[ap]\.?m)", lines[i + 1], re.I)
                    if mt:
                        tm = _ampm(mt.group(1))
                        break
        except Exception:  # noqa: BLE001
            pass
        tk = it.select_one('a[href*="salesforce-sites"], a[href*="ticket"]')
        p = _de_perf(house, _html.unescape(clean(a.get_text(" "))), d, tm, "",
                     "" if venue == cfg.get("hall") else venue, u, clean(it.get_text(" ")))
        p.ticket_url = tk["href"] if tk else ""
        out.append(p)
    return out


# ---------------------------------------------------------------- Centro de Bellas Artes Luis A. Ferré (San Juan)
# Sidan laddar sin egen öppna fil cba-data.json: {"events": [{title, sala, description, ticketUrl,
# schedules: [{date: "2026-12-12", time: "8:00 PM" eller ""}]}]}. cba_sala begränsar till en sal (Sala Sinfónica).

def fetch_cbajson(house: dict, cfg: dict) -> list[Performance]:
    today = today_in(ZoneInfo(house["tz"])).isoformat()
    sala = re.compile(cfg.get("cba_sala") or r".", re.I)
    join = re.compile(cfg.get("cba_join") or r"(?!x)x", re.I)  # "Concierto Clásico 6" + beskrivningens första rad
    out, seen = [], set()
    for e in get_json(cfg["cbajson"]).get("events", []):
        title, venue = clean(e.get("title", "")), clean(e.get("sala", ""))
        if not title or not sala.search(venue):
            continue
        desc = [clean(x) for x in (e.get("description") or "").split("\n") if clean(x)]
        if join.search(title) and desc:  # versalrubriker ("GRAN CIERRE DE TEMPORADA") hoppas över
            title = f"{title}: {next((x for x in desc if not x.isupper()), desc[0])}"
        for sc in e.get("schedules") or []:
            d, t = (sc.get("date") or "")[:10], (sc.get("time") or "").strip()
            tm = (_ampm(t) if re.search(r"\d\s*[ap]\.?\s*m", t, re.I) else
                  f"{int(t[:-3]):02d}:{t[-2:]}" if re.fullmatch(r"\d{1,2}:\d\d", t) else "")
            if not re.fullmatch(r"\d{4}-\d\d-\d\d", d) or d < today or (title, d, tm) in seen:
                continue
            seen.add((title, d, tm))
            p = _de_perf(house, title, d, tm, "", venue, cfg["cbajson"].rsplit("/", 1)[0] + "/", " ".join(desc)[:300])
            if e.get("ticketUrl"):
                p.ticket_url = e["ticketUrl"]
            out.append(p)
    return out


# ---------------------------------------------------------------- Datum och klockslag i själva länken
# Les Violons du Roy: /en/programming/quebec-city-season/2026-12-17_19h30_a-la-messe-de-minuit-4943/ med länktexten
# "Quebec City À la messe de minuit December 17, 2026 at 19:30". linkdates_match väljer stad/serie.

def fetch_linkdates(house: dict, cfg: dict) -> list[Performance]:
    today = today_in(ZoneInfo(house["tz"])).isoformat()
    rx = re.compile(cfg["linkdates_match"])
    tail = re.compile(r"\s*(?:[A-Z][a-z]+ \d{1,2}, \d{4}|\d{1,2} [a-zéû]+ \d{4})(?:\s*(?:at|à)\s*\d{1,2}[:h]\d\d)?\s*$")
    out, seen = [], set()
    for u in cfg["linkdates"] if isinstance(cfg["linkdates"], list) else [cfg["linkdates"]]:
        for a in _soup(u).select("a[href]"):
            href = urljoin(u, a["href"])
            m = rx.search(href)
            hm = re.search(r"/(\d{4}-\d\d-\d\d)_(\d{1,2})h(\d\d)?_", href)
            title = tail.sub("", clean(a.get_text(" ")))
            if not (m and hm and title) or hm.group(1) < today or href in seen:
                continue
            seen.add(href)
            out.append(_de_perf(house, title, hm.group(1), f"{int(hm.group(2)):02d}:{hm.group(3) or '00'}", "", "", href, ""))
    return out


# ---------------------------------------------------------------- WordPress-inlägg med <time datetime> på sidan
# Hamilton Philharmonic: /wp-json/wp/v2/event ger konsertsidorna (en sida per föreställning, titeln slutar ofta med
# " – December 4, 2026"); varje sida har <time class="date-and-time" datetime="2026-12-04T19:30:00-05:00">.

def fetch_wptime(house: dict, cfg: dict) -> list[Performance]:
    tz = ZoneInfo(house["tz"])
    today = today_in(tz).isoformat()
    rows = []
    for page in range(1, 4):
        try:
            got = _j(f"{cfg['wptime']}?per_page=100&page={page}&_fields=link,title,modified")
        except Exception:  # noqa: BLE001
            break
        rows += got
        if len(got) < 100:
            break
    since = (today_in(tz) - timedelta(days=cfg.get("since_days", 500))).isoformat()
    out = []
    for r in rows[:cfg.get("max_pages", 150)]:
        if (r.get("modified") or "9")[:10] < since:
            continue
        u = r["link"]
        try:
            s = _soup(u)
        except Exception:  # noqa: BLE001
            continue
        _time.sleep(_DELAY)
        t = s.find("time", attrs={"datetime": re.compile(r"^\d{4}-\d\d-\d\dT\d\d:\d\d")})
        if not t:
            continue
        dt = datetime.fromisoformat(t["datetime"])
        dt = dt.astimezone(tz) if dt.tzinfo else dt
        d = dt.date().isoformat()
        if d < today:
            continue
        title = _html.unescape(r["title"]["rendered"])
        title = re.sub(r"\s*[–—-]\s*(?:[A-Z][a-z]+day,?\s+)?[A-Z][a-z]+\.?\s+\d{1,2}(?:,\s*\d{4})?\s*$", "", title).strip()
        desc = s.find("meta", attrs={"name": "description"}) or s.find("meta", property="og:description")
        buy = s.select_one("a[href*='salesforce-sites.com'], a.button.purchase[href]")
        p = _de_perf(house, title, d, dt.strftime("%H:%M"), "", "", u,
                     _html.unescape(desc["content"]) if desc and desc.get("content") else "")
        if buy:
            p.ticket_url = buy["href"]
        out.append(p)
    return out


# ---------------------------------------------------------------- Säsongssida på spanska (Orquesta Sinfónica de Yucatán)
# "Septiembre - Diciembre 2026" (årtalet) / "Programa 8 Verdi 125" / "Diciembre" / "Viernes 4" / "8:00 p.m." / … / "Lugar"
# / "Palacio de la Música". En ny "Programa"-rad börjar nästa konsert.

_ES_MONTHS = {m: i for i, m in enumerate(["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
                                           "septiembre", "octubre", "noviembre", "diciembre"], 1)}
_ES_DAY = re.compile(r"^(?:lunes|martes|mi[eé]rcoles|jueves|viernes|s[aá]bado|domingo)\s+(\d{1,2})$", re.I)
_ES_TIME = re.compile(r"^(\d{1,2}):(\d\d)\s*([ap])\.?\s*m\.?$", re.I)


def fetch_es_season(house: dict, cfg: dict) -> list[Performance]:
    today = today_in(ZoneInfo(house["tz"]))
    out = []
    for u in cfg["es_season"] if isinstance(cfg["es_season"], list) else [cfg["es_season"]]:
        ls = [x for x in (clean(y) for y in _soup(u).get_text("\n").split("\n")) if x]
        year, title, month, last_m, day, venue_at = today.year, "", 0, 0, 0, {}
        perfs = []
        for i, line in enumerate(ls):
            y = re.search(r"\b(20\d\d)\b", line)
            if y and re.search(r"enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre",
                               line, re.I) and len(line) < 40:
                year, last_m = int(y.group(1)), 0
                if "-" in line:  # "Septiembre - Diciembre 2026": årtalet gäller sista månaden
                    first = _ES_MONTHS.get(line.split("-")[0].strip().lower(), 0)
                    last = _ES_MONTHS.get(re.sub(r"\s*20\d\d", "", line.split("-")[1]).strip().lower(), 0)
                    if first > last:
                        year -= 1
                continue
            if re.match(cfg.get("es_title", r"^Programa\b"), line, re.I):
                title, month, day = re.sub(r"^Programa\s+\d+\s*", "", line).strip() or line, 0, 0
                continue
            if line.lower() in _ES_MONTHS:
                m = _ES_MONTHS[line.lower()]
                if last_m and m < last_m:
                    year += 1
                month = last_m = m
                continue
            dm = _ES_DAY.match(line)
            if dm:
                day = int(dm.group(1))
                continue
            tm = _ES_TIME.match(line)
            if tm and title and month and day:
                t = f"{int(tm.group(1)) % 12 + (12 if tm.group(3).lower() == 'p' else 0):02d}:{tm.group(2)}"
                perfs.append([title, date(year, month, day), t, ""])
                continue
            if line == "Lugar" and i + 1 < len(ls):
                for p in perfs:
                    if p[0] == title and not p[3]:
                        p[3] = ls[i + 1]
        for title, d, t, venue in perfs:
            if d >= today:
                out.append(_de_perf(house, title, d.isoformat(), t, "", "" if venue == cfg.get("hall") else venue, u, ""))
    return out


# ---------------------------------------------------------------- Orquesta Filarmónica de la Ciudad de México (Drupal)
# /conciertos?field_fechas_value[value][year]=2026 listar säsongen: månadsrubrik ("Ene", "Feb" … "Dic"), en eller flera
# rader "Sáb 24 - 18:00" (åtskilda av "/"; "Dom 01" efter "Sáb 31" hör till nästa månad), titeln och "Leer más...".

_ES_MON3 = {"ene": 1, "feb": 2, "mar": 3, "abr": 4, "may": 5, "mayo": 5, "jun": 6, "jul": 7, "ago": 8, "sep": 9, "oct": 10,
            "nov": 11, "dic": 12}
_OFCM_DAY = re.compile(r"^(?:lun|mar|mi[eé]|jue|vie|s[aá]b|dom)\w*\.?\s+(\d{1,2})\s*-\s*(\d{1,2}):(\d\d)$", re.I)


def fetch_ofcm(house: dict, cfg: dict) -> list[Performance]:
    today = today_in(ZoneInfo(house["tz"]))
    out = []
    for year in (today.year, today.year + 1):
        u = f"{cfg['ofcm']}?field_fechas_value%5Bvalue%5D%5Byear%5D={year}"
        s = _soup(u)
        more = [urljoin(u, a["href"]) for a in s.select("a[href]") if clean(a.get_text(" ")).startswith("Leer más")]
        for t in s(["script", "style", "nav", "header", "footer"]):
            t.decompose()
        ls = [x for x in (clean(y) for y in s.get_text("\n").split("\n")) if x]
        month, dates, k = 0, [], 0
        for line in ls:
            low = line.lower().rstrip(".")
            if low in _ES_MON3:
                month = _ES_MON3[low]
                continue
            dm = _OFCM_DAY.match(line)
            if dm and month:
                day = int(dm.group(1))
                mo = month + 1 if dates and day < dates[-1][0].day and dates[-1][0].month == month else month
                yy = year + (1 if mo == 13 else 0)
                dates.append((date(yy, (mo - 1) % 12 + 1, day), f"{int(dm.group(2)):02d}:{dm.group(3)}"))
                continue
            if line.startswith("Leer más"):
                k += 1
                continue
            if line == "/" or not dates:
                continue
            if line.startswith("¡"):  # "¡Con preconcierto en el lobby!"
                continue
            title = line
            url = more[k] if k < len(more) else u
            if not re.search(r"suspendido|cancelado", title, re.I):
                for d, tm in dates:
                    if d >= today:
                        out.append(_de_perf(house, title, d.isoformat(), tm, "", "", url, ""))
            dates = []
    return out
