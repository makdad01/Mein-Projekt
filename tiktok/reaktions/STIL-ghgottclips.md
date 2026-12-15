# Schnittstil nach @ghgottclips (Standard für alle Edits ab 14.12.2026)

Analysiert: die 3 neuesten Videos (Papaplatte-Minecraft „Top 5“, Papaplatte „Kein Vegetarier mehr?“, Herr Neff „Notenwürfeln“), 64–90 s.

## Was sie machen
1. **Vollbild 9:16** statt Box mit Rand – das Video füllt den ganzen Screen. Bei Gaming: Facecam oben, Spiel unten, dazwischen lila Balken.
2. **Kein großer Titel** – stattdessen kleine **Titel-Pille oben links**: lila Tag (Streamer/Thema) + weiße Box mit Icon + kurzem Titel („🥦 Kein Vegetarier mehr?“). Bei Rankings: „#5 Nur ein Schlag“ im lila Balken.
3. **Untertitel Wort-für-Wort**: 2–3 Wörter pro Einblendung, groß, fett, **normale Groß-/Kleinschreibung**, Mitte unteres Drittel, 1 Schlüsselwort **gelb**, ab und zu **türkis**. Kleines Sprecher-Icon davor, wenn mehrere reden.
4. **Sticker an Schlüsselwörtern** – alle 2–4 Sekunden ein kleines Icon/Emoji, das zum gesagten Wort passt (Würfel bei „würfeln“, Knochen bei „Hundefutter“, ❌ bei „nicht“, Schweißtropfen, „?!“, Musiknoten, „BONK!“/„KLING“-Comic-Bursts, „HA HA HA“).
5. **Bild-Requisiten** zum Gesagten: Zeugnis mit Note 6, Antrag-Stempel „IN ARBEIT“, Menükarte die sich füllt, Polaroid „Barcelona, 2025“, Fortschrittsbalken („Lehrerjahr 6/15 → 15/15 PROFI-MODUS“), rote Stempel („AUFGEFLOGEN“, „LEIDER JA“).
6. **Archiv-Rückblenden** als Beweis: alter Clip mit Pille „◀◀ JAN. 2024“ / „◀◀ BARCELONA · APR. 2025“.
7. **Chat-Nachricht einblenden**, wenn der Streamer eine Chat-Nachricht vorliest (Twitch-Name: Text).
8. Schnelle Jump-Cuts, Kamera immer auf dem Sprecher, kleine Zooms bei Reaktionen.
9. Dezentes Wasserzeichen unter den Untertiteln.

## Umsetzung in make_short.py
- `"fg_y": 0, "fg_h": 1920` + `src_crop` passend → Vollbild.
- `"subs_chunk": 3, "subs_case": true` → Wort-für-Wort-Untertitel (gelb/türkis automatisch).
- Karte `pill`: `[von, bis, "pill", "Tag", "Titel", y, "Emoji", x]`.
- Karte `sticker`: `[von, bis, "sticker", "🤢" oder "WAS?!", "150", y, "CHAT", x_mitte]` (Pop-Sound automatisch).
- Weiter wie gehabt: `grade`, Original-Sounds, Safe-Zone, Kärtchen (rule, calc, scan, timer, slot …) als Requisiten.

## Story-Edits aus mehreren Mini-Clips (Maki 15.12.2026 – NEUER STANDARD)
Analysiert: ghgottclips „Rewi will nur Ausreden…“ (84 s, ARK) und „Papaplatte + Rewi – 2 Minuten allein“ (77 s).
Maki: „Nicht nur 30 Sekunden, sondern immer so kleine Clips, die miteinander verbunden sind und Sinn ergeben.“

1. **Eine Geschichte statt ein Clip**: 15–25 Mini-Schnipsel à 2–6 s aus einem längeren Zeitraum (oft 30–60 Min. Stream) zu EINEM roten Faden. Länge **75–90 s** (immer ≥ 61 s).
2. **Aufbau**: Auslöser (Problem) → Eskalation → Wendepunkt → Pointe. Beispiel Rewi: keiner antwortet → Hai frisst ihn → „Fullmute 2 Stunden“ → Support-Knopf → „35 MIN. SPÄTER“ → bastelt sich einen „Emotionaler-Support“-Knopf → „Ich bin es schon gewöhnt.“
3. **Cold Open**: Das Video startet mit der stärksten Zeile vom Ende (Rasierer-Satz) – dann chronologisch, und dieselbe Zeile kommt als Pointe wieder.
4. **Zeitsprung-Karten** zwischen Abschnitten: Vollbild „35 MIN. SPÄTER“ (lila Hintergrund, Herz-Icon), ca. 1,5 s.
5. **Mehrere Perspektiven**: Wenn ein anderer Streamer reagiert/reinruft, kurz auf DEREN Cam schneiden (Rumathra bei „Wieland Welte!“) – Clips anderer Streamer vom selben Moment nutzen.
6. **Requisiten, die mitlaufen**: Fullmute-Timer zählt runter (02:00:00 → 01:59:51), Zähler-Badge „Melkmaschine +1/+2“, Stream-Deck-Foto, Kreis-Zoom auf Gesichter im Hintergrund, „STUMM“-Tag.
7. **Titel-Pille** mit Story-Titel: „REWI WILL NUR AUSREDEN…“, „PAPAPLATTE + REWI · 2 MINUTEN ALLEIN“.
8. **Quelle**: viele Twitch-Clips verschiedener Clipper + verschiedener Streamer aus demselben Zeitfenster (Helix `clips?started_at=…`), am besten VOD (braucht Netzwerk-Freigabe für Twitch-VODs).
