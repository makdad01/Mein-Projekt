# Sticker – Quellen

Maki (02.01.2027): Sticker sollen **echt aussehen** (keine flachen/kindlichen Icons). Bevorzugt: echte Foto-Ausschnitte oder 3D-Emojis.

| Datei | Quelle | Lizenz |
|---|---|---|
| `amex_black_card.png` | Wikimedia Commons, „File:Amex black edition.png“ (Autor: Sinwar), ausgeschnitten | laut Commons-Seite prüfen, ggf. Namensnennung |
| `schraubenschluessel_3d.png`, `karton_3d.png`, `kreditkarte_3d.png` | Microsoft Fluent Emoji 3D (npm `@lobehub/fluent-emoji-3d`) | MIT |

Weitere 3D-Emojis: `npm pack @lobehub/fluent-emoji-3d` → `package/assets/<unicode>.webp` (z. B. 1f527 = 🔧, 1f4e6 = 📦).
Einbinden in `make_short.py`: Karte `[t0, t1, "sticker", "<pfad>.png", größe, y, "", x]`.
