# North American Opera Performances

Föreställningar på operahus och operafestivaler i USA, Kanada och Mexiko, samlade i en Android-app, från idag och framåt.
Appen omfattar de större operahusen och festivalerna, inte alla scener i Nordamerika, och säger det i appen.
Under ikonen på hemskärmen står det kortare "NA Opera" (ändras i `android/app/src/main/res/values/launcher.xml`).
I Google Play får titeln vara högst 30 tecken, så där heter appen "N. American Opera Performances".

Projektet bygger på European Opera Performances och har samma upplägg: GitHub hämtar spelschemat en gång per dygn och appen läser filen.

```
operahusens webbplatser och biljettsystem ──(varje dag, GitHub Actions)──▶ data/forestallningar.json ──▶ appen
```

## Tidszoner

Varje hus har sin egen tidszon (`tz` i `scraper/houses.py`, t.ex. `America/Los_Angeles`).

- **Hämtningen:** alla datum och klockslag sparas i husets lokala tid. Tider med tidszon från biljettsystemen
  (t.ex. `2027-01-22T19:30:00-06:00`) räknas om till husets tid, och "idag" räknas för varje hus i husets egen tidszon
  (`today_for()` i `run.py`, `today_in()` i `common.py`). En föreställning i Los Angeles i kväll finns alltså kvar
  i filen även när det redan är i morgon i New York eller hos GitHub (UTC).
- **Appen:** "Från idag" jämför varje föreställning med dagens datum *där huset ligger* (`House.today()` i `Model.kt`).
  En användare i Europa som tittar efter midnatt ser alltså fortfarande kvällens föreställningar i Los Angeles,
  och de försvinner först när dagen är slut i Los Angeles. Klockslagen visas i husets lokala tid, och det står i appens "Om"-text.
- Hämtningen körs 09:17 UTC, det vill säga tidig morgon i hela Nordamerika.

## Hämtare

| Sätt | Hus |
|---|---|
| **Tessitura/TNEW** (`scraper/sources/tnew.py`): biljettsystemets öppna evenemangslista (`POST /api/products/productionseasons`), samma anrop som husets egen sida gör | Houston Grand Opera, The Dallas Opera, Minnesota Opera, Boston Lyric Opera, San Diego Opera, Opera Theatre of Saint Louis, Lyric Opera of Kansas City, The Atlanta Opera, Arizona Opera, Utah Opera (bara operaproduktionerna i Utah Symphony \| Utah Operas kassa), Portland Opera, Cincinnati Opera, Detroit Opera, Florida Grand Opera, Opera Colorado, Austin Opera, Sarasota Opera (inte andra arrangörer i operahuset), Virginia Opera, Opera San José, Vancouver Opera, Calgary Opera, Edmonton Opera |
| **Generell hämtare** (`scraper/sources/generic.py`): schema.org/JSON-LD på kalendersidan, och med `follow=True` även på föreställningssidorna | LA Opera, Opera Philadelphia, The Santa Fe Opera, The Glimmerglass Festival, Pittsburgh Opera, Palm Beach Opera |
| **Egna hämtare** (`scraper/sources/na_custom.py`) | Metropolitan Opera (manuell fil, se nedan), San Francisco Opera (webbplatsens kalender-JSON), Canadian Opera Company (kalenderflödet som coc.ca använder), Opéra de Montréal (produktionssidorna, med engelska titlar från den engelska sidan), Opéra de Québec (produktionssidorna) |

Gemensamma delar från European Opera ligger kvar: `common.py`, `generic.py`, `datetext.py`, `sources/shared.py`
(datumtolkning, `fetch_secutix`, `fetch_koobin` och `_merge_en` för titlar på två språk), translitterering i appen (`data/Translit.kt`).

### Metropolitan Opera – inläst för hand

Mets webbplats skickar automatiska hämtningar till en väntekö (queue-it) och visar en robotkontroll (Cloudflare).
Skyddet kringgås inte. I stället läses säsongen in för hand till `scraper/manual/met-opera.json`, som den dagliga
hämtningen använder (föreställningar som har passerat sorteras bort automatiskt):

1. Öppna https://www.metopera.org/calendar/ i din vanliga webbläsare, välj filtret **On Stage**, och spara varje
   månad med Ctrl+S i `~/Downloads`.
2. Kör `python3 scraper/manual/met_from_html.py ~/Downloads/"Calendar _ Metropolitan Opera"*.html`.
3. Ladda upp den nya `scraper/manual/met-opera.json` till repot.

Gör om det när Met lägger ut nästa säsong eller ändrar i schemat (några gånger per år). Inläst 29 november 2026:
186 föreställningar 30 november 2026 – 24 juli 2027, inklusive American Ballet Theatres vårsäsong på Met. Utsålt och inställt syns inte.

### Hus som inte går att hämta just nu (0 föreställningar)

| Hus | Varför |
|---|---|
| Lyric Opera of Chicago | Cloudflare svarar 403 (bot-skydd). |
| Washington National Opera (Kennedy Center) | Cloudflare svarar 403 (bot-skydd). |
| Ópera de Bellas Artes (inba.gob.mx) | Webbplatsen svarar 403 på automatiska hämtningar. Kan fungera från GitHubs servrar i USA. |
| Seattle Opera | Datumen laddas med JavaScript efter en sessionskontroll, och TNEW-listan är tom. Kräver en egen hämtare i nästa omgång. |
| Chicago Opera Theater | Datumen står bara i löptext på säsongssidan ("May 19 @7:30 PM"); egen hämtare behövs. |
| Manitoba Opera, Pacific Opera Victoria, Opera Atelier | Webbplatserna svarar inte härifrån (anslutningen bryts). Kan fungera från GitHubs servrar i Nordamerika. |
| Central City Opera, Des Moines Metro Opera, Spoleto Festival USA | Sommarfestivaler: 2027 års föreställningar är inte publicerade ännu (biljettsläpp i januari). De dyker upp automatiskt om festivalerna publicerar dem med schema.org; annars behövs egna hämtare. |

Om ett hus slutar fungera behåller appen husets föreställningar från förra lyckade hämtningen. I `data/forestallningar.json`
står då `"status": "gammal-data"` och felet under `houses`, och i Actions-loggen syns `[FEL]` för huset.

## Lägga till ett hus

1. Lägg till en rad i `scraper/houses.py` med husets tidszon, t.ex.
   `H("nytt-hus", "Ny Opera", "Stad", "US", "https://…", "America/Chicago", tnew="tickets.nyopera.org")`
   (TNEW) eller med `calendar=[…]` för den generella hämtaren.
2. Säljer huset biljetter via Tessitura syns det ofta på biljettadressen (`my.`, `tickets.`, `secure.` …):
   prova `https://<värd>/events`. Annars, skriv en egen hämtare i `na_custom.py` och lägg den i `CUSTOM`.

Kör hämtningen lokalt: `pip install -r scraper/requirements.txt && python scraper/run.py`
(eller bara vissa hus: `python scraper/run.py la-opera sf-opera`). Tester: `python -m pytest scraper/tests`.

## I appen

- **Ort:** skriv en ort (Montreal och Montréal, Mexico City och Ciudad de México, NYC och New York fungerar). Orten sparas till nästa gång.
- **Från datum:** välj ett valfritt framtida datum så börjar listan där.
- **Operahus och genre:** filterknapparna under. Husen grupperas per land (USA, Kanada, Mexiko).
- **Sök:** förstoringsglaset i titelraden söker på föreställning eller operahus.

## Språk

Appen finns på engelska, spanska och franska och följer telefonens språk (andra språk, även svenska, får engelska).
På Android 13 och senare kan man välja språk bara för appen. Strängarna genereras med
`python3 gen_strings.py android/app/src/main/res`; ortsnamnen finns i `ui/CityNames.kt` och sökaliasen i `CITY_ALIASES` i `ui/OperaViewModel.kt`.
Opéra de Montréal publicerar titlarna på franska och engelska; appen väljer efter telefonens språk.

## Butikstexter och grafik

- `play-store/listing.py` skriver `play-store/LISTING.md` med butikstexter för en-US, es-419 och fr-CA och kontrollerar Plays teckengränser.
  Texterna säger inte "gratis", eftersom appen kan bli betald.
- `gen_icon/draw.py` ritar ikonen: samma egna förenklade teckning av Salle Le Peletier (Parisoperan 1821–1873) som i
  European Opera, men inverterad – vitt hus på mörklila botten (`ikon_bakgrund` i `values/themes.xml`).
  `python3 gen_icon/play_graphics.py` gör `play-store/icon-512.png` och `play-store/feature-1024x500.png`.

## Provperiod och köp

Appen fungerar i två veckor från första gången den öppnas. Därefter låses den upp med ett **engångsköp i Google Play**
(Play Billing Library 8, `data/Billing.kt`; tidslinjen i `data/Trial.kt`, skärmarna i `ui/Paywall.kt`):

| Dag | Vad som händer |
|---|---|
| 0 | välkomstruta första gången appen öppnas: två veckors provperiod, därefter engångsköp (visas en gång) |
| 0–6 | appen fungerar som vanligt |
| 7–13 | påminnelse när appen öppnas: "Provperioden slutar om X dagar" (Köp / Senare) |
| 14–27 | provperioden är slut; påminnelse när appen öppnas: "appen slutar fungera om X dagar" |
| från 28 | bara låssidan med köpknappen och "Redan köpt? Kontrollera igen" |

Påminnelsen visas inte igen om den visats för mindre än en halvtimme sedan (byte av app, vriden skärm). Datumet för
första öppningen följer med Androids säkerhetskopiering, och klockan räknas aldrig bakåt. Köpet sitter på
Google-kontot och kontrolleras vid varje start; ett återbetalt köp låser appen igen. Köp bekräftas (acknowledge)
direkt, annars betalar Google tillbaka dem efter tre dygn.

**I Play Console:**
1. *Tjäna pengar → Produkter → Produkter i appen → Skapa produkt*: produkt-id **`unlock_app`** (måste stämma med
   `Billing.PRODUCT_ID`), namn t.ex. "North American Opera Performances", engångsköp. Aktivera produkten.
2. Priset: i EU visar Google Play priset **inklusive moms** och betalar in momsen själv. För €1 plus moms anger du
   priset per land med momsen påslagen (t.ex. €1,25 i Sverige), eller ett standardpris som Play räknar om per land.
3. Köp kan bara provas med en version som laddats upp till Play (t.ex. *Testa → Intern testning*). Lägg in ditt
   Google-konto under *Inställningar → Licenstestning*, så görs testköp utan att kortet debiteras.
   Debug-APK:n från Actions kan inte göra köp; där visar köpknappen bara att köp inte är tillgängligt.

Butikstexten (`play-store/listing.py`) och integritetspolicyn (`PRIVACY.md`) beskriver villkoren.
Enhetstester för tidslinjen: `cd android && ./gradlew testDebugUnitTest`.

## Kom igång

1. **Skapa ett publikt repo** på GitHub, `Stalbin/north-american-opera-performances`, och ladda upp innehållet i den här mappen.
   Repot måste vara publikt så att appen kan läsa datafilen utan inloggning.
2. **Hämtningen** körs automatiskt varje dag (fliken *Actions* → *Hämta föreställningar* → *Run workflow* för att köra direkt).
3. **Bygg appen:** *Actions* → *Bygg Android-appen*. Datafilens adress sätts automatiskt utifrån repots namn.
4. **Google Play:** lägg upp signeringsnyckeln som hemligheter (`KEYSTORE_BASE64`, `KEYSTORE_PASSWORD`, `KEY_ALIAS`, `KEY_PASSWORD`),
   så bygger samma körning även en AAB-fil att ladda upp i Play Console som en ny app.

### App-id

`com.north_american_opera_performances.app` (i `android/app/build.gradle.kts`). Ange samma paketnamn när appen skapas i Play Console.
Det går inte att ändra efter första uppladdningen. Kotlin-paketet heter fortfarande `se.operaappen.app`; det syns inte för användarna.

## Bygga lokalt

Öppna `android/` i Android Studio, eller:
`JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64 ANDROID_HOME=~/Android/Sdk ./gradlew assembleDebug`.
För signerade byggen lokalt: skapa `android/keystore.properties` med `storeFile`, `storePassword`, `keyAlias`, `keyPassword` (filen ignoreras av git).

Sekretesspolicy: [PRIVACY.md](PRIVACY.md).
