"""Operahus och operafestivaler i USA, Kanada och Mexiko. Ordningen här är ordningen i appens filter.

Varje hus har sin egen tidszon ("tz"): alla datum och klockslag i datafilen gäller husets lokala tid,
och "från idag" räknas också i husets tid (både i hämtningen och i appen).

Hur huset hämtas:
  tnew="värd"   – biljettsystemet Tessitura (TNEW), se sources/tnew.py. Valfritt: skip, only, genre.
  annars        – den generella hämtaren (sources/generic.py) med fälten nedan, eller en egen hämtare i
                  sources/na_custom.py (CUSTOM), som då ersätter den generella.

Valfria fält för den generella hämtaren:
  calendar  – lista med kalendersidor
  detail    – regex för länkar till föreställningssidor (för hus utan JSON-LD i kalendern)
  exclude   – regex för titlar/länkar som inte ska med (t.ex. rundvisningar)
  only      – regex som titel/plats/länk måste matcha
  genre     – genre när inget annat framgår
  pages, page_fmt – sidnumrering, t.ex. pages=4, page_fmt="{url}?page={page}"
"""

ET, CT, MT, AZ, PT = "America/New_York", "America/Chicago", "America/Denver", "America/Phoenix", "America/Los_Angeles"

# Sådant som inte är föreställningar: samtal, kurser, rundvisningar, insamlingar m.m.
_EXCL = (r"\btours?\b|backstage|book club|dives? deep|meet the artists?|community conversation|master ?class|movie club|"
         r"uncorked|lecture|\btalks?\b|symposium|preview|open house|open rehearsal|finishing touches|workshop|"
         r"\bclass(es)?\b|camp\b|audition|gift card|gift certificate|subscription|membership|donat|parking|"
         r"\bball\b|gala dinner|luncheon|lunch (&|and) learn|brunch|\bdinners?\b|afternoon tea|happy hour|\bsummit\b|"
         r"visite|visita guiada|conférence|conferencia|taller|atelier\b")


def H(hid, name, city, country, web, tz, season="året runt", **cfg):
    cfg.setdefault("exclude", _EXCL)
    cfg.setdefault("genre", "Opera")  # operahusens okända titlar är oftast operor (nya verk m.m.)
    return {"id": hid, "name": name, "city": city, "country": country, "web": web, "season": season,
            "tz": tz, "cfg": cfg}


_ALL = [
    # USA
    H("met-opera", "Metropolitan Opera", "New York", "US", "https://www.metopera.org", ET,
      calendar=["https://www.metopera.org/calendar/"]),
    H("la-opera", "LA Opera", "Los Angeles", "US", "https://www.laopera.org", PT,
      calendar=["https://www.laopera.org/performances/"]),
    H("sf-opera", "San Francisco Opera", "San Francisco", "US", "https://www.sfopera.com", PT,
      calendar=["https://www.sfopera.com/calendar/"]),
    H("lyric-opera-chicago", "Lyric Opera of Chicago", "Chicago", "US", "https://www.lyricopera.org", CT,
      calendar=["https://www.lyricopera.org/calendar/"]),
    H("houston-grand-opera", "Houston Grand Opera", "Houston", "US", "https://www.houstongrandopera.org", CT,
      tnew="my.houstongrandopera.org"),
    H("washington-national-opera", "Washington National Opera", "Washington", "US", "https://www.kennedy-center.org/wno/", ET,
      calendar=["https://www.kennedy-center.org/wno/home/2026-2027/"]),
    H("seattle-opera", "Seattle Opera", "Seattle", "US", "https://www.seattleopera.org", PT,
      calendar=["https://www.seattleopera.org/performances-events/"]),
    H("dallas-opera", "The Dallas Opera", "Dallas", "US", "https://dallasopera.org", CT,
      tnew="secure.dallasopera.org"),
    H("minnesota-opera", "Minnesota Opera", "Minneapolis", "US", "https://mnopera.org", CT,
      tnew="my.mnopera.org"),
    H("opera-philadelphia", "Opera Philadelphia", "Philadelphia", "US", "https://www.operaphila.org", ET,
      calendar=["https://www.operaphila.org/whats-on/"]),
    H("boston-lyric-opera", "Boston Lyric Opera", "Boston", "US", "https://blo.org", ET,
      tnew="ticketing.blo.org"),
    H("santa-fe-opera", "The Santa Fe Opera", "Santa Fe", "US", "https://www.santafeopera.org", MT, "sommar",
      calendar=["https://www.santafeopera.org/season/"]),
    H("san-diego-opera", "San Diego Opera", "San Diego", "US", "https://www.sdopera.org", PT,
      tnew="tickets.sdopera.org"),
    H("opera-theatre-st-louis", "Opera Theatre of Saint Louis", "St. Louis", "US", "https://opera-stl.org", CT, "sommar",
      tnew="ticketing.opera-stl.org"),
    H("glimmerglass", "The Glimmerglass Festival", "Cooperstown", "US", "https://glimmerglass.org", ET, "sommar",
      calendar=["https://glimmerglass.org/calendar/"], follow=True, detail=r"/events/[^/]+/?$"),
    H("lyric-opera-kansas-city", "Lyric Opera of Kansas City", "Kansas City", "US", "https://kcopera.org", CT,
      tnew="tickets.kcopera.org"),
    H("atlanta-opera", "The Atlanta Opera", "Atlanta", "US", "https://www.atlantaopera.org", ET,
      tnew="tickets.atlantaopera.org"),
    H("arizona-opera", "Arizona Opera", "Phoenix", "US", "https://azopera.org", AZ,
      tnew="tickets.azopera.org"),
    H("utah-opera", "Utah Opera", "Salt Lake City", "US", "https://utahopera.org", MT,
      # Utah Symphony | Utah Opera säljer i samma kassa; bara operaproduktionerna tas med
      tnew="my.usuo.org", only=r"\bopera\b|don giovanni|cinderella|steve jobs|madama|traviata|tosca|bohème|boheme|"
                               r"carmen|rigoletto|figaro|magic flute|butterfly|turandot|aida\b|otello|faust|werther"),
    H("portland-opera", "Portland Opera", "Portland", "US", "https://www.portlandopera.org", PT,
      tnew="secure.portlandopera.org"),
    H("pittsburgh-opera", "Pittsburgh Opera", "Pittsburgh", "US", "https://pittsburghopera.org", ET,
      calendar=["https://pittsburghopera.org/calendar"], follow=True, detail=r"/season/[^/]+/?$"),
    H("cincinnati-opera", "Cincinnati Opera", "Cincinnati", "US", "https://www.cincinnatiopera.org", ET,
      tnew="my.cincinnatiopera.org"),
    H("detroit-opera", "Detroit Opera", "Detroit", "US", "https://detroitopera.org", "America/Detroit",
      tnew="cart.detroitopera.org", skip=r"sip (&|and) stroll|prima experience|street/hip ?hop"),
    H("florida-grand-opera", "Florida Grand Opera", "Miami", "US", "https://www.fgo.org", ET,
      tnew="my.fgo.org"),
    H("opera-colorado", "Opera Colorado", "Denver", "US", "https://www.operacolorado.org", MT,
      tnew="my.operacolorado.org"),
    H("austin-opera", "Austin Opera", "Austin", "US", "https://austinopera.org", CT,
      tnew="my.austinopera.org"),
    H("central-city-opera", "Central City Opera", "Central City", "US", "https://centralcityopera.org", MT, "sommar"),
    H("sarasota-opera", "Sarasota Opera", "Sarasota", "US", "https://www.sarasotaopera.org", ET,
      tnew="tickets.sarasotaopera.org",
      # Operahuset hyrs också ut till andra arrangörer ("presented by …", baletten, orkestern)
      skip=r"presented by|concert association|sarasota ballet|sarasota orchestra|la musica|cuban ballet|moonlight|"
           r"star academy|images of dance|key chorale|\beco summit|scd \+"),
    H("palm-beach-opera", "Palm Beach Opera", "West Palm Beach", "US", "https://pbopera.org", ET,
      calendar=["https://pbopera.org/"], follow=True, detail=r"/event/[^/]+/?$"),
    H("virginia-opera", "Virginia Opera", "Norfolk", "US", "https://vaopera.org", ET,
      tnew="ticketing.vaopera.org"),
    H("opera-san-jose", "Opera San José", "San José", "US", "https://www.operasj.org", PT,
      tnew="secure.operasj.org"),
    H("chicago-opera-theater", "Chicago Opera Theater", "Chicago", "US", "https://www.chicagooperatheater.org", CT),
    H("des-moines-metro-opera", "Des Moines Metro Opera", "Indianola", "US", "https://desmoinesmetroopera.org", CT, "sommar"),
    H("spoleto-festival-usa", "Spoleto Festival USA", "Charleston", "US", "https://spoletousa.org", ET, "sommar"),
    # Kanada
    H("canadian-opera-company", "Canadian Opera Company", "Toronto", "CA", "https://www.coc.ca", "America/Toronto",
      calendar=["https://www.coc.ca/productions"]),
    H("opera-de-montreal", "Opéra de Montréal", "Montréal", "CA", "https://operademontreal.com", "America/Toronto",
      calendar=["https://operademontreal.com/programmation"]),
    H("vancouver-opera", "Vancouver Opera", "Vancouver", "CA", "https://www.vancouveropera.ca", "America/Vancouver",
      tnew="secure.vancouveropera.ca", skip=r"goh ballet"),
    H("calgary-opera", "Calgary Opera", "Calgary", "CA", "https://www.calgaryopera.com", "America/Edmonton",
      tnew="shop.calgaryopera.com"),
    H("edmonton-opera", "Edmonton Opera", "Edmonton", "CA", "https://www.edmontonopera.com", "America/Edmonton",
      tnew="tickets.edmontonopera.com"),
    H("opera-de-quebec", "Opéra de Québec", "Québec", "CA", "https://operadequebec.com", "America/Toronto"),
    H("manitoba-opera", "Manitoba Opera", "Winnipeg", "CA", "https://manitobaopera.mb.ca", "America/Winnipeg"),
    H("pacific-opera-victoria", "Pacific Opera Victoria", "Victoria", "CA", "https://pov.ca", "America/Vancouver"),
    H("opera-atelier", "Opera Atelier", "Toronto", "CA", "https://www.operaatelier.com", "America/Toronto"),
    # Mexiko
    H("opera-bellas-artes", "Ópera de Bellas Artes", "Ciudad de México", "MX", "https://inba.gob.mx", "America/Mexico_City",
      calendar=["https://inba.gob.mx/opera"]),
]

# Konfiguration för hämtarna (följer inte med till appen)
GENERIC_CFG = {h["id"]: h["cfg"] for h in _ALL if "tnew" not in h["cfg"]}
TNEW_CFG = {h["id"]: h["cfg"] for h in _ALL if "tnew" in h["cfg"]}
HOUSES = [{k: v for k, v in h.items() if k != "cfg"} for h in _ALL]
HOUSE_BY_ID = {h["id"]: h for h in HOUSES}

# Föreställningar som ett hus publicerar men som visas under ett annat hus: (hus som hämtar, mönster i titeln, hus som visas)
REASSIGN: list[tuple[str, str, str]] = []

# Husnamn på latinska bokstäver för hus vars eget namn skrivs med andra bokstäver (inga i Nordamerika i dag)
LATIN_NAMES: dict[str, str] = {}
NAME_LANG_BY_COUNTRY: dict[str, str] = {}

COUNTRIES = sorted({h["country"] for h in HOUSES})
