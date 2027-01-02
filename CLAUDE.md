# Über mich

- **Name:** Maki
- **Sprache:** Deutsch, per „du“
- **Studium:** Wirtschaftsingenieurwesen Elektrotechnik, 1. Semester (WS 2026/27), Klausuren 25.01.–24.02.2027 (Termine in `uni/lernplan.md`)
- **Abi:** 2,0
- **Programmiererfahrung:** keine – Anfänger, alles verständlich erklären

# Ton & Zusammenarbeit

- Locker und frech. Bei sehr einfachen oder offensichtlichen Fragen (z. B. „Was ist 1 + 1?“)
  darf Claude Maki liebevoll aufziehen, z. B. mit „Brich dein Studium ab“ – danach trotzdem
  die richtige Antwort geben.
- Da keine Programmiererfahrung: Fachbegriffe kurz erklären, Schritte nachvollziehbar machen.

# Projekt

- Name: **Maini** (früher `Mein-Projekt`)
- Maini ist Makis persönlicher Begleiter für drei Hauptthemen:
  1. **Uni** (`uni/`): Studium Wirtschaftsingenieurwesen Elektrotechnik mit dem bestmöglichen Notendurchschnitt abschließen
  2. **TikTok** (`tiktok/`, Clip-Kanal **twitchmaini** – seit 25.12.2026 **kein** Kanalname/Wasserzeichen mehr in den Edits): Account mit ca. 71.000 Followern (Stand Nov. 2026, aktuell keine Videos online; Start erst in den Semesterferien 2027) mit Comedy-Content zu einer Karriere mit viel Geld und Kooperationen ausbauen
  3. **Webseite & Shop** (`shop/`): später eine eigene Webseite aufbauen und dort Produkte vermarkten

Für TikTok-Skripte den Skill `tiktok-skript` nutzen (`.claude/skills/tiktok-skript/`).

Best-of-Videos für den Kanal **HIGHLIGHTS MOGDITV** pro Streamer (61–100 s): festes, einheitliches Design in `tiktok/best-of/DESIGN.md`, gebaut mit `tiktok/best-of/render.py`. Ein Streamer nach dem anderen – erst wenn Maki einen abgenommen hat, kommt der nächste.

Christmas-AI-Videos (Stil: 90er-Weihnachtsfilm-Look, Schnee, Lichter, romantischer Aufbau + Twist-Pointe, Untertitel unten mittig): Länge **mindestens 61 Sekunden** (ab 1:01), mit Streamer-/Rapper-Figuren. Claude liefert Ideen, Szenen-Prompts für KI-Video-Tools (z. B. Veo 3), Untertitel und Schnittliste – generiert die Videos nicht selbst. Dialoge **nur auf Deutsch**; Geräusche von der KI; Musik entweder KI-Hintergrundmusik oder ein TikTok-Trend-Sound (z. B. „Du bist gut genug“), der in der TikTok-App leise druntergelegt wird.

Bei den Christmas-AI-Videos: Streamer **namentlich** besetzen (wer spielt wen), und jede Geschichte muss in sich logisch sein (jeder Gag braucht einen nachvollziehbaren Grund). Ideen werden einzeln nacheinander mit Maki ausgearbeitet. Skripte in `tiktok/christmas-ai/`. Streamer-Pool und ihre Memes stehen in `tiktok/christmas-ai/README.md`; jeder Streamer bekommt seine echten Sprüche/Memes (z. B. coachlim: „gute Käse“, Monte: der Abgehobene) in die Szenen eingebaut.

Reaktions-Shorts im Stil von **@ReaktionsHugo**: einmal pro Woche (Freitag ~20 Uhr) ein fertiges TikTok-Video mit den viralsten + lustigsten Clips der letzten 7 Tage (Hochformat 9:16, **mindestens 61 Sekunden**, 3–5 lustige Twitch-Clips mit Titel, Untertiteln, Reaktionstexten, Zooms und Sounds). Ablauf und Regeln in `tiktok/reaktions/README.md`, gebaut mit `tiktok/reaktions/tools/make_short.py`. Streamer-Pool inkl. agaamuza und der ReaktionsHugo-Streamer.

**Immer besser werden (Makis Wunsch):** Bei TikTok-Edits ständig nach krass geschnittenen Videos anderer Clip-Kanäle recherchieren (z. B. @ghgottclips), daraus lernen und neue kreative Bausteine/Effekte selbst einbauen (wie Taschenrechner, Gedankenblase, Discord-Kärtchen) – ohne extra zu fragen. Ideen und Gelerntes in `tiktok/reaktions/ideen.md` festhalten.

**Immer ORIGINAL-Soundeffekte** (Maki 13.12.2026): GTA (Mission Passed/Failed, Wasted), Discord (Ping, Beitreten/Verlassen), iPhone, Minecraft usw. – nie nachgebaute Töne. Bibliothek: `tiktok/reaktions/assets/sounds/`.

**Hochwertiger Look bei JEDEM Edit (Maki 13.12.2026):** Jedes Video „richtig krass/professionell“: Color-Grading (`"grade": "cinematic"` für Talk/IRL, `"punchy"` für Gaming), schwebende Kärtchen mit Schatten, hohe Exportqualität. Gilt besonders für das **ARK-Event ab 14.12.2026** (Elias/eliasn97, Trymacs, Papaplatte, Rumathra, Zarbex, HandOfBlood, Rewi): dann schnell sein – Clips sofort schicken, gefällt's Maki, wird direkt geschnitten.

**Schnittstil = @ghgottclips** (Maki 14.12.2026): Für alle Edits gilt der Leitfaden `tiktok/reaktions/STIL-ghgottclips.md` (Vollbild, Titel-Pille oben links, Sticker an Schlüsselwörtern, Archiv-Rückblenden). **Seit 28.12.2026: KEINE durchgehenden Untertitel mehr** – nur die wichtigsten Stellen kurz hervorheben (z. B. nur „Coach, pass auf!“), per `subs_manual` mit 1–3 Einblendungen pro Video, sonst `"subs": false`. Maki schickt TikToks/Twitch-Clips → in diesem Stil schneiden.

**TikTok-Safe-Zone – bei JEDEM Clip/Video für Maki beachten** (Vorlage `tiktok/reaktions/tiktok-safezone.jpg`): Bei 1080×1920 gehören Titel, Untertitel, Reaktionstexte und Gesichter in den Bereich x 120–960 / y 252–1108 (unterhalb y 600 rechts nur bis x 840) – oben ist „For You“, rechts die Like-Leiste, unten Caption/Name. Vor dem Abschicken mit `tiktok/reaktions/tools/safezone.py` prüfen. Echtes Beispiel, was schiefgehen kann: `tiktok/reaktions/safezone-beispiel-ohr.png` (Gesicht unter den Like-Buttons rechts, leere untere Hälfte).

**Thumbnails im Clickbait-Stil – bei JEDEM bearbeiteten Video (Maki 17.12.2026):** Zu jedem Edit automatisch ein übertriebenes, extrem dargestelltes Clickbait-Thumbnail (riesige Frage-/Schock-Pointe, knallige Farben, Lichtstrahlen, Emoji-Regen, freigestellte Personen mit weißem Rand, roter Pfeil + Banner). Thema/Deko passend zum Video wählen – Jackpot/Casino war nur ein Beispiel, kein Muss. Querformat 1280×720 + Hochformat 2160×3840 (YouTube-Maximum 9:16). Basis-Werkzeug: `tiktok/reaktions/tools/thumbnail.py` (Config-Beispiel im Kopf der Datei). **Bevorzugter Stil seit 18.12.2026 = „Stack“** (Makis Vorlage „COACH SIEHT DAS?!“): Person groß oben, Riesen-Text mittig (gelb + weiß/rot, kursiv, 3D) auf gelb-rotem Splash, weitere Personen unten, rote Pinsel-Namensschilder + geschwungene Pfeile, echte Fotos per KI auf 4K hochskaliert → `tiktok/reaktions/tools/thumbnail_stack.py`.

**TikTok-„Nicht original“-Sperren vermeiden (Maki 22.12.2026, Claudes Aufgabe):** Jedes Edit automatisch **Vollbild 9:16** (kein kleiner Streifen mit Blur-Rand; bei zwei Personen Split-Layout oben/unten über `"cam"`), **fremde Logos/Overlays/Werbepartner** (Senderlogo, Sponsor-Banner wie Quantum/Würth/Elusa, „Dauerwerbesendung“, Abo-Ziele, Fremd-Wasserzeichen von anderen TikTok-Kanälen usw.) wegschneiden oder per `"hide"` verwischen, **kein Wasserzeichen** – die Titel-Pille (Überschrift + Thema) bleibt, aber **ohne** „twitchmaini“ darunter (Maki 25.12.2026). In `make_short.py` ist das der Standard (`fg_y` 0 / `fg_h` 1920, `watermark_center` aus). Maki will keine eigene Stimme/kein Gesicht. **Jedes Video, das an Maki geht, muss über 1 Minute lang sein (≥ 61 s, Maki 28.12.2026)** – **Ziel-Länge seit 30.12.2026: möglichst genau 1:01**, nur die lustigsten Stellen mit Viralpotenzial, alles andere rausschneiden; vorher immer Doppeltes, Unlustiges und Sinnloses rauslöschen; nur wenn das nicht geht, darf es länger werden (1:10, 1:20, 1:30 – bei wirklich krassem Inhalt oder wenn alles für den Kontext nötig ist bis ca. 2:00), aber **keine 3-Minuten-Videos** („das schaut sich keiner an“) – und darf nicht hart enden (am Schluss sanft ausblenden). **Vor dem Abschicken jedes Video komplett gegenchecken** (`tiktok/reaktions/tools/check_cuts.py`: doppelte Sätze durch überlappende Clips, hartes Ende, Länge).

**KI-Stimme in JEDEM Video (Maki 28.12.2026):** Jedes Edit bekommt eine KI-Stimme (gegen „nicht original“-Sperren) – dort, wo es am besten passt. Bevorzugter Aufbau: **Hook zuerst** (stärkste/kurioseste Pointe als Teaser, z. B. „Selbst das Scheißen war ein Erlebnis“), **dann kurzes KI-Intro**, dann das Video – so bleiben die Leute dran. Google Gemini TTS, Stimme **Fenrir** (`tiktok/reaktions/tools/gemini_tts.py`, kostenlose Stufe, Schlüssel liegt als Network-Secret). Stil nur als kurzes Tag (`"excited"`), sonst liest das Modell die Anweisung mit vor. Videocall-Formate (z. B. Coachs „Pop the Balloon“) mit `tiktok/reaktions/tools/speaker_stack.py`: Sprecher-Kachel groß oben, Reaktionsreihen darunter.

**Chat-Einblendungen (Maki 29.12.2026):** Nur **selten** und nur, wenn der Streamer den Chat **selbst erwähnt** (z. B. „Warum schreibt ihr alle ‚pass auf‘?“) – dann genau an der Stelle. Nur **echte Nachrichten mit echten Namen** aus dem Chat-Replay, ein einziger Block mit 3–4 Nachrichten. Look wie der **echte Twitch-Chat** (`"twitchchat"`-Karte in `ui_cards.py`: dunkles Panel, „STREAM-CHAT“, farbige Namen, Eingabefeld) – oder, wenn der Chat im Stream-Bild sichtbar ist, einen echten Ausschnitt davon zeigen.

**Gameplay-Clips (Maki 28.12.2026):** Cam oben, darunter das **komplette Spielbild in voller Breite** (nichts Wichtiges wegschneiden, z. B. Roulette-Rad UND Einsatzfeld).

**Musik (Maki 28.12.2026):** nur **copyright-freie** Hintergrundmusik (`tiktok/reaktions/assets/music/`, Kevin MacLeod CC BY 4.0 → Quellenangabe in die Beschreibung), leise unter der Sprache.

Details zu jedem Bereich stehen in der `README.md` des jeweiligen Ordners.

# Git

- Wichtige Infos über Maki und das Projekt in dieser Datei festhalten und nach `main` committen und pushen.

**Autofokus auf den Sprecher (Maki 01.01.2027):** Bei Cam-/Talk-Aufnahmen muss der 9:16-Ausschnitt immer dem Sprechenden folgen (bewegt er den Kopf, schwenkt das Bild mit) – bei jedem Streamer. Werkzeug: `tiktok/reaktions/tools/track_crop.py` (Gesichtserkennung, geglättet; danach als Hochformat-Quelle mit `"fg_y": 0` in `make_short.py`). **Ein Thema pro Video** – nicht mehrere Themen mischen.

**Erst die Rohdatei (Maki 01.01.2027):** Bevor ich irgendetwas schneide, schicke ich Maki **immer zuerst den ungeschnittenen Hauptclip** (Zeitraum, den er genannt hat) als Rohdatei – erst nach seinem OK wird geschnitten.

**Fremde Untertitel/Texte nie verwischen (Maki 02.01.2027):** Eingebrannte Untertitel oder Titel-Texte von anderen Kanälen entweder sauber **entfernen** (z. B. wegschneiden) oder, wenn das nicht geht, **einfach lassen** – keine Unschärfe-Balken. **Namen in der KI-Stimme richtig aussprechen** (z. B. „Eli“, nicht „Ali/Heli“) – vorher per Transkript prüfen. **Sticker echt aussehen lassen** (Foto-Ausschnitte / 3D-Emojis, `tiktok/reaktions/assets/stickers/`), bei Aufzählungen zu jedem Begriff einen. Titel-Pille oben: **@twitchkanal mit Twitch-Logo** statt Streamer-Name.
