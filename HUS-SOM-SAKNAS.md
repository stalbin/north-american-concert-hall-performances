# Hus som saknas

Konserthus, orkestrar, jazzklubbar och festivaler som borde finnas i appen men som inte går att hämta automatiskt i dag
(kontrollerat 1 december 2026, delstat för delstat i USA, Kanada och Mexiko). Bot-skydd, köer, captcha och spärrar
kringgås inte, användaragenten förfalskas inte och API-nycklar läses inte ut ur webbplatsernas kod. Många av husen nedan
kan läsas in för hand om någon sparar sidan i webbläsaren (se "Hus som läses in för hand" i `README.md`).

ICSOM-orkestrar som saknas: **Grant Park Music Festival** (Chicago, 403; sommarsäsong) och **Pacific Symphony** (Costa Mesa).

## Stänger ute automatiska hämtningar (403/406, kö, captcha, anslutningen stängs)

| Hus | Stad | Vad som händer |
|---|---|---|
| Grant Park Music Festival | Chicago | 403 |
| SFJAZZ Center | San Francisco | 403, bot-skydd |
| Ravinia Festival | Highland Park (Chicago) | 406, bot-skydd |
| Kennedy Center (övriga program) | Washington | 403; National Symphony Orchestra läses in för hand |
| Strathmore | North Bethesda | kö-spärr (queue-it) |
| Wolf Trap | Vienna, VA | 403 |
| Flynn Center | Burlington, VT | 403 |
| Overture Center | Madison | 403; Madison Symphony hämtas från orkesterns egen kalender |
| Kentucky Performing Arts | Louisville | biljettsystemet svarar 403 |
| Lied Center for Performing Arts | Lincoln, NE | 403; Lincoln's Symphony läses in för hand |
| Spoleto Festival USA | Charleston, SC | 403 |
| Big Ears Festival | Knoxville | 403 |
| The VETS | Providence | 406; RI Philharmonic hämtas från orkesterns egna sidor |
| Peabody, Chesapeake Orchestra, Smith Center, Helena Symphony, UCO Jazz Lab | | 403 |
| Alberta Bair Theater | Billings | biljettsystemet (TNEW) svarar 403 |
| Thunder Bay Symphony, Okanagan Symphony | Kanada | 403 |
| Palacio de Bellas Artes (Orquesta Sinfónica Nacional, INBAL) | Ciudad de México | palacio.inba.gob.mx och inba.gob.mx svarar 403 |
| Roanoke Symphony, Charlottesville Symphony, Richmond Jazz Society | Virginia | stänger anslutningen för automatiska hämtningar |
| Spokane Symphony, Tacoma Symphony, Yakima Symphony, Earshot Jazz, Early Music Seattle | Washington | stänger anslutningen eller svarar inte |
| Regina Symphony, Orchestre symphonique de Laval, Yardbird Suite (Edmonton), Diese Onze (Montréal) | Kanada | stänger anslutningen eller svarar inte |
| OSEM, Filarmónica de Querétaro, Filarmónica de Boca del Río, OSUANL, Jazzatlán | Mexiko | svarar inte |
| Carnegie Hall – konsertsidorna | New York | bot-skydd på konsertsidorna; huset hämtas ur webbplatskartan (datum, tid och titel), utan sal |

## Biljettsystem utan öppen kalender

| Hus | Stad | Kommentar |
|---|---|---|
| Wichita Symphony, Bozeman Symphony, Chamber Music Northwest, Friends of Chamber Music, Cappella Romana, Huntington Symphony | | Salesforce PatronTicket; kan läsas in för hand med `patronticket_from_html.py` |
| Hus som säljer i CueBox, AudienceView, Etix, Ticketmaster eller Eventbrite (t.ex. Rudy's Jazz Room, Nashville) | | ingen öppen kalender; Chattanooga Symphony läses in för hand |
| Ferguson Center | Newport News | biljettsystemet (TNEW) visar inga konserter |

## Programmet byggs med JavaScript, eller ingen maskinläsbar kalender

| Hus | Stad | Kommentar |
|---|---|---|
| Lincoln Center (egna serier) | New York | kalendern laddas med JavaScript; NY Phil, Jazz at Lincoln Center och Chamber Music Society finns med var för sig |
| Aspen Music Festival and School | Aspen | sommarens program (2027) är inte publicerat; kalendern laddas med JavaScript |
| Orchestre Métropolitain | Montréal | programmet laddas med JavaScript |
| Village Vanguard, Birdland, Smoke | New York | ingen maskinläsbar kalender hittad |
| Middle C Jazz (Charlotte), PDX Jazz (Portland, OR), Missoula Symphony | | programmet laddas med JavaScript |
| Orchestra London, Ottawa Symphony, Present Music (Milwaukee) | | ingen öppen kalender |
| Symphony Nova Scotia | Halifax | Spektrix visar bara ungdomsorkestern |
| Meridian Symphony, Reno Chamber Orchestra, The Jewell, Providence Singers | | Wix (ingen öppen kalender) |
| Jazz Alley | Seattle | bara datumintervall ("Tue, Dec 1 – Wed, Dec 2"), inga klockslag |
| Fairfax Symphony | Fairfax, VA | datum utan årtal på säsongssidan |
| Mid-Atlantic Symphony | Maryland | datum utan årtal |
| Seattle Chamber Music Society | Seattle | sommarfestivalen kommer inte med; vinterfestivalen finns via Seattle Symphony (Benaroya Hall) |

## Delvis

| Hus | Kommentar |
|---|---|
| National Symphony Orchestra, Minnesota Orchestra | bot-skydd; konsertlistan läses in för hand och visas per program med spelperiod |
| San Francisco Symphony, Seattle Symphony | kö (queue-it); kalendern läses in för hand, en månad per sida. Seattle saknar december 2026 |
| Atlanta Symphony, Louisville Orchestra, Charlotte Symphony, Chattanooga Symphony, Everett Philharmonic, Sinfónica de Minería m.fl. | läses in för hand (se README) |
| New York Philharmonic, The Philadelphia Orchestra | programsidorna har bara första och sista föreställning; varje program visas en gång med spelperioden |
| Boston Symphony Orchestra, Tanglewood | servern begränsar antalet anrop (429); hämtaren går långsamt och väntar när servern ber om det |
| Koerner Hall, Les Violons du Roy, NAC Orchestra | sidorna visar bara de närmaste månaderna eller ett urval; resten kommer med när det syns på sidan |
| Orquesta Filarmónica de la Ciudad de México, Orquesta Sinfónica de Yucatán | bara december 2026 publicerat; nästa säsong kommer med automatiskt |
| Hollywood Bowl, Grand Teton Music Festival | säsongen är på sommaren; bara det som redan är publicerat för 2027 finns med |
| Puerto Rico Symphony | orkesterns webbplats svarar inte; konserterna kommer från Centro de Bellas Artes öppna datafil (Sala Sinfónica Pablo Casals) |
