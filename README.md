# North American Concert Halls

Konserter på konserthus, hos orkestrar, på jazzklubbar och musikfestivaler i USA, Kanada och Mexiko – samlade i en app för Android
och iPhone, från idag och framåt. Appen gäller ett urval konserthus och festivaler – inte alla scener i Nordamerika – och säger det i appen.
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
- Provperiod tre dygn, därefter engångsköp i Google Play (Play Billing 8, produkt-id `unlock_app`); påminnelse det
  sista dygnet, låst skärm från dag 3 och välkomstruta som bara stängs med OK (`ui/Paywall.kt`, `data/Billing.kt`, `data/Trial.kt`,
  testat i `TrialPolicyTest`)
- Ikon och Play-grafik: `gen_icon/draw.py` och `gen_icon/play_graphics.py` (en egen, förenklad konsertmussla)
- Butikstexter: `play-store/listing.py` → `play-store/LISTING.md` (en-US, es-419, fr-CA)

## iPhone-appen

Mappen `ios/` innehåller iPhone-versionen, skriven i SwiftUI (iOS 17 och senare). Koden är densamma som i de
europeiska opera- och konserthusapparna; det som skiljer kommer från Android-appen via `ios/gen_ios.py`:

| Från Android-appen | Blir i iPhone-appen |
|---|---|
| `res/values*/strings.xml` (engelska, spanska, franska) | `Localizable.strings` och `.stringsdict` (plural) per språk |
| `ui/CityNames.kt`, `CITY_ALIASES` i `ui/OperaViewModel.kt` | `cities.json` (ortnamn på appens språk, ortssökning) |
| `ui/Theme.kt` | `AppTheme.swift` (färger i ljust och mörkt läge) |
| `applicationId`, `launcher_name` | bundle-id `com.north-american-concert-hall-performances.app` (understreck blir bindestreck) och namnet under ikonen |
| `ios/AppIcon.png` (ritad ur `gen_icon/play_graphics.py` i 1024×1024) | appikonen |

Tiderna visas som i Android-appen: husets lokala tid med zonkoden under (ET, CT, MT, PT, MST för Arizona, CST för
Mexiko; tabellen står i `ios/App/Strings.swift`), och med AM/PM eller 24 timmar efter telefonens inställning.
"Från idag" räknas i varje hus egen tidszon. Kalenderknappen öppnar iPhonens ruta "Ny händelse" i husets tidszon.

Texter som bara finns i iPhone-appen (App Store i stället för Google Play, "Återställ köp" m.m.) står i
`ios/ios_strings.py`. Allt i `ios/Generated` skapas om varje gång och ska inte ändras för hand.

**Bygga.** En iPhone-app kan bara byggas med Apples Xcode på en Mac. Därför byggs den i GitHub Actions på en Mac
(*Bygg iPhone-appen*, `.github/workflows/ios.yml`; utan kostnad eftersom repot är publikt): skriptet körs, Xcode-projektet
skapas med XcodeGen, appen byggs, testerna körs i en iPhone-simulator och skärmbilder på engelska, spanska och
franska (och engelska i mörkt läge) sparas som artefakten **iphone-skarmbilder**. Om bygget misslyckas står felen
överst på körningens sida. Med en Mac: `cd ios && python3 gen_ios.py && xcodegen generate && open App.xcodeproj`.

**Flikar:** Konserter, Karta och Sparade, i båda apparna. Kartan har en markör per konserthus (MapKit på iPhone,
MapLibre med kartbilder från OpenFreeMap på Android). *Nära mig* visar konserter inom 50 km; positionen frågas
först när man trycker och lämnar aldrig telefonen. Stjärnan sparar en konsert i telefonen, med påminnelse som lokal
notis kvällen före (kl. 18 i husets tidszon) och/eller två timmar före. Widgeten följer med: har appen fått tillgång
till positionen (via Nära mig) visar den konserterna inom 50 km från där telefonen är. På iPhone frågar widgeten
platstjänsten själv (`NSWidgetWantsLocation`) och hämtar `data/widget/_houses.json` (husens land och position) och
de berörda ländernas `data/widget/<land>.json` (de 80 närmaste konserterna per land med husets position), som hämtaren
skriver varje natt; annars visar den ett valt land. På Android sparar appen den senaste positionen avrundad (ca 1 km,
utesluten ur säkerhetskopian) när den öppnas, och widgeten använder telefonens senast kända position eller den;
annars visar den sparade konserter, annars de närmaste på de valda husen.

**Husens positioner** ligger i `data/hus-koordinater.json` och läggs in i datafilen av `scraper/run.py` (lat, lon och
`approx` när bara ortens position är känd). Filen byggs med `python3 scraper/geocode_houses.py` (OpenStreetMap via
Nominatim, en fråga per sekund) när nya hus läggs till; hämtningen varje natt frågar inte Nominatim.
Texterna för de nya funktionerna på engelska, spanska och franska finns i `gen_strings_features.py`
(`python3 gen_strings_features.py android/app/src/main/res`), och iPhone-appen läser samma filer.

**Provperiod och köp:** tre dygn från första öppningen, en påminnelse det sista dygnet, därefter låst tills appen köps. Det sker via
App Store (StoreKit 2, `ios/App/Shop.swift`). Första öppningen sparas också i iPhonens nyckelring, så provperioden
börjar inte om om appen installeras om. Raden överst i listan visar hur många dygn som är kvar och öppnar *Lås upp appen* (status, vad som låses, pris, köp och
"Återställ köp"), som också nås under Om appen. Köpet ska alltid gå att nå, inte bara på låssidan: Apple avslog EU-operaappen enligt
5.6 när låsningen inte syntes under granskningen. Anteckningar till granskaren finns i `ios/anteckningar-till-granskningen.txt`.

**Lägga ut i App Store** (kräver Apple Developer Program, 99 USD/år):
1. Skapa appen i App Store Connect med bundle-id `com.north-american-concert-hall-performances.app`.
2. Under *Köp inom appen* skapa två icke förbrukningsbara produkter: `concerts_unlock_app` (priset) och `concerts_3_day_trial`
   med priset 0 och namnet "3-day Trial" (namnet måste stämma med provperiodens längd). Den senare är hur Apple vill att en tidsbegränsad provperiod före ett
   engångsköp ska se ut (App Review Guidelines 3.1.1); välkomstrutan startar den.
   Produkt-id:n är unika för hela utvecklarkontot, därför prefixet (`unlock_app` används redan av Arena-appen).
   I Google Play heter engångsköpet fortfarande `unlock_app`.
3. Signering och uppladdning till TestFlight läggs till i byggflödet när kontot är aktiverat.

## GitHub Actions

- `.github/workflows/data.yml` – hämtar konserterna varje natt och sparar `data/forestallningar.json`
- `.github/workflows/build.yml` – bygger testversionen (APK, laddas upp först) och, om signeringsnyckeln finns som secrets
  (`KEYSTORE_BASE64`, `KEYSTORE_PASSWORD`, `KEY_ALIAS`, `KEY_PASSWORD`), Play-versionen (AAB). versionCode = körningens nummer.
