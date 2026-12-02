"""Konserthus, orkestrar med egen sal, jazzscener och konsertfestivaler i USA, Kanada och Mexiko. Ordningen här är ordningen i appens filter.

Varje hus har sin egen tidszon ("tz"): alla datum och klockslag i datafilen gäller husets lokala tid,
och "från idag" räknas också i husets tid (både i hämtningen och i appen).

Hur huset hämtas (ett av):
  cards={...}      – programsidan i vanlig HTML, se sources/cards.py
  tnew="värd"      – biljettsystemet Tessitura (TNEW), se sources/tnew.py
  secutix="adress" – biljettsystemet Secutix, se sources/shared.py
  koobin="adress"  – biljettsystemet Koobin
  spektrix=(domän, kund) – biljettsystemet Spektrix (sources/concert_custom.py)
  custom="namn"    – en egen hämtare i sources/concert_custom.py (fetch_<namn>), t.ex. custom="carnegie" 
  annars           – den generella hämtaren (sources/generic.py, schema.org/JSON-LD) med calendar/detail/follow

Gemensamma fält:
  genre   – genre när inget annat framgår (Orkester för orkestrarnas egna serier, Jazz för jazzklubbar …)
  strict  – bara det som känns igen som klassiskt eller jazz tas med (för hus med mycket pop, standup m.m.)
  skip    – regex för sådant som inte ska med
  exclude/only – regex för titlar/länkar som inte ska med / måste finnas
Genrerna och vad som sorteras bort: sources/genres.py.
"""

ET, CT, MT, AZ, PT = "America/New_York", "America/Chicago", "America/Denver", "America/Phoenix", "America/Los_Angeles"
TOR, MTL, WPG, EDM, VAN, MEX = ("America/Toronto", "America/Toronto", "America/Winnipeg", "America/Edmonton",
                                "America/Vancouver", "America/Mexico_City")

# Sådant som inte är konserter: rundvisningar, föredrag, kurser, presentkort m.m. (gäller alla hämtare)
_EXCL = (r"führung|fuehrung|guided tour|backstage|\btours?\b|rundvisning|omvisning|rondleiding|guidad tur|guidad visning|opastettu kierros|visite guidée|visita guiada|"
         r"gutschein|gift ?card|gift voucher|presentkort|gavekort|abonnement|subscription|season ticket|wahlabo|membership|"
         r"workshop|masterclass|meisterkurs|\bkurs\b|vortrag|lecture|\btalk\b|föredrag|symposium|"
         r"parking|parkering|garderob|cloakroom|\bdinner\b|brunch|\bquiz\b|yoga|ticket protection|prosecco|champagne|"
         r"glass of|\bprogramme\b|drinks? (package|voucher)|pre-?order|test event|donation|merch|happy hour|book club|open rehearsal|pre-concert|preconcert|concert preview|insights|community conversation|camp\b|audition|rehearsal|\bin concert\b|live to film|film with (live|(the )?\w*\s?(orchestra|symphony))|movies? (in concert|with (the )?live|screening)|live to picture|™|\btest\b|fundrais")


def H(hid, name, city, country, web, tz, season="året runt", **cfg):
    cfg.setdefault("exclude", _EXCL)
    return {"id": hid, "name": name, "city": city, "country": country, "web": web, "season": season,
            "tz": tz, "cfg": cfg}


_ALL = [
    # ------------------------------------------------------------ USA
    H("carnegie-hall", "Carnegie Hall", "New York", "US", "https://www.carnegiehall.org", ET, custom="carnegie"),
    H("ny-philharmonic", "New York Philharmonic (David Geffen Hall)", "New York", "US", "https://www.nyphil.org", ET,
      custom="made", sitemap="https://nyphil.org/sitemap", made_match=r"/concerts-tickets/({0}|{1})/[^/]+$", genre="Orkester",
      made_skip=r"/subscriptions|/explore/|gala|-tour|on-tour|/(asia|europe)"),
    H("jazz-at-lincoln-center", "Jazz at Lincoln Center (Rose Theater, The Appel Room)", "New York", "US", "https://jazz.org", ET,
      custom="wp_pages", wp="https://jazz.org", wp_types=["concert"], local_times=True, genre="Jazz", force_genre=True),
    H("dizzys-club", "Dizzy's Club (Jazz at Lincoln Center)", "New York", "US", "https://jazz.org/dizzys/", ET,
      calendar=["https://jazz.org/dizzys/"], genre="Jazz", force_genre=True),
    H("chamber-music-society", "Chamber Music Society of Lincoln Center (Alice Tully Hall)", "New York", "US",
      "https://www.chambermusicsociety.org", ET, tnew="my.chambermusicsociety.org", genre="Kammarmusik"),
    H("boston-symphony", "Boston Symphony Orchestra (Symphony Hall)", "Boston", "US", "https://www.bso.org", ET,
      custom="bso", genre="Orkester"),
    H("boston-philharmonic", "Boston Philharmonic Orchestra (Symphony Hall)", "Boston", "US", "https://www.bostonphil.org", ET,
      custom="manual", genre="Orkester"),  # för hand: scraper/manual/bostonphil_from_html.py
    H("springfield-symphony", "Springfield Symphony Orchestra (Symphony Hall)", "Springfield, MA", "US",
      "https://www.springfieldsymphony.org", ET, custom="manual"),  # för hand: scraper/manual/springfield_from_html.py
    H("tanglewood", "Tanglewood", "Lenox", "US", "https://www.bso.org/tanglewood", ET, "festival",
      custom="bso", tanglewood=True, genre="Orkester"),
    H("chicago-symphony", "Chicago Symphony Orchestra (Symphony Center)", "Chicago", "US", "https://chicagosymphony.org", CT,
      custom="cso", cso_pages=["/concerts-tickets/on-stage/", "/concerts-tickets/on-stage/chicago-symphony-orchestra/",
                               "/concerts-tickets/on-stage/chicago-symphony-presents/",
                               "/concerts-tickets/on-stage/civic-orchestra-of-chicago/"]),
    H("krannert-center", "Krannert Center for the Performing Arts", "Urbana", "US", "https://krannertcenter.com", CT,
      custom="krannert", krannert="https://krannertcenter.com", strict=True, orchestra=False,
      skip=r"parkinson|school performance"),
    H("illinois-symphony", "Illinois Symphony Orchestra (UIS Performing Arts Center)", "Springfield, IL", "US",
      "https://www.ilsymphony.org", CT, custom="manual", genre="Orkester"),  # för hand: scraper/manual/ilsymphony_from_html.py
    H("peoria-symphony", "Peoria Symphony Orchestra (Peoria Civic Center)", "Peoria", "US", "https://peoriasymphony.org", CT,
      custom="peoria", peoria="https://peoriasymphony.org/calendar/", genre="Orkester",
      skip=r"luncheon|whiskey|guild|social"),
    H("indianapolis-symphony", "Indianapolis Symphony Orchestra (Hilbert Circle Theatre)", "Indianapolis", "US",
      "https://www.indianapolissymphony.org", ET, tnew="tickets.indianapolissymphony.org", genre="Orkester",
      skip=r"into the music|first thursday|aperitif|a discussion with"),
    H("indianapolis-chamber-orchestra", "Indianapolis Chamber Orchestra", "Indianapolis", "US", "https://www.icomusic.org", ET,
      custom="tribe", tribe="https://www.icomusic.org", tribe_skip=r"silent film|steamboat bill", genre="Orkester"),
    H("south-bend-symphony", "South Bend Symphony Orchestra (Morris Performing Arts Center)", "South Bend", "US",
      "https://southbendsymphony.org", ET, custom="sitemap_jsonld", sitemap="https://southbendsymphony.org/sitemap.xml",
      sm_match=r"/events/[^/]+/$", since_days=400, genre="Orkester",
      skip=r"listen \+ learn|tales \+ tunes"),
    # Michigan
    H("detroit-symphony", "Detroit Symphony Orchestra (Orchestra Hall)", "Detroit", "US", "https://www.dso.org", ET,
      custom="dso", dso="https://www.dso.org/events-and-tickets/list", genre="Orkester",
      skip=r"annual meeting|memory caf|open rehearsal|community ensembles|family experience|academy showcase|civic jazz|"
           r"sensory-friendly|dementia-friendly|danceability|neighbors in harmony"),
    H("ums-ann-arbor", "UMS – University Musical Society (Hill Auditorium)", "Ann Arbor", "US", "https://ums.org", ET,
      tnew="tickets.ums.org", strict=True, orchestra=False),
    H("ann-arbor-symphony", "Ann Arbor Symphony Orchestra (Michigan Theater)", "Ann Arbor", "US", "https://a2so.org", ET,
      spektrix=("system.spektrix.com", "annarborsymphonyorchestra"), genre="Orkester"),
    H("grand-rapids-symphony", "Grand Rapids Symphony (DeVos Performance Hall)", "Grand Rapids", "US",
      "https://www.grsymphony.org", ET, custom="grs", wp="https://www.grsymphony.org", genre="Orkester", force_genre=True,
      skip=r"coffee with"),
    H("flint-symphony", "Flint Symphony Orchestra (The Whiting)", "Flint", "US", "https://www.thefim.org", ET,
      tnew="tickets.thefim.org", only=r"flint (youth )?symphony|fsolive", skip=r"^fsolive", genre="Orkester"),
    H("lansing-symphony", "Lansing Symphony Orchestra (Wharton Center)", "East Lansing", "US",
      "https://www.lansingsymphony.org", ET, spektrix=("system.spektrix.com", "lansingsymphonyorchestra"),
      skip=r"meet (&|and) greet", genre="Orkester"),
    H("saginaw-bay-symphony", "Saginaw Bay Symphony Orchestra (Temple Theatre)", "Saginaw", "US",
      "https://saginawbayorchestra.com", ET, custom="mec", wp="https://saginawbayorchestra.com", genre="Orkester", force_genre=True),
    H("cliff-bells", "Cliff Bell's", "Detroit", "US", "https://www.cliffbells.com", ET, custom="tribe",
      tribe="https://www.cliffbells.com", tribe_skip=r"closed for", genre="Jazz"),
    H("dirty-dog-jazz-cafe", "Dirty Dog Jazz Café", "Grosse Pointe Farms", "US", "https://www.dirtydogjazz.com", ET,
      custom="tribe", tribe="https://www.dirtydogjazz.com", genre="Jazz"),
    # New Mexico
    H("new-mexico-philharmonic", "New Mexico Philharmonic (Popejoy Hall m.fl.)", "Albuquerque", "US", "https://nmphil.org", MT,
      custom="tribe", tribe="https://nmphil.org", genre="Orkester"),
    H("santa-fe-pro-musica", "Santa Fe Pro Musica (Lensic, Loretto Chapel)", "Santa Fe", "US", "https://santafepromusica.com",
      MT, tnew="tickets.sfpromusica.org", genre="Kammarmusik"),
    H("santa-fe-chamber-music-festival", "Santa Fe Chamber Music Festival (St. Francis Auditorium, Lensic)", "Santa Fe", "US",
      "https://santafechambermusic.org", MT, "festival", tnew="secure.santafechambermusic.com", genre="Kammarmusik",
      skip=r"brain and music"),
    # Lensic: Santa Fe Symphony, jazz m.m.; Pro Musica ("270214 Borromeo Quartet") hämtas ovan, Met Opera-sändningarna tas inte med
    H("lensic", "Lensic Performing Arts Center (Santa Fe Symphony m.fl.)", "Santa Fe", "US", "https://lensic.org", MT,
      tnew="tickets.lensic.org", strict=True, orchestra=False,
      skip=r"^\d{6}|bach festival|winter orchestra|live in hd|samson et dalila|\botello\b|\bparsifal\b"),
    # Ohio (Cleveland Orchestra och Cincinnati Symphony finns ovan)
    H("columbus-symphony", "Columbus Symphony Orchestra (Ohio Theatre)", "Columbus", "US", "https://www.columbussymphony.com",
      ET, custom="tribe", tribe="https://www.columbussymphony.com", genre="Orkester", tribe_skip=r"ministry of sound"),
    H("dayton-performing-arts", "Dayton Philharmonic & Dayton Opera (Schuster Center)", "Dayton", "US",
      "https://www.daytonperformingarts.org", ET, tnew="secure.daytonperformingarts.org", genre="Orkester",
      skip=r"nutcracker|ballet|pointes of view|sensory|magic carpet|ghibli"),
    H("toledo-symphony", "Toledo Symphony Orchestra (Peristyle, Stranahan Theater)", "Toledo", "US",
      "https://www.toledosymphony.com", ET, custom="toledo", toledo="https://liveartstoledo.com/events/toledo-symphony/",
      genre="Orkester", skip=r"\s-\s*YP$"),  # YP = skolkonserter
    H("akron-symphony", "Akron Symphony Orchestra (E.J. Thomas Hall)", "Akron", "US", "https://akronsymphony.org", ET,
      custom="tribe", tribe="https://akronsymphony.org", genre="Orkester", tribe_skip=r"\bgala\b|celebrating 20 years"),
    H("canton-symphony", "Canton Symphony Orchestra (Umstattd Hall)", "Canton", "US", "https://www.cantonsymphony.org", ET,
      custom="tribe", tribe="https://www.cantonsymphony.org", genre="Orkester", tribe_skip=r"kinder concert"),
    H("jazz-arts-group-columbus", "Jazz Arts Group (Columbus Jazz Orchestra)", "Columbus", "US", "https://www.jazzartsgroup.org",
      ET, custom="tribe", tribe="https://www.jazzartsgroup.org", genre="Jazz", tribe_skip=r"pbj & jazz|youth jazz|jazzfest"),
    # Alabama
    H("alabama-symphony", "Alabama Symphony Orchestra (Jemison Concert Hall m.fl.)", "Birmingham", "US",
      "https://alabamasymphony.org", CT, custom="datelines", sitemap="https://alabamasymphony.org/concert-sitemap.xml",
      sm_match=r"/concert/[^/]+/$", no_weekday=True, title_suffix=r"\s*[-–|]\s*Alabama Symphony.*$", genre="Orkester"),
    H("mobile-symphony", "Mobile Symphony Orchestra (Saenger Theatre)", "Mobile", "US", "https://www.mobilesymphony.org",
      CT, custom="tribe", tribe="https://www.mobilesymphony.org", genre="Orkester"),
    # Alaska
    H("anchorage-symphony", "Anchorage Symphony Orchestra (Atwood Concert Hall)", "Anchorage", "US",
      "https://www.anchoragesymphony.org", "America/Anchorage", custom="squarespace",
      squarespace="https://www.anchoragesymphony.org/concerts-events", genre="Orkester", sq_skip=r"silent film"),
    # Arkansas
    H("arkansas-symphony", "Arkansas Symphony Orchestra (Robinson Center)", "Little Rock", "US",
      "https://www.arkansassymphony.org", CT, custom="rangepages",
      sitemap="https://www.arkansassymphony.org/event-sitemap.xml", sm_match=r"/events/[^/]+/$",
      title_suffix=r"\s*-\s*Arkansas Symphony.*$", genre="Orkester"),
    H("symphony-of-northwest-arkansas", "Symphony of Northwest Arkansas (SoNA, Walton Arts Center)", "Fayetteville", "US",
      "https://www.sonamusic.org", CT, custom="pagelines", pagelines="https://www.sonamusic.org/ticketed-performances",
      genre="Orkester"),
    H("walton-arts-center", "Walton Arts Center", "Fayetteville", "US", "https://www.waltonartscenter.org", CT,
      tnew="tickets.waltonartscenter.org", strict=True, orchestra=False,
      skip=r"dolly parton|piano battle|sona'?s"),  # SoNA:s konserter finns under eget hus
    # Connecticut
    H("new-haven-symphony", "New Haven Symphony Orchestra (Woolsey Hall m.fl.)", "New Haven", "US",
      "https://newhavensymphony.org", ET, spektrix=("tickets.newhavensymphony.org", "elmcitytickets"), genre="Orkester",
      title_strip=r"\s*\|\s*[A-Z][a-z]{2}\.?\s+\d{1,2}$", skip=r"pre-registration"),
    H("yale-school-of-music", "Yale School of Music (Morse Recital Hall, Sprague Hall m.fl.)", "New Haven", "US",
      "https://music.yale.edu", ET, tnew="music-tickets.yale.edu", strict=True, orchestra=False),
    H("firehouse-12", "Firehouse 12", "New Haven", "US", "https://firehouse12.com", ET, custom="squarespace",
      squarespace="https://firehouse12.com/jazz-series", genre="Jazz", force_genre=True),
    # Delaware
    H("delaware-symphony", "Delaware Symphony Orchestra (The Grand, Copeland Hall m.fl.)", "Wilmington, DE", "US",
      "https://www.delawaresymphony.org", ET, custom="manual", genre="Orkester"),
      # Salesforce-biljetter; läses in för hand, se scraper/manual/patronticket_from_html.py
    H("grand-opera-house-wilmington", "The Grand Opera House (Wilmington)", "Wilmington, DE", "US",
      "https://www.thegrandwilmington.org", ET, tnew="tickets.thegrandwilmington.org", strict=True, orchestra=False,
      skip=r"rock orchestra|daydreamer"),
    # Georgia
    H("atlanta-symphony", "Atlanta Symphony Orchestra (Atlanta Symphony Hall)", "Atlanta", "US", "https://www.aso.org", ET,
      custom="manual", genre="Orkester"),  # bot-skydd (406); läses in för hand, se scraper/manual/aso_from_html.py
    H("spivey-hall", "Spivey Hall (Clayton State University)", "Morrow", "US", "https://www.spiveyhall.org", ET,
      custom="datelines", links_from="https://spiveyhall.org/events/upcoming-events/", sm_match=r"/events/event/[^/]+/$",
      join_next=2, first_dateline=True, title_suffix=r"\s*[|–-]\s*Spivey Hall.*$", strict=True, orchestra=False,
      skip=r"opera studio"),  # skolföreställning
    H("emory-schwartz-center", "Emory Arts (Schwartz Center for Performing Arts)", "Atlanta", "US",
      "https://arts.emory.edu", ET, tnew="tickets.arts.emory.edu", strict=True, orchestra=False),
    H("savannah-music-festival", "Savannah Music Festival", "Savannah", "US", "https://www.savannahmusicfestival.org", ET,
      "festival", custom="tribe", tribe="https://www.savannahmusicfestival.org", strict=True, orchestra=False,
      tribe_skip=r"dancehall|blues in the garden"),
    H("augusta-symphony", "Augusta Symphony (Miller Theater)", "Augusta", "US", "https://augustasymphony.com", ET,
      custom="rhp", rhp="https://augustasymphony.com/calendar/", genre="Orkester",
      skip=r"\bgala\b|(masterworks|pops!) series"),  # säsongskorten ("2026-27 Piedmont Augusta Masterworks Series")
    H("savannah-philharmonic", "Savannah Philharmonic (Lucas Theatre for the Arts)", "Savannah", "US",
      "https://savannahphilharmonic.org", ET, custom="manual", genre="Orkester"),
      # bot-skydd (403); säsongs-pdf:en läses in för hand, se scraper/manual/savphil_from_pdf.py
    H("atlanta-chamber-players", "Atlanta Chamber Players", "Atlanta", "US", "https://www.atlantachamberplayers.com", ET,
      custom="tribe", tribe="https://www.atlantachamberplayers.com", genre="Kammarmusik"),
    H("velvet-note", "The Velvet Note", "Alpharetta", "US", "https://www.thevelvetnote.com", ET,
      calendar=["https://www.thevelvetnote.com/"], genre="Jazz", force_genre=True, skip=r"open mic",
      title_strip=r"^(?:(?:mon|tues|wednes|thurs|fri|satur|sun)days?,?\s+)?(?:[a-z]+\s+\d{1,2}(?:st|nd|rd|th)?"
                  r"(?:\s*(?:,|and|&)\s*(?:[a-z]+\s+)?\d{1,2}(?:st|nd|rd|th)?)*)\s*:\s*"),
    # Hawaii
    H("hawaii-symphony", "Hawaiʻi Symphony Orchestra (Blaisdell Concert Hall)", "Honolulu", "US", "https://www.myhso.org",
      "Pacific/Honolulu", custom="hsoh", hsoh="https://www.myhso.org/concerts", hall="Blaisdell Concert Hall",
      genre="Orkester"),
    # Idaho
    H("boise-philharmonic", "Boise Philharmonic (Morrison Center)", "Boise", "US", "https://boisephil.org", MT,
      calendar=["https://boisephil.org/"], genre="Orkester", skip=r"led zeppelin"),
    H("idaho-falls-symphony", "Idaho Falls Symphony (Frontier Center for the Performing Arts)", "Idaho Falls", "US",
      "https://ifsymphony.org", MT, custom="eventitems", eventitems="https://ifsymphony.org/calendar/",
      hall="Frontier Center for the Performing Arts", genre="Orkester"),
    # Iowa
    H("des-moines-symphony", "Des Moines Symphony (Des Moines Civic Center)", "Des Moines", "US", "https://dmsymphony.org",
      CT, custom="datelines", links_from=[f"https://dmsymphony.org/concerts-events/?page={i}" for i in range(1, 7)],
      sm_match=r"/concerts-events/[a-z0-9-]+/$", join_next=1, title_suffix=r"\s*-\s*Des Moines Symphony.*$",
      genre="Orkester", skip=r"maestro class"),
    H("orchestra-iowa", "Orchestra Iowa (Paramount Theatre, Cedar Rapids)", "Cedar Rapids", "US", "https://orchestraiowa.org",
      CT, custom="tribe", tribe="https://orchestraiowa.org", genre="Orkester"),
    H("quad-city-symphony", "Quad City Symphony Orchestra (Adler Theatre)", "Davenport", "US", "https://www.qcso.org", CT,
      custom="tribe", tribe="https://www.qcso.org", genre="Orkester", tribe_skip=r"behemoth"),  # filmvisning
    H("sioux-city-symphony", "Sioux City Symphony Orchestra (Orpheum Theatre)", "Sioux City", "US",
      "https://www.siouxcitysymphony.org", CT, custom="pagelines", pagelines="https://www.siouxcitysymphony.org/calendar",
      genre="Orkester"),
    H("waterloo-cedar-falls-symphony", "Waterloo-Cedar Falls Symphony (Gallagher Bluedorn)", "Cedar Falls", "US",
      "https://www.wcfsymphony.org", CT, custom="tribe", tribe="https://www.wcfsymphony.org", genre="Orkester"),
    # Kansas (Wichita Symphony säljer i Salesforce: manual/patronticket_from_html.py; Topeka Symphony: biljettsidan hos Arts People)
    H("lied-center-kansas", "Lied Center of Kansas (University of Kansas)", "Lawrence", "US", "https://lied.ku.edu", CT,
      custom="datelines", sitemap="https://lied.ku.edu/event-sitemap.xml", sm_match=r"/event/[a-z0-9-]+/$", no_weekday=True,
      title_suffix=r"\s*[|–-]\s*Lied Center.*$", strict=True, orchestra=False),
    H("topeka-symphony", "Topeka Symphony Orchestra (White Concert Hall)", "Topeka", "US", "https://www.topekasymphony.org",
      CT, custom="artspeople", artspeople="tso", hall="White Concert Hall", genre="Orkester"),
    # Kentucky (Kentucky Performing Arts: biljettsystemet svarar 403)
    H("louisville-orchestra", "Louisville Orchestra (Kentucky Center, Whitney Hall)", "Louisville", "US",
      "https://louisvilleorchestra.org", ET, custom="manual", genre="Orkester"),  # bot-skydd (406); se manual/louisville_from_html.py
    H("lexington-philharmonic", "Lexington Philharmonic (Singletary Center for the Arts)", "Lexington", "US",
      "https://lexphil.org", ET, custom="blocks", blocks="https://lexphil.org/events", hall="Singletary Center for the Arts",
      genre="Orkester"),
    # Maryland (Baltimore Symphony ovan; Strathmore: kö-spärr (queue-it))
    H("shriver-hall", "Shriver Hall Concert Series (Johns Hopkins University)", "Baltimore", "US", "https://shriverconcerts.org", ET,
      cards={"url": "https://shriverconcerts.org/concert/", "card": ".shriver_event", "title": "all:h3, .event_details > p",
             "date": "h2"}, title_strip=r"\s*\((?:Baltimore Debut|Winner of[^)]*)\)", genre="Kammarmusik"),
    H("annapolis-symphony", "Annapolis Symphony Orchestra (Maryland Hall)", "Annapolis", "US", "https://annapolissymphony.org",
      ET, custom="mcpages", mcpages="https://annapolissymphony.org/events/", sm_match=r"/events/[a-z0-9-]+/$",
      title_suffix=r"\s*[|–-]\s*Annapolis Symphony.*$", genre="Orkester",
      skip=r"pre[- ]concert lecture|\bgala\b|^bilingual"),  # "Bilingual Peter and the Wolf": skolföreställning
    H("maryland-symphony", "Maryland Symphony Orchestra (The Maryland Theatre)", "Hagerstown", "US",
      "https://www.marylandsymphony.org", ET, custom="tribe", tribe="https://www.marylandsymphony.org", genre="Orkester"),
    H("keystone-korner", "Keystone Korner Baltimore", "Baltimore", "US", "https://www.keystonekornerbaltimore.com", ET,
      custom="ecal", ecal="https://clickgobuynow.com/keystonekorner/calendar/", ecal_skip=r"^\(broadcast\)", genre="Jazz",
      force_genre=True),
    H("national-philharmonic", "National Philharmonic (The Music Center at Strathmore)", "North Bethesda", "US",
      "https://nationalphilharmonic.org", ET, custom="datelines",
      links_from="https://nationalphilharmonic.org/2026-2027-season-concerts/", sm_match=r"/event/[a-z0-9-]+/$",
      title_suffix=r"\s*[|–-]\s*National Philharmonic.*$", genre="Orkester"),
    H("clarice-smith-center", "The Clarice Smith Performing Arts Center (University of Maryland)", "College Park", "US",
      "https://theclarice.umd.edu", ET, custom="datelines",
      links_from=["https://theclarice.umd.edu/events/2026-27-season",
                  "https://theclarice.umd.edu/events/calendar?title=&field_genre_target_id=14176&field_event_category_target_id=All"],
      sm_match=r"/events/(?!calendar|festivals|20\d\d)[a-z0-9-]+$", join_next=2, first_dateline=True,
      title_suffix=r"\s*\|.*$", strict=True, orchestra=False, skip=r"^cancel"),
    # Maine
    H("portland-symphony-maine", "Portland Symphony Orchestra (Merrill Auditorium)", "Portland, ME", "US",
      "https://portlandsymphony.org", ET, cards={"url": "https://portlandsymphony.org/events/", "card": "article.type-event",
                                                 "title": "h1", "date": ".date", "time": ".time"},
      genre="Orkester", skip=r"^digital\b"),
    H("bangor-symphony", "Bangor Symphony Orchestra (Collins Center for the Arts)", "Bangor", "US",
      "https://www.bangorsymphony.org", ET, custom="datelines",
      links_from=["https://www.bangorsymphony.org/", "https://www.bangorsymphony.org/schedule/",
                  "https://www.bangorsymphony.org/schedule/chamber-music-series/"],  # webbplatskartan är inaktuell
      sm_match=r"/show/", no_weekday=True, title_suffix=r"\s*[|–-]\s*Bangor Symphony.*$", genre="Orkester",
      skip=r"soir[ée]e"),
    H("portland-ovations", "Portland Ovations", "Portland, ME", "US", "https://portlandovations.org", ET, custom="datelines",
      links_from="https://portlandovations.org/calendar/classical-events/", sm_match=r"/event/[a-z0-9-]+/$", no_weekday=True,
      title_suffix=r"\s*[|–-]\s*Portland Ovations.*$", title_strip=r"[“”\"]", genre="Kammarmusik"),
    # Mississippi
    H("mississippi-symphony", "Mississippi Symphony Orchestra (Thalia Mara Hall)", "Jackson, MS", "US", "https://msorchestra.com", CT,
      custom="tribe", tribe="https://msorchestra.com", hall="Thalia Mara Hall", genre="Orkester"),
    # Montana (Bozeman Symphony säljer i Salesforce: manual/patronticket_from_html.py)
    H("great-falls-symphony", "Great Falls Symphony (Mansfield Theater)", "Great Falls", "US", "https://www.gfsymphony.org", MT,
      custom="artspeople", artspeople="gfs", hall="Mansfield Theater", genre="Orkester"),
    H("billings-symphony", "Billings Symphony Orchestra & Chorale (Alberta Bair Theater)", "Billings", "US",
      "https://billingssymphony.org", MT, custom="datelines",
      links_from=["https://billingssymphony.org/", "https://billingssymphony.org/events/"],
      sm_match=r"/shows/[a-z0-9-]+/[a-z0-9-]+/$", no_weekday=True, join_next=1,
      title_suffix=r"\s*[|–-]\s*Billings Symphony.*$", genre="Orkester", skip=r"soir[ée]e"),
    # Nebraska (Lied Center for Performing Arts: 403)
    H("lincoln-symphony", "Lincoln's Symphony Orchestra (Lied Center for Performing Arts)", "Lincoln", "US",
      "https://lincolnsymphony.com", CT, custom="manual", genre="Orkester"),  # svarar inte härifrån; se manual/lincoln_from_html.py
    H("omaha-symphony", "Omaha Symphony (Holland Performing Arts Center)", "Omaha", "US", "https://www.omahasymphony.org", CT,
      custom="fullcal", fullcal="https://www.omahasymphony.org/concerts.json", genre="Orkester",
      title_strip=r"^\ufeff", skip=r"wizard of oz"),  # filmvisning med orkester
    H("omaha-chamber-music-society", "Omaha Chamber Music Society (Omaha Conservatory of Music)", "Omaha", "US",
      "https://www.omahachambermusic.org", CT, custom="pagelines", pagelines="https://www.omahachambermusic.org/concerts-new",
      genre="Kammarmusik", skip=r"^when & where"),
    # North Carolina (Middle C Jazz: programmet laddas med JavaScript)
    H("north-carolina-symphony", "North Carolina Symphony (Meymandi Concert Hall)", "Raleigh", "US", "https://www.ncsymphony.org",
      ET, custom="datelines", sitemap="https://ncsymphony.org/events-sitemap.xml", sm_match=r"/events/[a-z0-9-]+/$",
      since_days=200, no_weekday=True, join_next=1, first_dateline=True,
      title_suffix=r"\s*[|–-]\s*North Carolina Symphony.*$", genre="Orkester",
      title_strip=r"\s+(?:-\s+(?:Pops|Special)\s+|Special\s+)?(?:(?:Raleigh|Chapel Hill|Pinehurst|Southern Pines|Wilmington|"
                  r"Fayetteville|New Bern|Durham)\s+)?(?:(?:Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day\s+)?"
                  r"(?:[A-Z][a-z]+ \d{1,2}\s+)?(?:\d{1,4}(?::\d\d)?\s*[ap]m|Noon)$"),  # "Mozart … Chapel Hill Sunday 3pm"
    H("charlotte-symphony", "Charlotte Symphony Orchestra (Belk Theater, Knight Theater)", "Charlotte", "US",
      "https://www.charlottesymphony.org", ET, custom="manual", genre="Orkester"),  # bot-skydd; se manual/charlotte_from_html.py
    H("greensboro-symphony", "Greensboro Symphony Orchestra (Steven Tanger Center)", "Greensboro", "US",
      "https://www.greensborosymphony.org", ET, custom="tribe", tribe="https://www.greensborosymphony.org",
      hall="Steven Tanger Center", genre="Orkester"),
    H("winston-salem-symphony", "Winston-Salem Symphony (Reynolds Auditorium)", "Winston-Salem", "US",
      "https://www.wssymphony.org", ET, custom="tribe", tribe="https://www.wssymphony.org", hall="Reynolds Auditorium",
      genre="Orkester"),
    H("western-piedmont-symphony", "Western Piedmont Symphony", "Hickory", "US", "https://www.wpsymphony.org", ET,
      custom="tribe", tribe="https://www.wpsymphony.org", genre="Orkester"),
    H("wilmington-symphony", "Wilmington Symphony Orchestra (Wilson Center)", "Wilmington, NC", "US",
      "https://www.wilmingtonsymphony.org", ET, custom="pagelines", pagelines="https://www.wilmingtonsymphony.org/concerts",
      hall="Wilson Center @ CFCC", genre="Orkester", skip=r"mixer",
      title_up=r"series$|^family-friendly$|^youth concerts$|^special event$|presents$|^(?:buy tickets|learn more|view details)$"
               r"|\$|^on sale"),  # serie / titel / verk / datumrad
    H("carolina-performing-arts", "Carolina Performing Arts (Memorial Hall, UNC Chapel Hill)", "Chapel Hill", "US",
      "https://carolinaperformingarts.org", ET, tnew="tickets.carolinaperformingarts.org", strict=True, orchestra=False,
      title_strip=r"^CPA Series \|\s*"),
    H("ciompi-quartet", "Ciompi Quartet (Duke University)", "Durham", "US", "https://ciompi.org", ET,
      calendar=["https://ciompi.org/"], genre="Kammarmusik", skip=r"cultural crossroads"),  # turnéer i andra delstater
    # South Carolina (Spoleto Festival USA: 403; Greenville Symphonys konserter kommer via Peace Center)
    H("charleston-symphony", "Charleston Symphony (Gaillard Center)", "Charleston, SC", "US", "https://www.charlestonsymphony.org", ET,
      custom="nextconcerts", nextconcerts="https://www.charlestonsymphony.org/concerts/", hall="Gaillard Center",
      genre="Orkester", title_strip=r"^sold out:?\s*|\s*\((?:waitlist|now at [^)]*)\)", skip=r"dress rehearsal"),
    H("charleston-jazz", "Charleston Jazz (Charleston Music Hall m.fl.)", "Charleston, SC", "US", "https://www.charlestonjazz.com",
      ET, custom="tribe", tribe="https://www.charlestonjazz.com", genre="Jazz", force_genre=True, fix_caps=True),
    H("sc-philharmonic", "South Carolina Philharmonic (Koger Center for the Arts)", "Columbia", "US",
      "https://www.scphilharmonic.com", ET, custom="datelines",
      links_from=["https://www.scphilharmonic.com/", "https://www.scphilharmonic.com/calendar/"],
      sm_match=r"/concerts/20\d\d-20\d\d/[a-z0-9-]+/$", no_weekday=True, join_next=1, first_dateline=True,
      hall="Koger Center for the Arts", genre="Orkester"),
    H("peace-center", "Peace Center (Greenville Symphony m.fl.)", "Greenville", "US", "https://www.peacecenter.org", ET,
      tnew="secure.peacecenter.org", strict=True, orchestra=False),
    # Oklahoma
    H("tulsa-symphony", "Tulsa Symphony Orchestra (Tulsa Performing Arts Center)", "Tulsa", "US",
      "https://www.tulsasymphony.org", CT, custom="squarespace", squarespace="https://www.tulsasymphony.org/calendar",
      genre="Orkester", fix_caps=True),
    H("chamber-music-tulsa", "Chamber Music Tulsa", "Tulsa", "US", "https://chambermusictulsa.org", CT, custom="datelines",
      links_from="https://chambermusictulsa.org/season/2026-2027/", sm_match=r"/season-listings/[a-z0-9-]+/$", join_next=1,
      title_suffix=r"\s*[|–-]\s*Chamber Music Tulsa.*$", genre="Kammarmusik", fix_caps=True),
    H("oklahoma-city-philharmonic", "Oklahoma City Philharmonic (Civic Center Music Hall)", "Oklahoma City", "US",
      "https://www.okcphil.org", CT, custom="datelines",
      links_from=["https://www.okcphil.org/", "https://www.okcphil.org/events-tickets/"], sm_match=r"/concerts/[a-z0-9-]+/$",
      title_suffix=r"\s*[|–-]\s*Oklahoma City Phil.*$", genre="Orkester",
      skip=r"how to train your dragon|bugs bunny"),  # filmvisningar med orkester
    # Oregon (Oregon Symphony ovan; Chamber Music Northwest, Friends of Chamber Music, Cappella Romana: Salesforce)
    H("hult-center", "Hult Center for the Performing Arts (Eugene Symphony m.fl.)", "Eugene", "US", "https://www.hultcenter.org",
      PT, tnew="tickets.hultcenter.org", strict=True, orchestra=False, skip=r"star wars"),
    # Rhode Island (The VETS: 406; Providence Singers: Wix)
    H("rhode-island-philharmonic", "Rhode Island Philharmonic (The VETS)", "Providence", "US", "https://www.riphil.org", ET,
      custom="datelines", links_from="https://www.riphil.org/2026-2027-season", sm_match=r"riphil\.org/[a-z]{3}2[67]$",
      title_after=r"^20\d\d-\d\d SEASON$", year_less=True, genre="Orkester"),
    # South Dakota (Washington Pavilion: mest turnéer, SDSO:s konserter hämtas från orkesterns egna sidor)
    H("south-dakota-symphony", "South Dakota Symphony Orchestra (Washington Pavilion)", "Sioux Falls", "US",
      "https://www.sdsymphony.org", CT, custom="datelines",
      links_from=["https://www.sdsymphony.org/", "https://www.sdsymphony.org/concerts-tickets/"],
      sm_match=r"/all-concerts/(?!20\d\d-)[a-z0-9-]+/$", title_suffix=r"\s*[|–-]\s*South Dakota Symph.*$", no_weekday=True,
      first_dateline=True, split_dates=True, title_strip=r"\s*\(\d\)$", skip=r"star wars", genre="Orkester"),
    H("black-hills-symphony", "Black Hills Symphony Orchestra (Performing Arts Center)", "Rapid City", "US",
      "https://www.bhsymphony.org", MT, custom="pagelines", pagelines="https://www.bhsymphony.org/concert-schedule",
      title_up=r"get tickets|performing arts", genre="Orkester"),
    # Tennessee (Nashville Symphony ovan; Big Ears: 403; Rudy's Jazz Room: Eventbrite)
    H("jackson-symphony", "The Jackson Symphony (Carl Perkins Civic Center)", "Jackson, TN", "US",
      "https://www.thejacksonsymphony.org", CT, custom="pagelines", pagelines="https://www.thejacksonsymphony.org/concerts",
      venue_up=r"center|church|hall|theat|auditorium", title_up=r"learn more|buy tickets|free concert|sold out|ticket purchases",
      skip=r"^in concert: film with live", genre="Orkester"),  # Star Wars med orkester (titeln blir "In Concert: …")
    H("chattanooga-symphony", "Chattanooga Symphony & Opera", "Chattanooga", "US", "https://www.chattanoogasymphony.org", ET,
      custom="manual", genre="Orkester"),  # för hand: scraper/manual/chattanooga_from_html.py (CueBox, JavaScript)
    H("memphis-symphony", "Memphis Symphony Orchestra", "Memphis", "US", "https://www.memphissymphony.org", CT,
      custom="squarespace", squarespace="https://www.memphissymphony.org/calendar", fix_caps=True, genre="Orkester"),
    H("memphis-chamber-music", "Memphis Chamber Music Society", "Memphis", "US", "https://www.memphischambermusic.org", CT,
      custom="squarespace", squarespace="https://www.memphischambermusic.org/calendar", genre="Kammarmusik"),
    H("knoxville-symphony", "Knoxville Symphony Orchestra (Tennessee Theatre)", "Knoxville", "US",
      "https://www.knoxvillesymphony.com", ET, custom="datelines", links_from="https://knoxvillesymphony.com/concert-calendar/",
      sm_match=r"/concert/[a-z0-9-]+/$", title_suffix=r"\s*[|–-]\s*Knoxville Symphony.*$", year_less=True,
      skip=r"pirates of the caribbean|in concert$", genre="Orkester"),
    H("nashville-jazz-workshop", "Nashville Jazz Workshop (Jazz Cave)", "Nashville", "US", "https://www.nashvillejazz.org", CT,
      custom="squarespace", squarespace="https://www.nashvillejazz.org/concerts-1", force_genre="Jazz", genre="Jazz"),
    # Vermont (Flynn Center: 403; Lane Series: våren inte publicerad än)
    H("vermont-philharmonic", "Vermont Philharmonic", "Barre", "US", "https://www.vermontphilharmonic.com", ET,
      custom="pagelines", pagelines="https://www.vermontphilharmonic.com/calendar", skip=r"time tbd", genre="Orkester"),
    # Virginia (Wolf Trap: 403; Roanoke, Charlottesville, Richmond Jazz Society: stänger anslutningen för automatiska
    # hämtningar; Ferguson Center: inga konserter i biljettsystemet; Fairfax Symphony: datum utan årtal)
    H("virginia-symphony", "Virginia Symphony Orchestra (Chrysler Hall m.fl.)", "Norfolk", "US", "https://www.virginiasymphony.org",
      ET, tnew="tickets.virginiasymphony.org", genre="Orkester"),
    H("richmond-symphony", "Richmond Symphony (Carpenter Theatre)", "Richmond", "US", "https://www.richmondsymphony.com", ET,
      custom="tribe", tribe="https://www.richmondsymphony.com", genre="Orkester"),
    H("seattle-symphony", "Seattle Symphony (Benaroya Hall)", "Seattle", "US", "https://www.seattlesymphony.org", PT,
      custom="manual", genre="Orkester"),  # för hand: scraper/manual/seattle_from_html.py (queue-it)
    H("everett-philharmonic", "Everett Philharmonic Orchestra (Everett Civic Auditorium)", "Everett", "US",
      "https://www.everettphil.org", PT, custom="manual", genre="Orkester"),  # för hand: scraper/manual/everett_from_html.py
    # Washington (Spokane, Tacoma, Yakima, Earshot Jazz, Early Music Seattle: stänger
    # anslutningen; Jazz Alley: bara datumintervall utan klockslag)
    # West Virginia (Huntington Symphony: Wix och Salesforce)
    H("west-virginia-symphony", "West Virginia Symphony Orchestra (Clay Center)", "Charleston, WV", "US",
      "https://wvsymphony.org", ET, custom="datelines", links_from="https://wvsymphony.org/browseconcerts",
      sm_match=r"/season-calendar/[a-z0-9-]+$", join_next=1, title_suffix=r"\s*[—–-]\s*West Virginia Symph.*$",
      fix_caps=True, skip=r"in concert", genre="Orkester"),
    # Wisconsin (Grant Park ligger i Chicago; Overture Center: 403; Present Music: ingen kalender i Squarespace)
    H("milwaukee-symphony", "Milwaukee Symphony Orchestra (Bradley Symphony Center)", "Milwaukee", "US", "https://www.mso.org",
      CT, custom="datelines", links_from=["https://www.mso.org/concerts/"],
      links_months="https://www.mso.org/concerts/calendar/{year}/{month}/",
      sm_match=r"mso\.org/concerts/(?!common|packages|directions|groups|savings|calendar|events)[a-z0-9-]+/$",
      title_suffix=r"\s*[|–-]\s*Milwaukee Symph.*$", year_less=True, skip=r"in concert|our voice", genre="Orkester"),
    H("madison-symphony", "Madison Symphony Orchestra (Overture Hall)", "Madison", "US", "https://madisonsymphony.org", CT,
      custom="tribe", tribe="https://madisonsymphony.org", genre="Orkester"),
    H("milwaukee-musaik", "Milwaukee Chamber Orchestra (MusAIK)", "Milwaukee", "US", "https://www.milwaukeemusaik.org", CT,
      custom="datelines", links_from="https://www.milwaukeemusaik.org/event-calendar/", sm_match=r"/events/[a-z0-9-]+/$",
      title_suffix=r"\s*-\s*Milwaukee Chamber Orch.*$", fix_caps=True, genre="Kammarmusik"),
    H("la-crosse-symphony", "La Crosse Symphony Orchestra (Viterbo Fine Arts Center)", "La Crosse", "US",
      "https://www.lacrossesymphony.org", CT, custom="datelines",
      links_from="https://www.lacrossesymphony.org/concerts-events/concerts/", sm_match=r"/event/[a-z0-9-]+/$", join_next=1,
      title_suffix=r"\s*-\s*La Crosse Symph.*$", skip=r"rehearsal", genre="Orkester"),
    # Wyoming (Grand Teton Music Festival ovan; Cheyenne Symphony: 520)
    H("wyoming-symphony", "Wyoming Symphony Orchestra", "Casper", "US", "https://www.wyomingsymphony.org", MT,
      custom="pagelines", pagelines="https://www.wyomingsymphony.org/season", join_next=True, genre="Orkester"),
    # Puerto Rico: Orquesta Sinfónica de Puerto Rico och Festival Casals via Centro de Bellas Artes öppna datafil
    H("bellas-artes-san-juan", "Centro de Bellas Artes Luis A. Ferré (Sala Sinfónica Pablo Casals)", "San Juan", "US",
      "https://www.cba.pr.gov", "America/Puerto_Rico", custom="cbajson", cbajson="https://www.cba.pr.gov/cba-data.json",
      cba_sala=r"sinf", cba_join=r"^concierto cl[aá]sico \d+$", skip=r"star wars|george michael|reborn|tribut",
      strict=True, orchestra=False, genre="Orkester"),
    # Texas
    H("houston-symphony", "Houston Symphony (Jones Hall)", "Houston", "US", "https://houstonsymphony.org", CT,
      tnew="cart.houstonsymphony.org", genre="Orkester", skip=r"^live from jones hall"),  # strömmade konserter
    H("dallas-symphony", "Dallas Symphony Orchestra (Meyerson Symphony Center)", "Dallas", "US",
      "https://www.dallassymphony.org", CT, tnew="secure.dallassymphony.org", genre="Orkester"),
    H("fort-worth-symphony", "Fort Worth Symphony Orchestra (Bass Performance Hall)", "Fort Worth", "US",
      "https://fwsymphony.org", CT, custom="datelines",
      links_from=["https://fwsymphony.org/concerts-tickets/26-27-season/" + x
                  for x in ("symphonic-series", "pops-series", "chamber-series", "family-series", "specials")],
      sm_match=r"/26-27-season/[a-z-]+/[^/]+$", title_suffix=r"\s*[|–-]\s*Fort Worth Symphony.*$", genre="Orkester"),
    H("austin-symphony", "Austin Symphony Orchestra (Long Center)", "Austin", "US", "https://austinsymphony.org", CT,
      tnew="my.austinsymphony.org", genre="Orkester", skip=r"^bats\b"),
    H("da-camera", "Da Camera of Houston", "Houston", "US", "https://www.dacamera.com", CT,
      spektrix=("purchase.dacamera.com", "dacamera"), genre="Kammarmusik"),
    H("mercury-houston", "Mercury Chamber Orchestra", "Houston", "US", "https://www.mercuryhouston.org", CT,
      spektrix=("tix.mercuryhouston.org", "mercurychamberorchestra"), genre="Orkester", skip=r"\(virtual\)"),
    H("plano-symphony", "Plano Symphony Orchestra (Eisemann Center)", "Plano", "US", "https://www.planosymphony.org", CT,
      spektrix=("tickets.planosymphony.org", "planosymphony"), genre="Orkester",
      skip=r"reception|intersection of arts|school concerts|guild festive"),
    H("dallas-chamber-music", "Dallas Chamber Music", "Dallas", "US", "https://www.dallaschambermusic.org", CT,
      custom="pagelines", pagelines="https://www.dallaschambermusic.org/concerts", genre="Kammarmusik"),
    H("el-paso-symphony", "El Paso Symphony Orchestra (Plaza Theatre)", "El Paso", "US", "https://www.epso.org", MT,
      custom="tribe", tribe="https://www.epso.org", genre="Orkester", tribe_and_dates=True,
      tribe_skip=r"armon[ií]a symphony collective|auditions|led zeppelin"),
    H("lubbock-symphony", "Lubbock Symphony Orchestra (Buddy Holly Hall)", "Lubbock", "US",
      "https://www.lubbocksymphony.org", CT, custom="pagelines", pagelines="https://www.lubbocksymphony.org/concerts",
      hall="The Buddy Holly Hall", genre="Orkester"),
    H("cliburn", "Cliburn Concerts", "Fort Worth", "US", "https://cliburn.org", CT,
      calendar=["https://cliburn.org/concerts/"], genre="Recital"),
    # Pennsylvania
    H("pittsburgh-symphony", "Pittsburgh Symphony Orchestra (Heinz Hall)", "Pittsburgh", "US",
      "https://www.pittsburghsymphony.org", ET, custom="pso", pso="https://www.pittsburghsymphony.org/calendar",
      pso_org=r"^Pittsburgh Symphony", genre="Orkester", skip=r"sensory friendly|star wars"),  # filmvisningar
    H("philadelphia-chamber-music-society", "Philadelphia Chamber Music Society", "Philadelphia", "US",
      "https://www.pcmsconcerts.org", ET, custom="wp_pages", wp="https://www.pcmsconcerts.org", wp_types=["product"],
      genre="Kammarmusik", orchestra=False),
    H("curtis-institute", "Curtis Institute of Music (Field Concert Hall)", "Philadelphia", "US", "https://www.curtis.edu",
      ET, custom="curtis", curtis="https://www.curtis.edu/wp-json/curtis/v1/events?upcomingOnly=true", genre="Recital",
      orchestra=False),
    H("chris-jazz-cafe", "Chris' Jazz Cafe", "Philadelphia", "US", "https://www.chrisjazzcafe.com", ET,
      calendar=["https://www.chrisjazzcafe.com/events"], genre="Jazz", force_genre=True),
    H("bach-choir-of-bethlehem", "Bach Choir of Bethlehem", "Bethlehem", "US", "https://www.bach.org", ET,
      custom="tribe", tribe="https://www.bach.org", genre="Kör & vokal"),
    H("erie-philharmonic", "Erie Philharmonic (Warner Theatre)", "Erie", "US", "https://eriephil.org", ET,
      custom="squarespace", squarespace="https://eriephil.org/calendar", genre="Orkester"),
    H("lancaster-symphony", "Lancaster Symphony Orchestra", "Lancaster", "US", "https://www.lancastersymphony.org", ET,
      custom="datelines", links_from="https://www.lancastersymphony.org/",
      sm_match=r"^https://www\.lancastersymphony\.org/[a-z0-9-]+$", title_suffix=r"\s*—.*$", genre="Orkester"),
    H("reading-symphony", "Reading Symphony Orchestra (Santander Performing Arts Center)", "Reading", "US",
      "https://readingsymphony.org", ET, custom="tribe", tribe="https://readingsymphony.org", genre="Orkester"),
    # North Dakota
    H("fargo-moorhead-symphony", "Fargo-Moorhead Symphony Orchestra", "Fargo", "US", "https://www.fmsymphony.org", CT,
      custom="squarespace", squarespace="https://www.fmsymphony.org/upcoming-events", genre="Orkester"),
    H("bismarck-mandan-symphony", "Bismarck-Mandan Symphony Orchestra (Belle Mehus Auditorium)", "Bismarck", "US",
      "https://www.bismarckmandansymphony.org", CT, custom="daysline", daysline="https://www.bismarckmandansymphony.org/events/",
      link_match=r"/events/[A-Za-z0-9]+/$", hall="Belle Mehus Auditorium", genre="Orkester", force_genre=True,
      skip=r"red white (&|and) boom"),
    # Delstaten New York
    H("rochester-philharmonic", "Rochester Philharmonic Orchestra (Kodak Hall at Eastman Theatre)", "Rochester", "US",
      "https://rpo.org", ET, tnew="my.rpo.org", genre="Orkester", skip=r"sensory friendly"),
    H("buffalo-philharmonic", "Buffalo Philharmonic Orchestra (Kleinhans Music Hall)", "Buffalo", "US", "https://bpo.org", ET,
      custom="tribe", tribe="https://bpo.org", genre="Orkester", tribe_skip=r"little kids"),
    H("symphoria", "Symphoria (Crouse Hinds Theater, Syracuse)", "Syracuse", "US", "https://experiencesymphoria.org", ET,
      custom="tribe", tribe="https://experiencesymphoria.org", genre="Orkester"),
    H("albany-symphony", "Albany Symphony Orchestra (Palace Theatre, Troy Savings Bank Music Hall)", "Albany", "US",
      "https://albanysymphony.com", ET, spektrix=("system.spektrix.com", "albanysymphonyorchestra"), genre="Orkester",
      skip=r"concert shuttle"),
    H("caramoor", "Caramoor Center for Music and the Arts", "Katonah", "US", "https://caramoor.org", ET,
      spektrix=("system.spektrix.com", "caramoor"), strict=True, orchestra=False, skip=r"juilliard extension"),
    H("saratoga-performing-arts-center", "Saratoga Performing Arts Center (SPAC)", "Saratoga Springs", "US",
      "https://www.spac.org", ET, spektrix=("sales.spac.org", "saratogaperformingartscenter"), strict=True, orchestra=False,
      skip=r"munchkins|nutcracker notes"),
    H("bargemusic", "Bargemusic", "Brooklyn", "US", "https://www.bargemusic.org", ET, custom="tribe",
      tribe="https://www.bargemusic.org", genre="Kammarmusik"),
    # New Jersey
    H("new-jersey-symphony", "New Jersey Symphony (NJPAC Prudential Hall m.fl.)", "Newark", "US", "https://www.njsymphony.org",
      ET, tnew="my.njsymphony.org", genre="Orkester"),
    H("mccarter-theatre", "McCarter Theatre Center (Matthews Theatre, Berlind Theatre)", "Princeton", "US",
      "https://www.mccarter.org", ET, tnew="tickets.mccarter.org", strict=True, orchestra=False,
      skip=r"christmas carol|concessions"),
    H("princeton-university-concerts", "Princeton University Concerts (Richardson Auditorium)", "Princeton", "US",
      "https://concerts.princeton.edu", ET, custom="datelines", sitemap="https://concerts.princeton.edu/events-sitemap.xml",
      sm_match=r"/events/\d\d-\d\d-[^/]+/$", first_dateline=True, title_suffix=r"\s*[-–|]\s*Princeton University Concerts\s*$",
      genre="Kammarmusik", skip=r"book group|meditation|speed dating|mingle|do re meet|piano jam|movie|documentary|"
      r"hearing math|alec baldwin"),
    # Missouri
    H("kauffman-center", "Kauffman Center for the Performing Arts (Kansas City Symphony, Helzberg Hall)", "Kansas City", "US",
      "https://www.kauffmancenter.org", CT, tnew="tickets.kauffmancenter.org", strict=True, orchestra=False,
      skip=r"ballet|music theatre|lyric opera|broadway|high school|tubachristmas|classic albums live"),
    H("st-louis-symphony", "St. Louis Symphony Orchestra (Powell Hall)", "St. Louis", "US", "https://slso.org", CT,
      custom="datelines", sitemap="https://slso.org/event-sitemap.xml", sm_match=r"/event/[^/]+/$",
      title_suffix=r"\s*[-–|]\s*St\. Louis Symphony Orchestra\s*$", genre="Orkester",
      skip=r"muppet christmas carol|star wars: a new hope|^one piece|black jacket symphony"),  # filmvisningar, rockband
    # Nevada
    H("las-vegas-philharmonic", "Las Vegas Philharmonic (The Smith Center, Reynolds Hall)", "Las Vegas", "US",
      "https://lvphil.org", PT, custom="dso", dso="https://lvphil.org/2026-2027-season/", dso_links="lvphil.org/events/",
      hall="The Smith Center", title_suffix=r"\s*[-–|]\s*Las Vegas Philharmonic\s*$", genre="Orkester",
      exclude=_EXCL.replace("|™", "")),  # "A Very Vegas Christmas™" är orkesterns julkonsert
    H("reno-philharmonic", "Reno Philharmonic (Pioneer Center for the Performing Arts)", "Reno", "US", "https://renophil.com",
      PT, custom="ics", hall="Pioneer Center for the Performing Arts", genre="Orkester",
      ics="https://calendar.google.com/calendar/ical/8268766b3705685ecc29c9d69f610239a4a4bcf33afaf47654b507f05017f65e"
          "%40group.calendar.google.com/public/basic.ics",  # orkesterns offentliga kalender ("Public Calendar")
      ics_prefix=r"^Reno Phil(?: Classix)?(?: Finale)?:\s*", skip=r"conversations|play (&|and) sing for a day"),
    # Minnesota (Minnesota Orchestra ovan läses in för hand)
    H("saint-paul-chamber-orchestra", "The Saint Paul Chamber Orchestra (Ordway Concert Hall)", "Saint Paul", "US",
      "https://www.thespco.org", CT, custom="spco", spco="https://content.thespco.org/events/calendar", genre="Orkester"),
    H("duluth-superior-symphony", "Duluth Superior Symphony Orchestra (DECC Symphony Hall)", "Duluth", "US",
      "https://dsso.com", CT, custom="dsso", dsso="https://dsso.com/2026-27-concerts/", genre="Orkester"),
    H("schubert-club", "Schubert Club", "Saint Paul", "US", "https://schubert.org", CT, custom="tribe",
      tribe="https://schubert.org", tribe_skip=r"kidsjam", genre="Kammarmusik"),
    H("louisiana-philharmonic", "Louisiana Philharmonic Orchestra (Orpheum Theater)", "New Orleans", "US", "https://lpomusic.com",
      CT, custom="squarespace", squarespace="https://lpomusic.com/events", sq_skip=r"open rehearsal|market nights",
      genre="Orkester"),
    H("baton-rouge-symphony", "Baton Rouge Symphony Orchestra (River Center Theatre)", "Baton Rouge", "US",
      "https://www.brso.org", CT, custom="squarespace", squarespace="https://www.brso.org/event-calendar", genre="Orkester"),
    H("shreveport-symphony", "Shreveport Symphony Orchestra (RiverView Theater)", "Shreveport", "US",
      "https://www.shreveportsymphony.com", CT, custom="manual", genre="Orkester"),  # för hand: scraper/manual/shreveport_from_html.py
    H("la-phil", "LA Phil (Walt Disney Concert Hall)", "Los Angeles", "US", "https://www.laphil.com", PT,
      custom="instances", instances="https://www.laphil.com/sitemaps/event-instances-1.xml", genre="Orkester"),
    H("hollywood-bowl", "Hollywood Bowl", "Los Angeles", "US", "https://www.hollywoodbowl.com", PT, "festival",
      custom="instances", instances="https://www.hollywoodbowl.com/sitemaps/event-instances-1.xml", strict=True,
      skip=r"fireworks|b-52s|taskmaster|zelda|a perfect circle"),
    H("philadelphia-orchestra", "The Philadelphia Orchestra (Marian Anderson Hall)", "Philadelphia", "US",
      "https://philorch.ensembleartsphilly.org", ET, custom="made", sitemap="https://philorch.ensembleartsphilly.org/sitemap",
      made_match=r"/tickets-and-events/({2}|{3})-season/[^/]+$", genre="Orkester"),
    H("cleveland-orchestra", "The Cleveland Orchestra (Severance Music Center)", "Cleveland", "US",
      "https://www.clevelandorchestra.com", ET, custom="event_pages",
      events="https://www.clevelandorchestra.com/sitemaps/events-1.xml", genre="Orkester"),
    H("la-master-chorale", "Los Angeles Master Chorale (Walt Disney Concert Hall)", "Los Angeles", "US",
      "https://lamasterchorale.org", PT, tnew="tickets.lamasterchorale.org", genre="Kör & vokal"),
    H("la-chamber-orchestra", "LA Chamber Orchestra (LACO)", "Los Angeles", "US", "https://www.laco.org", PT,
      custom="sitemap_jsonld", sitemap="https://www.laco.org/sitemap.xml", sm_match=r"/events/[^/]+/$", genre="Orkester"),
    H("pasadena-symphony", "Pasadena Symphony and POPS (Ambassador Auditorium)", "Pasadena", "US",
      "https://pasadenasymphony-pops.org", PT, custom="tribe", tribe="https://pasadenasymphony-pops.org", genre="Orkester",
      tribe_page_times=True),
    H("long-beach-symphony", "Long Beach Symphony (Terrace Theater)", "Long Beach", "US", "https://longbeachsymphony.org", PT,
      custom="lbso", lbso="https://longbeachsymphony.org/calendar/"),
    H("san-diego-symphony", "San Diego Symphony (Jacobs Music Center)", "San Diego", "US", "https://www.sandiegosymphony.org", PT,
      custom="sdso", sdso=["https://www.sandiegosymphony.org/performances/list/", "https://www.theshell.org/performances/list/"],
      sdso_skip=r"san diego opera", strict=True, orchestra=False,
      skip=r"classic albums live"),  # husen hyrs ut: pop bara med symfoniorkester
    H("sf-performances", "San Francisco Performances (Herbst Theatre)", "San Francisco", "US", "https://sfperformances.org", PT,
      tnew="secure.sfperformances.org", strict=True),
    H("sacramento-philharmonic", "Sacramento Philharmonic & Opera (SAFE Credit Union PAC)", "Sacramento", "US",
      "https://www.sacphilopera.org", PT, spektrix=("system.spektrix.com", "sacphilopera"), genre="Orkester"),
    H("sf-symphony", "San Francisco Symphony (Davies Symphony Hall)", "San Francisco", "US", "https://www.sfsymphony.org",
      PT, custom="manual", genre="Orkester"),  # läses in för hand: scraper/manual/sfsymphony_from_html.py
    H("nso-kennedy-center", "National Symphony Orchestra (Kennedy Center)", "Washington", "US",
      "https://www.kennedy-center.org/nso/", ET, custom="manual", genre="Orkester"),  # för hand: scraper/manual/nso_from_html.py
    H("minnesota-orchestra", "Minnesota Orchestra (Orchestra Hall)", "Minneapolis", "US", "https://www.minnesotaorchestra.org",
      CT, custom="manual", genre="Orkester"),  # för hand: scraper/manual/minnesota_from_html.py
    H("cincinnati-symphony", "Cincinnati Symphony Orchestra (Music Hall)", "Cincinnati", "US", "https://www.cincinnatisymphony.org",
      ET, tnew="secure.cincinnatisymphony.org", genre="Orkester"),
    H("baltimore-symphony", "Baltimore Symphony Orchestra (Meyerhoff Symphony Hall)", "Baltimore", "US", "https://www.bsomusic.org",
      ET, tnew="my.bsomusic.org", genre="Orkester"),
    H("nashville-symphony", "Nashville Symphony (Schermerhorn Symphony Center)", "Nashville", "US",
      "https://www.nashvillesymphony.org", CT, tnew="tickets.nashvillesymphony.org", genre="Orkester"),
    H("colorado-symphony", "Colorado Symphony (Boettcher Concert Hall)", "Denver", "US", "https://coloradosymphony.org", MT,
      tnew="tickets.coloradosymphony.org", genre="Orkester"),
    H("colorado-springs-philharmonic", "Colorado Springs Philharmonic (Pikes Peak Center)", "Colorado Springs", "US",
      "https://csphilharmonic.org", MT, custom="manual", genre="Orkester"),  # för hand: scraper/manual/csphil_from_html.py
    H("utah-symphony", "Utah Symphony (Abravanel Hall)", "Salt Lake City", "US", "https://usuo.org", MT,
      calendar=["https://usuo.org/schedule/"], genre="Orkester"),
    H("salt-lake-symphony", "Salt Lake Symphony (Libby Gardner Concert Hall)", "Salt Lake City", "US",
      "https://saltlakesymphony.org", MT, custom="tribe", tribe="https://saltlakesymphony.org", tribe_cats="concerts",
      genre="Orkester"),  # www-adressen har fel certifikat
    H("orchestra-of-southern-utah", "Orchestra of Southern Utah (Heritage Center Theater)", "Cedar City", "US",
      "https://www.myosu.org", MT, custom="osu", osu="https://www.myosu.org/api/concerts",
      page="https://www.myosu.org/season", hall="Heritage Center Theater", genre="Orkester",
      skip=r"season tickets", title_suffix=r"\s*-\s*\w+day night$"),  # "Messiah -Sunday night"
    H("nova-chamber-music", "NOVA Chamber Music Series (Libby Gardner Concert Hall)", "Salt Lake City", "US",
      "https://www.novaslc.org", MT, custom="datelines", links_from="https://www.novaslc.org/concerts",
      sm_match=r"/concerts/\d{4}-\d{4}/concert-", join_next=True, first_dateline=True,
      title_suffix=r"\s*—\s*NOVA.*$", genre="Kammarmusik"),
    H("oregon-symphony", "Oregon Symphony (Arlene Schnitzer Concert Hall)", "Portland, OR", "US", "https://www.orsymphony.org", PT,
      calendar=["https://www.orsymphony.org/calendar"], genre="Orkester"),
    H("grand-teton-music-festival", "Grand Teton Music Festival", "Jackson, WY", "US", "https://gtmf.org", MT, "festival",
      custom="tribe", tribe="https://gtmf.org", tribe_skip=r"met opera in hd|live in hd"),
    H("phoenix-symphony", "The Phoenix Symphony (Symphony Hall)", "Phoenix", "US", "https://www.phoenixsymphony.org", AZ,
      custom="phoenix", wp="https://www.phoenixsymphony.org"),
    H("tucson-symphony", "Tucson Symphony Orchestra (Linda Ronstadt Music Hall)", "Tucson", "US", "https://www.tucsonsymphony.org",
      AZ, custom="tribe", tribe="https://www.tucsonsymphony.org", tribe_skip=r"ballet|nutcracker",
      genre="Orkester"),
    H("the-nash", "The Nash", "Phoenix", "US", "https://thenash.org", AZ, custom="nash", wp="https://thenash.org",
      genre="Jazz", force_genre=True),
    H("new-world-symphony", "New World Symphony (New World Center)", "Miami Beach", "US", "https://www.nws.edu", ET,
      tnew="cart.nws.edu", genre="Orkester"),
    H("jacksonville-symphony", "Jacksonville Symphony (Jacoby Symphony Hall)", "Jacksonville", "US", "https://www.jaxsymphony.org",
      ET, tnew="my.jaxsymphony.org", genre="Orkester"),
    H("florida-orchestra", "The Florida Orchestra", "Tampa", "US", "https://floridaorchestra.org", ET, custom="manual",
      genre="Orkester",  # för hand (bot-skydd): scraper/manual/tfo_from_html.py
      exclude=_EXCL.replace(r"|\bin concert\b", "")),  # filmerna sorteras redan bort på kategorin; Fidelio in Concert ska med
    H("sarasota-orchestra", "Sarasota Orchestra", "Sarasota", "US", "https://www.sarasotaorchestra.org", ET,
      tnew="buy.sarasotaorchestra.org", genre="Orkester", skip=r"conductor.s corner"),
    H("orlando-philharmonic", "Orlando Philharmonic Orchestra (Dr. Phillips Center)", "Orlando", "US", "https://orlandophil.org",
      ET, custom="orlando", orlando="https://orlandophil.org/calendar/",
      orlando_sitemap="https://orlandophil.org/event-sitemap.xml", genre="Orkester", skip=r"opera orlando presents"),
    H("dr-phillips-center", "Dr. Phillips Center for the Performing Arts (Steinmetz Hall)", "Orlando", "US",
      "https://www.drphillipscenter.org", ET, custom="manual", orchestra=False),  # för hand: scraper/manual/drphillips_from_html.py
    H("kravis-center", "Kravis Center for the Performing Arts", "West Palm Beach", "US", "https://www.kravis.org", ET,
      custom="manual", orchestra=False),  # för hand: scraper/manual/kravis_from_html.py
    H("blue-note-nyc", "Blue Note", "New York", "US", "https://www.bluenotejazz.com/nyc/", ET, custom="bluenote",
      bluenote="https://www.bluenotejazz.com/nyc/shows/", genre="Jazz", force_genre=True),
    # ------------------------------------------------------------ Kanada
    H("toronto-symphony", "Toronto Symphony Orchestra (Roy Thomson Hall)", "Toronto", "CA", "https://www.tso.ca", TOR,
      tnew="my.tso.ca", genre="Orkester"),
    H("osm-montreal", "Orchestre symphonique de Montréal (Maison symphonique)", "Montréal", "CA", "https://www.osm.ca", MTL,
      tnew="my.osm.ca", genre="Orkester"),
    H("vancouver-symphony", "Vancouver Symphony Orchestra (Orpheum)", "Vancouver", "CA", "https://www.vancouversymphony.ca", VAN,
      tnew="secure.vancouversymphony.ca", genre="Orkester"),
    H("osq-quebec", "Orchestre symphonique de Québec (Grand Théâtre de Québec)", "Québec", "CA", "https://www.osq.org", MTL,
      custom="sitemap_jsonld", sitemap="https://www.osq.org/concert-sitemap.xml", sm_match=r"/concerts/[^/]+/$",
      genre="Orkester"),
    H("winspear-centre", "Winspear Centre (Edmonton Symphony Orchestra)", "Edmonton", "CA", "https://www.winspearcentre.com", EDM,
      tnew="my.winspearcentre.com", strict=True, orchestra=False),  # huset hyrs också ut: bara ESO:s pop (titeln)
    H("winnipeg-symphony", "Winnipeg Symphony Orchestra (Centennial Concert Hall)", "Winnipeg", "CA", "https://wso.ca", WPG,
      tnew="my.wso.ca", genre="Orkester"),
    H("jazz-bistro", "Jazz Bistro", "Toronto", "CA", "https://jazzbistro.ca", TOR, custom="tribe", tribe="https://jazzbistro.ca",
      genre="Jazz", force_genre=True),
    H("upstairs-jazz", "Upstairs Jazz Bar & Grill", "Montréal", "CA", "https://www.upstairsjazz.com", MTL,
      calendar=["https://www.upstairsjazz.com/"], genre="Jazz", force_genre=True),
    # Kanada, fler (Orchestre Métropolitain: programmet laddas med JavaScript;
    # Symphony Nova Scotia: bara ungdomsorkestern i Spektrix; Thunder Bay, Okanagan: 403; Regina, Laval, Yardbird
    # Suite, Diese Onze: stänger anslutningen eller svarar inte; Orchestra London, Ottawa Symphony: ingen öppen kalender)
    H("nac-orchestra", "National Arts Centre Orchestra (Southam Hall)", "Ottawa", "CA", "https://nac-cna.ca", TOR,
      custom="sitemap_jsonld", links_from=["https://nac-cna.ca/en/orchestra"], sm_match=r"/en/event/\d+$", genre="Orkester"),
    H("koerner-hall", "Koerner Hall (The Royal Conservatory)", "Toronto", "CA", "https://www.rcmusic.com", TOR,
      custom="pagelines", pagelines="https://www.rcmusic.com/concerts", title_below=True, orchestra=False),
    H("tafelmusik", "Tafelmusik (Jeanne Lamon Hall m.fl.)", "Toronto", "CA", "https://tafelmusik.org", TOR,
      tnew="my.tafelmusik.org", genre="Orkester"),
    H("toronto-mendelssohn-choir", "Toronto Mendelssohn Choir", "Toronto", "CA", "https://tmchoir.org", TOR, custom="tribe",
      tribe="https://tmchoir.org", genre="Kör & vokal"),
    H("music-toronto", "Music Toronto (Jane Mallett Theatre)", "Toronto", "CA", "https://music-toronto.com", TOR,
      custom="squarespace", squarespace="https://music-toronto.com/2026-27-concerts", genre="Kammarmusik"),
    H("the-rex", "The Rex Hotel Jazz & Blues Bar", "Toronto", "CA", "https://www.therex.ca", TOR, custom="squarespace",
      squarespace="https://www.therex.ca/events", genre="Jazz", force_genre="Jazz"),
    H("violons-du-roy-quebec", "Les Violons du Roy (Palais Montcalm)", "Québec", "CA", "https://www.violonsduroy.com", MTL,
      custom="linkdates", linkdates=["https://www.violonsduroy.com/en/", "https://www.violonsduroy.com/en/programming/"],
      linkdates_match=r"/quebec-city-season/", genre="Orkester"),
    H("violons-du-roy-montreal", "Les Violons du Roy (Maison symphonique)", "Montréal", "CA", "https://www.violonsduroy.com",
      MTL, custom="linkdates", linkdates=["https://www.violonsduroy.com/en/", "https://www.violonsduroy.com/en/programming/"],
      linkdates_match=r"/montreal-season/", genre="Orkester"),
    H("hamilton-philharmonic", "Hamilton Philharmonic Orchestra (FirstOntario Concert Hall)", "Hamilton", "CA",
      "https://www.hpo.org", TOR, custom="wptime", wptime="https://www.hpo.org/wp-json/wp/v2/event",
      skip=r"^talk\s*(?:&|and)\s*tea", genre="Orkester"),
    H("windsor-symphony", "Windsor Symphony Orchestra (The Capitol Theatre)", "Windsor", "CA", "https://www.windsorsymphony.com",
      TOR, custom="tribe", tribe="https://www.windsorsymphony.com", genre="Orkester"),
    H("niagara-symphony", "Niagara Symphony Orchestra (FirstOntario PAC)", "St. Catharines", "CA", "https://niagarasymphony.com",
      TOR, custom="tribe", tribe="https://niagarasymphony.com", genre="Orkester"),
    H("calgary-philharmonic", "Calgary Philharmonic Orchestra (Werklund Centre)", "Calgary", "CA", "https://calgaryphil.com", EDM,
      spektrix=("boxoffice.calgaryphil.com", "calgaryphil"), skip=r"education concert", genre="Orkester"),
    H("saskatoon-symphony", "Saskatoon Symphony Orchestra", "Saskatoon", "CA", "https://saskatoonsymphony.org", "America/Regina",
      custom="sitemap_jsonld", links_from=["https://saskatoonsymphony.org/", "https://saskatoonsymphony.org/season"],
      sm_match=r"saskatoonsymphony\.org/event/[a-z0-9-]+/$", skip=r"home alone|how to train your dragon|in concert|\bsale\b",
      genre="Orkester"),
    H("victoria-symphony", "Victoria Symphony (Royal Theatre m.fl.)", "Victoria", "CA", "https://victoriasymphony.ca", VAN,
      custom="tribe", tribe="https://victoriasymphony.ca", genre="Orkester"),
    H("early-music-vancouver", "Early Music Vancouver", "Vancouver", "CA", "https://www.earlymusic.bc.ca", VAN,
      custom="datelines", links_from="https://www.earlymusic.bc.ca/events/", sm_match=r"/events/[a-z0-9-]+/$", join_next=1,
      first_dateline=True, title_suffix=r"\s*-\s*Early Music Vancouver.*$", genre="Kammarmusik"),
    # ------------------------------------------------------------ Mexiko
    H("unam-sala-nezahualcoyotl", "Sala Nezahualcóyotl (OFUNAM, Música UNAM)", "Ciudad de México", "MX", "https://musica.unam.mx",
      MEX, custom="unam", venue_only=r"^(?!.*(Querétaro|Guanajuato|Puebla|Morelia|Oaxaca|Tlaxcala))"),
    # Mexiko, fler (Palacio de Bellas Artes / Orquesta Sinfónica Nacional: 403;
    # OSEM, Querétaro, Boca del Río, OSUANL, Jazzatlán: svarar inte)
    H("filarmonica-ciudad-de-mexico", "Orquesta Filarmónica de la Ciudad de México (Sala Silvestre Revueltas)",
      "Ciudad de México", "MX", "http://ofcm.cultura.cdmx.gob.mx", MEX, custom="ofcm",
      ofcm="http://ofcm.cultura.cdmx.gob.mx/conciertos", skip=r"\bgala\b", genre="Orkester"),
    H("sinfonica-mineria", "Orquesta Sinfónica de Minería (Sala Nezahualcóyotl)", "Ciudad de México", "MX",
      "https://mineria.org.mx", MEX, custom="manual", genre="Orkester"),  # för hand: scraper/manual/mineria_from_html.py
    H("orquesta-sinfonica-yucatan", "Orquesta Sinfónica de Yucatán (Palacio de la Música)", "Mérida", "MX",
      "https://sinfonicadeyucatan.com.mx", "America/Merida", custom="es_season",
      es_season=["https://sinfonicadeyucatan.com.mx/conciertos/", "https://sinfonicadeyucatan.com.mx/eventos-especiales/"],
      hall="Palacio de la Música", genre="Orkester"),
    H("zinco-jazz", "Zinco Jazz Club", "Ciudad de México", "MX", "https://zincojazz.com", MEX, custom="tribe",
      tribe="https://zincojazz.com", skip=r"tribut", genre="Jazz", force_genre="Jazz"),
    H("parker-lenox", "Parker & Lenox", "Ciudad de México", "MX", "https://parkerandlenox.com", MEX,
      calendar=["https://parkerandlenox.com/en/cartelera", "https://parkerandlenox.com/en"], genre="Jazz", force_genre="Jazz"),
    H("filarmonica-jalisco", "Orquesta Filarmónica de Jalisco (Teatro Degollado)", "Guadalajara", "MX", "https://ofj.com.mx", MEX,
      custom="ofj", genre="Orkester"),
]

# Konfiguration för hämtarna (följer inte med till appen)
CFG = {h["id"]: h["cfg"] for h in _ALL}
HOUSES = [{k: v for k, v in h.items() if k != "cfg"} for h in _ALL]
HOUSE_BY_ID = {h["id"]: h for h in HOUSES}

# Föreställningar som ett hus publicerar men som visas under ett annat hus: (hus som hämtar, mönster i titeln, hus som visas)
REASSIGN: list[tuple[str, str, str]] = []

# Husnamn på latinska bokstäver för hus vars eget namn skrivs med andra bokstäver
LATIN_NAMES: dict[str, str] = {}
NAME_LANG_BY_COUNTRY: dict[str, str] = {}

COUNTRIES = sorted({h["country"] for h in HOUSES})
