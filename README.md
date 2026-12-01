# North American Concert Halls

Konserter på konserthus, hos orkestrar, på jazzklubbar och musikfestivaler i USA, Kanada och Mexiko – samlade i en Android-app,
från idag och framåt. Appen gäller ett urval konserthus och festivaler – inte alla scener i Nordamerika – och säger det i appen.
Bara klassisk musik och jazz tas med.

Bygger på European Concert Halls (samma upplägg, samma betalmodell) med det nordamerikanska från North American Opera Performances:
tidszon per hus med tidszonskod efter klockslaget (ET, CT, MT, MST för Arizona, PT), ortsalias (Montreal/Montréal, NYC, Mexico City/CDMX),
husen grupperade per land (USA, Kanada, Mexiko) och tre språk: engelska, spanska och franska.
(Under ikonen på hemskärmen står det kortare "NA Concerts"; ändra i `android/app/src/main/res/values/launcher.xml`.)

```
konserthusens webbplatser ──(varje natt, GitHub Actions)──▶ data/forestallningar.json ──▶ appen
```

## Husen och hur de hämtas

Husen listas i `scraper/houses.py`, ett hus per rad och grupperade per delstat/provins, med husets tidszon (`tz`, IANA-namn
som `America/Chicago`). Alla datum och klockslag i datafilen gäller husets lokala tid. I dag (1 december 2026) finns
**225 hus** – 195 i USA (alla 50 delstater och Puerto Rico), 23 i Kanada och 7 i Mexiko – med drygt 6 000 kommande
föreställningar. Alla ICSOM-orkestrar är med utom Grant Park (Chicago) och Pacific Symphony (Costa Mesa).

Orter som finns i flera delstater har delstatskoden i stadsnamnet ("Portland, ME" / "Portland, OR", "Charleston, SC" /
"Charleston, WV", "Jackson, MS" / "Jackson, TN" / "Jackson, WY", "Springfield, MA" / "Springfield, IL",
"Wilmington, DE" / "Wilmington, NC"); samma namn står i `android/…/ui/CityNames.kt`.

Varje hus hämtas på ett av sätten nedan (`custom=` i `houses.py` väljer hämtaren i `scraper/sources/concert_custom.py`):

| Sätt | Antal hus | Exempel | Kod |
|---|---|---|---|
| WordPress "The Events Calendar" (öppet REST-API) | 39 | Columbus Symphony, Richmond Symphony, Madison Symphony, Victoria Symphony, Zinco Jazz Club | `fetch_tribe` |
| Biljettsystemet Tessitura (TNEW), samma öppna anrop som husets evenemangslista gör | 38 | Toronto Symphony, OSM, Cincinnati, Baltimore, Nashville, Virginia Symphony, Tafelmusik | `scraper/sources/tnew.py` |
| Konsertsidorna (länkade från en översikt eller ur webbplatskartan), datumrad med klockslag; också datum utan årtal och flera datum på en rad | 26 | Milwaukee Symphony, Knoxville Symphony, RI Philharmonic, South Dakota Symphony, West Virginia Symphony | `fetch_datelines` |
| Inläst för hand (se nedan) | 21 | Seattle Symphony, Atlanta Symphony, San Francisco Symphony, Minnesota Orchestra | `fetch_manual` |
| Squarespace-kalender (öppen JSON) | 12 | Memphis Symphony, Tulsa Symphony, Music Toronto, The Rex | `fetch_squarespace` |
| Biljettsystemet Spektrix (öppet API) | 11 | Calgary Philharmonic, Da Camera of Houston, New Haven Symphony | `fetch_spektrix` |
| En programsida med datumrader (titel ovanför eller under) | 11 | Koerner Hall, Jackson Symphony, Wyoming Symphony, Vermont Philharmonic | `fetch_pagelines` |
| schema.org/JSON-LD på kalendersidan | 10 | Dizzy's Club, Parker & Lenox, Cliburn Concerts | `scraper/sources/generic.py` |
| schema.org/JSON-LD på varje konsertsida | 5 | Orchestre symphonique de Québec, NAC Orchestra, Saskatoon Symphony | `fetch_sitemap_jsonld` |
| Egna hämtare för en plattform eller ett hus | 52 | Carnegie Hall (`fetch_carnegie`), LA Phil (`fetch_instances`), Chicago Symphony (`fetch_cso`), NY Phil (`fetch_made`), BSO (`fetch_bso`), Les Violons du Roy (`fetch_linkdates`), Hamilton Philharmonic (`fetch_wptime`), Centro de Bellas Artes, San Juan (`fetch_cbajson`), OFCM (`fetch_ofcm`), Sinfónica de Yucatán (`fetch_es_season`) | `concert_custom.py` |

Allt går sedan genom `cards.finish` (`scraper/sources/cards.py`): genre, bort med pop utan orkester, filmvisningar med
orkester ("in Concert", Star Wars, Harry Potter …), galor, föredrag, generalrepetitioner, skolkonserter och rundvisningar,
och bara kommande konserter. Pop med symfoniorkester tas med; en känd opera i konsertform ("Carmen in Concert") räknas
inte som filmvisning. Genrerna och vad som sorteras bort: `scraper/sources/genres.py`.

Hus som stänger ute automatiska hämtningar med bot-skydd, captcha, kö eller spärr kringgås inte, användaragenten
förfalskas inte och API-nycklar läses inte ut ur webbplatsernas kod. Se `HUS-SOM-SAKNAS.md` för vilka hus det gäller.

### Hus som läses in för hand

Några hus går bara att läsa i en vanlig webbläsare (kö, bot-skydd, reCAPTCHA, eller ett biljettsystem som bara visar
listan med JavaScript). För dem sparar man sidan i webbläsaren (*Spara sida som*, hela sidan) i Hämtade filer och kör
husets importskript. Skriptet skriver `scraper/manual/<hus-id>.json`, som laddas upp till repot; nattens hämtning läser
filen (`custom="manual"`, `fetch_manual`). Kommande konserter som redan finns i filen behålls och de som passerat faller
bort av sig själva, så det går att spara om några månader i taget. Instruktionerna (adress, filnamn, kommando) står överst
i varje skript.

| Hus | Skript | Vad som sparas |
|---|---|---|
| San Francisco Symphony | `sfsymphony_from_html.py` | kalendern, en månad per sida (numrera filerna 1…, 2…) |
| Seattle Symphony (Benaroya Hall) | `seattle_from_html.py` | benaroyahall.org/calendar/?month=…, en månad per sida (1Calendar.html …) |
| National Symphony Orchestra (Kennedy Center) | `nso_from_html.py` | konsertlistan "NSO Classical"; visas per program med spelperiod |
| Minnesota Orchestra | `minnesota_from_html.py` | konsertlistan "Classical"; visas per program med spelperiod |
| Atlanta Symphony Orchestra | `aso_from_html.py` | konsertlistan (concerts-tickets) |
| Louisville Orchestra | `louisville_from_html.py` | evenemangssidan (rulla till slutet först) |
| Charlotte Symphony | `charlotte_from_html.py` | programsidan, en fil per sida i listan |
| Chattanooga Symphony & Opera | `chattanooga_from_html.py` | biljettsidan hos CueBox (klicka "Show More" först) |
| Everett Philharmonic | `everett_from_html.py` | biljettsidans evenemangslista |
| The Florida Orchestra | `tfo_from_html.py` | evenemangslistan |
| Boston Philharmonic | `bostonphil_from_html.py` | säsongssidan |
| Springfield Symphony (MA) | `springfield_from_html.py` | evenemangssidan |
| Illinois Symphony | `ilsymphony_from_html.py` | konsertsidan |
| Shreveport Symphony | `shreveport_from_html.py` | seriesidan |
| Colorado Springs Philharmonic | `csphil_from_html.py` | evenemangssidan |
| Lincoln's Symphony Orchestra | `lincoln_from_html.py` | events-and-single-tickets |
| Dr. Phillips Center (Orlando) | `drphillips_from_html.py` | kalendern, klassiskt |
| Kravis Center (West Palm Beach) | `kravis_from_html.py` | kalendern, klassiska konserter |
| Orquesta Sinfónica de Minería | `mineria_from_html.py` | konsertsidan (sommarsäsongen när den publicerats) |
| Savannah Philharmonic | `savphil_from_pdf.py` | säsongsöversikten som pdf (kräver pdftotext) |
| Delaware Symphony (och andra hus i Salesforce PatronTicket) | `patronticket_from_html.py <hus-id>` | biljettsidans evenemangslista |

Skripten ligger i `scraper/manual/`.

## Köra hämtningen lokalt

```
pip install -r scraper/requirements.txt pytest
python -m pytest -q scraper/tests
python scraper/run.py                 # alla hus
python scraper/run.py carnegie-hall   # bara ett hus (övriga behåller förra körningens data)
```

## Appen

`android/` – Kotlin och Jetpack Compose. Läser `data/forestallningar.json` från raw.githubusercontent.com
(`operaDataUrl` i `android/gradle.properties`). Språk: engelska (standard), spanska och franska; strängarna genereras av
`gen_strings.py` (`python3 gen_strings.py android/app/src/main/res`).

- applicationId `com.north_american_concert_hall_performances.app` (Kotlin-paketet heter fortfarande `se.operaappen.app`)
- Provperiod två veckor, därefter engångsköp i Google Play (Play Billing 8, produkt-id `unlock_app`); påminnelser,
  låst skärm efter 28 dagar och välkomstruta som bara stängs med OK (`ui/Paywall.kt`, `data/Billing.kt`, `data/Trial.kt`,
  testat i `TrialPolicyTest`)
- Ikon och Play-grafik: `gen_icon/draw.py` och `gen_icon/play_graphics.py` (en egen, förenklad konsertmussla)
- Butikstexter: `play-store/listing.py` → `play-store/LISTING.md` (en-US, es-419, fr-CA)

## GitHub Actions

- `.github/workflows/data.yml` – hämtar konserterna varje natt och sparar `data/forestallningar.json`
- `.github/workflows/build.yml` – bygger testversionen (APK, laddas upp först) och, om signeringsnyckeln finns som secrets
  (`KEYSTORE_BASE64`, `KEYSTORE_PASSWORD`, `KEY_ALIAS`, `KEY_PASSWORD`), Play-versionen (AAB). versionCode = körningens nummer.
