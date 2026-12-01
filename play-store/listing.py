# Butikstexter för Google Play, ett språk per Play-språkkod. Kör: python3 play-store/listing.py
# Skriver play-store/LISTING.md och kontrollerar Plays teckengränser (titel 30, kort 80 – här högst 75 –, full 4000).
# Skriv inte "gratis"/"free": appen har en provperiod och ett engångsköp.
# Sökningen gäller konsertens titel, konserthuset och orten (inte verk eller medverkande) – lova inte mer än så.
import os
import re

TITLE = "North American Concert Halls"

L = {
"en-US": ('English (United States)',
 "Concerts at North America's concert halls, jazz clubs and festivals.",
 """See what is playing at the concert halls, orchestras, jazz clubs and music festivals of the United States, Canada and Mexico – all in one place, from today onward.

North American Concert Halls gathers the calendars of concert halls and festivals across the continent, from Carnegie Hall, the New York Philharmonic and Jazz at Lincoln Center to the Boston Symphony, LA Phil, the Philadelphia and Cleveland Orchestras, the Toronto Symphony and the Orchestre symphonique de Montréal. The list is updated every day from the concert halls' own websites.

• Choose a city – type Montreal or Montréal, NYC or New York, the app understands them all
• Pick a start date and see what is on from then on
• Filter by concert hall, grouped by country, and by genre: orchestral, chamber music, recital, choral & vocal, opera in concert, jazz and family concerts
• Search by concert title, concert hall or city
• Tap a concert to read more on the concert hall's own page, or go straight to the ticket shop
• Add a concert to your calendar with one tap
• Times are always the hall's local time, marked with the time zone (ET, CT, MT, PT)
• Sold-out and canceled concerts are marked when the concert hall publishes it
• Works offline with the most recently downloaded list
• Available in English, Spanish and French

The app covers classical music and jazz at a selection of larger concert halls and festivals, not every stage in North America, and some concert halls' calendars cannot be read automatically. Always check the time and venue with the concert hall before buying tickets.

No advertising, no accounts and no tracking."""),
"es-419": ('Español (Latinoamérica)',
 "Conciertos en salas, clubes de jazz y festivales de América del Norte.",
 """Mira qué se presenta en las salas de conciertos, orquestas, clubes de jazz y festivales de música de Estados Unidos, Canadá y México, todo en un solo lugar, a partir de hoy.

North American Concert Halls reúne la programación de salas de conciertos y festivales de todo el continente, desde Carnegie Hall, la Filarmónica de Nueva York y Jazz at Lincoln Center hasta la Sinfónica de Boston, la LA Phil, las orquestas de Filadelfia y Cleveland, la Sinfónica de Toronto y la Orchestre symphonique de Montréal. La lista se actualiza todos los días a partir de las páginas web de las propias salas.

• Elige una ciudad: escribe Ciudad de México, Mexico City o CDMX, la app las entiende todas
• Elige una fecha de inicio y mira qué hay a partir de ese día
• Filtra por sala, agrupadas por país, y por género: orquesta, música de cámara, recital, coro y voz, ópera en versión de concierto, jazz y conciertos familiares
• Busca por título del concierto, sala o ciudad
• Toca un concierto para leer más en la página de la sala o ir directo a la compra de boletos
• Agrega un concierto a tu calendario con un toque
• Los horarios siempre son la hora local de la sala, con la zona horaria (ET, CT, MT, PT)
• Los conciertos agotados y cancelados se marcan cuando la sala lo publica
• Funciona sin conexión con la última lista descargada
• Disponible en inglés, español y francés

La app incluye música clásica y jazz en una selección de grandes salas de conciertos y festivales, no todos los escenarios de América del Norte, y algunos calendarios no se pueden leer automáticamente. Confirma siempre la hora y el lugar con la sala antes de comprar boletos.

Sin anuncios, sin cuentas y sin rastreo."""),
"fr-CA": ('Français (Canada)',
 "Concerts des salles, clubs de jazz et festivals d'Amérique du Nord.",
 """Découvrez ce qui est à l'affiche dans les salles de concert, chez les orchestres, dans les clubs de jazz et les festivals de musique des États-Unis, du Canada et du Mexique – au même endroit, à partir d'aujourd'hui.

North American Concert Halls rassemble la programmation des salles de concert et des festivals de tout le continent, du Carnegie Hall, de l'Orchestre philharmonique de New York et de Jazz at Lincoln Center à l'Orchestre symphonique de Boston, au LA Phil, aux orchestres de Philadelphie et de Cleveland, à l'Orchestre symphonique de Toronto et à l'Orchestre symphonique de Montréal. La liste est mise à jour chaque jour à partir des sites Web des salles.

• Choisissez une ville : tapez Montréal ou Montreal, NYC ou New York, l'appli les comprend toutes
• Choisissez une date de début et voyez ce qui est à l'affiche à partir de ce jour
• Filtrez par salle, regroupées par pays, et par genre : orchestre, musique de chambre, récital, chœur et voix, opéra en version de concert, jazz et concerts famille
• Recherchez par titre du concert, salle ou ville
• Touchez un concert pour en savoir plus sur le site de la salle ou aller directement à la billetterie
• Ajoutez un concert à votre calendrier d'un seul toucher
• Les heures sont toujours celles de la salle, avec le fuseau horaire (ET, CT, MT, PT)
• Les concerts complets et annulés sont indiqués lorsque la salle le publie
• Fonctionne hors ligne avec la dernière liste téléchargée
• Offerte en anglais, en espagnol et en français

L'appli couvre la musique classique et le jazz dans une sélection de grandes salles de concert et de festivals, pas toutes les scènes d'Amérique du Nord, et le calendrier de certaines salles ne peut pas être lu automatiquement. Vérifiez toujours l'heure et le lieu auprès de la salle avant d'acheter des billets.

Aucune publicité, aucun compte, aucun suivi."""),
}

TRIAL = {
 "en-US": "Try the app for two weeks. After that it is unlocked for good with a one-time purchase in Google Play; without a purchase it stops working two weeks after the trial period ends.",
 "es-419": "Prueba la app durante dos semanas. Después se desbloquea para siempre con una compra única en Google Play; sin compra, deja de funcionar dos semanas después de que termina el periodo de prueba.",
 "fr-CA": "Essayez l'appli pendant deux semaines. Elle se débloque ensuite pour de bon avec un achat unique dans Google Play; sans achat, elle cesse de fonctionner deux semaines après la fin de la période d'essai.",
}

# Kort beskrivning: Plays gräns är 80 tecken, men 75 används som säkerhetsmarginal.
LIMITS = {"title": 30, "short": 75, "full": 4000}


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    problems = []
    out = ["# Google Play – butikstexter för North American Concert Halls", "",
           "Klistra in under *Play Console → Väx → Butiksnärvaro → Huvudbutiksinfo*. Engelska (en-US) är standardspråk;",
           "övriga läggs till under *Hantera översättningar → Lägg till egna översättningar*. Genereras av `listing.py`,",
           "som också kontrollerar Plays teckengränser (titel 30, kort beskrivning 80 – här högst 75 –, fullständig beskrivning 4 000).", "",
           "Integritetspolicyns adress: https://github.com/Stalbin/north-american-concert-hall-performances/blob/main/PRIVACY.md", "",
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
        for text in (TITLE, short, full):
            if re.search(r"\b(free|gratis|gratuit\w*)\b", text, re.I):
                problems.append(f"{code}: ordet free/gratis/gratuit får inte användas")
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
