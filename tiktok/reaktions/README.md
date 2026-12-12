# Reaktions-Shorts (Stil wie @ReaktionsHugo)

Ziel: **jeden Tag ein fertiges TikTok-Video** aus lustigen deutschen Twitch-Clips, das Maki direkt posten kann.

## Format (fest)
- **Hochformat 1080×1920 (9:16)**, 30 fps, Ton auf TikTok-Lautstärke (-14 LUFS).
- **Länge mindestens 61 Sekunden** (Ziel 61–90 s) → mehrere Clips (3–5) hintereinander.
- Pro Clip:
  - Titel oben (gelbe zweite Zeile + Emoji), z. B. „Quiz-Fails bei Zarbex 💀“
  - Bild in 4:5 mittig, Hintergrund unscharf (auf Gesicht/Cam ausrichten mit `focus_x`)
  - automatische Untertitel Wort für Wort (groß, weiß, schwarzer Rand)
  - 1–3 Reaktionstexte mit Emoji in der Pointe („WAS?! 😳“, „Ach so 😂“)
  - Zooms auf den, der gerade redet (optional)
  - Sounds: whoosh beim Clip-Wechsel, boom bei der Pointe, pop bei Text
  - „Clip von <streamer> (Twitch)“ unten (Pflicht, v. a. bei Coach Lim)
- Beschreibung im Stil von ReaktionsHugo: kurzer Satz + `#funny #memes #lustig #twitch #<streamer> #fyp`

## Streamer
Alle aus `tiktok/clips/config.json` – inkl. ReaktionsHugo-Pool (Elotrix, EliasN97, Zarbex, Sidney,
Noreax, Fibi, Trymacs, NiklasWilson, Rohat, Schradin, Elquaria, Reved, LetsHugo) und **agaamuza**
(Makis Wunsch, 12.12.2026). Papaplatte bleibt raus.

## Inhalt-Regeln
Wie bei den Clip-Läufen: kein Sex, keine Politik, keine Religion, keine Drogen, keine Gewalt,
kein Lästern über echte Personen, kein Glücksspiel – nichts, was einen Shitstorm geben kann.

## Ablauf (täglicher Lauf)
1. Clips der letzten 24 h sammeln: `tiktok/clips/empfohlen.txt` (neueste) + frische Clips der Streamer.
2. 3–5 Clips wählen, die zusammen ≥ 61 s ergeben (stärkster Clip zuerst = Hook!).
3. Clips im Querformat laden: `yt-dlp -f "best[format_id!^=portrait]" -o name.mp4 <url>`
4. Kontaktabzug ansehen (wo sind Gesicht/Cam?), Transkript prüfen, Pointen-Zeiten notieren.
5. `config.json` schreiben (Beispiel unten) und bauen:
   `python3 tiktok/reaktions/tools/make_short.py config.json`
6. Vorschau-Bilder prüfen (nichts abgeschnitten?), Video an Maki schicken (SendUserFile) mit
   Beschreibung + Hashtags. mp4 liegt in `tiktok/edits/` (nicht in Git).
7. Kurz in `tiktok/reaktions/log.md` eintragen (Datum, Clips, Titel).

## Beispiel-Config
```json
{"out": "tiktok/edits/reaktion-2026-12-12.mp4", "segments": [
  {"input": "z1.mp4", "start": 0, "end": 30, "title": "Quiz-Fails bei Zarbex", "title_emoji": "💀",
   "focus_x": 0.5,
   "zooms": [[17.0, 24.0, 0.5, 0.45, 0.75]],
   "texts": [[20.0, 30.0, "Bernstein = BLAU?!", "💀", "#FFE14D"]],
   "sfx": [[0.0, "whoosh"], [20.0, "boom"]],
   "credit": "Clip von zarbex (Twitch)"}
]}
```
Zeiten in `zooms`/`texts`/`sfx` sind relativ zum Clip-Start. `zooms`: [von, bis, mitte_x, mitte_y, Bildanteil].
