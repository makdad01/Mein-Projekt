---
name: twitch-clips
description: Sucht zu festen Zeiten (0, 2, 8, 12, 18, 20, 22 Uhr) die neuen Twitch-Clips seit dem letzten Lauf von Makis Lieblings-Streamern heraus und wählt die 5 noch nicht empfohlenen mit dem größten Viral-Potenzial für TikTok aus (max. 59 Sekunden). Nutzen, wenn Maki nach Clips, Twitch-Highlights oder Clip-Vorschlägen fragt, beim geplanten Lauf, oder wenn Maki zurückmeldet, welche Clips viral gegangen sind.
---

# Twitch-Clips für TikTok auswählen

Ziel: Zu jeder Lauf-Zeit aus allen Clips **seit dem letzten Lauf** die **Top 5** für Makis TikTok finden – nur Clips, die noch nie empfohlen wurden.
Du lieferst **Links + Begründung**, keine Videodateien. Maki schaut sie an und lädt hoch, was ihm gefällt.

## Streamer-Liste

Gepflegt in `tiktok/clips/streamer.md`. **Hauptstreamer:** jeden Clip durchsehen.

**Andere Streamer (seit 27.11.2026):** Das Skript überfliegt zusätzlich andere deutsche Streamer (`config.json` → `neben`: Extra-Kanäle wie Rewinside plus die Kategorien Just Chatting und GTA V/VI). Von denen kommen nur Clips mit mindestens `min_views` Views (Standard 100) in die Liste, im JSON an `"hauptstreamer": false` erkennbar. Davon nur die **krassesten** anschauen und nur nehmen, wenn sie klar viral-tauglich sind (Score ≥ 80). Alles darunter weglassen. Papaplatte bleibt komplett raus. **Gesperrte Streamer** (`config.json` → `gesperrt`, z. B. BauPenner seit 15.12.2026) filtert das Skript automatisch raus – nie empfehlen.

## Harte Regeln

1. **Länge ≤ 59 Sekunden.** Längere Clips fliegen raus.
2. **Zeitraum:** immer seit dem letzten Lauf (deutsche Zeit):

   | Lauf | Zeitfenster |
   |---|---|
   | 00:00 | 22–24 Uhr |
   | 02:00 | 0–2 Uhr |
   | 08:00 | 2–8 Uhr |
   | 12:00 | 8–12 Uhr |
   | 18:00 | 12–18 Uhr |
   | 20:00 | 18–20 Uhr |
   | 22:00 | 20–22 Uhr |

   Das Skript bestimmt das Fenster automatisch (Zeiten in `config.json` → `laufzeiten`) und schaut 15 min weiter zurück, damit nichts durchrutscht – doppelte fallen durch `empfohlen.txt` raus. So bekommt Maki jeden Clip mit Viral-Potenzial genau einmal.
3. **Keine Wiederholungen:** Clips aus `tiktok/clips/empfohlen.txt` nie nochmal vorschlagen (das Skript filtert sie raus).
4. **Sprache:** Deutsch bevorzugt (alle Streamer der Liste sind deutsch).
5. Keine Clips mit Gewalt, Hass, sexuellen Inhalten oder echten Privatdaten – die bringen Strikes auf TikTok.

## Ablauf

1. Clips abrufen: `python3 .claude/skills/twitch-clips/fetch_clips.py > <scratchpad>/clips.json`
   Gibt alle Clips ≤ 59 s seit dem letzten Lauf als JSON aus, sortiert nach Views pro Stunde.
   Der Twitch-Zugangscode wird automatisch vom Proxy an api.twitch.tv angehängt.
   Bei **Fehler 401**: Code abgelaufen → Maki benachrichtigen, Anleitung in `tiktok/clips/README.md` („Code erneuern“).
2. Filtern: Dauer ≤ 59 s.
3. Jeden Clip mit dem **Viral-Score** bewerten (unten).
4. **Top 5** auswählen – höchstens 2 vom selben Streamer, damit es abwechslungsreich bleibt. Gibt es weniger als 5 brauchbare neue Clips, nur die brauchbaren nehmen und das dazuschreiben.
5. Die URLs der ausgewählten Clips ans Ende von `tiktok/clips/empfohlen.txt` anhängen (eine pro Zeile).
6. Ergebnis als `tiktok/clips/JJJJ-MM-TT-HHMM.md` speichern, nach `main` committen und pushen.

## Viral-Score (0–100)

| Kriterium | Gewicht | Wie messen |
|---|---|---|
| **Views pro Stunde** seit Erstellung | 35 | im Vergleich zu den anderen Clips des Laufs (Rang → Punkte) |
| **Hook in den ersten 3 Sekunden** | 20 | Titel/Inhalt deutet auf sofortige Reaktion hin (Schrei, Rage, Lachflash, Fail, „Ich bin raus“) |
| **Verständlich ohne Kontext** | 15 | Witz funktioniert auch für Leute, die den Stream nicht kennen |
| **Länge** | 10 | 15–40 s ideal, 41–59 s okay, < 10 s schwach |
| **Streamer-Bonus** | 10 | aus `tiktok/clips/learnings.md` – Streamer, deren Clips bei Maki viral gingen |
| **Learnings-Bonus** | 10 | passt zu Mustern, die laut `learnings.md` funktionieren |

Lies **vor jedem Lauf** `tiktok/clips/learnings.md` und wende die Learnings an.

## Grenzen (ehrlich angeben)
- Du kannst die Clips **nicht anschauen**, nur Titel, Länge und Zahlen sehen. Hook und Kontext sind aus dem Titel geschätzt – das im Ergebnis dazuschreiben.
- Twitch zählt Views verzögert, und viele Clips sind erst wenige Stunden alt. Deshalb zählen **Titel, Streamer und wie viele Leute denselben Moment geclippt haben** (mehrere Clips zur gleichen Zeit beim gleichen Streamer = großer Moment) genauso viel wie die Views.
- Clips mit dem Stream-Titel als Clip-Titel (z. B. „[DROPS] …“) sind meist unbenannt und schwer einzuschätzen → nur nehmen, wenn die Zahlen klar herausstechen.

## Alte Inhalte aussortieren (seit 03.12.2026)

Manche Zuschauer schneiden nachträglich Clips aus **alten VODs** – der Clip ist dann neu, der Inhalt aber Tage oder Wochen alt.
- `fetch_clips.py` wirft Clips raus, die erstellt wurden, während der Streamer **nicht live** war (Abgleich mit VODs/aktuellem Stream). Sie stehen im JSON unter `vod_clips_ausgeblendet`.
- Clips mit `"clipper_macht_vod_clips": true` sind verdächtig: Derselbe Clipper hat auch VOD-Clips gemacht. Nur nehmen, wenn das Thema klar zum heutigen Stream passt (gleiches Spiel/Format wie die anderen Clips des Abends, Stream-Titel).
- Allgemein: Passt das Thema nicht zu dem, was der Streamer heute macht → weglassen.

## Antwort an Maki im Chat

Nach jedem Lauf (auch bei Extra-Wünschen) jeden ausgewählten Clip einzeln schicken: kurze Beschreibung, **Link** und darunter ein fertiger **Einblende-Titel fürs TikTok-Video** im Codeblock, damit Maki ihn direkt kopieren kann.
Links, die auf `_` oder `-` enden, schneidet die Chat-App ab → im Chat solche Links immer mit `?filter=clips` am Ende schicken (z. B. `…n8f_?filter=clips`).

## Ausgabeformat

```markdown
# Clips – <Datum, Uhrzeit>

| # | Streamer | Titel | Länge | Views | Score | Link |
|---|---|---|---|---|---|---|
| 1 | … | … | 0:23 | 12.400 | 87 | https://clips.twitch.tv/… |

### 1. <Titel>
- **Warum viral:** <1–2 Sätze>
- **Hook für TikTok:** <Texteinblendung für die ersten 2 Sekunden>
- **Caption:** <Vorschlag>
- **Hashtags:** <4–6>
```

## Lernen aus Makis Feedback

Wenn Maki meldet, welche Clips viral gingen (oder floppten):
1. In `tiktok/clips/feedback.md` eintragen: Datum, Clip, Streamer, Views/Likes auf TikTok, viral ja/nein.
2. Muster ableiten (Streamer, Art des Moments, Länge, Hook, Uhrzeit des Postings) und in `tiktok/clips/learnings.md` festhalten.
3. Wenn ein Muster mehrfach bestätigt ist: Gewichte im Viral-Score oben anpassen und die Änderung in `learnings.md` mit Datum notieren.
4. Committen und nach `main` pushen.
