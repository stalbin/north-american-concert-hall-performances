# Genererar strings.xml för appens tre språk (engelska, spanska, franska). Kör: python3 gen_strings.py android/app/src/main/res
import sys, os
from xml.sax.saxutils import escape

KEYS = ["app_name","cd_search_open","cd_search_close","cd_about","no_performances","retry","city_placeholder","cd_all_cities",
 "from_today","from_date","date_show","date_title","search_placeholder","cd_clear_search","all_houses","nothing_matches","show_all",
 "today","tomorrow","status_sold_out","status_cancelled","status_few_left","footer","unknown","choose_houses","none_selected_hint",
 "country_se","country_dk","country_no","country_fi","country_fo","season_summer","season_project","season_district","none_right_now","close","about_title","about_text",
 "house_none","updated","error_no_data","error_offline","note_premiere","note_period","note_other_organizer",
 "genre_opera","genre_operetta","genre_dance","genre_musical","genre_concert","genre_children","genre_other","tap_for_info","tickets"]
PLURALS = ["n_houses","n_selected","n_performances"]
FORMAT_KEYS = ["fmt_day","fmt_day_year","fmt_short","fmt_short_year"]
FMT_DOT = dict(fmt_day="EEEE d. MMMM", fmt_day_year="EEEE d. MMMM yyyy", fmt_short="d. MMM", fmt_short_year="d. MMM yyyy")
FMT_PLAIN = dict(fmt_day="EEEE d MMMM", fmt_day_year="EEEE d MMMM yyyy", fmt_short="d MMM", fmt_short_year="d MMM yyyy")

T = {
"en": dict(app_name="Nordic Opera Performances", cd_search_open="Search performances", cd_search_close="Close search", cd_about="About the app",
 no_performances="No performances.", retry="Try again", city_placeholder="City", cd_all_cities="All cities", from_today="From today",
 from_date="From %1$s", date_show="Show", date_title="Show performances from", search_placeholder="Search performance or opera house",
 cd_clear_search="Clear search", all_houses="All opera houses", nothing_matches="No performances match.", show_all="Show all",
 today="Today", tomorrow="Tomorrow", status_sold_out="Sold out", status_cancelled="Cancelled", status_few_left="Few tickets left",
 footer="Updated %1$s. Performances are fetched once a day from the opera houses' websites – always check the time and venue with the opera house before buying tickets.",
 unknown="unknown", choose_houses="Choose opera houses", none_selected_hint="Nothing selected = all opera houses are shown.",
 country_se="Sweden", country_dk="Denmark", country_no="Norway", country_fi="Finland", country_fo="Faroe Islands", season_summer="summer opera", season_project="independent opera company", season_district="regional opera",
 none_right_now="none right now", close="Close", about_title="About Nordic Opera Performances",
 about_text="Performances at the opera houses and summer operas of Sweden, Denmark, Norway, Finland and the Faroe Islands, gathered in one place from today onwards. Tap a performance to read more on the opera house's own page.",
 house_none="no published performances", updated="Updated %1$s",
 error_no_data="Could not fetch the performances. Check your internet connection and try again.",
 error_offline="No connection – showing the most recently fetched performances.",
 note_premiere="Premiere", note_period="Runs %1$s", note_other_organizer="Other organiser",
 genre_opera="Opera", genre_operetta="Operetta", genre_dance="Ballet/dance", genre_musical="Musical", genre_concert="Concert",
 genre_children="Children & youth", genre_other="Other", tap_for_info="Tap for more information", tickets="Tickets",
 n_houses=("%d opera house","%d opera houses"), n_selected=("%d selected","%d selected"), n_performances=("%d performance","%d performances")),
"sv": dict(app_name="Nordic Opera Performances", cd_search_open="Sök föreställning", cd_search_close="Stäng sökning", cd_about="Om appen",
 no_performances="Inga föreställningar.", retry="Försök igen", city_placeholder="Ort", cd_all_cities="Alla orter", from_today="Från idag",
 from_date="Från %1$s", date_show="Visa", date_title="Visa föreställningar från", search_placeholder="Sök föreställning eller operahus",
 cd_clear_search="Rensa sökning", all_houses="Alla operahus", nothing_matches="Inga föreställningar matchar.", show_all="Visa allt",
 today="Idag", tomorrow="Imorgon", status_sold_out="Utsålt", status_cancelled="Inställd", status_few_left="Få biljetter kvar",
 footer="Uppdaterad %1$s. Föreställningarna hämtas en gång per dygn från operahusens webbplatser – kontrollera alltid tid och plats hos operahuset innan du köper biljett.",
 unknown="okänt", choose_houses="Välj operahus", none_selected_hint="Inga val = alla operahus visas.",
 country_se="Sverige", country_dk="Danmark", country_no="Norge", country_fi="Finland", country_fo="Färöarna", season_summer="sommaropera", season_project="fritt operakompani", season_district="regionopera",
 none_right_now="inga just nu", close="Stäng", about_title="Om Nordic Opera Performances",
 about_text="Föreställningar på operahus och sommaroperor i Sverige, Danmark, Norge, Finland och på Färöarna samlade på ett ställe, från idag och framåt. Tryck på en föreställning för att läsa mer på operahusets egen sida.",
 house_none="inga publicerade föreställningar", updated="Uppdaterad %1$s",
 error_no_data="Kunde inte hämta föreställningarna. Kontrollera internetanslutningen och försök igen.",
 error_offline="Ingen anslutning – visar senast hämtade föreställningar.",
 note_premiere="Premiär", note_period="Spelas %1$s", note_other_organizer="Annan arrangör",
 genre_opera="Opera", genre_operetta="Operett", genre_dance="Balett/dans", genre_musical="Musikal", genre_concert="Konsert",
 genre_children="Barn & unga", genre_other="Övrigt", tap_for_info="Tryck för mer information", tickets="Biljetter",
 n_houses=("%d operahus","%d operahus"), n_selected=("%d vald","%d valda"), n_performances=("%d föreställning","%d föreställningar")),
"da": dict(app_name="Nordic Opera Performances", cd_search_open="Søg forestilling", cd_search_close="Luk søgning", cd_about="Om appen",
 no_performances="Ingen forestillinger.", retry="Prøv igen", city_placeholder="By", cd_all_cities="Alle byer", from_today="Fra i dag",
 from_date="Fra %1$s", date_show="Vis", date_title="Vis forestillinger fra", search_placeholder="Søg forestilling eller operahus",
 cd_clear_search="Ryd søgning", all_houses="Alle operahuse", nothing_matches="Ingen forestillinger matcher.", show_all="Vis alt",
 today="I dag", tomorrow="I morgen", status_sold_out="Udsolgt", status_cancelled="Aflyst", status_few_left="Få billetter tilbage",
 footer="Opdateret %1$s. Forestillingerne hentes én gang i døgnet fra operahusenes hjemmesider – tjek altid tid og sted hos operahuset, før du køber billet.",
 unknown="ukendt", choose_houses="Vælg operahuse", none_selected_hint="Intet valgt = alle operahuse vises.",
 country_se="Sverige", country_dk="Danmark", country_no="Norge", country_fi="Finland", country_fo="Færøerne", season_summer="sommeropera", season_project="frit operakompagni", season_district="regionalt operakompagni",
 none_right_now="ingen lige nu", close="Luk", about_title="Om Nordic Opera Performances",
 about_text="Forestillinger på operahuse og sommeroperaer i Sverige, Danmark, Norge, Finland og på Færøerne samlet ét sted, fra i dag og frem. Tryk på en forestilling for at læse mere på operahusets egen side.",
 house_none="ingen offentliggjorte forestillinger", updated="Opdateret %1$s",
 error_no_data="Kunne ikke hente forestillingerne. Tjek internetforbindelsen, og prøv igen.",
 error_offline="Ingen forbindelse – viser senest hentede forestillinger.",
 note_premiere="Premiere", note_period="Spilles %1$s", note_other_organizer="Anden arrangør",
 genre_opera="Opera", genre_operetta="Operette", genre_dance="Ballet/dans", genre_musical="Musical", genre_concert="Koncert",
 genre_children="Børn & unge", genre_other="Andet", tap_for_info="Tryk for mere information", tickets="Billetter",
 n_houses=("%d operahus","%d operahuse"), n_selected=("%d valgt","%d valgt"), n_performances=("%d forestilling","%d forestillinger")),
"nb": dict(app_name="Nordic Opera Performances", cd_search_open="Søk etter forestilling", cd_search_close="Lukk søk", cd_about="Om appen",
 no_performances="Ingen forestillinger.", retry="Prøv igjen", city_placeholder="Sted", cd_all_cities="Alle steder", from_today="Fra i dag",
 from_date="Fra %1$s", date_show="Vis", date_title="Vis forestillinger fra", search_placeholder="Søk etter forestilling eller operahus",
 cd_clear_search="Tøm søket", all_houses="Alle operahus", nothing_matches="Ingen forestillinger passer.", show_all="Vis alt",
 today="I dag", tomorrow="I morgen", status_sold_out="Utsolgt", status_cancelled="Avlyst", status_few_left="Få billetter igjen",
 footer="Oppdatert %1$s. Forestillingene hentes én gang i døgnet fra nettsidene til operahusene – sjekk alltid tid og sted hos operahuset før du kjøper billett.",
 unknown="ukjent", choose_houses="Velg operahus", none_selected_hint="Ingen valgt = alle operahus vises.",
 country_se="Sverige", country_dk="Danmark", country_no="Norge", country_fi="Finland", country_fo="Færøyene", season_summer="sommeropera", season_project="fritt operakompani", season_district="distriktsopera",
 none_right_now="ingen akkurat nå", close="Lukk", about_title="Om Nordic Opera Performances",
 about_text="Forestillinger ved operahus og sommeroperaer i Sverige, Danmark, Norge, Finland og på Færøyene samlet på ett sted, fra i dag og fremover. Trykk på en forestilling for å lese mer på operahusets egen side.",
 house_none="ingen publiserte forestillinger", updated="Oppdatert %1$s",
 error_no_data="Kunne ikke hente forestillingene. Sjekk internettforbindelsen og prøv igjen.",
 error_offline="Ingen tilkobling – viser sist hentede forestillinger.",
 note_premiere="Premiere", note_period="Spilles %1$s", note_other_organizer="Annen arrangør",
 genre_opera="Opera", genre_operetta="Operette", genre_dance="Ballett/dans", genre_musical="Musikal", genre_concert="Konsert",
 genre_children="Barn og unge", genre_other="Annet", tap_for_info="Trykk for mer informasjon", tickets="Billetter",
 n_houses=("%d operahus","%d operahus"), n_selected=("%d valgt","%d valgt"), n_performances=("%d forestilling","%d forestillinger")),
"nn": dict(app_name="Nordic Opera Performances", cd_search_open="Søk etter framsyning", cd_search_close="Lukk søket", cd_about="Om appen",
 no_performances="Ingen framsyningar.", retry="Prøv igjen", city_placeholder="Stad", cd_all_cities="Alle stader", from_today="Frå i dag",
 from_date="Frå %1$s", date_show="Vis", date_title="Vis framsyningar frå", search_placeholder="Søk etter framsyning eller operahus",
 cd_clear_search="Tøm søket", all_houses="Alle operahus", nothing_matches="Ingen framsyningar passar.", show_all="Vis alt",
 today="I dag", tomorrow="I morgon", status_sold_out="Utseld", status_cancelled="Avlyst", status_few_left="Få billettar att",
 footer="Oppdatert %1$s. Framsyningane blir henta éin gong i døgeret frå nettsidene til operahusa – sjekk alltid tid og stad hos operahuset før du kjøper billett.",
 unknown="ukjend", choose_houses="Vel operahus", none_selected_hint="Ingen valde = alle operahus blir viste.",
 country_se="Sverige", country_dk="Danmark", country_no="Noreg", country_fi="Finland", country_fo="Færøyane", season_summer="sommaropera", season_project="fritt operakompani", season_district="distriktsopera",
 none_right_now="ingen akkurat no", close="Lukk", about_title="Om Nordic Opera Performances",
 about_text="Framsyningar ved operahus og sommaroperaer i Sverige, Danmark, Noreg, Finland og på Færøyane samla på éin stad, frå i dag og framover. Trykk på ei framsyning for å lese meir på operahuset si eiga side.",
 house_none="ingen publiserte framsyningar", updated="Oppdatert %1$s",
 error_no_data="Klarte ikkje å hente framsyningane. Sjekk internettsambandet og prøv igjen.",
 error_offline="Ikkje noko samband – viser sist henta framsyningar.",
 note_premiere="Premiere", note_period="Blir spela %1$s", note_other_organizer="Annan arrangør",
 genre_opera="Opera", genre_operetta="Operette", genre_dance="Ballett/dans", genre_musical="Musikal", genre_concert="Konsert",
 genre_children="Born og unge", genre_other="Anna", tap_for_info="Trykk for meir informasjon", tickets="Billettar",
 n_houses=("%d operahus","%d operahus"), n_selected=("%d vald","%d valde"), n_performances=("%d framsyning","%d framsyningar")),
"fi": dict(app_name="Nordic Opera Performances", cd_search_open="Hae esitystä", cd_search_close="Sulje haku", cd_about="Tietoa sovelluksesta",
 no_performances="Ei esityksiä.", retry="Yritä uudelleen", city_placeholder="Paikkakunta", cd_all_cities="Kaikki paikkakunnat", from_today="Tästä päivästä",
 from_date="Alkaen %1$s", date_show="Näytä", date_title="Näytä esitykset alkaen", search_placeholder="Hae esitystä tai oopperataloa",
 cd_clear_search="Tyhjennä haku", all_houses="Kaikki oopperatalot", nothing_matches="Hakua vastaavia esityksiä ei löytynyt.", show_all="Näytä kaikki",
 today="Tänään", tomorrow="Huomenna", status_sold_out="Loppuunmyyty", status_cancelled="Peruttu", status_few_left="Vain muutama lippu jäljellä",
 footer="Päivitetty %1$s. Esitykset haetaan kerran vuorokaudessa oopperatalojen verkkosivuilta – tarkista aina aika ja paikka oopperatalolta ennen lipun ostamista.",
 unknown="tuntematon", choose_houses="Valitse oopperatalot", none_selected_hint="Ei valintoja = kaikki oopperatalot näytetään.",
 country_se="Ruotsi", country_dk="Tanska", country_no="Norja", country_fi="Suomi", country_fo="Färsaaret", season_summer="kesäooppera", season_project="vapaa oopperaryhmä", season_district="alueooppera",
 none_right_now="ei juuri nyt", close="Sulje", about_title="Tietoa: Nordic Opera Performances",
 about_text="Ruotsin, Tanskan, Norjan, Suomen ja Färsaarten oopperatalojen ja kesäoopperoiden esitykset koottuna yhteen paikkaan tästä päivästä eteenpäin. Napauta esitystä lukeaksesi lisää oopperatalon omalta sivulta.",
 house_none="ei julkaistuja esityksiä", updated="Päivitetty %1$s",
 error_no_data="Esityksiä ei voitu hakea. Tarkista internetyhteys ja yritä uudelleen.",
 error_offline="Ei yhteyttä – näytetään viimeksi haetut esitykset.",
 note_premiere="Ensi-ilta", note_period="Esitetään %1$s", note_other_organizer="Muu järjestäjä",
 genre_opera="Ooppera", genre_operetta="Operetti", genre_dance="Baletti/tanssi", genre_musical="Musikaali", genre_concert="Konsertti",
 genre_children="Lapset ja nuoret", genre_other="Muut", tap_for_info="Napauta saadaksesi lisätietoja", tickets="Liput",
 n_houses=("%d oopperatalo","%d oopperataloa"), n_selected=("%d valittu","%d valittu"), n_performances=("%d esitys","%d esitystä")),
"is": dict(app_name="Nordic Opera Performances", cd_search_open="Leita að sýningu", cd_search_close="Loka leit", cd_about="Um appið",
 no_performances="Engar sýningar.", retry="Reyna aftur", city_placeholder="Staður", cd_all_cities="Allir staðir", from_today="Frá deginum í dag",
 from_date="Frá %1$s", date_show="Sýna", date_title="Sýna sýningar frá", search_placeholder="Leita að sýningu eða óperuhúsi",
 cd_clear_search="Hreinsa leit", all_houses="Öll óperuhús", nothing_matches="Engar sýningar passa við leitina.", show_all="Sýna allt",
 today="Í dag", tomorrow="Á morgun", status_sold_out="Uppselt", status_cancelled="Aflýst", status_few_left="Fáir miðar eftir",
 footer="Uppfært %1$s. Sýningarnar eru sóttar einu sinni á sólarhring af vefsíðum óperuhúsanna – athugaðu alltaf tíma og stað hjá óperuhúsinu áður en þú kaupir miða.",
 unknown="óþekkt", choose_houses="Veldu óperuhús", none_selected_hint="Ekkert valið = öll óperuhús eru sýnd.",
 country_se="Svíþjóð", country_dk="Danmörk", country_no="Noregur", country_fi="Finnland", country_fo="Færeyjar", season_summer="sumarópera", season_project="sjálfstæður óperuhópur", season_district="svæðisópera",
 none_right_now="engar núna", close="Loka", about_title="Um Nordic Opera Performances",
 about_text="Sýningar óperuhúsa og sumaróperu í Svíþjóð, Danmörku, Noregi, Finnlandi og Færeyjum á einum stað, frá deginum í dag og áfram. Ýttu á sýningu til að lesa meira á síðu óperuhússins.",
 house_none="engar birtar sýningar", updated="Uppfært %1$s",
 error_no_data="Ekki tókst að sækja sýningarnar. Athugaðu nettenginguna og reyndu aftur.",
 error_offline="Engin tenging – síðast sóttu sýningarnar eru sýndar.",
 note_premiere="Frumsýning", note_period="Sýnt %1$s", note_other_organizer="Annar skipuleggjandi",
 genre_opera="Ópera", genre_operetta="Óperetta", genre_dance="Ballett/dans", genre_musical="Söngleikur", genre_concert="Tónleikar",
 genre_children="Börn og ungmenni", genre_other="Annað", tap_for_info="Ýttu til að fá nánari upplýsingar", tickets="Miðar",
 n_houses=("%d óperuhús","%d óperuhús"), n_selected=("%d valið","%d valin"), n_performances=("%d sýning","%d sýningar")),
}

# ---------------------------------------------------------------- European Opera Performances
KEYS = [k for k in KEYS if not k.startswith("country_") and k != "house_none"] + ["country_ru"]
PLURALS = PLURALS + ["n_countries"]

_EU = {
 "en": dict(country_ru="Russian Federation", season_summer="summer festival", n_countries=("%d country", "%d countries"),
   about_text="Performances at opera houses and opera festivals all over Europe – including Turkey and the Russian Federation – gathered in one place from today onwards. Tap a performance to read more on the opera house's own page."),
 "sv": dict(country_ru="Ryska federationen", season_summer="sommarfestival", n_countries=("%d land", "%d länder"),
   about_text="Föreställningar på operahus och operafestivaler i hela Europa – inklusive Turkiet och Ryska federationen – samlade på ett ställe, från idag och framåt. Tryck på en föreställning för att läsa mer på operahusets egen sida."),
 "da": dict(country_ru="Den Russiske Føderation", season_summer="sommerfestival", n_countries=("%d land", "%d lande"),
   about_text="Forestillinger på operahuse og operafestivaler i hele Europa – inklusive Tyrkiet og Den Russiske Føderation – samlet ét sted, fra i dag og frem. Tryk på en forestilling for at læse mere på operahusets egen side."),
 "nb": dict(country_ru="Den russiske føderasjon", season_summer="sommerfestival", n_countries=("%d land", "%d land"),
   about_text="Forestillinger ved operahus og operafestivaler i hele Europa – inkludert Tyrkia og Den russiske føderasjon – samlet på ett sted, fra i dag og fremover. Trykk på en forestilling for å lese mer på operahusets egen side."),
 "nn": dict(country_ru="Den russiske føderasjonen", season_summer="sommarfestival", n_countries=("%d land", "%d land"),
   about_text="Framsyningar ved operahus og operafestivalar i heile Europa – medrekna Tyrkia og Den russiske føderasjonen – samla på éin stad, frå i dag og framover. Trykk på ei framsyning for å lese meir på operahuset si eiga side."),
 "fi": dict(country_ru="Venäjän federaatio", season_summer="kesäfestivaali", n_countries=("%d maa", "%d maata"),
   about_title="Tietoja: European Opera Performances",
   about_text="Oopperatalojen ja oopperafestivaalien esitykset koko Euroopasta – myös Turkista ja Venäjän federaatiosta – koottuna yhteen paikkaan tästä päivästä eteenpäin. Napauta esitystä lukeaksesi lisää oopperatalon omalta sivulta."),
 "is": dict(country_ru="Rússneska sambandsríkið", season_summer="sumarhátíð", n_countries=("%d land", "%d lönd"),
   about_text="Sýningar óperuhúsa og óperuhátíða um alla Evrópu – þar á meðal í Tyrklandi og Rússneska sambandsríkinu – á einum stað, frá deginum í dag og áfram. Ýttu á sýningu til að lesa meira á síðu óperuhússins."),
}
for _l, _d in _EU.items():
    T[_l].update(_d)
    T[_l]["app_name"] = "European Opera Performances"
    if "about_title" not in _d:
        T[_l]["about_title"] = {"en": "About European Opera Performances", "is": "Um European Opera Performances"}.get(
            _l, "Om European Opera Performances")

T["de"] = dict(app_name="European Opera Performances", cd_search_open="Vorstellungen suchen", cd_search_close="Suche schließen", cd_about="Über die App",
 no_performances="Keine Vorstellungen.", retry="Erneut versuchen", city_placeholder="Stadt", cd_all_cities="Alle Städte", from_today="Ab heute",
 from_date="Ab %1$s", date_show="Anzeigen", date_title="Vorstellungen anzeigen ab", search_placeholder="Vorstellung oder Opernhaus suchen",
 cd_clear_search="Suche löschen", all_houses="Alle Opernhäuser", nothing_matches="Keine passenden Vorstellungen.", show_all="Alle anzeigen",
 today="Heute", tomorrow="Morgen", status_sold_out="Ausverkauft", status_cancelled="Abgesagt", status_few_left="Wenige Karten",
 footer="Aktualisiert %1$s. Die Vorstellungen werden einmal täglich von den Websites der Opernhäuser abgerufen – prüfen Sie Zeit und Ort immer beim Opernhaus, bevor Sie Karten kaufen.",
 unknown="unbekannt", choose_houses="Opernhäuser auswählen", none_selected_hint="Keine Auswahl = alle Opernhäuser werden angezeigt.",
 country_ru="Russische Föderation", season_summer="Sommerfestival", season_project="freie Operncompagnie", season_district="Regionaloper",
 none_right_now="derzeit keine", close="Schließen", about_title="Über European Opera Performances",
 about_text="Vorstellungen der Opernhäuser und Opernfestivals in ganz Europa – einschließlich der Türkei und der Russischen Föderation – ab heute an einem Ort gesammelt. Tippen Sie auf eine Vorstellung, um auf der Seite des Opernhauses mehr zu erfahren.",
 updated="Aktualisiert %1$s", error_no_data="Die Vorstellungen konnten nicht geladen werden. Prüfen Sie Ihre Internetverbindung und versuchen Sie es erneut.",
 error_offline="Keine Verbindung – die zuletzt geladenen Vorstellungen werden angezeigt.",
 note_premiere="Premiere", note_period="Gespielt %1$s", note_other_organizer="Anderer Veranstalter",
 genre_opera="Oper", genre_operetta="Operette", genre_dance="Ballett/Tanz", genre_musical="Musical", genre_concert="Konzert",
 genre_children="Kinder & Jugend", genre_other="Sonstiges", tap_for_info="Tippen für mehr Informationen", tickets="Karten",
 n_houses=("%d Opernhaus", "%d Opernhäuser"), n_selected=("%d ausgewählt", "%d ausgewählt"), n_performances=("%d Vorstellung", "%d Vorstellungen"),
 n_countries=("%d Land", "%d Länder"))

T["fr"] = dict(app_name="European Opera Performances", cd_search_open="Rechercher des représentations", cd_search_close="Fermer la recherche", cd_about="À propos de l'application",
 no_performances="Aucune représentation.", retry="Réessayer", city_placeholder="Ville", cd_all_cities="Toutes les villes", from_today="À partir d'aujourd'hui",
 from_date="À partir du %1$s", date_show="Afficher", date_title="Afficher les représentations à partir du", search_placeholder="Rechercher une représentation ou un opéra",
 cd_clear_search="Effacer la recherche", all_houses="Tous les opéras", nothing_matches="Aucune représentation ne correspond.", show_all="Tout afficher",
 today="Aujourd'hui", tomorrow="Demain", status_sold_out="Complet", status_cancelled="Annulé", status_few_left="Dernières places",
 footer="Mis à jour le %1$s. Les représentations sont récupérées une fois par jour sur les sites des opéras – vérifiez toujours l'heure et le lieu auprès de l'opéra avant d'acheter vos billets.",
 unknown="inconnu", choose_houses="Choisir les opéras", none_selected_hint="Aucune sélection = tous les opéras sont affichés.",
 country_ru="Fédération de Russie", season_summer="festival d'été", season_project="compagnie indépendante", season_district="opéra régional",
 none_right_now="aucune pour l'instant", close="Fermer", about_title="À propos d'European Opera Performances",
 about_text="Les représentations des maisons d'opéra et des festivals de toute l'Europe – Turquie et Fédération de Russie comprises – réunies en un seul endroit, à partir d'aujourd'hui. Touchez une représentation pour en savoir plus sur le site de l'opéra.",
 updated="Mis à jour le %1$s", error_no_data="Impossible de récupérer les représentations. Vérifiez votre connexion Internet et réessayez.",
 error_offline="Pas de connexion – affichage des dernières représentations récupérées.",
 note_premiere="Première", note_period="Représentations %1$s", note_other_organizer="Autre organisateur",
 genre_opera="Opéra", genre_operetta="Opérette", genre_dance="Ballet/danse", genre_musical="Comédie musicale", genre_concert="Concert",
 genre_children="Jeune public", genre_other="Autre", tap_for_info="Touchez pour plus d'informations", tickets="Billets",
 n_houses=("%d opéra", "%d opéras"), n_selected=("%d sélectionné", "%d sélectionnés"), n_performances=("%d représentation", "%d représentations"),
 n_countries=("%d pays", "%d pays"))

T["it"] = dict(app_name="European Opera Performances", cd_search_open="Cerca spettacoli", cd_search_close="Chiudi ricerca", cd_about="Informazioni sull'app",
 no_performances="Nessuno spettacolo.", retry="Riprova", city_placeholder="Città", cd_all_cities="Tutte le città", from_today="Da oggi",
 from_date="Dal %1$s", date_show="Mostra", date_title="Mostra spettacoli dal", search_placeholder="Cerca spettacolo o teatro d'opera",
 cd_clear_search="Cancella ricerca", all_houses="Tutti i teatri d'opera", nothing_matches="Nessuno spettacolo corrispondente.", show_all="Mostra tutto",
 today="Oggi", tomorrow="Domani", status_sold_out="Esaurito", status_cancelled="Annullato", status_few_left="Ultimi biglietti",
 footer="Aggiornato %1$s. Gli spettacoli vengono raccolti una volta al giorno dai siti dei teatri – verifica sempre orario e luogo con il teatro prima di acquistare i biglietti.",
 unknown="sconosciuto", choose_houses="Scegli i teatri d'opera", none_selected_hint="Nessuna selezione = vengono mostrati tutti i teatri.",
 country_ru="Federazione Russa", season_summer="festival estivo", season_project="compagnia indipendente", season_district="opera regionale",
 none_right_now="nessuno al momento", close="Chiudi", about_title="Informazioni su European Opera Performances",
 about_text="Gli spettacoli dei teatri d'opera e dei festival di tutta Europa – compresi la Turchia e la Federazione Russa – riuniti in un unico posto, da oggi in poi. Tocca uno spettacolo per saperne di più sul sito del teatro.",
 updated="Aggiornato %1$s", error_no_data="Impossibile caricare gli spettacoli. Controlla la connessione a Internet e riprova.",
 error_offline="Nessuna connessione – vengono mostrati gli ultimi spettacoli scaricati.",
 note_premiere="Prima", note_period="In scena %1$s", note_other_organizer="Altro organizzatore",
 genre_opera="Opera", genre_operetta="Operetta", genre_dance="Balletto/danza", genre_musical="Musical", genre_concert="Concerto",
 genre_children="Bambini e ragazzi", genre_other="Altro", tap_for_info="Tocca per maggiori informazioni", tickets="Biglietti",
 n_houses=("%d teatro d'opera", "%d teatri d'opera"), n_selected=("%d selezionato", "%d selezionati"), n_performances=("%d spettacolo", "%d spettacoli"),
 n_countries=("%d paese", "%d paesi"))

T["es"] = dict(app_name="European Opera Performances", cd_search_open="Buscar funciones", cd_search_close="Cerrar búsqueda", cd_about="Acerca de la app",
 no_performances="No hay funciones.", retry="Reintentar", city_placeholder="Ciudad", cd_all_cities="Todas las ciudades", from_today="Desde hoy",
 from_date="Desde el %1$s", date_show="Mostrar", date_title="Mostrar funciones desde", search_placeholder="Buscar función o teatro de ópera",
 cd_clear_search="Borrar búsqueda", all_houses="Todos los teatros", nothing_matches="Ninguna función coincide.", show_all="Mostrar todo",
 today="Hoy", tomorrow="Mañana", status_sold_out="Agotado", status_cancelled="Cancelada", status_few_left="Últimas entradas",
 footer="Actualizado %1$s. Las funciones se obtienen una vez al día de las webs de los teatros: comprueba siempre la hora y el lugar con el teatro antes de comprar entradas.",
 unknown="desconocido", choose_houses="Elegir teatros de ópera", none_selected_hint="Sin selección = se muestran todos los teatros.",
 country_ru="Federación de Rusia", season_summer="festival de verano", season_project="compañía independiente", season_district="ópera regional",
 none_right_now="ninguna por ahora", close="Cerrar", about_title="Acerca de European Opera Performances",
 about_text="Las funciones de los teatros de ópera y festivales de toda Europa, incluidas Turquía y la Federación de Rusia, reunidas en un solo lugar a partir de hoy. Toca una función para saber más en la web del teatro.",
 updated="Actualizado %1$s", error_no_data="No se pudieron cargar las funciones. Comprueba tu conexión a Internet y vuelve a intentarlo.",
 error_offline="Sin conexión: se muestran las últimas funciones descargadas.",
 note_premiere="Estreno", note_period="En cartel %1$s", note_other_organizer="Otro organizador",
 genre_opera="Ópera", genre_operetta="Opereta/zarzuela", genre_dance="Ballet/danza", genre_musical="Musical", genre_concert="Concierto",
 genre_children="Infantil y juvenil", genre_other="Otros", tap_for_info="Toca para más información", tickets="Entradas",
 n_houses=("%d teatro de ópera", "%d teatros de ópera"), n_selected=("%d seleccionado", "%d seleccionados"), n_performances=("%d función", "%d funciones"),
 n_countries=("%d país", "%d países"))

T["pt"] = dict(app_name="European Opera Performances", cd_search_open="Pesquisar espetáculos", cd_search_close="Fechar pesquisa", cd_about="Sobre a app",
 no_performances="Sem espetáculos.", retry="Tentar novamente", city_placeholder="Cidade", cd_all_cities="Todas as cidades", from_today="A partir de hoje",
 from_date="A partir de %1$s", date_show="Mostrar", date_title="Mostrar espetáculos a partir de", search_placeholder="Pesquisar espetáculo ou teatro de ópera",
 cd_clear_search="Limpar pesquisa", all_houses="Todos os teatros de ópera", nothing_matches="Nenhum espetáculo corresponde.", show_all="Mostrar tudo",
 today="Hoje", tomorrow="Amanhã", status_sold_out="Esgotado", status_cancelled="Cancelado", status_few_left="Últimos bilhetes",
 footer="Atualizado %1$s. Os espetáculos são recolhidos uma vez por dia dos sites dos teatros – confirme sempre a hora e o local junto do teatro antes de comprar bilhetes.",
 unknown="desconhecido", choose_houses="Escolher teatros de ópera", none_selected_hint="Nada selecionado = são mostrados todos os teatros.",
 country_ru="Federação Russa", season_summer="festival de verão", season_project="companhia independente", season_district="ópera regional",
 none_right_now="nenhum de momento", close="Fechar", about_title="Sobre European Opera Performances",
 about_text="Os espetáculos dos teatros de ópera e festivais de toda a Europa – incluindo a Turquia e a Federação Russa – reunidos num só lugar, a partir de hoje. Toque num espetáculo para saber mais no site do teatro.",
 updated="Atualizado %1$s", error_no_data="Não foi possível carregar os espetáculos. Verifique a ligação à Internet e tente novamente.",
 error_offline="Sem ligação – a mostrar os últimos espetáculos carregados.",
 note_premiere="Estreia", note_period="Em cena %1$s", note_other_organizer="Outro organizador",
 genre_opera="Ópera", genre_operetta="Opereta", genre_dance="Bailado/dança", genre_musical="Musical", genre_concert="Concerto",
 genre_children="Crianças e jovens", genre_other="Outros", tap_for_info="Toque para mais informações", tickets="Bilhetes",
 n_houses=("%d teatro de ópera", "%d teatros de ópera"), n_selected=("%d selecionado", "%d selecionados"), n_performances=("%d espetáculo", "%d espetáculos"),
 n_countries=("%d país", "%d países"))

T["nl"] = dict(app_name="European Opera Performances", cd_search_open="Voorstellingen zoeken", cd_search_close="Zoeken sluiten", cd_about="Over de app",
 no_performances="Geen voorstellingen.", retry="Opnieuw proberen", city_placeholder="Plaats", cd_all_cities="Alle plaatsen", from_today="Vanaf vandaag",
 from_date="Vanaf %1$s", date_show="Tonen", date_title="Voorstellingen tonen vanaf", search_placeholder="Zoek voorstelling of operahuis",
 cd_clear_search="Zoekopdracht wissen", all_houses="Alle operahuizen", nothing_matches="Geen voorstellingen gevonden.", show_all="Alles tonen",
 today="Vandaag", tomorrow="Morgen", status_sold_out="Uitverkocht", status_cancelled="Geannuleerd", status_few_left="Laatste kaarten",
 footer="Bijgewerkt %1$s. De voorstellingen worden eenmaal per dag opgehaald van de websites van de operahuizen – controleer altijd tijd en plaats bij het operahuis voordat je kaarten koopt.",
 unknown="onbekend", choose_houses="Operahuizen kiezen", none_selected_hint="Niets gekozen = alle operahuizen worden getoond.",
 country_ru="Russische Federatie", season_summer="zomerfestival", season_project="onafhankelijk operagezelschap", season_district="regionale opera",
 none_right_now="momenteel geen", close="Sluiten", about_title="Over European Opera Performances",
 about_text="Voorstellingen van operahuizen en operafestivals in heel Europa – inclusief Turkije en de Russische Federatie – vanaf vandaag op één plek verzameld. Tik op een voorstelling om meer te lezen op de website van het operahuis.",
 updated="Bijgewerkt %1$s", error_no_data="De voorstellingen konden niet worden opgehaald. Controleer je internetverbinding en probeer het opnieuw.",
 error_offline="Geen verbinding – de laatst opgehaalde voorstellingen worden getoond.",
 note_premiere="Première", note_period="Speelt %1$s", note_other_organizer="Andere organisator",
 genre_opera="Opera", genre_operetta="Operette", genre_dance="Ballet/dans", genre_musical="Musical", genre_concert="Concert",
 genre_children="Kinderen & jongeren", genre_other="Overig", tap_for_info="Tik voor meer informatie", tickets="Kaarten",
 n_houses=("%d operahuis", "%d operahuizen"), n_selected=("%d gekozen", "%d gekozen"), n_performances=("%d voorstelling", "%d voorstellingen"),
 n_countries=("%d land", "%d landen"))

# Polska, tjeckiska och ryska har fyra pluralformer: (one, few, many, other)
T["pl"] = dict(app_name="European Opera Performances", cd_search_open="Szukaj spektakli", cd_search_close="Zamknij wyszukiwanie", cd_about="O aplikacji",
 no_performances="Brak spektakli.", retry="Spróbuj ponownie", city_placeholder="Miasto", cd_all_cities="Wszystkie miasta", from_today="Od dziś",
 from_date="Od %1$s", date_show="Pokaż", date_title="Pokaż spektakle od", search_placeholder="Szukaj spektaklu lub teatru operowego",
 cd_clear_search="Wyczyść wyszukiwanie", all_houses="Wszystkie teatry operowe", nothing_matches="Brak pasujących spektakli.", show_all="Pokaż wszystko",
 today="Dziś", tomorrow="Jutro", status_sold_out="Wyprzedane", status_cancelled="Odwołany", status_few_left="Ostatnie bilety",
 footer="Zaktualizowano %1$s. Spektakle są pobierane raz dziennie ze stron teatrów – przed zakupem biletów zawsze sprawdź godzinę i miejsce w teatrze.",
 unknown="nieznany", choose_houses="Wybierz teatry operowe", none_selected_hint="Brak wyboru = wyświetlane są wszystkie teatry.",
 country_ru="Federacja Rosyjska", season_summer="festiwal letni", season_project="niezależny zespół operowy", season_district="opera regionalna",
 none_right_now="obecnie brak", close="Zamknij", about_title="O European Opera Performances",
 about_text="Spektakle teatrów operowych i festiwali z całej Europy – w tym z Turcji i Federacji Rosyjskiej – zebrane w jednym miejscu, od dziś. Dotknij spektaklu, aby dowiedzieć się więcej na stronie teatru.",
 updated="Zaktualizowano %1$s", error_no_data="Nie udało się pobrać spektakli. Sprawdź połączenie z internetem i spróbuj ponownie.",
 error_offline="Brak połączenia – wyświetlane są ostatnio pobrane spektakle.",
 note_premiere="Premiera", note_period="Grane %1$s", note_other_organizer="Inny organizator",
 genre_opera="Opera", genre_operetta="Operetka", genre_dance="Balet/taniec", genre_musical="Musical", genre_concert="Koncert",
 genre_children="Dzieci i młodzież", genre_other="Inne", tap_for_info="Dotknij, aby zobaczyć więcej", tickets="Bilety",
 n_houses=("%d teatr operowy", "%d teatry operowe", "%d teatrów operowych", "%d teatru operowego"),
 n_selected=("%d wybrany", "%d wybrane", "%d wybranych", "%d wybranego"),
 n_performances=("%d spektakl", "%d spektakle", "%d spektakli", "%d spektaklu"),
 n_countries=("%d kraj", "%d kraje", "%d krajów", "%d kraju"))

T["cs"] = dict(app_name="European Opera Performances", cd_search_open="Hledat představení", cd_search_close="Zavřít hledání", cd_about="O aplikaci",
 no_performances="Žádná představení.", retry="Zkusit znovu", city_placeholder="Město", cd_all_cities="Všechna města", from_today="Od dneška",
 from_date="Od %1$s", date_show="Zobrazit", date_title="Zobrazit představení od", search_placeholder="Hledat představení nebo operní dům",
 cd_clear_search="Vymazat hledání", all_houses="Všechny operní domy", nothing_matches="Žádná odpovídající představení.", show_all="Zobrazit vše",
 today="Dnes", tomorrow="Zítra", status_sold_out="Vyprodáno", status_cancelled="Zrušeno", status_few_left="Poslední vstupenky",
 footer="Aktualizováno %1$s. Představení se jednou denně stahují z webů operních domů – před nákupem vstupenek si vždy ověřte čas a místo u divadla.",
 unknown="neznámé", choose_houses="Vybrat operní domy", none_selected_hint="Nic nevybráno = zobrazí se všechny operní domy.",
 country_ru="Ruská federace", season_summer="letní festival", season_project="nezávislý operní soubor", season_district="regionální opera",
 none_right_now="momentálně žádná", close="Zavřít", about_title="O aplikaci European Opera Performances",
 about_text="Představení operních domů a festivalů z celé Evropy – včetně Turecka a Ruské federace – na jednom místě, od dneška dál. Klepnutím na představení se dozvíte více na webu divadla.",
 updated="Aktualizováno %1$s", error_no_data="Představení se nepodařilo načíst. Zkontrolujte připojení k internetu a zkuste to znovu.",
 error_offline="Bez připojení – zobrazují se naposledy načtená představení.",
 note_premiere="Premiéra", note_period="Hraje se %1$s", note_other_organizer="Jiný pořadatel",
 genre_opera="Opera", genre_operetta="Opereta", genre_dance="Balet/tanec", genre_musical="Muzikál", genre_concert="Koncert",
 genre_children="Děti a mládež", genre_other="Ostatní", tap_for_info="Klepněte pro více informací", tickets="Vstupenky",
 n_houses=("%d operní dům", "%d operní domy", "%d operního domu", "%d operních domů"),
 n_selected=("%d vybrán", "%d vybrány", "%d vybráno", "%d vybráno"),
 n_performances=("%d představení", "%d představení", "%d představení", "%d představení"),
 n_countries=("%d země", "%d země", "%d země", "%d zemí"))

T["hu"] = dict(app_name="European Opera Performances", cd_search_open="Előadások keresése", cd_search_close="Keresés bezárása", cd_about="Az alkalmazásról",
 no_performances="Nincs előadás.", retry="Újra", city_placeholder="Város", cd_all_cities="Minden város", from_today="Mától",
 from_date="Ettől: %1$s", date_show="Mutasd", date_title="Előadások megjelenítése ettől a naptól", search_placeholder="Előadás vagy operaház keresése",
 cd_clear_search="Keresés törlése", all_houses="Minden operaház", nothing_matches="Nincs megfelelő előadás.", show_all="Összes mutatása",
 today="Ma", tomorrow="Holnap", status_sold_out="Telt ház", status_cancelled="Elmarad", status_few_left="Kevés jegy",
 footer="Frissítve: %1$s. Az előadásokat naponta egyszer gyűjtjük az operaházak honlapjairól – jegyvásárlás előtt mindig ellenőrizze az időpontot és a helyszínt az operaháznál.",
 unknown="ismeretlen", choose_houses="Operaházak kiválasztása", none_selected_hint="Nincs kiválasztás = minden operaház látható.",
 country_ru="Oroszországi Föderáció", season_summer="nyári fesztivál", season_project="független operatársulat", season_district="regionális opera",
 none_right_now="jelenleg nincs", close="Bezárás", about_title="A European Opera Performances névjegye",
 about_text="Egész Európa – Törökországot és az Oroszországi Föderációt is beleértve – operaházainak és fesztiváljainak előadásai egy helyen, mától kezdve. Koppintson egy előadásra, hogy többet megtudjon az operaház honlapján.",
 updated="Frissítve: %1$s", error_no_data="Nem sikerült betölteni az előadásokat. Ellenőrizze az internetkapcsolatot, és próbálja újra.",
 error_offline="Nincs kapcsolat – a legutóbb letöltött előadások láthatók.",
 note_premiere="Bemutató", note_period="Műsoron: %1$s", note_other_organizer="Más szervező",
 genre_opera="Opera", genre_operetta="Operett", genre_dance="Balett/tánc", genre_musical="Musical", genre_concert="Koncert",
 genre_children="Gyerekeknek és fiataloknak", genre_other="Egyéb", tap_for_info="Koppintson a részletekért", tickets="Jegyek",
 n_houses=("%d operaház", "%d operaház"), n_selected=("%d kiválasztva", "%d kiválasztva"), n_performances=("%d előadás", "%d előadás"),
 n_countries=("%d ország", "%d ország"))

T["ru"] = dict(app_name="European Opera Performances", cd_search_open="Поиск спектаклей", cd_search_close="Закрыть поиск", cd_about="О приложении",
 no_performances="Нет спектаклей.", retry="Повторить", city_placeholder="Город", cd_all_cities="Все города", from_today="С сегодняшнего дня",
 from_date="С %1$s", date_show="Показать", date_title="Показать спектакли с", search_placeholder="Поиск спектакля или театра",
 cd_clear_search="Очистить поиск", all_houses="Все оперные театры", nothing_matches="Подходящих спектаклей нет.", show_all="Показать все",
 today="Сегодня", tomorrow="Завтра", status_sold_out="Билеты проданы", status_cancelled="Отменён", status_few_left="Мало билетов",
 footer="Обновлено %1$s. Спектакли загружаются раз в день с сайтов театров – перед покупкой билетов всегда уточняйте время и место в театре.",
 unknown="неизвестно", choose_houses="Выбрать оперные театры", none_selected_hint="Ничего не выбрано = показаны все театры.",
 country_ru="Российская Федерация", season_summer="летний фестиваль", season_project="независимая оперная труппа", season_district="региональная опера",
 none_right_now="сейчас нет", close="Закрыть", about_title="О European Opera Performances",
 about_text="Спектакли оперных театров и фестивалей всей Европы – включая Турцию и Российскую Федерацию – в одном месте, начиная с сегодняшнего дня. Нажмите на спектакль, чтобы узнать больше на сайте театра.",
 updated="Обновлено %1$s", error_no_data="Не удалось загрузить спектакли. Проверьте подключение к интернету и повторите попытку.",
 error_offline="Нет подключения – показаны последние загруженные спектакли.",
 note_premiere="Премьера", note_period="Идёт %1$s", note_other_organizer="Другой организатор",
 genre_opera="Опера", genre_operetta="Оперетта", genre_dance="Балет/танец", genre_musical="Мюзикл", genre_concert="Концерт",
 genre_children="Детям и юношеству", genre_other="Другое", tap_for_info="Нажмите, чтобы узнать больше", tickets="Билеты",
 n_houses=("%d оперный театр", "%d оперных театра", "%d оперных театров", "%d оперного театра"),
 n_selected=("%d выбран", "%d выбрано", "%d выбрано", "%d выбрано"),
 n_performances=("%d спектакль", "%d спектакля", "%d спектаклей", "%d спектакля"),
 n_countries=("%d страна", "%d страны", "%d стран", "%d страны"))

T["tr"] = dict(app_name="European Opera Performances", cd_search_open="Gösteri ara", cd_search_close="Aramayı kapat", cd_about="Uygulama hakkında",
 no_performances="Gösteri yok.", retry="Tekrar dene", city_placeholder="Şehir", cd_all_cities="Tüm şehirler", from_today="Bugünden itibaren",
 from_date="%1$s tarihinden itibaren", date_show="Göster", date_title="Gösterileri şu tarihten itibaren göster", search_placeholder="Gösteri veya opera binası ara",
 cd_clear_search="Aramayı temizle", all_houses="Tüm opera binaları", nothing_matches="Eşleşen gösteri yok.", show_all="Tümünü göster",
 today="Bugün", tomorrow="Yarın", status_sold_out="Tükendi", status_cancelled="İptal edildi", status_few_left="Az bilet kaldı",
 footer="Güncellendi: %1$s. Gösteriler günde bir kez opera binalarının web sitelerinden alınır – bilet almadan önce saati ve yeri her zaman opera binasından teyit edin.",
 unknown="bilinmiyor", choose_houses="Opera binalarını seç", none_selected_hint="Seçim yok = tüm opera binaları gösterilir.",
 country_ru="Rusya Federasyonu", season_summer="yaz festivali", season_project="bağımsız opera topluluğu", season_district="bölgesel opera",
 none_right_now="şu an yok", close="Kapat", about_title="European Opera Performances hakkında",
 about_text="Türkiye ve Rusya Federasyonu dahil tüm Avrupa'daki opera binalarının ve festivallerin gösterileri, bugünden itibaren tek bir yerde. Bir gösteriye dokunduğunuzda opera binasının kendi sayfasında daha fazla bilgi bulabilirsiniz.",
 updated="Güncellendi: %1$s", error_no_data="Gösteriler alınamadı. İnternet bağlantınızı kontrol edip tekrar deneyin.",
 error_offline="Bağlantı yok – en son alınan gösteriler gösteriliyor.",
 note_premiere="Prömiyer", note_period="Sahnede: %1$s", note_other_organizer="Başka düzenleyici",
 genre_opera="Opera", genre_operetta="Operet", genre_dance="Bale/dans", genre_musical="Müzikal", genre_concert="Konser",
 genre_children="Çocuk ve gençlik", genre_other="Diğer", tap_for_info="Daha fazla bilgi için dokunun", tickets="Biletler",
 n_houses=("%d opera binası", "%d opera binası"), n_selected=("%d seçili", "%d seçili"), n_performances=("%d gösteri", "%d gösteri"),
 n_countries=("%d ülke", "%d ülke"))

# Synlig upplysning om att appen gäller de större husen
COVERAGE = {'en': 'Covers the larger opera houses and festivals – not every stage in Europe. More are added over time.', 'sv': 'Omfattar de större operahusen och festivalerna – inte alla scener i Europa. Fler läggs till efter hand.', 'da': 'Omfatter de større operahuse og festivaler – ikke alle scener i Europa. Flere kommer til løbende.', 'nb': 'Omfatter de større operahusene og festivalene – ikke alle scener i Europa. Flere legges til etter hvert.', 'nn': 'Omfattar dei større operahusa og festivalane – ikkje alle scener i Europa. Fleire kjem til etter kvart.', 'fi': 'Mukana ovat suurimmat oopperatalot ja festivaalit – eivät kaikki Euroopan näyttämöt. Lisää tulee vähitellen.', 'is': 'Nær yfir stærri óperuhús og hátíðir – ekki öll svið í Evrópu. Fleiri bætast við smám saman.', 'de': 'Enthält die größeren Opernhäuser und Festivals – nicht jede Bühne Europas. Weitere kommen nach und nach hinzu.', 'fr': "Couvre les principales maisons d'opéra et festivals – pas toutes les scènes d'Europe. D'autres s'ajoutent au fil du temps.", 'it': "Comprende i principali teatri d'opera e festival – non tutti i palcoscenici d'Europa. Altri verranno aggiunti col tempo.", 'es': 'Incluye los principales teatros de ópera y festivales, no todos los escenarios de Europa. Se irán añadiendo más.', 'pt': 'Inclui os principais teatros de ópera e festivais – não todos os palcos da Europa. Outros serão acrescentados com o tempo.', 'nl': 'Bevat de grotere operahuizen en festivals – niet elk podium in Europa. Er komen er geleidelijk meer bij.', 'pl': 'Obejmuje większe teatry operowe i festiwale – nie wszystkie sceny w Europie. Kolejne będą stopniowo dodawane.', 'cs': 'Zahrnuje větší operní domy a festivaly – ne všechny scény v Evropě. Další budou postupně přibývat.', 'hu': 'A nagyobb operaházakat és fesztiválokat tartalmazza – nem Európa összes színpadát. Továbbiak folyamatosan bekerülnek.', 'ru': 'Охватывает крупные оперные театры и фестивали – не все сцены Европы. Со временем будут добавляться новые.', 'tr': "Büyük opera binalarını ve festivalleri kapsar – Avrupa'daki tüm sahneleri değil. Zamanla yenileri eklenecek."}
KEYS = KEYS + ["coverage_note"]
for _l, _t in COVERAGE.items():
    T[_l]["coverage_note"] = _t

# Upplysning om att vissa hus inte går att läsa automatiskt (utan att nämna vilka)
UNREACHABLE = {
    "en": "Some opera houses' calendars cannot be read automatically at the moment, so their performances are missing from the app.",
    "sv": "Kalendrarna för några operahus går för närvarande inte att läsa in automatiskt, så deras föreställningar saknas i appen.",
    "da": "Nogle operahuses kalendere kan i øjeblikket ikke indlæses automatisk, så deres forestillinger mangler i appen.",
    "nb": "Kalenderne til noen operahus kan for øyeblikket ikke leses inn automatisk, så forestillingene deres mangler i appen.",
    "nn": "Kalendrane til nokre operahus kan for augneblinken ikkje lesast inn automatisk, så framsyningane deira manglar i appen.",
    "fi": "Joidenkin oopperatalojen kalentereita ei tällä hetkellä voida lukea automaattisesti, joten niiden esitykset puuttuvat sovelluksesta.",
    "is": "Ekki er hægt að lesa dagatöl sumra óperuhúsa sjálfvirkt eins og er, svo sýningar þeirra vantar í appið.",
    "de": "Die Spielpläne einiger Opernhäuser lassen sich derzeit nicht automatisch einlesen; deren Vorstellungen fehlen daher in der App.",
    "fr": "Les calendriers de certains opéras ne peuvent pas être lus automatiquement pour le moment ; leurs représentations ne figurent donc pas dans l'application.",
    "it": "I calendari di alcuni teatri d'opera al momento non possono essere letti automaticamente, perciò i loro spettacoli mancano nell'app.",
    "es": "Por ahora no es posible leer automáticamente los calendarios de algunos teatros de ópera, por lo que sus funciones no aparecen en la aplicación.",
    "pt": "De momento, não é possível ler automaticamente os calendários de alguns teatros de ópera, por isso os seus espetáculos não aparecem na aplicação.",
    "nl": "De agenda's van sommige operahuizen kunnen op dit moment niet automatisch worden ingelezen, dus hun voorstellingen ontbreken in de app.",
    "pl": "Kalendarzy niektórych teatrów operowych nie da się obecnie odczytać automatycznie, dlatego ich spektakli brakuje w aplikacji.",
    "cs": "Kalendáře některých operních domů zatím nelze načíst automaticky, proto jejich představení v aplikaci chybí.",
    "hu": "Néhány operaház műsornaptárát jelenleg nem lehet automatikusan beolvasni, ezért az előadásaik hiányoznak az alkalmazásból.",
    "ru": "Афиши некоторых оперных театров пока невозможно считать автоматически, поэтому их спектаклей нет в приложении.",
    "tr": "Bazı opera binalarının takvimleri şu anda otomatik olarak okunamıyor, bu yüzden gösterileri uygulamada yer almıyor.",
}
KEYS = KEYS + ["unreachable_note"]
for _l, _t in UNREACHABLE.items():
    T[_l]["unreachable_note"] = _t

# ---------------------------------------------------------------- North American Opera Performances
# Texterna nedan ersätter de europeiska. Appen finns på engelska, spanska och franska.
NA_NAME = "North American Opera Performances"
_NA = {
 "en": dict(about_title="About " + NA_NAME,
   about_text="Performances at opera houses and opera festivals in the United States, Canada and Mexico, gathered in one place from today onwards. Dates and times are always the opera house's local time. Tap a performance to read more on the opera house's own page.",
   coverage_note="Covers the larger opera houses and festivals – not every stage in North America. More are added over time.",
   season_summer="summer festival"),
 "sv": dict(about_title="Om " + NA_NAME,
   about_text="Föreställningar på operahus och operafestivaler i USA, Kanada och Mexiko, samlade på ett ställe från idag och framåt. Datum och klockslag gäller alltid operahusets lokala tid. Tryck på en föreställning för att läsa mer på operahusets egen sida.",
   coverage_note="Omfattar de större operahusen och festivalerna – inte alla scener i Nordamerika. Fler läggs till efter hand.",
   season_summer="sommarfestival"),
 "es": dict(about_title="Acerca de " + NA_NAME,
   about_text="Las funciones de los teatros de ópera y festivales de Estados Unidos, Canadá y México, reunidas en un solo lugar a partir de hoy. Las fechas y horas son siempre la hora local del teatro. Toca una función para saber más en la web del teatro.",
   coverage_note="Incluye los principales teatros de ópera y festivales, no todos los escenarios de Norteamérica. Se irán añadiendo más.",
   season_summer="festival de verano"),
 "fr": dict(about_title="À propos de " + NA_NAME,
   about_text="Les représentations des maisons d'opéra et des festivals des États-Unis, du Canada et du Mexique, réunies en un seul endroit, à partir d'aujourd'hui. Les dates et heures sont toujours l'heure locale de l'opéra. Touchez une représentation pour en savoir plus sur le site de l'opéra.",
   coverage_note="Couvre les principales maisons d'opéra et festivals – pas toutes les scènes d'Amérique du Nord. D'autres s'ajoutent au fil du temps.",
   season_summer="festival d'été"),
}
for _l, _d in _NA.items():
    T[_l].update(_d)
    T[_l]["app_name"] = NA_NAME
# Spanska: "Opereta/zarzuela" passar Spanien; i Nordamerika räcker "Opereta"
T["es"]["genre_operetta"] = "Opereta"

# Kalenderknappen på varje föreställning: (beskrivning för skärmläsare, meddelande om ingen kalenderapp finns)
CALENDAR = {
    "en": ("Add to calendar", "No calendar app found on this phone."),
    "sv": ("Lägg till i kalendern", "Ingen kalenderapp hittades på telefonen."),
    "da": ("Føj til kalenderen", "Der blev ikke fundet nogen kalenderapp på telefonen."),
    "nb": ("Legg til i kalenderen", "Fant ingen kalenderapp på telefonen."),
    "nn": ("Legg til i kalenderen", "Fann ingen kalenderapp på telefonen."),
    "fi": ("Lisää kalenteriin", "Puhelimesta ei löytynyt kalenterisovellusta."),
    "is": ("Bæta við dagatal", "Ekkert dagatalsforrit fannst í símanum."),
    "de": ("Zum Kalender hinzufügen", "Auf diesem Telefon wurde keine Kalender-App gefunden."),
    "fr": ("Ajouter à l'agenda", "Aucune application d'agenda n'a été trouvée sur ce téléphone."),
    "it": ("Aggiungi al calendario", "Nessuna app di calendario trovata sul telefono."),
    "es": ("Añadir al calendario", "No se encontró ninguna aplicación de calendario en el teléfono."),
    "pt": ("Adicionar ao calendário", "Não foi encontrada nenhuma aplicação de calendário no telemóvel."),
    "nl": ("Toevoegen aan agenda", "Geen agenda-app gevonden op deze telefoon."),
    "pl": ("Dodaj do kalendarza", "Nie znaleziono aplikacji kalendarza w telefonie."),
    "cs": ("Přidat do kalendáře", "V telefonu nebyla nalezena žádná aplikace kalendáře."),
    "hu": ("Hozzáadás a naptárhoz", "Nem található naptáralkalmazás a telefonon."),
    "ru": ("Добавить в календарь", "На телефоне не найдено приложение календаря."),
    "tr": ("Takvime ekle", "Telefonda takvim uygulaması bulunamadı."),
}
KEYS = KEYS + ["add_to_calendar", "no_calendar_app"]
for _l, (_a, _n) in CALENDAR.items():
    if _l in T:
        T[_l]["add_to_calendar"] = _a
        T[_l]["no_calendar_app"] = _n

# Datummönster (java.time) per språk: veckodag + dag + månad, med och utan år; kort form
# ---------------------------------------------------------------- Provperiod och engångsköp
# (provperiod, köptext, köp, köp för pris, senare, låsrubrik, låstext, kontrollera köp, tack, väntar, ej tillgängligt,
#  dagar kvar av provperioden (plural), dagar tills appen slutar fungera (plural)). Skriv inte "gratis"/"free".
PAY_KEYS = ["trial_title", "buy_text", "buy_button", "buy_button_price", "later", "locked_title", "locked_text",
            "check_purchase", "purchase_thanks", "purchase_pending", "billing_unavailable"]
PAY = {
 "en": ("Trial period", "Unlock North American Opera Performances for good with a one-time purchase.", "Buy", "Buy for %1$s", "Later",
        "The trial period has ended",
        "Buy the app to keep seeing the performances. The purchase is a one-time payment, lasts for good and follows your Google account.",
        "Already bought? Check again", "Thank you for your purchase!",
        "Your purchase is waiting for payment confirmation. The app unlocks as soon as it is completed.",
        "Purchases are not available right now. Check that Google Play is installed and that you are online, then try again.",
        ("The trial period ends in %d day.", "The trial period ends in %d days."),
        ("The trial period has ended. Without a purchase the app stops working in %d day.",
         "The trial period has ended. Without a purchase the app stops working in %d days.")),
 "sv": ("Provperiod", "Lås upp North American Opera Performances för alltid med ett engångsköp.", "Köp", "Köp för %1$s", "Senare",
        "Provperioden är slut",
        "Köp appen för att fortsätta se föreställningarna. Köpet är en engångsbetalning, gäller för alltid och följer ditt Google-konto.",
        "Redan köpt? Kontrollera igen", "Tack för köpet!",
        "Köpet väntar på att betalningen bekräftas. Appen låses upp så snart den är klar.",
        "Köp är inte tillgängligt just nu. Kontrollera att Google Play finns och att du är uppkopplad, och försök igen.",
        ("Provperioden slutar om %d dag.", "Provperioden slutar om %d dagar."),
        ("Provperioden är slut. Utan köp slutar appen fungera om %d dag.",
         "Provperioden är slut. Utan köp slutar appen fungera om %d dagar.")),
 "da": ("Prøveperiode", "Lås North American Opera Performances op for altid med et engangskøb.", "Køb", "Køb for %1$s", "Senere",
        "Prøveperioden er slut",
        "Køb appen for at blive ved med at se forestillingerne. Købet er en engangsbetaling, gælder for altid og følger din Google-konto.",
        "Allerede købt? Tjek igen", "Tak for købet!",
        "Købet venter på, at betalingen bliver bekræftet. Appen låses op, så snart den er gennemført.",
        "Køb er ikke tilgængeligt lige nu. Tjek, at Google Play er installeret, og at du er online, og prøv igen.",
        ("Prøveperioden slutter om %d dag.", "Prøveperioden slutter om %d dage."),
        ("Prøveperioden er slut. Uden køb holder appen op med at virke om %d dag.",
         "Prøveperioden er slut. Uden køb holder appen op med at virke om %d dage.")),
 "nb": ("Prøveperiode", "Lås opp North American Opera Performances for godt med et engangskjøp.", "Kjøp", "Kjøp for %1$s", "Senere",
        "Prøveperioden er over",
        "Kjøp appen for å fortsette å se forestillingene. Kjøpet er en engangsbetaling, gjelder for alltid og følger Google-kontoen din.",
        "Allerede kjøpt? Sjekk igjen", "Takk for kjøpet!",
        "Kjøpet venter på at betalingen bekreftes. Appen låses opp så snart den er fullført.",
        "Kjøp er ikke tilgjengelig akkurat nå. Sjekk at Google Play er installert og at du er på nett, og prøv igjen.",
        ("Prøveperioden slutter om %d dag.", "Prøveperioden slutter om %d dager."),
        ("Prøveperioden er over. Uten kjøp slutter appen å virke om %d dag.",
         "Prøveperioden er over. Uten kjøp slutter appen å virke om %d dager.")),
 "nn": ("Prøveperiode", "Lås opp North American Opera Performances for godt med eit eingongskjøp.", "Kjøp", "Kjøp for %1$s", "Seinare",
        "Prøveperioden er over",
        "Kjøp appen for å halde fram med å sjå framsyningane. Kjøpet er ei eingongsbetaling, gjeld for alltid og følgjer Google-kontoen din.",
        "Allereie kjøpt? Sjekk igjen", "Takk for kjøpet!",
        "Kjøpet ventar på at betalinga blir stadfesta. Appen blir låst opp så snart ho er fullført.",
        "Kjøp er ikkje tilgjengeleg akkurat no. Sjekk at Google Play er installert og at du er på nett, og prøv igjen.",
        ("Prøveperioden sluttar om %d dag.", "Prøveperioden sluttar om %d dagar."),
        ("Prøveperioden er over. Utan kjøp sluttar appen å verke om %d dag.",
         "Prøveperioden er over. Utan kjøp sluttar appen å verke om %d dagar.")),
 "fi": ("Kokeilujakso", "Avaa North American Opera Performances pysyvästi kertaostolla.", "Osta", "Osta hintaan %1$s", "Myöhemmin",
        "Kokeilujakso on päättynyt",
        "Osta sovellus, niin näet esitykset jatkossakin. Ostos on kertamaksu, se on voimassa pysyvästi ja kulkee Google-tilisi mukana.",
        "Jo ostettu? Tarkista uudelleen", "Kiitos ostoksesta!",
        "Ostos odottaa maksun vahvistusta. Sovellus avautuu heti, kun maksu on valmis.",
        "Ostaminen ei ole nyt mahdollista. Tarkista, että Google Play on asennettu ja että olet verkossa, ja yritä uudelleen.",
        ("Kokeilujakso päättyy %d päivän kuluttua.", "Kokeilujakso päättyy %d päivän kuluttua."),
        ("Kokeilujakso on päättynyt. Ilman ostoa sovellus lakkaa toimimasta %d päivän kuluttua.",
         "Kokeilujakso on päättynyt. Ilman ostoa sovellus lakkaa toimimasta %d päivän kuluttua.")),
 "is": ("Prufutími", "Opnaðu North American Opera Performances til frambúðar með stakri greiðslu.", "Kaupa", "Kaupa fyrir %1$s", "Síðar",
        "Prufutímanum er lokið",
        "Keyptu appið til að halda áfram að sjá sýningarnar. Kaupin eru stök greiðsla, gilda til frambúðar og fylgja Google-reikningnum þínum.",
        "Þegar keypt? Athugaðu aftur", "Takk fyrir kaupin!",
        "Kaupin bíða staðfestingar á greiðslu. Appið opnast um leið og henni er lokið.",
        "Kaup eru ekki í boði núna. Athugaðu að Google Play sé uppsett og að nettenging sé virk, og reyndu aftur.",
        ("Prufutímanum lýkur eftir %d dag.", "Prufutímanum lýkur eftir %d daga."),
        ("Prufutímanum er lokið. Án kaupa hættir appið að virka eftir %d dag.",
         "Prufutímanum er lokið. Án kaupa hættir appið að virka eftir %d daga.")),
 "de": ("Testzeitraum", "Schalte North American Opera Performances mit einem einmaligen Kauf dauerhaft frei.", "Kaufen", "Für %1$s kaufen", "Später",
        "Der Testzeitraum ist abgelaufen",
        "Kaufe die App, um die Vorstellungen weiterhin zu sehen. Der Kauf ist eine einmalige Zahlung, gilt dauerhaft und ist mit deinem Google-Konto verknüpft.",
        "Schon gekauft? Erneut prüfen", "Vielen Dank für deinen Kauf!",
        "Dein Kauf wartet auf die Zahlungsbestätigung. Die App wird freigeschaltet, sobald sie abgeschlossen ist.",
        "Käufe sind gerade nicht möglich. Prüfe, ob Google Play installiert ist und du online bist, und versuche es erneut.",
        ("Der Testzeitraum endet in %d Tag.", "Der Testzeitraum endet in %d Tagen."),
        ("Der Testzeitraum ist abgelaufen. Ohne Kauf funktioniert die App in %d Tag nicht mehr.",
         "Der Testzeitraum ist abgelaufen. Ohne Kauf funktioniert die App in %d Tagen nicht mehr.")),
 "fr": ("Période d'essai", "Débloquez North American Opera Performances pour de bon avec un achat unique.", "Acheter", "Acheter pour %1$s", "Plus tard",
        "La période d'essai est terminée",
        "Achetez l'application pour continuer à voir les représentations. L'achat est un paiement unique, valable pour toujours et lié à votre compte Google.",
        "Déjà acheté ? Vérifier à nouveau", "Merci pour votre achat !",
        "Votre achat attend la confirmation du paiement. L'application sera débloquée dès qu'il sera finalisé.",
        "Les achats ne sont pas disponibles pour le moment. Vérifiez que Google Play est installé et que la connexion Internet fonctionne, puis réessayez.",
        ("La période d'essai se termine dans %d jour.", "La période d'essai se termine dans %d jours."),
        ("La période d'essai est terminée. Sans achat, l'application cessera de fonctionner dans %d jour.",
         "La période d'essai est terminée. Sans achat, l'application cessera de fonctionner dans %d jours.")),
 "it": ("Periodo di prova", "Sblocca North American Opera Performances per sempre con un acquisto unico.", "Acquista", "Acquista a %1$s", "Più tardi",
        "Il periodo di prova è terminato",
        "Acquista l'app per continuare a vedere gli spettacoli. L'acquisto è un pagamento unico, vale per sempre ed è legato al tuo account Google.",
        "Già acquistata? Controlla di nuovo", "Grazie per l'acquisto!",
        "L'acquisto è in attesa della conferma del pagamento. L'app verrà sbloccata non appena sarà completato.",
        "Gli acquisti non sono disponibili al momento. Verifica che Google Play sia installato e che la connessione a Internet funzioni, poi riprova.",
        ("Il periodo di prova termina tra %d giorno.", "Il periodo di prova termina tra %d giorni."),
        ("Il periodo di prova è terminato. Senza acquisto l'app smetterà di funzionare tra %d giorno.",
         "Il periodo di prova è terminato. Senza acquisto l'app smetterà di funzionare tra %d giorni.")),
 "es": ("Periodo de prueba", "Desbloquea North American Opera Performances para siempre con una compra única.", "Comprar", "Comprar por %1$s", "Más tarde",
        "El periodo de prueba ha terminado",
        "Compra la app para seguir viendo las funciones. La compra es un pago único, es para siempre y va vinculada a tu cuenta de Google.",
        "¿Ya la compraste? Volver a comprobar", "¡Gracias por tu compra!",
        "Tu compra está pendiente de la confirmación del pago. La app se desbloqueará en cuanto se complete.",
        "Las compras no están disponibles ahora mismo. Comprueba que Google Play está instalado y que tienes conexión a Internet, y vuelve a intentarlo.",
        ("El periodo de prueba termina en %d día.", "El periodo de prueba termina en %d días."),
        ("El periodo de prueba ha terminado. Sin compra, la app dejará de funcionar en %d día.",
         "El periodo de prueba ha terminado. Sin compra, la app dejará de funcionar en %d días.")),
 "pt": ("Período de teste", "Desbloqueie a North American Opera Performances para sempre com uma compra única.", "Comprar", "Comprar por %1$s", "Mais tarde",
        "O período de teste terminou",
        "Compre a app para continuar a ver os espetáculos. A compra é um pagamento único, é para sempre e fica associada à sua conta Google.",
        "Já comprou? Verificar novamente", "Obrigado pela sua compra!",
        "A sua compra aguarda a confirmação do pagamento. A app será desbloqueada assim que estiver concluída.",
        "As compras não estão disponíveis neste momento. Verifique se o Google Play está instalado e se tem ligação à Internet, e tente novamente.",
        ("O período de teste termina dentro de %d dia.", "O período de teste termina dentro de %d dias."),
        ("O período de teste terminou. Sem compra, a app deixa de funcionar dentro de %d dia.",
         "O período de teste terminou. Sem compra, a app deixa de funcionar dentro de %d dias.")),
 "nl": ("Proefperiode", "Ontgrendel North American Opera Performances voorgoed met een eenmalige aankoop.", "Kopen", "Kopen voor %1$s", "Later",
        "De proefperiode is voorbij",
        "Koop de app om de voorstellingen te blijven zien. De aankoop is een eenmalige betaling, geldt voorgoed en is gekoppeld aan je Google-account.",
        "Al gekocht? Opnieuw controleren", "Bedankt voor je aankoop!",
        "Je aankoop wacht op bevestiging van de betaling. De app wordt ontgrendeld zodra die is afgerond.",
        "Aankopen zijn nu niet beschikbaar. Controleer of Google Play is geïnstalleerd en of je online bent, en probeer het opnieuw.",
        ("De proefperiode eindigt over %d dag.", "De proefperiode eindigt over %d dagen."),
        ("De proefperiode is voorbij. Zonder aankoop werkt de app over %d dag niet meer.",
         "De proefperiode is voorbij. Zonder aankoop werkt de app over %d dagen niet meer.")),
 "pl": ("Okres próbny", "Odblokuj North American Opera Performances na stałe jednorazowym zakupem.", "Kup", "Kup za %1$s", "Później",
        "Okres próbny dobiegł końca",
        "Kup aplikację, aby nadal widzieć spektakle. Zakup to jednorazowa płatność, działa na stałe i jest powiązany z Twoim kontem Google.",
        "Już kupione? Sprawdź ponownie", "Dziękujemy za zakup!",
        "Zakup czeka na potwierdzenie płatności. Aplikacja zostanie odblokowana, gdy tylko płatność zostanie zakończona.",
        "Zakupy są teraz niedostępne. Sprawdź, czy Google Play jest zainstalowany i czy masz połączenie z internetem, a następnie spróbuj ponownie.",
        ("Okres próbny kończy się za %d dzień.", "Okres próbny kończy się za %d dni.", "Okres próbny kończy się za %d dni.",
         "Okres próbny kończy się za %d dnia."),
        ("Okres próbny dobiegł końca. Bez zakupu aplikacja przestanie działać za %d dzień.",
         "Okres próbny dobiegł końca. Bez zakupu aplikacja przestanie działać za %d dni.",
         "Okres próbny dobiegł końca. Bez zakupu aplikacja przestanie działać za %d dni.",
         "Okres próbny dobiegł końca. Bez zakupu aplikacja przestanie działać za %d dnia.")),
 "cs": ("Zkušební období", "Odemkněte North American Opera Performances natrvalo jednorázovým nákupem.", "Koupit", "Koupit za %1$s", "Později",
        "Zkušební období skončilo",
        "Kupte si aplikaci, abyste představení viděli i nadále. Nákup je jednorázová platba, platí natrvalo a je spojen s vaším účtem Google.",
        "Už zakoupeno? Zkontrolovat znovu", "Děkujeme za nákup!",
        "Nákup čeká na potvrzení platby. Aplikace se odemkne, jakmile bude dokončena.",
        "Nákupy teď nejsou k dispozici. Zkontrolujte, zda je nainstalován Google Play a zda jste online, a zkuste to znovu.",
        ("Zkušební období skončí za %d den.", "Zkušební období skončí za %d dny.", "Zkušební období skončí za %d dne.",
         "Zkušební období skončí za %d dní."),
        ("Zkušební období skončilo. Bez nákupu aplikace přestane fungovat za %d den.",
         "Zkušební období skončilo. Bez nákupu aplikace přestane fungovat za %d dny.",
         "Zkušební období skončilo. Bez nákupu aplikace přestane fungovat za %d dne.",
         "Zkušební období skončilo. Bez nákupu aplikace přestane fungovat za %d dní.")),
 "hu": ("Próbaidőszak", "Oldd fel a North American Opera Performances alkalmazást végleg egyszeri vásárlással.", "Vásárlás", "Megveszem %1$s áron", "Később",
        "A próbaidőszak lejárt",
        "Vásárold meg az alkalmazást, hogy továbbra is lásd az előadásokat. A vásárlás egyszeri fizetés, véglegesen érvényes, és a Google-fiókodhoz kötődik.",
        "Már megvetted? Ellenőrzés újra", "Köszönjük a vásárlást!",
        "A vásárlás a fizetés megerősítésére vár. Az alkalmazás feloldódik, amint ez megtörténik.",
        "A vásárlás most nem érhető el. Ellenőrizd, hogy a Google Play telepítve van-e, és van-e internetkapcsolatod, majd próbáld újra.",
        ("A próbaidőszak %d nap múlva lejár.", "A próbaidőszak %d nap múlva lejár."),
        ("A próbaidőszak lejárt. Vásárlás nélkül az alkalmazás %d nap múlva leáll.",
         "A próbaidőszak lejárt. Vásárlás nélkül az alkalmazás %d nap múlva leáll.")),
 "ru": ("Пробный период", "Разблокируйте North American Opera Performances навсегда разовой покупкой.", "Купить", "Купить за %1$s", "Позже",
        "Пробный период закончился",
        "Купите приложение, чтобы и дальше видеть спектакли. Это разовая оплата, покупка действует навсегда и привязана к вашему аккаунту Google.",
        "Уже купили? Проверить снова", "Спасибо за покупку!",
        "Покупка ожидает подтверждения оплаты. Приложение разблокируется, как только она завершится.",
        "Покупки сейчас недоступны. Проверьте, что Google Play установлен и есть подключение к интернету, и повторите попытку.",
        ("Пробный период закончится через %d день.", "Пробный период закончится через %d дня.",
         "Пробный период закончится через %d дней.", "Пробный период закончится через %d дня."),
        ("Пробный период закончился. Без покупки приложение перестанет работать через %d день.",
         "Пробный период закончился. Без покупки приложение перестанет работать через %d дня.",
         "Пробный период закончился. Без покупки приложение перестанет работать через %d дней.",
         "Пробный период закончился. Без покупки приложение перестанет работать через %d дня.")),
 "tr": ("Deneme süresi", "North American Opera Performances uygulamasının kilidini tek seferlik bir satın alma ile kalıcı olarak açın.", "Satın al",
        "%1$s karşılığında satın al", "Daha sonra",
        "Deneme süresi sona erdi",
        "Gösterileri görmeye devam etmek için uygulamayı satın alın. Satın alma tek seferlik bir ödemedir, kalıcıdır ve Google hesabınıza bağlıdır.",
        "Zaten satın aldınız mı? Tekrar kontrol et", "Satın aldığınız için teşekkürler!",
        "Satın alma işleminiz ödeme onayını bekliyor. Tamamlanır tamamlanmaz uygulamanın kilidi açılacak.",
        "Satın alma şu anda kullanılamıyor. Google Play'in yüklü olduğunu ve internete bağlı olduğunuzu kontrol edip tekrar deneyin.",
        ("Deneme süresi %d gün sonra bitiyor.", "Deneme süresi %d gün sonra bitiyor."),
        ("Deneme süresi sona erdi. Satın alınmazsa uygulama %d gün sonra çalışmayı durduracak.",
         "Deneme süresi sona erdi. Satın alınmazsa uygulama %d gün sonra çalışmayı durduracak.")),
}
KEYS = KEYS + PAY_KEYS
PLURALS = PLURALS + ["n_trial_days_left", "n_days_until_lock"]
for _l, _v in PAY.items():
    assert len(_v) == len(PAY_KEYS) + 2, _l
    T[_l].update(zip(PAY_KEYS, _v[:len(PAY_KEYS)]))
    T[_l]["n_trial_days_left"], T[_l]["n_days_until_lock"] = _v[-2], _v[-1]
    assert not any(w in " ".join(map(str, _v)).lower() for w in ("gratis", " free", "kostenlos")), _l

# Välkomstrutan första gången appen öppnas: (rubrik, text, knapp). Skriv inte "gratis"/"free".
WELCOME_KEYS = ["welcome_title", "welcome_text", "welcome_ok"]
WELCOME = {
 "en": ("Welcome!", "You can try North American Opera Performances for two weeks. After that the app can be unlocked for good with a one-time purchase in Google Play. You will get a reminder a week before the trial period ends.", "OK"),
 "sv": ("Välkommen!", "Du kan prova North American Opera Performances i två veckor. Därefter kan appen låsas upp för alltid med ett engångsköp i Google Play. Du får en påminnelse en vecka innan provperioden slutar.", "OK"),
 "da": ("Velkommen!", "Du kan prøve North American Opera Performances i to uger. Derefter kan appen låses op for altid med et engangskøb i Google Play. Du får en påmindelse en uge før prøveperioden slutter.", "OK"),
 "nb": ("Velkommen!", "Du kan prøve North American Opera Performances i to uker. Deretter kan appen låses opp for godt med et engangskjøp i Google Play. Du får en påminnelse en uke før prøveperioden er over.", "OK"),
 "nn": ("Velkomen!", "Du kan prøve North American Opera Performances i to veker. Deretter kan appen låsast opp for godt med eit eingongskjøp i Google Play. Du får ei påminning ei veke før prøveperioden er over.", "OK"),
 "fi": ("Tervetuloa!", "Voit kokeilla sovellusta North American Opera Performances kahden viikon ajan. Sen jälkeen sovelluksen voi avata pysyvästi kertaostolla Google Playssa. Saat muistutuksen viikkoa ennen kokeilujakson päättymistä.", "OK"),
 "is": ("Velkomin!", "Þú getur prófað North American Opera Performances í tvær vikur. Eftir það er hægt að opna appið varanlega með stakri greiðslu í Google Play. Þú færð áminningu viku áður en prufutímabilinu lýkur.", "Í lagi"),
 "de": ("Willkommen!", "Du kannst North American Opera Performances zwei Wochen lang ausprobieren. Danach lässt sich die App mit einem einmaligen Kauf bei Google Play dauerhaft freischalten. Eine Woche vor Ende des Testzeitraums bekommst du eine Erinnerung.", "OK"),
 "fr": ("Bienvenue !", "Vous pouvez essayer North American Opera Performances pendant deux semaines. Ensuite, l'application peut être débloquée définitivement par un achat unique sur Google Play. Vous recevrez un rappel une semaine avant la fin de la période d'essai.", "OK"),
 "it": ("Benvenuto!", "Puoi provare North American Opera Performances per due settimane. Poi l'app si può sbloccare per sempre con un acquisto unico su Google Play. Riceverai un promemoria una settimana prima della fine del periodo di prova.", "OK"),
 "es": ("¡Bienvenido!", "Puedes probar North American Opera Performances durante dos semanas. Después, la aplicación se puede desbloquear para siempre con una compra única en Google Play. Recibirás un recordatorio una semana antes de que termine el periodo de prueba.", "Aceptar"),
 "pt": ("Bem-vindo!", "Pode experimentar a North American Opera Performances durante duas semanas. Depois, a aplicação pode ser desbloqueada para sempre com uma compra única no Google Play. Receberá um lembrete uma semana antes de o período experimental terminar.", "OK"),
 "nl": ("Welkom!", "Je kunt North American Opera Performances twee weken uitproberen. Daarna kun je de app voorgoed ontgrendelen met een eenmalige aankoop in Google Play. Een week voordat de proefperiode afloopt, krijg je een herinnering.", "OK"),
 "pl": ("Witamy!", "Możesz wypróbować North American Opera Performances przez dwa tygodnie. Potem aplikację można odblokować na zawsze jednorazowym zakupem w Google Play. Tydzień przed końcem okresu próbnego otrzymasz przypomnienie.", "OK"),
 "cs": ("Vítejte!", "North American Opera Performances můžete dva týdny zkoušet. Poté lze aplikaci natrvalo odemknout jednorázovým nákupem v Google Play. Týden před koncem zkušební doby dostanete připomínku.", "OK"),
 "hu": ("Üdvözöljük!", "A North American Opera Performances két hétig kipróbálható. Utána az alkalmazás egyszeri vásárlással véglegesen feloldható a Google Playen. A próbaidőszak vége előtt egy héttel emlékeztetőt kap.", "OK"),
 "ru": ("Добро пожаловать!", "Вы можете пользоваться North American Opera Performances две недели в пробном режиме. После этого приложение можно разблокировать навсегда разовой покупкой в Google Play. За неделю до конца пробного периода вы получите напоминание.", "OK"),
 "tr": ("Hoş geldiniz!", "North American Opera Performances uygulamasını iki hafta boyunca deneyebilirsiniz. Ardından uygulamanın kilidi Google Play'de tek seferlik bir satın alma ile kalıcı olarak açılabilir. Deneme süresi bitmeden bir hafta önce bir hatırlatma alacaksınız.", "Tamam"),
}
KEYS = KEYS + WELCOME_KEYS
for _l, _v in WELCOME.items():
    T[_l].update(zip(WELCOME_KEYS, _v))
    assert not any(w in " ".join(_v).lower() for w in ("gratis", " free", "kostenlos", "ücretsiz", "бесплатн")), _l



# Priset i välkomstrutan: det riktiga priset från Google Play, annars ett ungefärligt pris.
WELCOME_PRICE = {'en': 'The low one-time price is %1$s.', 'sv': 'Det låga engångspriset är %1$s.', 'da': 'Den lave engangspris er %1$s.', 'nb': 'Den lave engangsprisen er %1$s.', 'nn': 'Den låge eingongsprisen er %1$s.', 'fi': 'Edullinen kertahinta on %1$s.', 'is': 'Lága eingreiðsluverðið er %1$s.', 'de': 'Der niedrige Einmalpreis beträgt %1$s.', 'fr': 'Le prix unique est de seulement %1$s.', 'it': 'Il prezzo unico è di soli %1$s.', 'es': 'El precio único es de solo %1$s.', 'pt': 'O preço único é de apenas %1$s.', 'nl': 'De lage eenmalige prijs is %1$s.', 'pl': 'Niska jednorazowa cena to %1$s.', 'cs': 'Nízká jednorázová cena je %1$s.', 'hu': 'Az alacsony egyszeri ár %1$s.', 'ru': 'Низкая разовая цена – %1$s.', 'tr': 'Düşük tek seferlik fiyat: %1$s.'}
WELCOME_PRICE_APPROX = {'en': 'The low one-time price is about US$1 in your local currency.', 'es': 'El precio único es de solo 1 US$ aproximadamente en tu moneda local.', 'fr': 'Le prix unique est de seulement 1 $ US environ dans votre monnaie locale.'}
KEYS = KEYS + ["welcome_price", "welcome_price_approx"]
for _l in WELCOME_PRICE_APPROX:
    T[_l]["welcome_price"] = WELCOME_PRICE[_l]
    T[_l]["welcome_price_approx"] = WELCOME_PRICE_APPROX[_l]


FMTS = {
    "en": ("EEEE d MMMM", "EEEE d MMMM yyyy", "d MMM", "d MMM yyyy"),
    "sv": ("EEEE d MMMM", "EEEE d MMMM yyyy", "d MMM", "d MMM yyyy"),
    "da": ("EEEE d. MMMM", "EEEE d. MMMM yyyy", "d. MMM", "d. MMM yyyy"),
    "nb": ("EEEE d. MMMM", "EEEE d. MMMM yyyy", "d. MMM", "d. MMM yyyy"),
    "nn": ("EEEE d. MMMM", "EEEE d. MMMM yyyy", "d. MMM", "d. MMM yyyy"),
    "fi": ("cccc d. MMMM", "cccc d. MMMM yyyy", "d. MMM", "d. MMM yyyy"),
    "is": ("EEEE d. MMMM", "EEEE d. MMMM yyyy", "d. MMM", "d. MMM yyyy"),
    "de": ("EEEE, d. MMMM", "EEEE, d. MMMM yyyy", "d. MMM", "d. MMM yyyy"),
    "fr": ("EEEE d MMMM", "EEEE d MMMM yyyy", "d MMM", "d MMM yyyy"),
    "it": ("EEEE d MMMM", "EEEE d MMMM yyyy", "d MMM", "d MMM yyyy"),
    "es": ("EEEE, d 'de' MMMM", "EEEE, d 'de' MMMM 'de' yyyy", "d MMM", "d MMM yyyy"),
    "pt": ("EEEE, d 'de' MMMM", "EEEE, d 'de' MMMM 'de' yyyy", "d MMM", "d MMM yyyy"),
    "nl": ("EEEE d MMMM", "EEEE d MMMM yyyy", "d MMM", "d MMM yyyy"),
    "pl": ("EEEE, d MMMM", "EEEE, d MMMM yyyy", "d MMM", "d MMM yyyy"),
    "cs": ("EEEE d. MMMM", "EEEE d. MMMM yyyy", "d. MMM", "d. MMM yyyy"),
    "hu": ("MMMM d., EEEE", "yyyy. MMMM d., EEEE", "MMM d.", "yyyy. MMM d."),
    "ru": ("EEEE, d MMMM", "EEEE, d MMMM yyyy", "d MMM", "d MMM yyyy"),
    "tr": ("d MMMM EEEE", "d MMMM yyyy EEEE", "d MMM", "d MMM yyyy"),
}

FOLDERS = {"en": "values", "es": "values-es", "fr": "values-fr"}


def aesc(s):
    # Android: escape apostrofer och citattecken, samt XML-tecken
    return escape(s).replace("'", "\\'").replace('"', '\\"')


def main(res):
    for code, folder in FOLDERS.items():
        lang = "nb" if code == "no" else code
        d = T[lang]
        missing = [k for k in KEYS + PLURALS if k not in d]
        assert not missing, (lang, missing)
        lines = ['<?xml version="1.0" encoding="utf-8"?>', "<resources>"]
        for k in KEYS:
            lines.append(f'    <string name="{k}">{aesc(d[k])}</string>')
        for k, v in zip(["fmt_day", "fmt_day_year", "fmt_short", "fmt_short_year"], FMTS[lang]):
            lines.append(f'    <string name="{k}">{aesc(v)}</string>')
        for k in PLURALS:
            forms = d[k]
            qs = ["one", "other"] if len(forms) == 2 else ["one", "few", "many", "other"]
            assert len(forms) == len(qs), (lang, k)
            lines.append(f'    <plurals name="{k}">')
            lines += [f'        <item quantity="{q}">{aesc(f)}</item>' for q, f in zip(qs, forms)]
            lines.append("    </plurals>")
        lines.append("</resources>")
        os.makedirs(os.path.join(res, folder), exist_ok=True)
        open(os.path.join(res, folder, "strings.xml"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("ok", len(FOLDERS), "mappar")


if __name__ == "__main__":
    main(sys.argv[1])
