package se.operaappen.app.ui

/**
 * Ortnamn på appens språk (engelska, spanska, franska). Datafilen använder ortens eget namn
 * (Montréal, Québec, Ciudad de México); här finns namnen på de språk där de skiljer sig.
 * Alla namnformer används också i ortssökningen, så att "Mexico City" och "Ciudad de México" hittar samma stad.
 */
private val RAW = listOf(
    // USA
    "New York|es=Nueva York", "Philadelphia|es=Filadelfia|fr=Philadelphie", "Washington", "Boston",
    "Pittsburgh", "Cincinnati", "Detroit", "Atlanta", "Miami", "West Palm Beach", "Sarasota", "Norfolk",
    "Cooperstown", "Charleston", "Chicago", "Minneapolis", "St. Louis|fr=Saint-Louis|es=San Luis",
    "Kansas City", "Indianola", "Houston", "Dallas", "Austin", "Denver", "Central City", "Santa Fe",
    "Salt Lake City", "Phoenix", "Tucson", "Los Angeles", "San Diego", "San Francisco", "San José|en=San Jose",
    "Seattle", "Portland",
    // Kanada
    "Toronto", "Montréal|en=Montreal|es=Montreal", "Québec|en=Quebec City|es=Quebec",
    "Winnipeg", "Calgary", "Edmonton", "Vancouver", "Victoria",
    // Mexiko
    "Ciudad de México|en=Mexico City|fr=Mexico",
)

private class City(val canonical: String, val names: Map<String, String>) {
    val variants: Set<String> = (names.values + canonical).map { it.foldAccents() }.toSet()
}

private val CITIES: List<City> by lazy {
    RAW.map { line ->
        val parts = line.split("|")
        City(parts[0], parts.drop(1).associate { p -> p.substringBefore("=") to p.substringAfter("=") })
    }
}

private val BY_VARIANT: Map<String, City> by lazy {
    buildMap { CITIES.forEach { c -> c.variants.forEach { v -> putIfAbsent(v, c) } } }
}

private fun langKey(lang: String) = when (lang) {
    "nb", "nn", "no" -> "no"
    else -> lang
}

/** Ortens namn på appens språk, t.ex. "Göteborg" → "Gothenburg" på engelska. Okända orter visas som de är. */
fun cityLabel(raw: String, lang: String): String {
    if (raw.isBlank()) return raw
    val c = BY_VARIANT[raw.foldAccents()] ?: return raw
    return c.names[langKey(lang)] ?: c.canonical
}

/** Alla namnformer för orten (gemener utan accenter), för sökningen. Tom lista om orten är okänd. */
fun cityVariants(name: String): Set<String> {
    val t = name.foldAccents()
    BY_VARIANT[t]?.let { return it.variants }
    if (t.length < 3) return emptySet()
    return CITIES.firstOrNull { c -> c.variants.any { it.startsWith(t) } }?.variants ?: emptySet()
}
