# Learnings: Was funktioniert bei Makis Clips?

## Was viral ging (Stand 25.11.2026, 4 Treffer)

1. **GTA-6-Meinungen ziehen** (2 von 4): „Game ist komplett unspielbar“ (Zarbex) und „GTA 6 besser als San Andreas“ (Trymacs). Eine klare, steile Meinung zum Hype-Spiel bringt Kommentare. → **+10 Learnings-Bonus** für Hot Takes zu GTA 6 bzw. zum aktuellen Hype-Game.
2. **Zarbex ist der stärkste Streamer** (2 von 4). → **+10 Streamer-Bonus für Zarbex**, +5 für Coach Lim und Trymacs (je 1 Treffer).
3. **Meme-Sounds schlagen „eigener Inhalt“:** „Die Vision ist Tach tach tach“ ging viral, obwohl es eine Reaction auf ein fremdes TikTok ist und ich es als schwach bewertet hatte. Ein wiederholbarer, absurder Satz oder Sound ist wichtiger als die Frage, wessen Video es ist. → Reactions mit Ohrwurm-Satz **nicht mehr abwerten**.
4. **Running Gags / Spitznamen** („Eli der Ägypter“) funktionieren.
5. **Was bisher nicht ging:** die meisten Clips, die ich nur nach Titel und Views ausgewählt hatte.

## Regeln aus Makis Feedback

- **25.11.2026:** Keine Clips vom selben Moment wie früher empfohlene, auch wenn der Link anders ist (Beispiel: „Zarbex ironische game bewertung“). Vor der Auswahl Titel und Uhrzeit mit den letzten Ergebnis-Dateien vergleichen.
- **25.11.2026:** Papaplatte komplett raus (Maki: „alle unlustig“). Aus `config.json` und `streamer.md` entfernt.
- **26.11.2026:** Maki will nur **frische Clips (max. ein paar Stunden alt)**, nichts von gestern. Bei Extra-Wünschen nur seit dem letzten Abend suchen, nicht 30 Stunden zurück.
- **02.12.2026:** Nach jedem Lauf Maki im Chat **jeden Clip einzeln** schicken: Link + ein fertiger **Einblende-Titel fürs TikTok-Video** (zum Kopieren im Codeblock).
- **27.11.2026:** Andere Streamer dürfen rein, aber nur sehr starke Clips (Score ≥ 80). Das Skript lässt nur Clips mit ≥ 100 Views durch.

## Änderungen am Viral-Score

| Datum | Änderung | Grund |
|---|---|---|

## Technik-Learning (02.12.2026)

- **Beim Anschauen immer die Querformat-Version laden.** Twitch bietet für frische Clips zusätzlich Hochformat-Versionen (`portrait-…`) an. Die enthielten am 02.12. teils einen ganz anderen Moment als der eigentliche Clip → alle Beschreibungen passten nicht zu den Links. yt-dlp deshalb mit `-f "worst[height>=360][format_id!^=portrait]"` aufrufen.

- **03.12.2026:** Clips können aus alten VODs geschnitten sein (z. B. Hamed „Urlaub“/„Einnahmen“, Inhalt ca. 2 Wochen alt, nachts nach Streamende von demselben Clipper geclippt). `fetch_clips.py` filtert jetzt Clips raus, die nicht während eines Live-Streams entstanden sind, und markiert verdächtige Clipper.
