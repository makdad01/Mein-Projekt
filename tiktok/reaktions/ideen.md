# Ideen-Log – immer besser werden

Makis Auftrag (13.12.2026): „Guck nach anderen Videos, die krass geschnitten sind, lern daraus, bau neue Ideen ein – sei kreativ.“
Hier landet alles, was ich bei der Recherche lerne, und Ideen, die noch eingebaut werden.

## Gelernt (Vorlagen)
- **@ghgottclips** (Rohat 55k, Noreax 82k, Hugo/Simplicissimus): Layoutwechsel Vollbild ↔ Split, lila Namensbalken,
  gelbes Schlüsselwort, Gaming-UI-Kärtchen, Achievement am Ende, Schwarz-Weiß-Rückblende „<< VORHIN“,
  bei Info-Videos animierte Grafiken unten (Maskottchen, Chat-Karten, Suchleiste, Zähler/Diagramme).
- **Papaplatte-Fortnite-Edit** (@ghgottclips): Spielszenen-Einblendungen „KURZ ZUVOR“, Geldzähler 50 € → 100 € → 200 €,
  Spielergebnis-Screens („PLATZ 2“), Suche/„Anfrage gesendet“-UI.

## Eingebaut
- Taschenrechner (`calc`) – Maki: „perfekt“ ✅
- Schwarz-Weiß-Rückblende (`flashback`: [von, bis, "<< VOR 10 MONATEN"]) ✅
- Instagram-Umfrage (`poll`, text2 = "JA:94|NEIN:6") ✅
- Gedankenblase (`thought`), Discord/iPhone/WhatsApp, Minecraft, GTA, Level-Up, Herzen, Quest, Kill-Feed, Ladebalken

- GTA MISSION PASSED / MISSION FAILED mit dunklem Band + Sound (Maki-Wunsch) ✅

- Bildschirm-Streams (Discord/Browser): nur Webcam groß oben, darunter eigenes Panel (z. B. ChatGPT-Kugel) statt verpixeltem Desktop ✅
- „ChatGPT.exe – Rücken nicht gefunden“: Fehlerfenster als Pointe, wenn jemand etwas Unmögliches mit einer KI macht ✅

## Ideen-Warteschlange (als Nächstes bauen)
- **Echtes Archiv-Material als Rückblende** (Bild-in-Bild oder kurzer Einschnitt mit Datum „<< 28.01.2026“) – Maki-Wunsch, bei jeder Erwähnung früherer Momente
- Geld-/Zahlen-Zähler, der hochzählt (z. B. Einnahmen, Subs)
- ~~„Suchleiste“~~ → gebaut als Kärtchen `google` (13.12.2026, Schradin „Gilt das als Unfall?“): erst nur Suchleiste + Tipp-Sound, dann Snippet mit ironischer Antwort. Super für dumme Fragen von Streamern.
- Google-Übersetzer-Karte (falsch verstanden / Englisch-Fails)
- Lügendetektor-Ausschlag bei offensichtlichen Lügen
- Instagram-Umfrage-Sticker („Soll er…? JA 12 % / NEIN 88 %“)
- Countdown-Timer, Ladebalken „Ausrede wird generiert…“
- Freeze-Frame + Kreis/Pfeil auf ein Detail („Achtet auf …“)

## Gelernt beim Schneiden
- **Sound-Guide (yakiv.gubariev, 63k):** Click/Pop bei Text, Synth-Hit am Anfang, Faaah/Core bei Überraschung, Typing bei Überschriften, Whoosh/Swipe bei Übergängen, Thug Life für Dynamik → als Automatik in make_short.py eingebaut.
- Fremde TikToks als Quelle: Video-Band (16:9) ausschneiden, Titel/Logo/Untertitel/Chat weg; 3:2-Ausschnitt statt Quadrat, sonst fehlt eine Person.
- Untertitel bei engem Bild UNTER das Bild setzen (nicht über die Körper).
- **Erwartung vs. Realität** aus zwei Clips (Redo dribbelt nachts „Weltklasse“ ↔ Redo mit platten Ball bei Marli):
  Labels „SO SIEHT REDO SICH:“ / „DIE REALITÄT:“, LEVEL-UP vs. WASTED. Funktioniert für jede Selbstüberschätzung. ✅
- Fremde TikTok-Wasserzeichen wandern (oben links → unten rechts): pro Zeitfenster eigene `hide`-Box, im Kontrollbild prüfen.
- **Abstimmung in den Kommentaren**: Kommentar mit „Like = JA / Antwort = NEIN“ zum Anpinnen mitliefern (Maki-Wunsch).

## Hochwertiger Look (13.12.2026, Maki: „richtig professionell“)
- `"grade": "cinematic"` in make_short: Kontrast, Teal/Orange-Look, Nachschärfen, leichte Vignette – nur aufs Hauptbild, nicht auf Texte. `"punchy"` = knalliger für Gaming-Clips.
- Alle Kärtchen haben jetzt einen weichen Schlagschatten (wirkt „schwebend“, wie bei großen Clip-Kanälen).
- Export mit höherer Qualität (CRF 17 statt 19).
- Standard ab jetzt: jedes Edit mit `grade` (cinematic für Talk/IRL, punchy für Gaming).

## Neue Bausteine (13./14.12.2026)
- `scan`: grünes Scan-Raster + pendelnder Scan-Balken + „SCANNING…“ + Kassen-Piep (Maki-Idee: Trymacs scannt Elias' Kühlschrank). Danach Ergebnis als `rule`-Karte „SCAN ABGESCHLOSSEN ✅ …“.
- `rule`: Regel-/Listen-Karte im Pergament-Look, Zeilen mit ✅/❌, kann Zeile für Zeile wachsen (Villa-Regeln, Ausnahmen-Liste).
- `google`: Google-Suche mit ironischem Snippet (dumme Fragen beantworten).
- `timer`: Stoppuhr zählt hoch, bleibt rot stehen („9,0 s ohne Unfall“).
- `avatar`: Profilbild-Reihe für Line-ups (ARK-Squad).
- `cut`: Kamera springt auf den Sprecher (Maki: „wer redet, muss zu sehen sein“).
- `slot`: Slot-Maschine mit 3 Walzen – erst schnell wechselnde Symbole (Spin), dann Ergebnis (z. B. „STRESS | STRESS | STRESS“ → JACKPOT) mit Original-Slot-Sounds (Maki-Idee, Elias-Handbewegung 14.12.2026).

## Maki mag das NICHT (Stand 15.12.2026)
- „Bruh“-Sound: veraltet, höchstens noch ganz selten.
- Box-Ring-Glocke und „You Win! Perfect!“-Sound.
- Selbstgezeichnete Handy-/Anruf-Icons – lieber echte Screenshots/Vorlagen.
- Personen-Einblendungen (z. B. „kleines Kind“): lieber ein echtes Foto statt Emoji (Maki 16.12.2026) – vorher rechtzeitig ein freies Bild besorgen oder Maki um eins bitten.
- **Nie ein eingefrorenes Ende** (Maki 16.12.2026, TikTok schränkt sonst wegen „Static/Frozen“ ein): `hold_end` lässt das Video jetzt weiterlaufen bzw. zoomt langsam, nie Standbild.
- Unscharfe Quellen: nie eine 540p-TikTok-Quelle zusätzlich reinzoomen. Erst Twitch-Clip suchen, sonst die 1080p-Version (`yt-dlp -F`) ohne Extra-Zoom nehmen.

## Auswechseltafel (Maki 15.12.2026)
- Bei „Einwechslung“/„rein-raus“-Momenten: LED-Auswechseltafel wie im Fußball – ▲ grün = rein, ▼ rot = raus, daneben **freigestellter, realistischer Kopf** (kein Hintergrund, kein Anime) + Name.
- Köpfe freistellen mit `rembg` (Modell `u2net_human_seg`), Kopf per Ellipsen-Maske, unterm Kinn ausblenden. Fertige Köpfe in `assets/koepfe/` (coachlim, sinimini).
- Lieber ein gutes Foto vom Streamer (Insta/Selfie) als ein kleines Stream-Standbild.

## Thumbnail-Vorlage Clickbait (Maki 17.12.2026 – ab jetzt IMMER)
- Maki: „Muss nicht unbedingt Jackpot-Stil sein, aber Clickbait – alles ein bisschen extrem darstellen.“ Deko/Emoji/Farben je nach Thema wechseln.
- Jedes bearbeitete Video bekommt ein Thumbnail im Stil des Slump-„CORONA = JACKPOT?!“-Thumbnails: `tools/thumbnail.py config.json` → `<name>-thumbnail.jpg` (1280×720) + `<name>-thumbnail-hoch.jpg` (2160×3840).
- Übertrieben/clickbaitig: Frage-Pointe in Zeile 2 („JACKPOT?!“, „DEUTSCHER?!“), schräger Banner mit dem Gag, Emoji-Regen passend zum Thema (Geld, 😂💀, 🔥💢 …).
- Personen NICHT vor hellem/weißem Hintergrund freistellen (rembg lässt sonst Kanten stehen) – lieber Webcam-/Studio-Bilder nehmen.
- Keine zufälligen Google-Fotos echter Privatleute als Gag-Figuren (z. B. „typischer Lukas“) – stattdessen gezeichnete Polaroids (Emoji-Gesicht + Name) oder Bilder, die Maki selbst schickt.

## 22.12.2026 – Feedback Maki
- „MISSION PASSED“-Karte **nicht automatisch ans Ende** – nur wenn es inhaltlich passt (z. B. jemand gewinnt wirklich). Sonst passender Abschluss-Sticker (z. B. 🕊️ „ENDLICH FREI“).
- Bei Aufzählungen/Phasen („Phase 1: glücklich“) echte Bilder der Person einblenden (Polaroid „ELIAS DAMALS“).
- Es heißt **Win Challenge** (nicht „Wind“).
- (22.12.) Sticker, Leisten (z. B. „GEDULD“-Herzen) und Boom-Sounds **sparsam** – nur wenn sie wirklich zum Moment passen. Im Zweifel weglassen: Untertitel + Titel-Pille reichen.
- (23.12.) **Untertitel nur bei wichtigen Sätzen** (Pointe, Zahlen, Namen wie „Urus“, „900 €“) – nicht jedes Wort/Komma untertiteln. Ganze Sätze auf einmal statt Wort-für-Wort (`subs_chunk` groß, kein Highlight).
- (23.12.) Neues Layout „Reaktion aus Sicht von X“: X im Vollbild 9:16, die andere Person als abgerundete, leicht gekippte Webcam (weißer Rahmen, Schatten, Twitch-Namensschild mit echtem Kanalnamen, z. B. „EliasN97“). Ton über Clip-Audio-Abgleich synchronisieren.

## Multicam-Reaktion (23.12.2026, Win Challenge „Er spielt mit dir“)
- Wenn mehrere Streamer denselben Moment erleben (z. B. CS2 im selben Discord): erst Cam des Haupt-Streamers groß oben + Spiel unten, beim Ausraster/Schreien **2×2-Raster mit allen Cams** (lila Namensschilder mit echten Twitch-Namen) – Maki fand die Idee „richtig gut“.
- Clips der anderen per Audio-Kreuzkorrelation synchronisieren (`sync.py` im Scratchpad: Hüllkurven bei 4 kHz vergleichen); Ton nur vom Haupt-Clip.
- Sponsor-Leisten unter Cams (FOKUS/Trade Republic), Sub-Zähler, „more“-Logo beim Cam-Crop weglassen.

## 28.12.2026 – Gelernt aus Makis ghgottclips-Beispiel (Rosemondy 100k)
- Hook-Text riesig mittig in den ersten 2–3 s („ROSEMONDY AHNT NICHTS“), danach 2–3-Wort-Untertitel mit gelbem/türkisem Schlüsselwort.
- Layout wechselt ständig: Vollbild-Gesicht ↔ Video oben + lila Info-Panel unten (z. B. YouTube-Profilkarte mit Abozahl), Split oben/unten für zwei Personen.
- Neu gebaut: **speaker_stack.py** – Videocall-Grid → Sprecher automatisch groß (grüner Rahmen wird erkannt), Reaktionsreihen darunter.
- Neu: **KI-Erzählerstimme** (Gemini Fenrir) fürs Intro, Originalton leise druntergelegt.

- **Soundeffekte nur passend zum Thema (Maki 28.12.2026):** kein Casino-/Jackpot-Sound bei Nicht-Casino-Themen (z. B. Restaurant-Rechnung) – lieber Kasse/Münze oder gar nichts.
- **Split-Layout mit 2 Personen (Maki 28.12.2026):** Beide müssen IMMER komplett im Bild sein, vor allem wer gerade redet (Schradin war unten teils abgeschnitten). Vor dem Rendern Frames über den ganzen Clip prüfen (alle ~10 s) und Ausschnitt nachführen.
- **Chat-Einblendungen nur ECHT (Maki 28.12.2026):** Nur Nachrichten, die wirklich so im Chat standen, mit den echten Namen (aus dem VOD-Chat-Replay über gql.twitch.tv). Ein einziger Chat-Block mit 3–4 passenden Nachrichten im richtigen Moment, nicht alle paar Sekunden neue.

## 29.12.2026 – Chat realistischer + nur wenn erwähnt (Maki)
- Neue Karte `"twitchchat"` (ui_cards.py): sieht aus wie das echte Twitch-Chatfenster (Panel #18181B, „STREAM-CHAT“-Kopf, Sub-Badge, Twitch-Namensfarben, Zeilenumbruch, Eingabefeld + lila „Chat“-Button). Ersetzt `chatstack`.
- Einsatz NUR, wenn der Streamer auf den Chat reagiert/ihn anspricht – sonst gar kein Chat. Alternative: echten Chat-Ausschnitt aus dem Stream-Bild croppen, wenn er im Bild ist.

## 29.12.2026 – Gruppen-Formate (Quiz usw.): IMMER alle Teilnehmer zeigen (Maki)
- Bei Formaten mit mehreren Leuten (z. B. Fußball-Quiz mit Eli, Sidney, Willy, Basti) immer **alle Cams** ins Bild (2×2-Raster), auch wenn eine Cam gerade schwarz ist oder nur die Tastatur zeigt – nicht auf 2 Personen reduzieren.

## 30.12.2026 – Länge: Ziel 1:01 (Maki)
- Jedes Edit so kompakt schneiden, dass es auf **~1:01** kommt (Hook + KI-Intro + nur die lustigsten/viralsten Stellen). Ausnahme bis ~1:20, wenn wichtige Pointen sonst fehlen. Keine 2–3-Minuten-Videos mehr.
- (30.12.2026, Maki) Chat-Einblendung **synchron zum Vorlesen**: jede Nachricht genau in dem Moment einblenden, in dem sie vorgelesen wird – und aus dem Chat DESSEN, der vorliest (eigene Kärtchen „ALIS CHAT“ / „ROHATS CHAT“ über `"twitchchat"` mit t1 = Überschrift). Nachrichten per Chat-Replay des jeweiligen VODs suchen (gql comments).

## Gelernt 01.01.2027 (Zarbex-Silvester, Makis Feedback)
- **Nur schneiden, wenn es wirklich starke Szenen gibt.** Lieber gar kein Video als eines mit langweiligem Gerede (z. B. Zarbex' Meinung/Moral-Monolog über Strafen, „jedes Jahr dasselbe“).
- Hook muss **spannend** sein – ein Bild allein (brennender Parkplatz) + Kommentar reicht nicht.
- Was zieht: **konkrete krasse Fakten/Momente** („Böller in die Menschenmenge geschossen, Kranhäuser/Balkone beschossen“), laute Schock-Reaktionen („Oh mein Gott! Riesenböller!“).

## Lektion 02.01.2027: TikTok-Verstoß „Gefährliche Aktivität und Challenges“
- Ein Video wurde wegen „Gefährliche Aktivität und Challenges“ disqualifiziert (Silvester/Böller-Thema).
- Ab jetzt: keine Clips, in denen Böller, Brandbomben, Explosionen oder Sprengungen **gezeigt** werden (auch nicht als Reaktion). Kommentar/Kritik ohne Bilder der Aktion ist okay.
- Kein Böller-Knall als Hook verwenden.

## Lektion 02.01.2027: Sticker bei Aufzählungen – echt, nicht kindlich
- Wenn jemand Dinge aufzählt (z. B. „Bankkarte … Schraubenschlüssel … Verpackung“), zu jedem Begriff einen Sticker einblenden.
- Maki: flache Flaticon-Icons sehen „kindlich“ aus → stattdessen **echt aussehende** Sticker: Foto-Ausschnitte (z. B. echte Amex-Black-Karte) oder 3D-Emojis (Microsoft Fluent 3D). Bibliothek: `assets/stickers/`.
