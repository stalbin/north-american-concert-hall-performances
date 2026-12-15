# Texter för flikarna, kartan, Nära mig, sparade föreställningar, påminnelser och widgeten, på appens tre språk (engelska, spanska, franska).
# Skrivs till en egen fil, values*/strings_features.xml, så att handskrivna strängar i strings.xml inte rörs.
# iPhone-appen läser samma filer (ios/gen_ios.py). Skriv inte "gratis"/"free".
# Kör: python3 gen_strings_features.py android/app/src/main/res
import os
import sys
from xml.sax.saxutils import escape

NEAR_KM = 50  # samma som i apparna

KEYS = ["tab_list", "tab_map", "tab_saved", "near_me", "locating", "location_denied", "within_km", "save", "unsave",
        "saved_upcoming", "saved_past", "saved_clear_past", "saved_empty_title", "saved_empty_text", "saved_help",
        "reminder", "reminder_off", "reminder_evening", "reminder_two_hours", "reminder_both", "reminder_tomorrow",
        "reminder_tomorrow_at", "reminder_starts_at", "reminder_channel", "notifications_off", "remove",
        "map_none", "map_houses", "map_approx", "about_features", "about_osm",
        "widget_next", "widget_saved", "widget_none", "widget_description", "widget_country"]

T = {
"en": ('Concerts',
       'Map',
       'Saved',
       'Near me',
       'Locating …',
       "The app has no access to your location. You can change this in the phone's settings.",
       '%1$s within %2$d km (30 miles)',
       'Save and remind me',
       'Remove from saved',
       'Upcoming',
       'Earlier',
       'Clear',
       'No saved concerts',
       'Save the concerts you want to hear with the star. They are collected here, and you get a reminder before they start.',
       'Tap the star on a concert to save it. The reminder comes as a notification on the phone.',
       'Reminder',
       'No reminder',
       'The evening before (6 pm)',
       'Two hours before',
       'The evening before and two hours before',
       'Tomorrow',
       'Tomorrow at %1$s',
       'Starts at %1$s · %2$s',
       'Reminders',
       'Notifications are turned off for the app. Open settings',
       'Remove',
       'No concerts with a location on the map',
       'Concert halls on the map: %1$d',
       'The location is approximate (the city of %1$s).',
       'Save concerts with the star and you get a reminder before they start. The map shows where the concert halls are, and Near me shows concerts within 50 km (30 miles). Your location is used only on the phone and is not saved or sent anywhere.',
       'Map data: © OpenStreetMap contributors (ODbL)',
       'Next concerts',
       'Saved concerts',
       'No upcoming concerts',
       'The next concerts in a country you choose.',
       'Country'),
"es": ('Conciertos',
       'Mapa',
       'Guardados',
       'Cerca de mí',
       'Buscando ubicación …',
       'La app no tiene acceso a tu ubicación. Puedes cambiarlo en los ajustes del teléfono.',
       '%1$s a menos de %2$d km',
       'Guardar y recordármelo',
       'Quitar de guardados',
       'Próximos',
       'Anteriores',
       'Borrar',
       'No hay conciertos guardados',
       'Guarda con la estrella los conciertos que quieres escuchar. Se reúnen aquí y recibes un recordatorio antes de que empiecen.',
       'Toca la estrella de un concierto para guardarlo. El recordatorio llega como notificación en el teléfono.',
       'Recordatorio',
       'Sin recordatorio',
       'La tarde anterior (18:00)',
       'Dos horas antes',
       'La tarde anterior y dos horas antes',
       'Mañana',
       'Mañana a las %1$s',
       'Empieza a las %1$s · %2$s',
       'Recordatorios',
       'Las notificaciones están desactivadas para la app. Abrir ajustes',
       'Quitar',
       'No hay conciertos con lugar en el mapa',
       'Salas de conciertos en el mapa: %1$d',
       'La ubicación es aproximada (la ciudad de %1$s).',
       'Guarda conciertos con la estrella y recibes un recordatorio antes de que empiecen. El mapa muestra dónde están las salas de conciertos, y Cerca de mí muestra conciertos a menos de 50 km. Tu ubicación solo se usa en el teléfono y no se guarda ni se envía.',
       'Datos del mapa: © colaboradores de OpenStreetMap (ODbL)',
       'Próximos conciertos',
       'Conciertos guardados',
       'No hay próximos conciertos',
       'Los próximos conciertos en el país que elijas.',
       'País'),
"fr": ('Concerts',
       'Carte',
       'Enregistrés',
       'Près de moi',
       'Localisation …',
       "L'application n'a pas accès à votre position. Vous pouvez le modifier dans les réglages du téléphone.",
       '%1$s dans un rayon de %2$d km',
       'Enregistrer et me le rappeler',
       'Retirer des enregistrés',
       'À venir',
       'Passés',
       'Effacer',
       'Aucun concert enregistré',
       "Enregistrez avec l'étoile les concerts que vous voulez entendre. Ils sont réunis ici, et vous recevez un rappel avant qu'ils commencent.",
       "Touchez l'étoile d'un concert pour l'enregistrer. Le rappel arrive sous forme de notification sur le téléphone.",
       'Rappel',
       'Aucun rappel',
       'La veille au soir (18 h)',
       'Deux heures avant',
       'La veille au soir et deux heures avant',
       'Demain',
       'Demain à %1$s',
       'Commence à %1$s · %2$s',
       'Rappels',
       "Les notifications sont désactivées pour l'application. Ouvrir les réglages",
       'Retirer',
       'Aucun concert localisé sur la carte',
       'Salles de concert sur la carte : %1$d',
       "L'emplacement est approximatif (la ville de %1$s).",
       "Enregistrez des concerts avec l'étoile et vous recevez un rappel avant qu'ils commencent. La carte montre où se trouvent les salles de concert, et Près de moi affiche les concerts dans un rayon de 50 km. Votre position n'est utilisée que sur le téléphone ; elle n'est ni enregistrée ni envoyée.",
       "Données cartographiques : © contributeurs d'OpenStreetMap (ODbL)",
       'Prochains concerts',
       'Concerts enregistrés',
       'Aucun concert à venir',
       'Les prochains concerts dans le pays de votre choix.',
       'Pays'),
}

FOLDERS = {"en": "values", "es": "values-es", "fr": "values-fr"}

for _l, _v in T.items():
    assert len(_v) == len(KEYS), (_l, len(_v))
    _all = " ".join(_v).lower()
    assert not any(w in _all for w in ("gratis", " free", "kostenlos", "ücretsiz", "бесплатн")), _l
    assert f"{NEAR_KM} " in _v[KEYS.index("about_features")], _l


def aesc(s):
    return escape(s).replace("'", "\\'").replace('"', '\\"')


def main(res):
    for code, folder in FOLDERS.items():
        v = T["nb" if code == "no" else code]
        lines = ['<?xml version="1.0" encoding="utf-8"?>',
                 "<!-- Skapad av gen_strings_features.py; ändra där. -->", "<resources>"]
        lines += [f'    <string name="{k}">{aesc(s)}</string>' for k, s in zip(KEYS, v)]
        lines.append("</resources>")
        os.makedirs(os.path.join(res, folder), exist_ok=True)
        with open(os.path.join(res, folder, "strings_features.xml"), "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
    print("ok", len(FOLDERS), "mappar")


if __name__ == "__main__":
    main(sys.argv[1])
