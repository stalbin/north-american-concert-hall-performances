# Google Play – butikstexter för North American Concert Halls

Klistra in under *Play Console → Väx → Butiksnärvaro → Huvudbutiksinfo*. Engelska (en-US) är standardspråk;
övriga läggs till under *Hantera översättningar → Lägg till egna översättningar*. Genereras av `listing.py`,
som också kontrollerar Plays teckengränser (titel 30, kort beskrivning 80 – här högst 75 –, fullständig beskrivning 4 000).

Integritetspolicyns adress: https://github.com/Stalbin/north-american-concert-hall-performances/blob/main/PRIVACY.md

Grafik: `icon-512.png` (appikon 512×512) och `feature-1024x500.png` (funktionsbild 1024×500) i den här mappen,
gjorda av `gen_icon/play_graphics.py`. Skärmbilder från telefonen (minst 2) laddar du upp själv.

## Datasäkerhet (Play Console → Policy → Appinnehåll → Datasäkerhet)

- Samlar eller delar appen användardata? **Nej.** Appen hämtar en offentlig datafil och sparar filterval och sparade
  konserter lokalt. Positionen (Nära mig) används bara i telefonen för att räkna avstånd och lämnar den aldrig,
  så den räknas inte som insamlad. Om Play frågar varför appen har positionsbehörighet: "Visa konserter
  inom 50 km (Nära mig). Positionen behandlas bara på enheten och skickas aldrig; widgeten använder den senaste positionen, avrundad till ca 1 km och sparad bara i telefonen."
- Notiser: används bara för påminnelser om konserter som användaren själv har sparat.
- Kartbilderna (Android) hämtas från OpenFreeMap; ingen position skickas, bara vilket kartområde som visas.
- Krypteras data under överföring? **Ja** (https till raw.githubusercontent.com).
- Kan användare begära att data raderas? Ingen data samlas in; lokala inställningar raderas när appen avinstalleras.
- Annonser: **Nej**. Målgrupp: alla åldrar, men appen riktar sig inte särskilt till barn.
- Appåtkomst: alla funktioner är tillgängliga utan inloggning.
- Köp i appen: ett engångsköp (produkt-id `unlock_app`) efter tre dygns provperiod; betalningen sköts av Google Play.

## English (United States) (en-US)

**Appnamn** (28 tecken)

```
North American Concert Halls
```

**Kort beskrivning** (68 tecken)

```
Concerts at North America's concert halls, jazz clubs and festivals.
```

**Fullständig beskrivning** (2078 tecken)

```
See what is playing at the concert halls, orchestras, jazz clubs and music festivals of the United States, Canada and Mexico – all in one place, from today onward.

North American Concert Halls gathers the calendars of concert halls and festivals across the continent, from Carnegie Hall, the New York Philharmonic and Jazz at Lincoln Center to the Boston Symphony, LA Phil, the Philadelphia and Cleveland Orchestras, the Toronto Symphony and the Orchestre symphonique de Montréal. The list is updated every day from the concert halls' own websites.

• Choose a city – type Montreal or Montréal, NYC or New York, the app understands them all
• Pick a start date and see what is on from then on
• Filter by concert hall, grouped by country, and by genre: orchestral, chamber music, recital, choral & vocal, opera in concert, jazz and family concerts
• Search by concert title, concert hall or city
• Tap a concert to read more on the concert hall's own page, or go straight to the ticket shop
• Add a concert to your calendar with one tap
• Map with all the concert halls – tap one to see what is on there
• Near me: concerts within 50 km (30 miles) of where you are; your location stays on the phone
• Save concerts with the star and get a reminder the evening before or two hours before
• Home screen widget with the concerts near you (within 30 miles), or in a country you choose
• Times are always the hall's local time, marked with the time zone (ET, CT, MT, PT)
• Sold-out and canceled concerts are marked when the concert hall publishes it
• Works offline with the most recently downloaded list
• Available in English, Spanish and French

The app covers classical music and jazz at a selection of larger concert halls and festivals, not every stage in North America, and some concert halls' calendars cannot be read automatically. Always check the time and venue with the concert hall before buying tickets.

No advertising, no accounts and no tracking.

Try the app for three days. After that it is unlocked for good with a one-time purchase in Google Play; without a purchase it stops working when the trial period ends.
```

## Español (Latinoamérica) (es-419)

**Appnamn** (28 tecken)

```
North American Concert Halls
```

**Kort beskrivning** (70 tecken)

```
Conciertos en salas, clubes de jazz y festivales de América del Norte.
```

**Fullständig beskrivning** (2196 tecken)

```
Mira qué se presenta en las salas de conciertos, orquestas, clubes de jazz y festivales de música de Estados Unidos, Canadá y México, todo en un solo lugar, a partir de hoy.

North American Concert Halls reúne la programación de salas de conciertos y festivales de todo el continente, desde Carnegie Hall, la Filarmónica de Nueva York y Jazz at Lincoln Center hasta la Sinfónica de Boston, la LA Phil, las orquestas de Filadelfia y Cleveland, la Sinfónica de Toronto y la Orchestre symphonique de Montréal. La lista se actualiza todos los días a partir de las páginas web de las propias salas.

• Elige una ciudad: escribe Ciudad de México, Mexico City o CDMX, la app las entiende todas
• Elige una fecha de inicio y mira qué hay a partir de ese día
• Filtra por sala, agrupadas por país, y por género: orquesta, música de cámara, recital, coro y voz, ópera en versión de concierto, jazz y conciertos familiares
• Busca por título del concierto, sala o ciudad
• Toca un concierto para leer más en la página de la sala o ir directo a la compra de boletos
• Agrega un concierto a tu calendario con un toque
• Mapa con todas las salas de conciertos: toca una para ver qué se programa allí
• Cerca de mí: conciertos a menos de 50 km de donde estás; tu ubicación se queda en el teléfono
• Guarda conciertos con la estrella y recibe un recordatorio la tarde anterior o dos horas antes
• Widget para la pantalla de inicio con los conciertos cerca de ti (a menos de 50 km) o en el país que elijas
• Los horarios siempre son la hora local de la sala, con la zona horaria (ET, CT, MT, PT)
• Los conciertos agotados y cancelados se marcan cuando la sala lo publica
• Funciona sin conexión con la última lista descargada
• Disponible en inglés, español y francés

La app incluye música clásica y jazz en una selección de grandes salas de conciertos y festivales, no todos los escenarios de América del Norte, y algunos calendarios no se pueden leer automáticamente. Confirma siempre la hora y el lugar con la sala antes de comprar boletos.

Sin anuncios, sin cuentas y sin rastreo.

Prueba la app durante tres días. Después se desbloquea para siempre con una compra única en Google Play; sin compra, deja de funcionar cuando termina el periodo de prueba.
```

## Français (Canada) (fr-CA)

**Appnamn** (28 tecken)

```
North American Concert Halls
```

**Kort beskrivning** (67 tecken)

```
Concerts des salles, clubs de jazz et festivals d'Amérique du Nord.
```

**Fullständig beskrivning** (2391 tecken)

```
Découvrez ce qui est à l'affiche dans les salles de concert, chez les orchestres, dans les clubs de jazz et les festivals de musique des États-Unis, du Canada et du Mexique – au même endroit, à partir d'aujourd'hui.

North American Concert Halls rassemble la programmation des salles de concert et des festivals de tout le continent, du Carnegie Hall, de l'Orchestre philharmonique de New York et de Jazz at Lincoln Center à l'Orchestre symphonique de Boston, au LA Phil, aux orchestres de Philadelphie et de Cleveland, à l'Orchestre symphonique de Toronto et à l'Orchestre symphonique de Montréal. La liste est mise à jour chaque jour à partir des sites Web des salles.

• Choisissez une ville : tapez Montréal ou Montreal, NYC ou New York, l'appli les comprend toutes
• Choisissez une date de début et voyez ce qui est à l'affiche à partir de ce jour
• Filtrez par salle, regroupées par pays, et par genre : orchestre, musique de chambre, récital, chœur et voix, opéra en version de concert, jazz et concerts famille
• Recherchez par titre du concert, salle ou ville
• Touchez un concert pour en savoir plus sur le site de la salle ou aller directement à la billetterie
• Ajoutez un concert à votre calendrier d'un seul toucher
• Carte de toutes les salles de concert – touchez-en une pour voir ce qui y est présenté
• Près de moi : les concerts dans un rayon de 50 km; votre position reste sur le téléphone
• Enregistrez des concerts avec l'étoile et recevez un rappel la veille au soir ou deux heures avant
• Widget pour l'écran d'accueil avec les concerts près de vous (à moins de 50 km) ou dans le pays de votre choix
• Les heures sont toujours celles de la salle, avec le fuseau horaire (ET, CT, MT, PT)
• Les concerts complets et annulés sont indiqués lorsque la salle le publie
• Fonctionne hors ligne avec la dernière liste téléchargée
• Offerte en anglais, en espagnol et en français

L'appli couvre la musique classique et le jazz dans une sélection de grandes salles de concert et de festivals, pas toutes les scènes d'Amérique du Nord, et le calendrier de certaines salles ne peut pas être lu automatiquement. Vérifiez toujours l'heure et le lieu auprès de la salle avant d'acheter des billets.

Aucune publicité, aucun compte, aucun suivi.

Essayez l'application pendant trois jours. Elle se débloque ensuite pour de bon avec un achat unique dans Google Play; sans achat, elle cesse de fonctionner à la fin de la période d'essai.
```
