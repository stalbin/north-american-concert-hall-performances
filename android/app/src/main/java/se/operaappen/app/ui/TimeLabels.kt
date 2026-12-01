package se.operaappen.app.ui

import java.time.LocalTime
import java.time.format.DateTimeFormatter
import java.util.Locale

/**
 * Nordamerikanska tidszonskoder som skrivs efter klockslaget, som på husens egna sidor och biljettsajter:
 * ET, CT, MT, PT. De växlar inte mellan sommar- och vintertid (till skillnad från EST/EDT).
 * Arizona och Mexiko har inte sommartid och skrivs därför MST respektive CST.
 */
private val ZONE_CODES = mapOf(
    "America/New_York" to "ET", "America/Detroit" to "ET", "America/Toronto" to "ET", "America/Montreal" to "ET",
    "America/Indiana/Indianapolis" to "ET", "America/Kentucky/Louisville" to "ET", "America/Halifax" to "AT",
    "America/Chicago" to "CT", "America/Winnipeg" to "CT",
    "America/Denver" to "MT", "America/Edmonton" to "MT", "America/Boise" to "MT",
    "America/Phoenix" to "MST",
    "America/Los_Angeles" to "PT", "America/Vancouver" to "PT",
    "America/Mexico_City" to "CST", "America/Monterrey" to "CST", "America/Merida" to "CST",
    "America/Anchorage" to "AKT", "Pacific/Honolulu" to "HST",
)

/** Tidszonskoden för ett hus, t.ex. "PT" för America/Los_Angeles. Tom sträng om zonen är okänd. */
fun zoneCode(tz: String): String = ZONE_CODES[tz].orEmpty()

private val H12 = DateTimeFormatter.ofPattern("h:mm a", Locale.US)

/**
 * Klockslaget som telefonen vill ha det: "7:30 PM" om telefonen använder 12-timmarsklocka (vanligt i USA,
 * engelska Kanada och Mexiko), annars "19:30" (t.ex. i Québec och Europa). Datafilen har alltid "HH:MM".
 */
fun formatTime(hhmm: String, use24h: Boolean): String {
    if (use24h) return hhmm
    val t = runCatching { LocalTime.parse(hhmm) }.getOrNull() ?: return hhmm
    return t.format(H12)
}
