"""Tester mot sparade utdrag av operahusens sidor och biljettsystem (struktur från november 2026).
Kör: python -m pytest scraper/tests  (eller python scraper/tests/test_parsers.py)"""
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "sources"))

from common import normalize_genre, iso_to_local, uncap  # noqa: E402


def fin(perfs):
    return [p.finalize().to_dict() for p in perfs]


# ---- tidszoner: datum och klockslag gäller husets lokala tid

def test_iso_to_local_house_time():
    # 03:30 UTC den 5 december är 19:30 den 4 december i Los Angeles och 22:30 den 4 december i New York
    assert iso_to_local("2099-12-05T03:30:00Z", "America/Los_Angeles") == ("2099-12-04", "19:30")
    assert iso_to_local("2099-12-05T03:30:00Z", "America/New_York") == ("2099-12-04", "22:30")
    assert iso_to_local("2099-12-04T19:30:00", "America/Chicago") == ("2099-12-04", "19:30")  # redan lokal tid


def test_today_per_house():
    import run
    from datetime import datetime
    from zoneinfo import ZoneInfo
    for hid in ("la-opera", "met-opera", "opera-bellas-artes"):
        tz = ZoneInfo(run.HOUSE_BY_ID[hid]["tz"])
        assert run.today_for(hid) == datetime.now(tz).date().isoformat()


def test_genre_normalization():
    assert normalize_genre("Barn och familj") == "Barn & unga"
    assert normalize_genre("", "Trettondagskonsert med bal") == "Konsert"
    assert uncap("TURANDOT") == "Turandot" and uncap("La traviata") == "La traviata"


# ---- Tessitura (TNEW)

def _tnew_prod(title, perfs, perf_title=None):
    return {"productionTitle": title, "description": "", "productionSeasonActionUrl": "https://my.example.org/100",
            "performances": [{"id": i, "iso8601DateString": iso, "performanceTitle": perf_title or title,
                              "actionUrl": f"https://my.example.org/100/{i}", "isPerformanceVisible": True,
                              "performanceStatusMessage": msg, "hasLimitedSeatingAvailable": False, "productTypeName": ""}
                             for i, (iso, msg) in enumerate(perfs)]}


def test_tnew_parse():
    import tnew
    house = {"id": "houston-grand-opera", "city": "Houston", "tz": "America/Chicago", "web": "https://example.org"}
    cfg = {"exclude": r"book club|tours?"}
    prods = [
        _tnew_prod("<em>Aida</em>", [("2099-01-22T19:30:00.0000000-06:00", ""), ("2099-01-24T19:30:00.0000000-06:00", "Sold Out!")]),
        _tnew_prod("TURANDOT", [("2099-02-12T19:30:00.0000000-06:00", "")]),
        _tnew_prod("<p>Nowell, Nowell</p>\n<p>presented by Key Chorale</p>", [("2099-03-01T16:00:00.0000000-06:00", "")]),
        _tnew_prod("Opera Book Club: Aida", [("2099-01-10T19:00:00.0000000-06:00", "")]),
        _tnew_prod("2026-27 Events", [("2099-04-01T19:00:00.0000000-05:00", "")], perf_title="Sip & Sing"),
        _tnew_prod("FY27 Carmen", [("2099-05-01T14:00:00", "")]),
        _tnew_prod("The Pirates of Penzance - Tucson", [("2099-02-06T19:30:00", "")]),
    ]
    rows = fin(tnew.parse(house, cfg, prods))
    got = [(r["title"], r["date"], r["time"], r["genre"], r["status"], r["city"]) for r in rows]
    assert ("Aida", "2099-01-22", "19:30", "Opera", "", "") in got
    assert ("Aida", "2099-01-24", "19:30", "Opera", "utsalt", "") in got
    assert ("Turandot", "2099-02-12", "19:30", "Opera", "", "") in got
    assert ("Nowell, Nowell", "2099-03-01", "16:00", "Opera", "", "") in got
    assert ("Sip & Sing", "2099-04-01", "19:00", "Opera", "", "") in got
    assert ("Carmen", "2099-05-01", "14:00", "Opera", "", "") in got
    assert ("The Pirates of Penzance", "2099-02-06", "19:30", "Operett", "", "Tucson") in got
    assert not any("Book Club" in r["title"] for r in rows)
    assert rows[0]["ticketUrl"].startswith("https://my.example.org/100/")


def test_tnew_timezone_conversion():
    import tnew
    # Tiden med UTC-offset räknas om till husets tid (här Phoenix, som inte har sommartid)
    house = {"id": "arizona-opera", "city": "Phoenix", "tz": "America/Phoenix", "web": "https://example.org"}
    rows = tnew.parse(house, {}, [_tnew_prod("Tosca", [("2099-07-04T02:30:00Z", "")])])
    assert (rows[0].date, rows[0].time) == ("2099-07-03", "19:30")


# ---- egna hämtare

def test_sf_opera():
    import na_custom
    rows = na_custom.parse_sf([
        {"name": "Tosca", "eventDate": "2099-06-04T19:30:00-07:00", "eventType": "Performance", "location": "War Memorial Opera House",
         "viewDetailCtaUrl": "/operas/tosca/", "buyTicketCtaUrl": "/smartseat/?itemNumber=1", "soldOut": False, "performanceNote": ""},
        {"name": "Pride Concert", "eventDate": "2099-06-25T20:00:00-07:00", "eventType": "Concert", "location": "x"},
        {"name": "Grand Finale Dinner", "eventDate": "2099-06-16T17:00:00-07:00", "eventType": None},
        {"name": "Opera in the Park", "eventDate": "2026-09-13T13:30:00", "eventType": None},
    ])
    assert [(r.title, r.date, r.time, r.genre) for r in rows] == [
        ("Tosca", "2099-06-04", "19:30", "Opera"), ("Pride Concert", "2099-06-25", "20:00", "Konsert")]
    assert rows[0].url == "https://www.sfopera.com/operas/tosca/"


def test_coc():
    import na_custom
    rows = na_custom.parse_coc([{
        "Title": "The Turn of the Screw", "Link": "/tickets/2627-season/the-turn-of-the-screw", "ProductionSeasonNumber": 2538,
        "Venue": {"Title": "Four Seasons Centre for the Performing Arts"}, "IsDuplicate": 0,
        "Performances": [{"PerformanceNumber": 2539, "PerformanceDate": "2099-01-23T19:30:00-05:00", "Availability": 10, "IsOnSale": True}]}])
    r = rows[0]
    assert (r.title, r.date, r.time, r.genre) == ("The Turn of the Screw", "2099-01-23", "19:30", "Opera")
    assert r.ticket_url == "https://my.coc.ca/2538/2539"


def test_french_dates():
    import na_custom
    t = "| 1 mai 2099 - 19h30 | | 4 mai 2099 - 19h30 | 9 mai 2099 - 14h00 | 22 mai 2099 à 14 h | 1er juin 2099 à 19 h 30 | 26 septembre 2099 |"
    assert na_custom.fr_datetimes(t) == [("2099-05-01", "19:30"), ("2099-05-04", "19:30"), ("2099-05-09", "14:00"),
                                         ("2099-05-22", "14:00"), ("2099-06-01", "19:30")]


# ---- generell hämtare
from zoneinfo import ZoneInfo as _Z


def test_generic_jsonld_events():
    from sources import generic as g
    html = '''<html><head><script type="application/ld+json">
    {"@context":"https://schema.org","@graph":[
      {"@type":"TheaterEvent","name":"La Traviata","startDate":"2099-12-03T19:30:00+01:00",
       "url":"/de/spielplan/traviata/","location":{"@type":"Place","name":"Großes Haus","address":{"addressLocality":"Wien"}},
       "offers":{"@type":"Offer","url":"https://tickets.example/1","availability":"https://schema.org/SoldOut"}},
      {"@type":["Event","DanceEvent"],"name":"Giselle","startDate":"2099-12-04T18:00:00Z"},
      {"@type":"Organization","name":"Oper"}]}
    </script></head></html>'''
    evs = g.events_from_jsonld(html, "https://oper.example/", _Z("Europe/Vienna"))
    assert len(evs) == 2
    t = evs[0]
    assert (t["title"], t["date"], t["time"], t["status"]) == ("La Traviata", "2099-12-03", "19:30", "utsalt")
    assert t["url"] == "https://oper.example/de/spielplan/traviata/" and t["venue"] == "Großes Haus"
    assert evs[1]["time"] == "19:00"  # 18:00 UTC = 19:00 i Wien
    assert g.guess_genre(evs[1]) == "Balett/dans"
    assert g.guess_genre(t) == "Övrigt" or g.guess_genre(t) == "Opera"


def test_generic_time_cards_and_genre():
    from sources import generic as g
    from bs4 import BeautifulSoup
    html = '''<div class="card"><a href="/opera/tosca"><h3>Tosca</h3></a><time datetime="2099-01-15T20:00">15/1</time></div>
              <div class="card"><h3>Lo Schiaccianoci</h3><p>Balletto</p><time datetime="2099-01-16">16/1</time></div>'''
    evs = g.events_from_time_cards(BeautifulSoup(html, "lxml"), "https://teatro.example/", _Z("Europe/Rome"))
    assert [(e["title"], e["date"], e["time"]) for e in evs] == [("Tosca", "2099-01-15", "20:00"), ("Lo Schiaccianoci", "2099-01-16", "")]
    assert g.guess_genre(evs[0]) == "Opera"
    assert g.guess_genre({"title": "Die lustige Witwe", "desc": "Operette von Lehár"}) == "Operett"
    assert g.guess_genre({"title": "Fiddler on the Roof"}) == "Musikal"
    assert g.guess_genre({"title": "Щелкунчик", "desc": "балет"}) == "Balett/dans"


def test_generic_discover_calendars():
    from sources import generic as g
    html = '<a href="/de/spielplan/">Spielplan</a><a href="/presse/">Presse</a><a href="https://other.example/kalender">x</a>'
    assert g.discover_calendars(html, "https://oper.example/") == ["https://oper.example/de/spielplan/"]


def test_all_houses_have_valid_config():
    from houses import HOUSES
    from zoneinfo import ZoneInfo
    import run
    ids = [h["id"] for h in HOUSES]
    assert len(ids) == len(set(ids))
    for h in HOUSES:
        assert h["country"] in ("US", "CA", "MX") and h["web"].startswith("http")
        assert h["tz"].startswith("America/"), h["id"]
        ZoneInfo(h["tz"])  # giltig tidszon
        assert h["id"] in run.FETCHERS


def test_generic_microdata_nested_location():
    from sources import generic as g
    from bs4 import BeautifulSoup
    html = '''<div itemscope itemtype="https://schema.org/TheaterEvent">
      <div itemprop="location" itemscope itemtype="https://schema.org/Place">
        <a itemprop="url" href="https://www.komische-oper-berlin.de/">x</a><span itemprop="name">Komische Oper Berlin</span>
        <span itemprop="address">Bismarckstraße 110</span></div>
      <meta itemprop="startDate" content="2099-03-01T19:30:00+01:00">
      <h3 itemprop="name">Die Zauberflöte</h3><a itemprop="url" href="/de/spielplan/zauberfloete/">mehr</a>
    </div>'''
    evs = g.events_from_microdata(BeautifulSoup(html, "lxml"), "https://www.komische-oper-berlin.de/", _Z("Europe/Berlin"))
    assert len(evs) == 1
    e = evs[0]
    assert e["title"] == "Die Zauberflöte" and e["venue"] == "Komische Oper Berlin" and e["time"] == "19:30"
    assert e["url"] == "https://www.komische-oper-berlin.de/de/spielplan/zauberfloete/"
    assert g.guess_genre(e) == "Opera"


def test_generic_time_cards_generic_heading():
    from sources import generic as g
    from bs4 import BeautifulSoup
    html = '''<div><a href="/produktion/hoffmanns-erzaehlungen-0">Hoffmanns Erzählungen</a><h4>Besetzung</h4>
              <a href="/ensemble/wolfgang-stefan-schwaiger">Wolfgang Stefan Schwaiger, Statisterie der Oper</a>
              <time datetime="2099-01-10T19:30">x</time><time datetime="2099-01-10T05:26">upd</time></div>
              <div><h3>Choose a performance</h3><a href="https://on.example/whats-on/don-giovanni/book/797401">Book</a>
              <time datetime="2099-02-05T19:00">x</time></div>'''
    evs = g.events_from_time_cards(BeautifulSoup(html, "lxml"), "https://oper.example/", _Z("Europe/Berlin"))
    assert [(e["title"], e["time"]) for e in evs] == [("Hoffmanns Erzählungen", "19:30"), ("Don Giovanni", "19:00")]
    assert g.guess_genre({"title": "Lo schiaccianoci"}) == "Balett/dans"
    assert g.guess_genre({"title": "Carmen-Suite"}) != "Opera"
    assert g.guess_genre({"title": "Die Fledermaus"}) == "Operett"


def test_met_manual_html():
    sys.path.insert(0, str(HERE.parent / "manual"))
    import met_from_html as m
    html = """<h2>December 2099</h2><ul>
    <li class="ace-cal-grid-day ace-cal-grid-day-inactive"><span class="ace-cal-grid-day-date">30</span></li>
    <li class="ace-cal-grid-day"><span class="ace-cal-grid-day-date">4</span><ul class="ace-cal-grid-day-content"><li>
      <div class="ace-cal-grid-time-group"><div class="ace-cal-grid-time-header"><p>7:30 PM</p></div>
      <div class="ace-cal-grid-event"><a href="https://www.metopera.org/season/x/jenufa/" class="ace-cal-grid-event-name">Jenůfa</a>
      <p class="ace-cal-grid-event-cta"><a href="https://www.metopera.org/smartseat?itemNumber=1">Buy Tickets</a></p></div></div>
      <div class="ace-cal-grid-time-group"><div class="ace-cal-grid-time-header"><p>1:00 PM</p></div>
      <div class="ace-cal-grid-event"><a class="ace-cal-grid-event-name">TAPED BROADCAST PRESENTATION: Medea</a></div></div>
      <div class="ace-cal-grid-time-group"><div class="ace-cal-grid-time-header"><p>12:00 PM</p></div>
      <div class="ace-cal-grid-event"><a class="ace-cal-grid-event-name">Swan Lake - ABT</a></div></div></li></ul></li></ul>"""
    rows = m.parse(html)
    assert [(r["title"], r["date"], r["time"], r["genre"]) for r in rows] == [
        ("Jenůfa", "2099-12-04", "19:30", ""), ("Swan Lake - ABT", "2099-12-04", "12:00", "Balett/dans")]
    assert rows[0]["ticket_url"].endswith("itemNumber=1")


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("OK", name)
