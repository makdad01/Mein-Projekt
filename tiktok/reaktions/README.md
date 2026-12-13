# Reaktions-Shorts (Stil wie @ReaktionsHugo)

Ziel: **einmal pro Woche (Freitag ~20 Uhr) ein fertiges TikTok-Video** mit „Potenzial pur“ – die viralsten
und lustigsten Clips der letzten 7 Tage, das Maki direkt posten kann. (Makis Wunsch 12.12.2026: lieber
eins pro Woche, das richtig knallt, als jeden Tag eins mit mittelmäßigen Clips.)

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

## Ablauf (wöchentlicher Lauf, Freitag)
1. Alle Clips der letzten 7 Tage holen: `python3 .claude/skills/twitch-clips/fetch_clips.py 168`
   und nach Views sortieren. Dazu die Wochen-Auswahl aus `tiktok/clips/empfohlen.txt` / den `.md`-Läufen.
2. Top ~30 nach Views transkribieren und ansehen. **Nur echte Knaller** nehmen: Views hoch UND
   wirklich lustig (klare Pointe, versteht man ohne Kontext, Lacher in den ersten 2 Sekunden).
   Lieber 3 Bomben als 5 mittelmäßige. Clips aus `log.md` nicht wiederholen.
3. 3–5 Clips, zusammen ≥ 61 s (Ziel 61–90 s), stärkster Clip zuerst = Hook!
   Reichen die Knaller für **2 Videos** (jeweils ≥ 61 s), dann 2 machen – aber nie mit Mittelmaß auffüllen.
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

## Neue Optionen in make_short.py (pro Segment)
- `"src_crop": [x, y, w, h]` – Quelle zuschneiden (Anteile 0..1). Damit eingebrannte Twitch-Untertitel,
  Namensbanner oder Stream-Leisten unten/oben wegschneiden.
- `"hide": [[x, y, w, h], ...]` – Bereiche verwischen (wenn Wegschneiden nicht geht).
- `"subs_manual": [[a, b, "TEXT"], ...]` – eigene Untertitel von Hand (Zeiten ab Segmentstart),
  wenn Whisper Mist versteht. `"subs_only": [[a, b], ...]` – Auto-Untertitel nur in diesen Fenstern.
  `"subs_fix": {"falsch": "richtig"}` – einzelne Wörter korrigieren. `"subs": false` – keine.

## Lernnotizen (immer ergänzen!)
- **Keine Doppel-Untertitel!** Vor dem Schnitt jeden Clip im Kontaktabzug prüfen: Hat der Streamer
  eigene Untertitel eingebrannt (z. B. BauPenner, unten mittig ~y 0.88–0.95)? → mit `src_crop`
  wegschneiden (oder `hide`), dann nur unsere eigenen Untertitel.
- Stream-Overlays (Namensbanner oben, Sub-Counter/Logo-Leiste unten) ebenfalls wegschneiden –
  wirkt sonst billig.
- Whisper erkennt Sätze, die mitten drin anfangen, schlecht → make_subs hört jetzt 8 s Vorlauf mit.
  Trotzdem jeden Untertitel gegenlesen; bei Fehlern („Ruhr“ statt „Ruhe“) `subs_manual` nehmen.
- Nach jedem Render Kontrollbilder (4–8 Frames) ansehen: abgeschnittene Texte, Banner, Untertitel?
- Clip-Auswahl: Views allein reichen nicht. Am besten funktionieren Clips mit **sichtbarer Pointe**
  (Semih trommelt hinter Jordan, während der „Die Ruhe“ predigt) oder einem klaren Fail
  (BauPenner „ich treff alle“ → 0 Treffer). Gelaber ohne Bild-Gag, Insider und Kontext-Clips raus.
- Clip abschneiden, sobald die Pointe vorbei ist bzw. die Kamera wegkippt.
- Maki-Feedback 12.12.2026: erster Test (Zarbex-Quiz usw.) war „katastrophal“ → nur echte Knaller.
- **Gaming-Clips: Webcam muss rein!** (Maki 12.12.2026, BauPenner-Vorschau) → `"cam": [x, y, w, h]` = Split-Layout
  (Cam oben, Spiel unten). Klappt auch für **2 Personen** nebeneinander: `cam` = Person A (oben),
  `src_crop` = Person B (unten), beide Ausschnitte im Seitenverhältnis 1,6 : 1 (h = w · Quellbreite / 1,6 / Quellhöhe).
- `"hide"` kann jetzt zeitlich begrenzt werden: `[x, y, w, h, von, bis]` – z. B. Sub-/Resub-Alerts nur
  so lange verwischen, wie sie eingeblendet sind. Koordinaten beziehen sich auf das Bild NACH `src_crop`.
- Titel mit festem Zeilenumbruch: `"title": "Zeile 1|Zeile 2"`.
- POV-Hooks funktionieren für Alltagssituationen (Maki-Idee: „POV: Der Lehrer nimmt dich dran,
  obwohl du dich nicht gemeldet hast“ für Redos „How old you?“). Nur die eine Szene nehmen, Rest weg.
- **Maki-Feedback Redo-Edit (12.12.2026):**
  - „Clip von … (Twitch)“ unten **weglassen** (`credit` nicht setzen) – Ausnahme: Coach Lim (Pflicht!).
  - Effekte **ins Bild** statt nur Text: z. B. „Gehirn lädt“ = animierter Ladebalken über dem Kopf
    (`"loadbar": [von, bis, mitte_x, y]`, bleibt bei 99 % hängen).
  - **Sounds müssen zum Moment passen:** `pop` = Text erscheint, `loading` = Ladebalken
    (`[zeit, "loading", dauer]`), `error` = falsche Antwort, `ding` = richtige Antwort, `boom` = große Pointe,
    `whoosh` = Clip-Wechsel.
  - Texte **nicht auf Gesichter/Köpfe**: beim Split-Layout Untertitel auf die Trennlinie
    (`"subs_y": 1110`) und Reaktionstexte knapp darüber (`"texts_y": 935`).
  - Sounds **leise** halten: Standard jetzt `"sfx_vol": 0.5` (Originalton bleibt im Vordergrund).
  - **Nie denselben Text doppelt** (Untertitel „ACH SO“ + Reaktionstext „Ach so 😂“ gleichzeitig) –
    dann den Untertitel weglassen. Und nicht jede Stelle kommentieren: weniger Reaktionstexte, nur die Pointe.
  - Ladebalken läuft **gleichmäßig bis zur Antwort** (99 % genau in dem Moment, in dem die Pointe kommt) –
    `loadbar`-Ende = Zeitpunkt der Pointe.
  - Effekt-Sounds auf der Pointe (z. B. `error`) nur **ganz leise im Hintergrund**: einzelne Lautstärke
    pro Sound über `[zeit, art, dauer|null, lautstärke]`, z. B. `[9.5, "error", null, 0.1]`.
- Video-Call-Clips (Gast links, Streamer rechts): Gast oben groß (`cam`, bis 60 % der Höhe),
  Reaktionen unten (`src_crop`). Untertitel auf die Trennlinie, Reaktionstexte unten über die Körper
  der Reagierenden (`texts_y` ≈ 1600) – nie auf Gesichter. **Vorher prüfen, WER spricht** (Ohr-Clip:
  es war der Gast, nicht Redo).
- Längere Geschichten mit 2 Segmenten aus demselben Clip kürzen (Pointe 1 + Pointe 2, Füllsätze raus).

## TikTok-Safe-Zone (Pflicht bei jedem Video!)
Vorlage: `tiktok-safezone.jpg`. Bei 1080×1920: oben 252 px, links/rechts 120 px, rechts ab y 600 → 240 px,
unten 812 px sind von TikTok-UI verdeckt. **Titel, Untertitel, Reaktionstexte, Gesichter** nur in
x 120–960 / y 252–1108. Prüfen: `python3 tools/safezone.py video.mp4 check.png 2 10 20` (rote Bereiche = verdeckt).
Layout-Optionen dafür: `title_y` (≈262), `title_size` (≈50), `fg_y`/`fg_h` (Bild höher/kompakter),
`subs_y`/`subs_size`/`subs_x` (≈480 = Mitte der Safe Zone), `texts_y`/`texts_size`.
Beispiel Split-Layout (Ohr-Edit): fg_y 380, fg_h 880, title_y 262/50, subs_y 748/56/480, texts_y 985/84.

## Effekt „vergiftet“ (`sick`)
`"sick": [[von, bis, x, y, w, h]]` (Pixel im fertigen Bild): Person wird leicht grünlich (weicher Rand)
+ dezenter grüner Gift-Rauch steigt auf. Für angeekelte Reaktionen. Nicht übertreiben (Maki).

## Effekt „Giftrauch aus dem Kopf“ (`toxic`)
`"toxic": [[von, bis, x, y, w, h, kopf_x, kopf_y]]` (Box in Pixeln, Kopf relativ zur Box): kurzer Moment
(~2–3 s), Person wird natürlich-kränklich grün (60 %), realistischer grüner Rauch (verwirbeltes Rauschen,
keine Kleckse) steigt aus dem Kopf. Vorlage/Stimmung: `vorlage-giftrauch.jpg`.
**Maki: „so real wie möglich, natürlich“** → keine Neonfarben auf Kleidung, keine Partikel-Kleckse,
Rauch muss aus dem Kopf kommen (Kopfposition im Kontrollbild prüfen!), nur kurz einsetzen.
- **Maki 13.12.2026: Grün-/Gift-Effekte (`sick`, `toxic`) „sehen scheiße aus“ → NICHT mehr verwenden**,
  außer Maki fragt ausdrücklich danach. Lieber saubere Schnitte, Texte, Sounds.

### Echter TikTok-Screenshot (Maki, 13.12.2026): `safezone-beispiel-ohr.png`
Was dort schiefging und ab jetzt gilt:
1. **Rechte Spalte (Profilbild, Like, Kommentar, Teilen) verdeckt Gesichter** – Redo saß ganz rechts und war
   unter dem Profilbild. → Bild schmaler und nach links: `"fg_w": 860, "fg_x": 20`; Texte/Untertitel
   auf x-Mitte 450 (`"texts_x": 450, "subs_x": 450`). Nichts Wichtiges rechts von x ≈ 880.
2. **Dunkle Balken neben Hochkant-Webcams** verschwenden Platz → Gast enger zuschneiden, damit er groß ist.
3. **Untere Hälfte war leer** (nur Unschärfe bis zur Caption bei y ≈ 1500) → Bild höher machen
   (`fg_h` ≈ 1030 bei `fg_y` 380), damit die Reagierenden groß sind. Caption/Name beginnen erst bei y ≈ 1500.
Bewährtes Ohr-Layout: fg_y 380, fg_h 1030, fg_w 860, fg_x 20, subs_y 890/52/450, texts_y 1200/80/450.

## Stil-Vorlage @ghgottclips (Maki, 13.12.2026) – Kanal-Wasserzeichen: **TWITCHMAINI**
Ein Moment pro Video (60–105 s). Analysiert: Rohat-„Freundschaftspreis“ (55k), Noreax-Einnahmen (82k), Hugo/Simplicissimus.
- Layout wechselt: Sprecher im Vollbild ↔ Split (oben/unten) mit lila Balken „NAME /// TWITCHMAINI /// NAME“.
- Untertitel groß, mittig, 1–3 Wörter, Schlüsselwort gelb.
- Gaming-UI-Kärtchen: Sprecher-Badge mit Sprachwelle, „<NAME>S CHAT: user: msg“, Windows-Fehler „X.exe ❌ Keine
  Rückmeldung“, Timer, Sterne-Bewertung (★★★★★ → ★☆☆☆☆), Angebot/Handel abgelehnt, **ACHIEVEMENT** am Ende.
- Rückblende in Schwarz-Weiß mit „<< VORHIN“; kleine Emoji-Partikel (Herzen/Sterne), „VS“.
- Info-Videos: unten animierte Grafik (Maskottchen, Chat-Karten, Suchleiste, Zähler/Diagramme).
- Beschreibung: Story-Satz + Frage an Zuschauer + 4–5 Hashtags.

## Baukasten (ui_cards.py) – Maki: „richtig viele nehmen, kreativ sein“
Kärtchen über `"cards": [[von, bis, art, text1, text2, y(, header)]]`, Vorschau: `python3 tools/ui_cards.py vorschau.png`.
Arten: image (eigenes PNG), chatgpt (ChatGPT-Sprachmodus-Panel mit Kugel), profile, calc, poll, thought, badge (🎙 Name + Sprachwelle), chat (<NAME>S CHAT), error (X.exe reagiert nicht), achievement, rating (Sterne),
label, discord, discord_join, iphone, whatsapp, minecraft („Fortschritt erzielt!“), mission (GTA „MISSION PASSED“, text2 = z. B. „RESPECT +“), failed (GTA „MISSION FAILED“, text2 = Grund),
wasted, levelup (XP-Balken), health (Herzen), quest („NEUE QUEST“), killfeed.
Layout: `"bar": [y, links, rechts]` (lila Balken mit 🦊 TWITCHMAINI), `"watermark": y`, `"label": "…"`,
`"subs_highlight": true` (wichtigstes Wort gelb). Vollbild: fg_y 0 / fg_h 1920; Split: `cam` + `src_crop` je 1080×960.
Sounds: pop, ding, error, whoosh, boom, loading, discord, notify, levelup, coin, mission, wasted (`[zeit, art, dauer|null, lautstärke]`).
Fuchs-Wasserzeichen: `assets/fuchs-skizze.png` (Skizze aus Makis Profilbild).
- `thought` (Gedankenblase „<NAME>S GEDANKEN“): für **jeden**, der komisch guckt, während der andere Unsinn
  redet → frecher innerer Monolog („Was labert der für 'ne Scheiße…“). Maki-Idee, oft einsetzen.
- **Immer die NEUEN Clips nehmen** (Maki 13.12.2026) – keine alten Clips durchwühlen.
- **Discord-Kärtchen immer mit Discord-Sound** (automatisch: discord = Ping, discord_join/leave = Kanal-Töne);
  iPhone/WhatsApp → notify, Level-Up/Minecraft → levelup, GTA → mission/wasted. Leise (0.2–0.3).
- **Alles bildlich zeigen** (Maki 13.12.2026): Wenn jemand über etwas redet, das man zeigen kann, wird es gezeigt –
  z. B. „vor 10 Monaten war ich bei dir“ → echten Clip vom damaligen Tag einblenden
  (Redos erster Besuch bei Marli: 28.01.2026, „REDO IN THE HOUSE“
  https://www.twitch.tv/marli/clip/WittyToughIguanaMingLee-naSkobcyU58gTzCm), damit die Leute sich erinnern.
  Vor jedem Edit fragen: Welche Erwähnungen (Orte, Personen, Zahlen, frühere Momente, Gegenstände) kann ich
  mit Material, Kärtchen oder Grafik sichtbar machen? Twitch-Clip-Archiv (Helix, auch Monate zurück) dafür nutzen.
- **Streamer-Profilkärtchen** (`profile`, text1 = Twitch-Name, text2 = "✅|Text" / "❌|Text" / "😇|Text"):
  rundes Twitch-Profilbild aus `assets/streamer/<name>.png` (holen über Helix `users` → profile_image_url,
  Host static-cdn.jtvnw.net ist freigegeben). **Immer einblenden, wenn ein Streamer erwähnt wird** (Maki-Wunsch).
- Instagram-Storys: Maki schickt Bildschirmaufnahmen; Insta-Leiste oben (y 0–13,5 %) und „Nachricht senden“
  unten (ab 89 %) wegschneiden → `src_crop [0, 0.135, 1, 0.75]`, Vollbild.
- TikTok-Kommentare kann ich nicht automatisch lesen → Maki um Screenshot bitten, wenn ein bestimmter Kommentar rein soll.
- Achievement-Texte kurz halten (max. ~22 Zeichen), sonst abgeschnitten.
- **ORIGINAL-Soundeffekte statt nachgebauter Töne** (Maki 13.12.2026): GTA Mission Passed/Failed/Wasted,
  Discord-Ping/Join/Leave, iPhone-Benachrichtigung, Minecraft-Advancement usw. Liegen in `assets/sounds/<name>.mp3`
  und haben Vorrang vor den synthetischen Sounds in make_short.py.
- `slap` (Comic-Zackenstern „SLAP!“ + Emojis, mit Original-Slap-Sound): genau auf den Treffer-Frame setzen
  (Frames in 0,25-s-Schritten prüfen). Maki: Fake-Chats sind okay, aber Chat-Texte lieber mit Maki abstimmen;
  keine Umfrage, wenn er sie nicht will.
- **Chats (Maki 13.12.2026):** Lach-Salven statt Diskussionsfragen – `chatstack` mit 3–4 Nachrichten an EINER Stelle
  (z. B. „HAHAHAHA“, „ICH KANN NICHT MEHR“, „KEKW“, „AMAR WAS MACHST DU“). Namen dürfen erfunden sein.
  Keine „ist das fremdgehen?“-Fragen, keine Umfrage am Ende.
- **Namensbalken:** links + rechts der **Streamer** (Twitch-Name, bei Solo-Streams beide Seiten gleich), Mitte 🦊 TWITCHMAINI.
  Nie „ChatGPT“ o. Ä. – das streamt ja nicht. Balken ~60 px hoch, ganz zwischen den Bildern (nicht drüber).
- Chat-Kärtchen nur, wenn sie wirklich passen – sonst GAR KEINE (Maki). Nie Sätze, die der Streamer selbst sagt.
- **Automatische Sounds** (Vorlage yakiv.gubariev „Soundeffekte, die deine Videos sofort besser machen“, 63k):
  Anfang = Synth-Hit, Überschrift/Label = Typing, Segmentwechsel = Swipe, Text-Kärtchen = Click,
  Überraschung = „Faaah“ (`faaah`) oder Bass-Drop, Dynamik = Thug Life (`thuglife`). Alles Originale aus assets/sounds.
