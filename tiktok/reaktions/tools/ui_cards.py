"""UI-Elemente im @ghgottclips-Stil für make_short.py (alles als 1080x1920-PNG-Overlay).

- bar(y, links, rechts)      lila Namensbalken im Split-Layout mit Wasserzeichen „TWITCHMAINI“ + Fuchs
- watermark(y)               kleines, halb durchsichtiges Wasserzeichen (Vollbild)
- card(art, text1, text2, y) Gaming-Kärtchen:
    "badge"  🎙 Name + Sprachwelle          "chat"  „<NAME>S CHAT“ + user: nachricht
    "error"  Windows-Fenster X.exe ❌ …      "achievement"  🏆 ACHIEVEMENT + Text
    "rating" Titel + Sterne (text2 = Anzahl 0–5)
    "label"  kleines Themen-Label oben links (wie „POST FÜR HUGO“)
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
FONT_B = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
ASSETS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")
MARK = "TWITCHMAINI"
PURPLE = (124, 58, 237, 255)
DARK = (26, 18, 48, 235)
YELLOW = (255, 225, 77, 255)


def f(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, size)


def emoji(ch, size):
    ef = ImageFont.truetype(EMOJI, 109)
    im = Image.new("RGBA", (136, 128), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, 0), ch, font=ef, embedded_color=True)
    im = im.crop(im.getbbox() or (0, 0, 136, 128))
    return im.resize((int(size * im.width / im.height), size), Image.LANCZOS)


def twitch_logo(size):
    """Twitch-Glitch-Logo (lila Sprechblase mit Augen) als Sticker mit weißem Rand, Höhe = size."""
    from PIL import ImageFilter
    S = 2400 / 2800; k = 4
    W, H = int(2400 * 0.1 * k), int(2800 * 0.1 * k)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); sc = W / 2400
    P = lambda pts: [(x * sc, y * sc) for x, y in pts]
    d.polygon(P([(500, 0), (0, 500), (0, 2300), (600, 2300), (600, 2800), (1100, 2300), (1500, 2300), (2400, 1400), (2400, 0)]), fill=(145, 70, 255, 255))
    d.polygon(P([(600, 200), (2200, 200), (2200, 1300), (1800, 1700), (1400, 1700), (1050, 2050), (1050, 1700), (600, 1700)]), fill=(255, 255, 255, 255))
    for x0 in (1150, 1700):
        d.rectangle(P([(x0, 550), (x0 + 200, 1150)]), fill=(145, 70, 255, 255))
    im = im.resize((int(size * W / H), size), Image.LANCZOS)
    pad = max(4, size // 10); a = im.split()[3]
    st = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    m = Image.new("L", st.size, 0); m.paste(a, (pad, pad)); m = m.filter(ImageFilter.MaxFilter(2 * (pad // 2) + 1))
    wh = Image.new("RGBA", st.size, (255, 255, 255, 255)); wh.putalpha(m); st.alpha_composite(wh); st.alpha_composite(im, (pad, pad))
    return st


def fox(size, alpha=255):
    im = Image.open(os.path.join(ASSETS, "fuchs-skizze.png")).convert("RGBA").resize((size, size), Image.LANCZOS)
    if alpha < 255:
        a = im.getchannel("A").point(lambda v: v * alpha // 255); im.putalpha(a)
    return im


def mark_img(size=30, alpha=255):
    """„🦊 TWITCHMAINI“ als kleines Bild."""
    ft = f(size)
    tw = ImageDraw.Draw(Image.new("L", (1, 1))).textbbox((0, 0), MARK, font=ft)[2]
    ic = fox(int(size * 1.15), alpha)
    im = Image.new("RGBA", (ic.width + 10 + tw, ic.height), (0, 0, 0, 0))
    im.alpha_composite(ic, (0, 0))
    ImageDraw.Draw(im).text((ic.width + 10, (ic.height - size) // 2 - size // 8), MARK, font=ft, fill=(255, 255, 255, alpha))
    return im


def bar(out, y, left="", right="", h=40):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rectangle([0, y - h // 2, W, y + h // 2], fill=PURPLE)
    d.rectangle([0, y - h // 2, W, y - h // 2 + 3], fill=(255, 255, 255, 90))      # feine Lichtkante
    fs = max(22, int(h * 0.5))
    ft = f(fs)
    if left:
        lw = d.textbbox((0, 0), left.upper(), font=ft)[2]
        d.text((270 - lw // 2, y - fs // 2 - 3), left.upper(), font=ft, fill=(255, 255, 255, 240))   # Mitte linke Hälfte
    if right:
        tw = d.textbbox((0, 0), right.upper(), font=ft)[2]
        d.text((810 - tw // 2, y - fs // 2 - 3), right.upper(), font=ft, fill=(255, 255, 255, 240))    # Mitte rechte Hälfte (vor den Buttons)
    m = mark_img(int(fs * 1.1))
    img.alpha_composite(m, ((W - m.width) // 2, y - m.height // 2))
    img.save(out)


def watermark(out, y, alpha=150, size=26):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    m = mark_img(size, alpha)
    img.alpha_composite(m, ((W - m.width) // 2, y))
    img.save(out)


def _box(w, h, r=22, fill=DARK, outline=PURPLE):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle([0, 0, w - 1, h - 1], r, fill=fill, outline=outline, width=4)
    return im


def card(out, kind, t1="", t2="", y=420, x=140, header="CHAT"):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if kind == "badge":            # 🎙 Name + Sprachwelle
        ft = f(40); tw = ImageDraw.Draw(img).textbbox((0, 0), t1, font=ft)[2]
        b = _box(tw + 270, 86, 43)
        d = ImageDraw.Draw(b)
        b.alpha_composite(emoji(t2 or "🎙️", 46), (24, 20))
        d.text((90, 18), t1, font=ft, fill="white")
        for i, hh in enumerate([16, 34, 52, 30, 44, 22, 38, 14]):
            cx = 110 + tw + i * 17
            d.rounded_rectangle([cx, 43 - hh // 2, cx + 8, 43 + hh // 2], 4, fill=(110, 255, 140, 255))
        img.alpha_composite(b, (x, y))
    elif kind == "chat":           # NAMES CHAT / user: msg
        size = 38
        d0 = ImageDraw.Draw(img)
        while True:                                # Schrift verkleinern, bis die Nachricht ins Kärtchen passt
            ft, fu = f(size, True), f(size)
            tw = d0.textbbox((0, 0), f"{t1}: {t2}", font=ft)[2]
            if tw + 60 <= 800 or size <= 24:
                break
            size -= 2
        b = _box(min(800, tw + 60), 130, 20)
        d = ImageDraw.Draw(b)
        d.text((28, 12), header.upper(), font=f(24), fill=(190, 170, 255, 255))
        d.text((28, 52), f"{t1}:", font=fu, fill=(150, 255, 160, 255))
        uw = d.textbbox((0, 0), f"{t1}: ", font=fu)[2]
        d.text((28 + uw, 52), t2, font=ft, fill="white")
        img.alpha_composite(b, (x, y))
    elif kind == "error":          # Windows-Fenster
        b = Image.new("RGBA", (620, 190), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
        d.rectangle([0, 0, 619, 189], fill=(240, 240, 240, 255), outline=(40, 40, 40, 255), width=3)
        d.rectangle([3, 3, 616, 46], fill=(0, 84, 166, 255))
        d.text((16, 8), t1, font=f(28, True), fill="white")
        d.rectangle([566, 9, 606, 41], fill=(200, 40, 40, 255)); d.text((577, 6), "×", font=f(30), fill="white")
        b.alpha_composite(emoji("❌", 56), (24, 94))
        d.text((100, 100), t2 or "Keine Rückmeldung.", font=f(36, True), fill=(20, 20, 20, 255))
        img.alpha_composite(b, (x, y))
    elif kind == "achievement":
        b = _box(760, 150, 24, outline=YELLOW); d = ImageDraw.Draw(b)
        b.alpha_composite(emoji("🏆", 84), (26, 33))
        d.text((140, 22), "ACHIEVEMENT FREIGESCHALTET", font=f(28), fill=YELLOW)
        d.text((140, 66), t1, font=f(44), fill="white")
        img.alpha_composite(b, ((W - 760) // 2 - 60, y))
    elif kind == "rating":
        n = int(t2 or 0)
        b = _box(560, 160, 24); d = ImageDraw.Draw(b)
        d.text((28, 18), t1, font=f(32), fill=(220, 210, 255, 255))
        for i in range(5):
            d.text((28 + i * 88, 64), "★", font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 72),
                   fill=YELLOW if i < n else (90, 80, 120, 255))
        img.alpha_composite(b, (x, y))
    elif kind == "label":
        ft = f(30); tw = ImageDraw.Draw(img).textbbox((0, 0), t1.upper(), font=ft)[2]
        b = _box(tw + 44, 58, 12, fill=(0, 0, 0, 200), outline=(0, 0, 0, 0))
        ImageDraw.Draw(b).text((22, 10), t1.upper(), font=ft, fill="white")
        img.alpha_composite(b, (x, y))
    else:
        extra(img, kind, t1, t2, y, x, header)
    if kind not in ("chatgpt", "mission", "failed", "wasted", "image"):   # weicher Schlagschatten = hochwertiger Look
        from PIL import ImageFilter
        a = img.getchannel("A").point(lambda v: int(v * 0.55)).filter(ImageFilter.GaussianBlur(14))
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); sh.putalpha(a)
        base = Image.new("RGBA", img.size, (0, 0, 0, 0)); base.alpha_composite(sh, (0, 10)); base.alpha_composite(img)
        img = base
    img.save(out)


def _circle_avatar(letter, size, color):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([0, 0, size - 1, size - 1], fill=color)
    ft = f(int(size * 0.5)); tw = d.textbbox((0, 0), letter, font=ft)
    d.text(((size - tw[2]) // 2, (size - tw[3]) // 2 - 4), letter, font=ft, fill="white")
    return im


def extra(img, kind, t1, t2, y, x, header="CHAT"):
    """Weitere Bausteine: Discord, iPhone, WhatsApp, Minecraft, GTA, Level-Up, Leben, Quest, Kill-Feed."""
    d0 = ImageDraw.Draw(img)
    if kind == "discord":                         # Discord-Nachricht: t1 = Name, t2 = Text
        b = Image.new("RGBA", (800, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
        d.rounded_rectangle([0, 0, 799, 149], 18, fill=(49, 51, 56, 245))
        b.alpha_composite(_circle_avatar(t1[:1].upper(), 84, (88, 101, 242, 255)), (22, 33))
        d.text((128, 28), t1, font=f(34, True), fill=(242, 63, 66, 255) if "mod" in t1.lower() else (255, 255, 255, 255))
        nw = d.textbbox((0, 0), t1, font=f(34, True))[2]
        d.text((140 + nw, 36), "Heute um 13:37", font=f(24, True), fill=(148, 155, 164, 255))
        d.text((128, 78), t2, font=f(36, True), fill=(219, 222, 225, 255))
        img.alpha_composite(b, (x, y))
    elif kind == "discord_join":                  # „→ t1 ist dem Sprachkanal beigetreten“
        b = Image.new("RGBA", (800, 90), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
        d.rounded_rectangle([0, 0, 799, 89], 16, fill=(49, 51, 56, 245))
        d.text((26, 18), "→", font=f(42), fill=(35, 165, 89, 255))
        d.text((86, 24), f"{t1}", font=f(34, True), fill="white")
        nw = d.textbbox((0, 0), t1, font=f(34, True))[2]
        d.text((96 + nw, 26), t2 or "ist dem Sprachkanal beigetreten", font=f(30, True), fill=(181, 186, 193, 255))
        img.alpha_composite(b, (x, y))
    elif kind == "thought":                       # Gedankenblase: t1 = Name (→ „NAMES GEDANKEN“), t2 = Gedanke
        ft = f(42); lines, cur = [], ""
        for w in t2.split():                      # Zeilenumbruch bei ~22 Zeichen
            if len(cur) + len(w) > 22 and cur:
                lines.append(cur); cur = w
            else:
                cur = (cur + " " + w).strip()
        lines.append(cur)
        tw = max(d0.textbbox((0, 0), l, font=ft)[2] for l in lines)
        bw, bh = tw + 110, 80 + 54 * len(lines)
        b = Image.new("RGBA", (bw + 40, bh + 90), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
        white = (255, 255, 255, 245)
        for i in range(7):                        # Wolken-Rand aus Kreisen
            cx = 30 + i * (bw - 60) / 6
            d.ellipse([cx - 38, -2, cx + 38, 70], fill=white); d.ellipse([cx - 38, bh - 70, cx + 38, bh + 2], fill=white)
        d.rounded_rectangle([0, 26, bw, bh - 26], 40, fill=white)
        d.ellipse([bw * 0.25 - 22, bh + 8, bw * 0.25 + 22, bh + 44], fill=white)       # kleine Denk-Kreise
        d.ellipse([bw * 0.25 - 50, bh + 52, bw * 0.25 - 28, bh + 74], fill=white)
        d.text((56, 22), (t1.upper() + ("' " if t1[-1:].lower() in "sxz" else "S ") + "GEDANKEN"), font=f(24), fill=(124, 58, 237, 255))   # Trymacs' statt TRYMACSS
        for i, l in enumerate(lines):
            d.text((56, 58 + i * 54), l, font=ft, fill=(25, 25, 30, 255))
        b.alpha_composite(emoji("💭", 46), (bw - 70, 10))
        img.alpha_composite(b, (x, y))
    elif kind == "receipt":                       # Kassenbon: t1 = "Posten|Preis;Posten|Preis", t2 = Summe (leer = keine Summenzeile), header = Ladenname
        items = [i.split("|") for i in t1.split(";") if i]
        mono = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 34)
        monob = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 44)
        hgt = 150 + 52 * len(items) + (110 if t2 else 20)
        b = Image.new("RGBA", (560, hgt + 24), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
        d.rectangle([0, 12, 559, hgt + 12], fill=(250, 248, 240, 255))
        for zx in range(0, 560, 24):                 # gezackte Papierkante oben/unten
            d.polygon([(zx, 12), (zx + 12, 0), (zx + 24, 12)], fill=(250, 248, 240, 255))
            d.polygon([(zx, hgt + 12), (zx + 12, hgt + 24), (zx + 24, hgt + 12)], fill=(250, 248, 240, 255))
        hd = header if header and header != "CHAT" else "KASSENBON"
        tw = d.textbbox((0, 0), hd, font=monob)[2]; d.text(((560 - tw) // 2, 34), hd, font=monob, fill=(20, 20, 20, 255))
        d.line([30, 100, 530, 100], fill=(60, 60, 60, 255), width=3)
        yy = 118
        for name, price in items:
            d.text((34, yy), name, font=mono, fill=(30, 30, 30, 255))
            tw = d.textbbox((0, 0), price, font=mono)[2]; d.text((526 - tw, yy), price, font=mono, fill=(30, 30, 30, 255))
            yy += 52
        if t2:
            d.line([30, yy + 8, 530, yy + 8], fill=(60, 60, 60, 255), width=3)
            d.text((34, yy + 24), "SUMME", font=monob, fill=(200, 20, 20, 255))
            tw = d.textbbox((0, 0), t2, font=monob)[2]; d.text((526 - tw, yy + 24), t2, font=monob, fill=(200, 20, 20, 255))
        b = b.rotate(-3, resample=Image.BICUBIC, expand=True)
        img.alpha_composite(b, (x, y))
    elif kind == "calc":                          # Taschenrechner: t1 = Rechnung, t2 = Ergebnis
        b = Image.new("RGBA", (620, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
        d.rounded_rectangle([0, 0, 619, 299], 36, fill=(28, 28, 30, 245), outline=(70, 70, 75, 255), width=4)
        d.text((36, 20), "RECHNER", font=f(24), fill=(255, 159, 10, 255))
        ft = f(44, True); tw = d.textbbox((0, 0), t1, font=ft)[2]
        d.text((584 - tw, 70), t1, font=ft, fill=(160, 160, 165, 255))
        fr = f(96); tw = d.textbbox((0, 0), t2, font=fr)[2]
        d.text((584 - tw, 140), t2, font=fr, fill="white")
        img.alpha_composite(b, (x, y))
    elif kind == "poll":                          # Instagram-Umfrage: t1 = Frage, t2 = "JA:97|NEIN:3"
        opts = [o.split(":") for o in (t2 or "JA:50|NEIN:50").split("|")]
        b = Image.new("RGBA", (700, 150 + 100 * len(opts)), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
        d.rounded_rectangle([0, 0, 699, b.height - 1], 34, fill=(255, 255, 255, 245))
        ft = f(38, True); words, lines, cur = t1.split(), [], ""
        for w in words:
            if len(cur) + len(w) > 26 and cur: lines.append(cur); cur = w
            else: cur = (cur + " " + w).strip()
        lines.append(cur)
        for i, l in enumerate(lines[:2]):
            tw = d.textbbox((0, 0), l, font=ft)[2]; d.text(((700 - tw) // 2, 26 + i * 46), l, font=ft, fill=(30, 30, 30, 255))
        for i, (lab, pct) in enumerate(opts):
            yy = 140 + i * 100; pc = int(pct) if pct.strip().isdigit() else -1   # "JA:-" = offene Umfrage ohne Prozente
            d.rounded_rectangle([34, yy, 666, yy + 76], 38, fill=(235, 235, 240, 255))
            if pc > 0:
                d.rounded_rectangle([34, yy, 34 + max(76, int(632 * pc / 100)), yy + 76], 38,
                                    fill=(168, 85, 247, 255) if i == 0 else (200, 200, 210, 255))
            d.text((64, yy + 16), lab, font=f(36), fill="white" if (i == 0 and pc > 0) else (40, 40, 40, 255))
            if pc >= 0:
                tw = d.textbbox((0, 0), f"{pc} %", font=f(34, True))[2]
                d.text((636 - tw, yy + 18), f"{pc} %", font=f(34, True), fill=(40, 40, 40, 255))
        img.alpha_composite(b, ((W - 700) // 2 - 50, y))
    elif kind == "flashback":                     # Rückblende-Label: t1 = Text (z. B. „<< VOR 10 MONATEN“)
        ft = f(44); tw = d0.textbbox((0, 0), t1, font=ft)[2]
        d0.rectangle([x - 20, y - 10, x + tw + 20, y + 60], fill=(0, 0, 0, 200))
        d0.text((x, y), t1, font=ft, fill="white")
    elif kind == "avatar":                        # kleines rundes Twitch-Profilbild + Name (für Line-ups): t1 = Login, t2 = Anzeigename
        sz = 104; ft = f(22)
        name = t2 or t1
        nw = d0.textbbox((0, 0), name, font=ft)[2]
        bw = max(sz + 12, nw + 20)
        b = Image.new("RGBA", (bw, sz + 52), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
        cx = (bw - sz - 12) // 2
        d.ellipse([cx, 0, cx + sz + 11, sz + 11], fill=PURPLE)
        pth = os.path.join(ASSETS, "streamer", t1.lower() + ".png")
        if os.path.exists(pth):
            pic = Image.open(pth).convert("RGBA").resize((sz, sz), Image.LANCZOS)
            m = Image.new("L", (sz, sz), 0); ImageDraw.Draw(m).ellipse([0, 0, sz - 1, sz - 1], fill=255); pic.putalpha(m)
            b.alpha_composite(pic, (cx + 6, 6))
        d.rounded_rectangle([(bw - nw) // 2 - 10, sz + 14, (bw + nw) // 2 + 10, sz + 50], 18, fill=DARK)
        d.text(((bw - nw) // 2, sz + 17), name, font=ft, fill="white")
        img.alpha_composite(b, (x - bw // 2, y))      # x = Mitte
    elif kind == "profile":                       # Streamer-Profil: t1 = Twitch-Name, t2 = "✅|Text" oder "❌|Text"
        st, txt = (t2.split("|", 1) + [""])[:2] if "|" in t2 else ("", t2)
        ring = {"✅": (60, 220, 110, 255), "❌": (240, 70, 70, 255), "😇": (255, 225, 77, 255)}.get(st, PURPLE)
        ft, fs = f(40), f(32, True)
        tw = max(d0.textbbox((0, 0), t1, font=ft)[2], d0.textbbox((0, 0), txt, font=fs)[2])
        b = Image.new("RGBA", (tw + 230, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
        d.rounded_rectangle([0, 10, tw + 229, 139], 64, fill=DARK, outline=ring, width=5)
        pth = os.path.join(ASSETS, "streamer", t1.lower() + ".png")
        if os.path.exists(pth):
            pic = Image.open(pth).convert("RGBA").resize((120, 120), Image.LANCZOS)
            m = Image.new("L", (120, 120), 0); ImageDraw.Draw(m).ellipse([0, 0, 119, 119], fill=255); pic.putalpha(m)
            d.ellipse([10, 10, 140, 140], fill=ring); b.alpha_composite(pic, (15, 15))
        d.text((165, 26), t1, font=ft, fill="white")
        d.text((165, 80), txt, font=fs, fill=(220, 220, 230, 255))
        if st:
            b.alpha_composite(emoji(st, 48), (98, 0))
        img.alpha_composite(b, (x, y))
    elif kind == "image":                         # beliebiges Bild (PNG): t1 = Pfad, t2 = Breite in px (optional)
        im = Image.open(t1).convert("RGBA")
        if t2:
            wdt = int(t2); im = im.resize((wdt, int(im.height * wdt / im.width)), Image.LANCZOS)
        img.alpha_composite(im, (x, y))
    elif kind == "chatgpt":                       # ChatGPT-Sprachmodus-Panel: t1 = Titel (optional)
        b = Image.new("RGBA", (W, 620), (0, 0, 0, 255)); d = ImageDraw.Draw(b)
        import numpy as np
        yy, xx = np.mgrid[0:300, 0:300].astype(np.float32) - 150
        r = np.sqrt(xx ** 2 + yy ** 2) / 150
        orb = np.zeros((300, 300, 4), np.uint8)
        orb[..., 0] = np.clip(170 + 85 * (1 - r) - 60 * (yy / 150), 0, 255)
        orb[..., 1] = np.clip(210 + 45 * (1 - r), 0, 255)
        orb[..., 2] = 255
        orb[..., 3] = (np.clip((1 - r) * 12, 0, 1) * 255).astype(np.uint8)
        glow = Image.fromarray(orb, "RGBA")
        from PIL import ImageFilter
        b.alpha_composite(glow.resize((420, 420)).filter(ImageFilter.GaussianBlur(30)), ((W - 420) // 2, 60))
        b.alpha_composite(glow, ((W - 300) // 2, 120))
        lab = t1 or "ChatGPT · Sprachmodus"; lw = d.textbbox((0, 0), lab, font=f(32, True))[2]
        d.text(((W - lw) // 2, 470), lab, font=f(32, True), fill=(200, 200, 210, 255))
        img.alpha_composite(b, (0, y))
    elif kind == "slap":                          # Comic-Treffer: Zackenstern + „SLAP!“ (t1) + Emojis (t2, z. B. "🍑🖐️")
        import math
        b = Image.new("RGBA", (560, 460), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
        cx, cy, pts = 280, 230, []
        for i in range(28):
            r = 220 if i % 2 == 0 else 140
            a = i * math.pi / 14
            pts.append((cx + r * math.cos(a) * 1.15, cy + r * math.sin(a) * 0.95))
        d.polygon(pts, fill=(255, 60, 60, 255))
        d.polygon([(cx + (px - cx) * 0.8, cy + (py - cy) * 0.8) for px, py in pts], fill=(255, 225, 60, 255))
        ft = f(110); txt = t1 or "SLAP!"; tw = d.textbbox((0, 0), txt, font=ft)[2]
        d.text((cx - tw // 2, cy - 75), txt, font=ft, fill="white", stroke_width=9, stroke_fill="black")
        for i, ch in enumerate(list(t2 or "")):
            if ch.strip() and ord(ch) > 0x2000 and ch not in "\ufe0f":
                b.alpha_composite(emoji(ch, 90), (40 + i * 380 // max(1, len(t2)), 340))
        img.alpha_composite(b.rotate(-8, resample=Image.BICUBIC, expand=False), (x, y))
    elif kind == "chatstack":                     # mehrere Chat-Nachrichten untereinander: t2 = "name:text|name:text|…"
        msgs = [m.split(":", 1) for m in t2.split("|") if ":" in m]
        cols = [(150, 255, 160, 255), (255, 140, 200, 255), (120, 200, 255, 255), (255, 210, 90, 255), (190, 160, 255, 255)]
        ft, fu = f(36, True), f(36)
        lh = 58
        wmax = max(d0.textbbox((0, 0), f"{n}: {t}", font=ft)[2] for n, t in msgs)
        b = _box(min(820, wmax + 60), 64 + lh * len(msgs), 20); d = ImageDraw.Draw(b)
        d.text((28, 14), (t1 or "CHAT").upper(), font=f(24), fill=(190, 170, 255, 255))
        for i, (n, t) in enumerate(msgs):
            yy = 52 + i * lh
            d.text((28, yy), f"{n}:", font=fu, fill=cols[i % len(cols)])
            nw = d.textbbox((0, 0), f"{n}: ", font=fu)[2]
            d.text((28 + nw, yy), t, font=ft, fill="white")
        img.alpha_composite(b, (x, y))
    elif kind == "twitchchat":                    # Echter Twitch-Chat-Look (Maki 29.12.2026): t2 = "name:text|name:text|…"
        # Nur einblenden, wenn der Streamer den Chat erwähnt! Nur echte Nachrichten mit echten Namen.
        msgs = [m.split(":", 1) for m in t2.split("|") if ":" in m]
        tcols = [(255, 69, 0), (30, 144, 255), (154, 205, 50), (218, 165, 32), (138, 43, 226), (255, 105, 180), (0, 255, 127), (210, 105, 30)]
        PW = 780                                   # schmale Variante: Überschrift "COACHS CHAT~520" -> 520 px breit
        if t1 and "~" in t1:
            t1, w_ = t1.rsplit("~", 1); PW = int(w_)
        fs = 34 if PW >= 700 else 28
        fn = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", fs)
        fm = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Regular.otf", fs)
        fh = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", 26 if PW >= 700 else 22)
        PAD, LH = (26, 46) if PW >= 700 else (18, 38)
        lines = []                                 # (zeilen) pro Nachricht, mit Umbruch
        for i, (n, t) in enumerate(msgs):
            n, t = n.strip(), t.strip(); col = tcols[sum(map(ord, n)) % len(tcols)] + (255,)
            nw = d0.textbbox((0, 0), n + ": ", font=fn)[2] if n else -44   # ohne Namen (kein Chat-Mitschnitt): nur Text
            words, cur, rows, avail = t.split(), "", [], PW - 2 * PAD - nw - 44
            for w in words:
                test = (cur + " " + w).strip()
                if d0.textbbox((0, 0), test, font=fm)[2] > avail and cur:
                    rows.append(cur); cur, avail = w, PW - 2 * PAD
                else:
                    cur = test
            rows.append(cur); lines.append((n, col, nw, rows))
        body = sum(len(r[3]) for r in lines) * LH + (len(lines) - 1) * 12
        HH, FH = 62, 92
        ph = HH + 22 + body + 22 + FH
        b = Image.new("RGBA", (PW, ph), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
        d.rounded_rectangle([0, 0, PW - 1, ph - 1], 14, fill=(24, 24, 27, 245), outline=(47, 47, 53, 255), width=2)
        d.text((PW // 2, HH // 2), (t1 or "STREAM-CHAT"), font=fh, fill=(239, 239, 241, 255), anchor="mm")
        d.line([0, HH, PW, HH], fill=(47, 47, 53, 255), width=2)
        yy = HH + 22
        for n, col, nw, rows in lines:
            bx = PAD                                # kleines Sub-Badge wie bei Twitch
            x0 = bx + 44
            if n:
                d.rounded_rectangle([bx, yy + 8, bx + 30, yy + 38], 5, fill=(145, 71, 255, 255))
                d.polygon([(bx + 15, yy + 12), (bx + 26, yy + 23), (bx + 15, yy + 34), (bx + 4, yy + 23)], fill=(255, 255, 255, 255))
                d.text((x0, yy), n, font=fn, fill=col)
                d.text((x0 + d0.textbbox((0, 0), n, font=fn)[2], yy), ":", font=fm, fill=(239, 239, 241, 255))
            for k, r in enumerate(rows):
                d.text(((x0 + nw) if k == 0 else PAD, yy), r, font=fm, fill=(239, 239, 241, 255)); yy += LH
            yy += 12
        fy = ph - FH + 14                           # Eingabefeld + Chat-Button
        d.rounded_rectangle([PAD, fy, PW - PAD - 140, fy + 62], 10, fill=(31, 31, 35, 255), outline=(83, 83, 95, 255), width=2)
        d.text((PAD + 20, fy + 31), "Nachricht senden", font=fm, fill=(173, 173, 184, 255), anchor="lm")
        d.rounded_rectangle([PW - PAD - 120, fy, PW - PAD, fy + 62], 10, fill=(145, 71, 255, 255))
        d.text((PW - PAD - 60, fy + 31), "Chat", font=fn, fill="white", anchor="mm")
        img.alpha_composite(b, ((W - PW) // 2 if x is None or x == "" else x, y))
    elif kind == "discord_leave":                 # „← t1 hat den Sprachkanal verlassen“
        b = Image.new("RGBA", (800, 90), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
        d.rounded_rectangle([0, 0, 799, 89], 16, fill=(49, 51, 56, 245))
        d.text((26, 18), "←", font=f(42), fill=(242, 63, 66, 255))
        d.text((86, 24), f"{t1}", font=f(34, True), fill="white")
        nw = d.textbbox((0, 0), t1, font=f(34, True))[2]
        d.text((96 + nw, 26), t2 or "hat den Sprachkanal verlassen", font=f(30, True), fill=(181, 186, 193, 255))
        img.alpha_composite(b, (x, y))
    elif kind == "iphone":                        # iOS-Banner: t1 = App/Absender, t2 = Text
        b = Image.new("RGBA", (800, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
        d.rounded_rectangle([0, 0, 799, 169], 40, fill=(245, 245, 247, 235))
        d.rounded_rectangle([26, 40, 116, 130], 22, fill=(52, 199, 89, 255))
        b.alpha_composite(emoji("💬", 54), (44, 58))
        d.text((140, 34), t1, font=f(34, True), fill=(20, 20, 20, 255))
        d.text((700, 38), "jetzt", font=f(26, True), fill=(130, 130, 135, 255))
        d.text((140, 86), t2, font=f(34, True), fill=(40, 40, 40, 255))
        img.alpha_composite(b, ((W - 800) // 2 - 50, y))
    elif kind == "whatsapp":                      # grüne Sprechblase: t1 = Text, t2 = Uhrzeit
        ft = f(40, True); tw = d0.textbbox((0, 0), t1, font=ft)[2]
        b = Image.new("RGBA", (tw + 150, 110), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
        d.rounded_rectangle([0, 0, tw + 149, 109], 26, fill=(0, 92, 75, 245))
        d.text((28, 26), t1, font=ft, fill="white")
        d.text((tw + 46, 64), (t2 or "13:37") + " ✓✓", font=f(22, True), fill=(83, 189, 235, 255))
        img.alpha_composite(b, (x, y))
    elif kind == "minecraft":                     # „Fortschritt erzielt!“: t1 = Titel, t2 = Emoji
        b = Image.new("RGBA", (700, 140), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
        d.rectangle([0, 0, 699, 139], fill=(33, 33, 33, 245), outline=(85, 85, 85, 255), width=6)
        b.alpha_composite(emoji(t2 or "🏆", 74), (26, 33))
        d.text((128, 24), "Fortschritt erzielt!", font=f(32, True), fill=(255, 255, 85, 255))
        d.text((128, 72), t1, font=f(36, True), fill="white")
        img.alpha_composite(b, (W - 700 - 140, y))
    elif kind in ("mission", "failed", "wasted"):  # GTA: „MISSION PASSED“ / „MISSION FAILED“ / „WASTED“
        big = {"wasted": "WASTED", "failed": t1 or "MISSION FAILED"}.get(kind, t1 or "MISSION PASSED")
        col = (200, 30, 30, 255) if kind in ("wasted", "failed") else (255, 205, 50, 255)
        # dunkles, weich auslaufendes Band quer übers Bild (wie im Spiel)
        band = Image.new("RGBA", (W, 300), (0, 0, 0, 0)); bd = ImageDraw.Draw(band)
        for i in range(300):
            a = int(170 * max(0.0, 1 - abs(i - 150) / 150) ** 0.6)
            bd.line([(0, i), (W, i)], fill=(0, 0, 0, a))
        img.alpha_composite(band, (0, y - 70))
        ft = f(110); tw = d0.textbbox((0, 0), big, font=ft)[2]
        d0.text(((W - tw) // 2, y), big, font=ft, fill=col, stroke_width=8, stroke_fill="black")
        if t2:
            ft2 = f(54); tw2 = d0.textbbox((0, 0), t2, font=ft2)[2]
            d0.text(((W - tw2) // 2, y + 140), t2, font=ft2, fill="white", stroke_width=5, stroke_fill="black")
    elif kind == "levelup":                       # LEVEL UP! + XP-Balken: t1 = Text, t2 = Level
        b = _box(700, 170, 24, outline=(80, 220, 255, 255)); d = ImageDraw.Draw(b)
        d.text((30, 16), f"LEVEL UP!  →  LVL {t2 or 2}", font=f(40), fill=(80, 220, 255, 255))
        d.text((30, 70), t1, font=f(32, True), fill="white")
        d.rounded_rectangle([30, 122, 670, 146], 12, fill=(60, 50, 90, 255))
        d.rounded_rectangle([30, 122, 640, 146], 12, fill=(80, 220, 255, 255))
        img.alpha_composite(b, (x, y))
    elif kind == "health":                        # Herzen-Leiste: t1 = Name, t2 = volle Herzen (0–5)
        n = int(t2 or 1)
        b = _box(560, 130, 22); d = ImageDraw.Draw(b)
        d.text((26, 12), t1, font=f(30), fill=(220, 210, 255, 255))
        for i in range(5):
            b.alpha_composite(emoji("❤️" if i < n else "🖤", 54), (26 + i * 100, 58))
        img.alpha_composite(b, (x, y))
    elif kind == "google":                        # Google-Suche: t1 = Suchanfrage, t2 = Antwort-Snippet ("" = nur Suchleiste)
        bw = 660; ft = f(36, True)
        lines, cur = [], ""
        for w in (t2 or "").split():
            if len(cur) + len(w) > 30 and cur: lines.append(cur); cur = w
            else: cur = (cur + " " + w).strip()
        if cur: lines.append(cur)
        bh = 100 + (60 + 50 * len(lines) if lines else 0)
        b = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
        d.rounded_rectangle([0, 0, bw - 1, 88], 44, fill=(255, 255, 255, 250), outline=(218, 220, 224, 255), width=3)
        gx = 30
        for ch, col in zip("Google", [(66, 133, 244), (234, 67, 53), (251, 188, 5), (66, 133, 244), (52, 168, 83), (234, 67, 53)]):
            d.text((gx, 22), ch, font=f(34), fill=col + (255,)); gx += d.textbbox((0, 0), ch, font=f(34))[2]
        d.line([gx + 16, 20, gx + 16, 68], fill=(218, 220, 224, 255), width=3)
        d.text((gx + 34, 24), t1, font=f(32, True), fill=(32, 33, 36, 255))
        d.ellipse([bw - 66, 26, bw - 38, 54], outline=(66, 133, 244, 255), width=5)         # Lupe
        d.line([bw - 42, 50, bw - 28, 64], fill=(66, 133, 244, 255), width=6)
        if lines:
            d.rounded_rectangle([0, 104, bw - 1, bh - 1], 24, fill=(255, 255, 255, 250))
            d.text((28, 116), "Hervorgehobenes Snippet", font=f(22, True), fill=(95, 99, 104, 255))
            for i, l in enumerate(lines):
                d.text((28, 150 + i * 50), l, font=ft, fill=(32, 33, 36, 255))
        img.alpha_composite(b, (x, y))
    elif kind == "rule":                          # Regel-/Listen-Karte: t1 = "📜|ÜBERSCHRIFT", t2 = Zeilen mit | getrennt ("✅ Text" / "❌ Text")
        icon, head = (t1.split("|", 1) + [""])[:2] if "|" in t1 else ("", t1)
        lines = [l for l in t2.split("|") if l]
        ft = f(40, True)
        tw = max([d0.textbbox((0, 0), l[2:] if l[:1] in "✅❌" else l, font=ft)[2] + (60 if l[:1] in "✅❌" else 0) for l in lines] + [d0.textbbox((0, 0), head, font=f(28))[2] + 60])
        bw, bh = max(520, tw + 70), 80 + 58 * len(lines)
        b = _box(bw, bh, 22, fill=(20, 16, 10, 238), outline=(214, 170, 80, 255)); d = ImageDraw.Draw(b)
        hx = 26
        if icon:
            b.alpha_composite(emoji(icon, 34), (24, 18)); hx = 70
        d.text((hx, 20), head, font=f(28), fill=(214, 170, 80, 255))
        for i, l in enumerate(lines):
            yy = 66 + i * 58; xx = 28
            if l[:1] in "✅❌":
                b.alpha_composite(emoji(l[:1], 40), (28, yy + 4)); xx = 84; l = l[1:].strip()
            d.text((xx, yy), l, font=ft, fill="white")
        img.alpha_composite(b, (x, y))
    elif kind == "slot":                          # Slot-Maschine: t1 = Überschrift, t2 = "A|B|C" (Text oder Emoji je Walze)
        reels = (t2.split("|") + ["", "", ""])[:3]
        bw, bh = 620, 270
        b = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
        d.rounded_rectangle([0, 0, bw - 1, bh - 1], 30, fill=(120, 10, 20, 245), outline=(255, 205, 50, 255), width=7)
        hw = d.textbbox((0, 0), t1, font=f(34))[2]
        d.text(((bw - hw) // 2, 14), t1, font=f(34), fill=(255, 225, 77, 255))
        for i in range(12):                                   # Lämpchen oben
            cx = 30 + i * (bw - 60) / 11
            d.ellipse([cx - 5, 60, cx + 5, 70], fill=(255, 240, 150, 255) if i % 2 == 0 else (255, 120, 60, 255))
        for i, r in enumerate(reels):
            x0 = 28 + i * 194
            d.rounded_rectangle([x0, 84, x0 + 176, 246], 16, fill=(250, 248, 240, 255), outline=(40, 0, 0, 255), width=4)
            if r and len(r) <= 2 and not r.isalnum():
                e = emoji(r, 90); b.alpha_composite(e, (x0 + 88 - e.width // 2, 120))
            else:
                fs = 40
                while d.textbbox((0, 0), r, font=f(fs))[2] > 160 and fs > 20: fs -= 2
                rw = d.textbbox((0, 0), r, font=f(fs))[2]
                d.text((x0 + 88 - rw // 2, 165 - fs // 2 - 4), r, font=f(fs), fill=(200, 20, 30, 255))
        img.alpha_composite(b, (x, y))
    elif kind == "pill":                          # ghgott-Titel-Pille oben links: t1 = kleines lila Tag (Streamer), t2 = Titel, header = Emoji
        ft1, ft2 = f(30), f(46, True)
        tag = t1 if t1.startswith("@") else t1.upper()   # „@kanal“ bleibt klein geschrieben + Twitch-Logo-Sticker davor
        tl = twitch_logo(72).rotate(-10, expand=True, resample=Image.BICUBIC) if t1.startswith("@") else None
        oy = 20 if tl else 0
        w1 = d0.textbbox((0, 0), tag, font=ft1)[2] + (tl.width - 10 if tl else 0); w2 = d0.textbbox((0, 0), t2, font=ft2)[2]
        ic = emoji(header, 52) if header and header != "CHAT" else None
        bw = max(w2 + 40 + (ic.width + 12 if ic else 0), w1 + 40)
        b = Image.new("RGBA", (bw + 10, 176 + oy), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
        tx = (bw - w1) // 2
        d.rounded_rectangle([tx - 16 + (tl.width // 2 if tl else 0), oy, (bw + w1) // 2 + 16, oy + 44], 22, fill=PURPLE)
        d.rounded_rectangle([0, oy + 36, bw, oy + 132], 26, fill=(255, 255, 255, 250), outline=PURPLE, width=5)
        if tl: b.alpha_composite(tl, (tx - 10, 0)); tx += tl.width - 10
        d.text((tx, oy + 6), tag, font=ft1, fill="white")
        xx = 24
        if ic: b.alpha_composite(ic, (20, oy + 58)); xx = 20 + ic.width + 14
        d.text((xx, oy + 60), t2, font=ft2, fill=(30, 20, 60, 255))
        # Kein Kanal-Name mehr unter der Pille (Maki 25.12.2026: Überschrift + Thema ja, „twitchmaini“ nein)
        img.alpha_composite(b, (x, y))
    elif kind == "sticker":                       # Sticker/Icon an Schlüsselwort: t1 = Emoji ODER Text (Comic-Burst), t2 = Größe
        sz = int(t2 or 120)
        if t1 and t1.lower().endswith(".png"):   # Icon-Datei (z. B. von Flaticon) mit weißem Sticker-Rand + Schatten
            from PIL import ImageFilter
            ic = Image.open(t1).convert("RGBA"); ic.thumbnail((sz, sz))
            pad = 16; a = ic.split()[3]
            st = Image.new("RGBA", (ic.width + 2 * pad, ic.height + 2 * pad), (0, 0, 0, 0))
            m = Image.new("L", st.size, 0); m.paste(a, (pad, pad)); m = m.filter(ImageFilter.MaxFilter(2 * (pad // 2) + 1))
            sh = Image.new("RGBA", st.size, (0, 0, 0, 0)); sh.putalpha(m.filter(ImageFilter.GaussianBlur(8)).point(lambda v: v * 0.5))
            st.alpha_composite(sh, (6, 8)); wh = Image.new("RGBA", st.size, (255, 255, 255, 255)); wh.putalpha(m)
            st.alpha_composite(wh); st.alpha_composite(ic, (pad, pad))
            img.alpha_composite(st, (x - st.width // 2, y))
        elif t1 and not t1[0].isalnum():
            e = emoji(t1, sz); img.alpha_composite(e, (x - e.width // 2, y))
        else:
            ft = f(int(sz * 0.42)); tw = d0.textbbox((0, 0), t1, font=ft)[2]
            import math
            b = Image.new("RGBA", (tw + 120, int(sz * 1.2)), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
            cx, cy, R = b.width / 2, b.height / 2, min(b.width, b.height) / 2
            pts = [(cx + (b.width / 2 - 4) * (1 if i % 2 == 0 else 0.72) * math.cos(i * math.pi / 9),
                    cy + (b.height / 2 - 4) * (1 if i % 2 == 0 else 0.72) * math.sin(i * math.pi / 9)) for i in range(18)]
            d.polygon(pts, fill=(255, 225, 77, 255), outline=(20, 20, 20, 255))
            d.text((cx - tw / 2, cy - sz * 0.25), t1, font=ft, fill=(200, 20, 30, 255), stroke_width=3, stroke_fill="white")
            img.alpha_composite(b, (x - b.width // 2, y))
    elif kind == "quest":                         # NEUE QUEST: t1 = Ziel
        b = _box(760, 140, 14, fill=(20, 16, 10, 235), outline=(214, 170, 80, 255)); d = ImageDraw.Draw(b)
        b.alpha_composite(emoji("❗", 34), (24, 16))
        d.text((66, 16), "NEUE QUEST", font=f(30), fill=(214, 170, 80, 255))
        d.text((28, 64), t1, font=f(40, True), fill="white")
        img.alpha_composite(b, (x, y))
    elif kind == "killfeed":                      # „t1 ⚔ t2“ oben rechts (innerhalb Safe Zone)
        ft = f(34, True); txt = f"{t1}  →  {t2}"; tw = d0.textbbox((0, 0), txt, font=ft)[2]
        b = Image.new("RGBA", (tw + 40, 64), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
        d.rounded_rectangle([0, 0, tw + 39, 63], 10, fill=(0, 0, 0, 170))
        d.text((20, 12), txt, font=ft, fill="white")
        img.alpha_composite(b, (900 - tw - 40, y))


if __name__ == "__main__":   # Vorschau aller Elemente
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else "ui_preview.png"
    base = Image.new("RGBA", (W, H), (70, 70, 80, 255))
    tmp = "/tmp/ui_prev"; os.makedirs(tmp, exist_ok=True)
    bar(f"{tmp}/a.png", 960, "Redo", "Marli"); watermark(f"{tmp}/b.png", 1500)
    card(f"{tmp}/c.png", "badge", "Kira", "🤖", 300); card(f"{tmp}/d.png", "chat", "leon61_", "mein hund heisst kira", 420)
    card(f"{tmp}/e.png", "error", "Kira.exe", "Keine Rückmeldung.", 600); card(f"{tmp}/f.png", "achievement", "KI-Therapeutin überfordert", "", 1100)
    card(f"{tmp}/g.png", "rating", "Therapie-Bewertung", "5", 1300); card(f"{tmp}/h.png", "label", "Redos Therapeutin", "", 260)
    extras = [("discord", "Kira", "Geh mal zu einem Therapeuten", 300), ("discord_join", "Kira", "", 470),
              ("iphone", "Kira", "Du bist doch mein Therapeut!", 580), ("whatsapp", "Ich versteh die Welt nicht", "02:14", 770),
              ("minecraft", "Therapie ohne Therapeut", "🧠", 900), ("mission", "MISSION PASSED", "RESPECT +", 1060), ("failed", "", "Redo hat den Ball verloren.", 1200),
              ("levelup", "Emotional unlocked", "3", 1260), ("health", "Kiras Nerven", "1", 1450), ("quest", "Finde einen echten Therapeuten", "", 1600),
              ("killfeed", "Redo", "Kira", 230), ("thought", "Marli", "Was labert der für 'ne Scheiße…", 1700)]
    base2 = Image.new("RGBA", (W, H), (70, 70, 80, 255))
    for i, (k, a, b, yy) in enumerate(extras):
        card(f"{tmp}/x{i}.png", k, a, b, yy); base2.alpha_composite(Image.open(f"{tmp}/x{i}.png"))
    base2.convert("RGB").resize((540, 960)).save(o.replace(".png", "_2.png"))
    for n in "abcdefgh":
        base.alpha_composite(Image.open(f"{tmp}/{n}.png"))
    base.convert("RGB").resize((540, 960)).save(o)
