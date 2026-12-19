# Stendor IPTV

Κατάλογοι για τις εφαρμογές **Stendor IPTV** (ελληνικό) και **Stendor IPTV RU** (ρωσικό περιεχόμενο, μενού στα αγγλικά). Ενημερώνονται αυτόματα από το GitHub Actions.

| Αρχείο | Τι είναι | Ενημέρωση |
|---|---|---|
| `live.m3u` | Live κανάλια: Ελλάδα, Ρωσία (iptv-org) + `extra.m3u` | κάθε 6 ώρες |
| `catalog/index.json` | Λίστα καναλιών με σειρές | κάθε μέρα |
| `catalog/<κανάλι>.json` | Εκπομπές & επεισόδια ανά κανάλι (`lang` gr = ελληνικό, ru = RU) | κάθε μέρα |
| `catalog/radio.m3u`, `catalog/radio_ru.m3u` | Ραδιόφωνο Ελλάδας / Ρωσίας (radio-browser, ελεγμένοι σταθμοί) | κάθε μέρα |
| `catalog/ru_*.json` | Ρωσικά: επίσημα κανάλια Rutube (Mosfilm, Lenfilm, Star Media, Kultura, Soyuzmultfilm, Channel One, Russia 1, NTV, Moscow 24 κ.ά.) και YouTube (`youtube_ru.txt`) | κάθε μέρα |

- Δικά σου κανάλια: πρόσθεσέ τα στο `extra.m3u`.
- Χειροκίνητη ενημέρωση: tab **Actions** → διάλεξε workflow → **Run workflow**.
- Αν μια πηγή χαλάσει, κρατιέται αυτόματα η τελευταία καλή έκδοση.
- Νέα κανάλια σειρών: `scripts/build.py` → λίστα `CHANNELS`. Ρωσικά κανάλια Rutube: λίστα `RUTUBE_GROUPS`.

Όλο το περιεχόμενο προέρχεται από τις επίσημες, δωρεάν πηγές των καναλιών. Το repository δεν αποθηκεύει βίντεο, μόνο διευθύνσεις.
