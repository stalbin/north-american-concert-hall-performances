# Butikstexter för Google Play, ett språk per Play-språkkod. Kör: python3 play-store/listing.py
# Skriver play-store/LISTING.md och kontrollerar Plays teckengränser (titel 30, kort 80, full 4000).
import os

# Plays titel får vara högst 30 tecken; appens fullständiga namn "North American Opera Performances" har 33.
TITLE = "N. American Opera Performances"

L = {
"en-US": ("English (United States)",
 "Opera, ballet and concerts at North America's opera houses – in one list.",
 """Find out what is on at the opera houses and opera festivals of the United States, Canada and Mexico – all in one place, from today onwards.

North American Opera Performances gathers the programs of more than 40 opera companies and festivals, from Houston, Chicago and San Francisco to Toronto, Montréal, Vancouver, Santa Fe and Cooperstown. The list is updated every day from the opera companies' own websites and box offices.

• Choose a city – type Montreal or Montréal, Mexico City or Ciudad de México, the app understands both
• Pick a start date and see what is playing from then on
• Filter by opera company and by genre: opera, operetta, ballet and dance, musical, concert, family
• Search for a work or an opera company
• Tap a performance to read more on the opera company's own page, or go straight to the box office
• Dates and curtain times are always shown in the opera house's local time, wherever you are
• Sold-out and cancelled performances and venues are shown when the opera company publishes them
• Works offline with the most recently downloaded list
• Available in English, Spanish and French

The app covers the larger opera companies and festivals, not every stage in North America, and some opera companies' calendars cannot be read automatically. Always check the time and venue with the opera company before buying tickets.

No advertising, no accounts and no tracking."""),
"es-419": ("Español (Latinoamérica)",
 "Ópera, ballet y conciertos en los teatros de Norteamérica, en una sola lista.",
 """Descubre qué se presenta en los teatros y festivales de ópera de Estados Unidos, Canadá y México, todo en un solo lugar, a partir de hoy.

North American Opera Performances reúne la programación de más de 40 compañías y festivales de ópera, de Houston, Chicago y San Francisco a Toronto, Montreal, Vancouver, Santa Fe y Cooperstown. La lista se actualiza cada día desde los sitios web y las taquillas de las propias compañías.

• Elige una ciudad: escribe Ciudad de México o Mexico City, Montreal o Montréal; la app entiende ambas
• Elige una fecha de inicio y mira qué hay en cartelera a partir de ese día
• Filtra por compañía y por género: ópera, opereta, ballet y danza, musical, concierto, familiar
• Busca una obra o una compañía de ópera
• Toca una función para saber más en la página de la compañía o ir directamente a la taquilla
• Las fechas y horas se muestran siempre en la hora local del teatro, estés donde estés
• Se indican las funciones agotadas y canceladas y los recintos cuando la compañía los publica
• Funciona sin conexión con la última lista descargada
• Disponible en español, inglés y francés

La app incluye las principales compañías y festivales de ópera, no todos los escenarios de Norteamérica, y los calendarios de algunas compañías no se pueden leer automáticamente. Confirma siempre la hora y el lugar con la compañía antes de comprar boletos.

Sin publicidad, sin cuentas y sin rastreo."""),
"fr-CA": ("Français (Canada)",
 "Opéra, ballet et concerts des maisons d'opéra d'Amérique du Nord, en une liste.",
 """Découvrez ce qui est à l'affiche des maisons d'opéra et des festivals d'opéra des États-Unis, du Canada et du Mexique – réunis en un seul endroit, à partir d'aujourd'hui.

North American Opera Performances rassemble la programmation de plus de 40 compagnies et festivals d'opéra, de Houston, Chicago et San Francisco à Toronto, Montréal, Vancouver, Santa Fe et Cooperstown. La liste est mise à jour chaque jour à partir des sites web et des billetteries des compagnies elles-mêmes.

• Choisissez une ville : tapez Montréal ou Montreal, Mexico ou Ciudad de México, l'application comprend les deux
• Choisissez une date de début et voyez ce qui est présenté à partir de ce jour
• Filtrez par compagnie et par genre : opéra, opérette, ballet et danse, comédie musicale, concert, famille
• Cherchez une œuvre ou une compagnie d'opéra
• Touchez une représentation pour en savoir plus sur la page de la compagnie, ou allez directement à la billetterie
• Les dates et heures sont toujours celles de l'heure locale de la salle, où que vous soyez
• Les représentations complètes et annulées et les salles sont indiquées lorsque la compagnie les publie
• Fonctionne hors ligne avec la dernière liste téléchargée
• Offerte en français, en anglais et en espagnol

L'application couvre les principales compagnies et festivals d'opéra, pas toutes les scènes d'Amérique du Nord, et les calendriers de certaines compagnies ne peuvent pas être lus automatiquement. Vérifiez toujours l'heure et le lieu auprès de la compagnie avant d'acheter des billets.

Aucune publicité, aucun compte, aucun pistage."""),
}

# Villkoren (Google kräver att de framgår): två veckors provperiod, sedan ett engångsköp i Google Play.
TRIAL = {
 "en-GB": "Try the app for two weeks. After that it is unlocked for good with a one-time purchase in Google Play; without a purchase it stops working two weeks after the trial period ends.",
 "sv-SE": "Prova appen i två veckor. Sedan låses den upp för alltid med ett engångsköp i Google Play; utan köp slutar den fungera två veckor efter att provperioden tagit slut.",
 "da-DK": "Prøv appen i to uger. Derefter låses den op for altid med et engangskøb i Google Play; uden køb holder den op med at virke to uger efter, at prøveperioden er slut.",
 "no-NO": "Prøv appen i to uker. Deretter låses den opp for godt med et engangskjøp i Google Play; uten kjøp slutter den å virke to uker etter at prøveperioden er over.",
 "fi-FI": "Kokeile sovellusta kaksi viikkoa. Sen jälkeen se avataan pysyvästi kertaostolla Google Playssa; ilman ostoa se lakkaa toimimasta kaksi viikkoa kokeilujakson päättymisen jälkeen.",
 "is-IS": "Prófaðu appið í tvær vikur. Eftir það er það opnað til frambúðar með stakri greiðslu í Google Play; án kaupa hættir það að virka tveimur vikum eftir að prufutímanum lýkur.",
 "de-DE": "Teste die App zwei Wochen lang. Danach wird sie mit einem einmaligen Kauf in Google Play dauerhaft freigeschaltet; ohne Kauf funktioniert sie zwei Wochen nach Ende des Testzeitraums nicht mehr.",
 "fr-FR": "Essayez l'application pendant deux semaines. Elle se débloque ensuite pour de bon avec un achat unique dans Google Play ; sans achat, elle cesse de fonctionner deux semaines après la fin de la période d'essai.",
 "it-IT": "Prova l'app per due settimane. Poi si sblocca per sempre con un acquisto unico su Google Play; senza acquisto smette di funzionare due settimane dopo la fine del periodo di prova.",
 "es-ES": "Prueba la app durante dos semanas. Después se desbloquea para siempre con una compra única en Google Play; sin compra, deja de funcionar dos semanas después de que termine el periodo de prueba.",
 "pt-PT": "Experimente a app durante duas semanas. Depois é desbloqueada para sempre com uma compra única no Google Play; sem compra, deixa de funcionar duas semanas após o fim do período de teste.",
 "nl-NL": "Probeer de app twee weken. Daarna ontgrendel je hem voorgoed met een eenmalige aankoop in Google Play; zonder aankoop werkt hij twee weken na het einde van de proefperiode niet meer.",
 "pl-PL": "Wypróbuj aplikację przez dwa tygodnie. Potem odblokujesz ją na stałe jednorazowym zakupem w Google Play; bez zakupu przestanie działać dwa tygodnie po zakończeniu okresu próbnego.",
 "cs-CZ": "Vyzkoušejte aplikaci dva týdny. Poté ji natrvalo odemknete jednorázovým nákupem v Google Play; bez nákupu přestane fungovat dva týdny po skončení zkušebního období.",
 "hu-HU": "Próbáld ki az alkalmazást két hétig. Utána egyszeri vásárlással véglegesen feloldható a Google Playen; vásárlás nélkül a próbaidőszak vége után két héttel leáll.",
 "ru-RU": "Попробуйте приложение в течение двух недель. После этого оно разблокируется навсегда разовой покупкой в Google Play; без покупки оно перестанет работать через две недели после окончания пробного периода.",
 "tr-TR": "Uygulamayı iki hafta deneyin. Ardından Google Play'de tek seferlik bir satın alma ile kalıcı olarak kilidi açılır; satın alınmazsa deneme süresinin bitiminden iki hafta sonra çalışmayı durdurur.",
 "en-US": "Try the app for two weeks. After that it is unlocked for good with a one-time purchase in Google Play; without a purchase it stops working two weeks after the trial period ends.",
 "es-419": "Prueba la app durante dos semanas. Después se desbloquea para siempre con una compra única en Google Play; sin compra, deja de funcionar dos semanas después de que termine el periodo de prueba.",
 "fr-CA": "Essayez l'application pendant deux semaines. Elle se débloque ensuite pour de bon avec un achat unique dans Google Play ; sans achat, elle cesse de fonctionner deux semaines après la fin de la période d'essai.",
}

LIMITS = {"title": 30, "short": 80, "full": 4000}


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    problems = []
    out = ["# Google Play – butikstexter för North American Opera Performances", "",
           "Klistra in under *Play Console → Väx → Butiksnärvaro → Huvudbutiksinfo*. Engelska (en-US) är standardspråk;",
           "övriga läggs till under *Hantera översättningar → Lägg till egna översättningar*. Genereras av `listing.py`,",
           "som också kontrollerar Plays teckengränser (titel 30, kort beskrivning 80, fullständig beskrivning 4 000).", "",
           "Appens namn \"North American Opera Performances\" har 33 tecken, så Play-titeln är förkortad till",
           f"\"{TITLE}\" ({len(TITLE)} tecken). Under ikonen på telefonen står \"NA Opera\".", "",
           "Integritetspolicyns adress: https://github.com/Stalbin/north-american-opera-performances/blob/main/PRIVACY.md", "",
           "Grafik: `icon-512.png` (appikon 512×512) och `feature-1024x500.png` (funktionsbild 1024×500) i den här mappen,",
           "gjorda av `gen_icon/play_graphics.py`. Skärmbilder från telefonen (minst 2) laddar du upp själv.", "",
           "## Datasäkerhet (Play Console → Policy → Appinnehåll → Datasäkerhet)", "",
           "- Samlar eller delar appen användardata? **Nej.** Appen hämtar bara en offentlig datafil och sparar filterval lokalt.",
           "- Krypteras data under överföring? **Ja** (https till raw.githubusercontent.com).",
           "- Kan användare begära att data raderas? Ingen data samlas in; lokala inställningar raderas när appen avinstalleras.",
           "- Annonser: **Nej**. Målgrupp: alla åldrar, men appen riktar sig inte särskilt till barn.",
           "- Appåtkomst: alla funktioner är tillgängliga utan inloggning.",
           "- Köp i appen: ett engångsköp (produkt-id `unlock_app`) efter två veckors provperiod; betalningen sköts av Google Play.", ""]
    for code, (lang, short, full) in L.items():
        full = full.rstrip() + "\n\n" + TRIAL[code]
        for key, text in (("title", TITLE), ("short", short), ("full", full)):
            if len(text) > LIMITS[key]:
                problems.append(f"{code} {key}: {len(text)} > {LIMITS[key]}")
        out += [f"## {lang} ({code})", "", f"**Appnamn** ({len(TITLE)} tecken)", "", "```", TITLE, "```", "",
                f"**Kort beskrivning** ({len(short)} tecken)", "", "```", short, "```", "",
                f"**Fullständig beskrivning** ({len(full)} tecken)", "", "```", full, "```", ""]
    open(os.path.join(here, "LISTING.md"), "w", encoding="utf-8").write("\n".join(out))
    print(f"{len(L)} språk skrivna till play-store/LISTING.md")
    if problems:
        print("FÖR LÅNGT:", *problems, sep="\n  ")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
