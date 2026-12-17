#!/usr/bin/env python3
"""Clickbait-Thumbnail im festen „Jackpot/Casino“-Stil (Makis Vorlage ab 17.12.2026).

Für JEDES bearbeitete Video: Querformat 1280x720 (YouTube) + Hochformat 2160x3840 (Shorts/TikTok, YouTube-Maximum 9:16).
Look: knallige Studio-/Stream-Kulisse, goldene Lichtstrahlen + Glow aus der Mitte, Geld-/Emoji-Regen,
freigestellte Personen mit dickem weißen Rand + Schatten, Zeile 1 weiß/schwarz, Zeile 2 RIESIG gelb mit rotem Rand,
großes Themen-Emoji (Standard 🎰), roter Pfeil + schräger Banner-Text.

Aufruf:  python3 thumbnail.py config.json
{
  "bg": "frame.png",                 # Standbild als Hintergrund (wird geblurrt + gesättigt)
  "bg_crop": [240, 0, 1680, 620],    # optional, Pixel [x0, y0, x1, y1]
  "left":  {"frame": "f1.png", "crop": [0, 60, 1920, 1000]},   # Person(en) links/unten – wird automatisch freigestellt (rembg)
  "right": {"frame": "f2.png", "crop": [380, 150, 1450, 1000]}, # Person rechts/oben (optional)
  "line1": "CORONA =", "line2": "JACKPOT?!",
  "emoji": "🎰",                     # großes Themen-Emoji
  "tag": "4 WOCHEN FREI!",           # schräger Banner neben dem Pfeil
  "rain": ["🪙", "💰", "💵"],        # Emoji-Regen (z. B. ["🔥","💢"] bei Rage, ["😂","💀"] bei Lachern)
  "out": "/pfad/name"                # erzeugt name-thumbnail.jpg + name-thumbnail-hoch.jpg
}
"""
import json, math, os, random, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ui_cards import emoji  # noqa: E402
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont  # noqa: E402

FB = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"


def cutout(spec, cache):
    """Person aus einem Standbild freistellen (rembg, u2net_human_seg)."""
    key = json.dumps(spec, sort_keys=True)
    if key in cache:
        return cache[key]
    from rembg import new_session, remove
    sess = cache.setdefault("_s", new_session("u2net_human_seg"))
    im = Image.open(spec["frame"]).convert("RGB")
    if spec.get("crop"):
        im = im.crop(tuple(spec["crop"]))
    out = remove(im, session=sess)
    cache[key] = out
    return out


def sticker(im, h, stroke):
    im = im.crop(im.getbbox()); im = im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
    a = im.getchannel("A").point(lambda v: 255 if v > 100 else 0)
    big = Image.new("RGBA", (im.width + 4 * stroke, im.height + 4 * stroke), (0, 0, 0, 0))
    m = Image.new("L", big.size, 0); m.paste(a, (2 * stroke, 2 * stroke)); m = m.filter(ImageFilter.MaxFilter(stroke * 2 + 1))
    sh = Image.new("RGBA", big.size, (0, 0, 0, 0)); sh.putalpha(m.point(lambda v: int(v * 0.7))); sh = sh.filter(ImageFilter.GaussianBlur(stroke * 1.5))
    out = Image.new("RGBA", big.size, (0, 0, 0, 0)); out.alpha_composite(sh, (stroke // 2, stroke))
    wh = Image.new("RGBA", big.size, (255, 255, 255, 255)); wh.putalpha(m); out.alpha_composite(wh)
    out.alpha_composite(im, (2 * stroke, 2 * stroke))
    return out


def text(t, size, fill, stroke, sw, rot=0):
    f = ImageFont.truetype(FB, size); bb = ImageDraw.Draw(Image.new("RGBA", (1, 1))).textbbox((0, 0), t, font=f, stroke_width=sw)
    im = Image.new("RGBA", (bb[2] - bb[0] + 40, bb[3] - bb[1] + 40), (0, 0, 0, 0))
    sh = im.copy(); ImageDraw.Draw(sh).text((20 - bb[0] + 8, 20 - bb[1] + 10), t, font=f, fill=(0, 0, 0, 200), stroke_width=sw, stroke_fill=(0, 0, 0, 200))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    ImageDraw.Draw(im).text((20 - bb[0], 20 - bb[1]), t, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke)
    return im.rotate(rot, expand=True, resample=Image.BICUBIC)


def fit_text(t, size, maxw, *a, **k):
    im = text(t, size, *a, **k)
    while im.width > maxw and size > 20:
        size = int(size * 0.92); im = text(t, size, *a, **k)
    return im


def arrow(L, th, rot):
    im = Image.new("RGBA", (L + 20, th * 3 + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im); y = im.height // 2
    pts = [(10, y - th // 2), (L - th * 1.6, y - th // 2), (L - th * 1.6, y - th * 1.4), (L + 10, y),
           (L - th * 1.6, y + th * 1.4), (L - th * 1.6, y + th // 2), (10, y + th // 2)]
    d.polygon(pts, fill=(235, 20, 30, 255), outline="white", width=max(4, th // 6))
    return im.rotate(rot, expand=True, resample=Image.BICUBIC)


def render(cfg, W, H, out, cache):
    random.seed(4)
    vert = H > W
    bg = Image.open(cfg["bg"]).convert("RGB")
    if cfg.get("bg_crop"):
        bg = bg.crop(tuple(cfg["bg_crop"]))
    s = max(W / bg.width, H / bg.height); bg = bg.resize((int(bg.width * s) + 1, int(bg.height * s) + 1))
    bg = bg.crop(((bg.width - W) // 2, 0, (bg.width - W) // 2 + W, H)).filter(ImageFilter.GaussianBlur(max(3, W // 250)))
    bg = ImageEnhance.Color(bg).enhance(1.5); bg = ImageEnhance.Brightness(bg).enhance(0.6)
    img = bg.convert("RGBA")
    # goldene Lichtstrahlen + Glow
    rays = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(rays)
    cx, cy = W * 0.5, H * 0.42; R = max(W, H) * 1.5
    for i in range(24):
        a0 = i * 2 * math.pi / 24; a1 = a0 + math.pi / 40
        d.polygon([(cx, cy), (cx + R * math.cos(a0), cy + R * math.sin(a0)), (cx + R * math.cos(a1), cy + R * math.sin(a1))], fill=(255, 200, 40, 70))
    img.alpha_composite(rays.filter(ImageFilter.GaussianBlur(4)))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([cx - W * .35, cy - H * .3, cx + W * .35, cy + H * .3], fill=(255, 190, 30, 120))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(min(W, H) * 0.12)))
    # Emoji-Regen (Dichte unabhängig von der Auflösung)
    k = min(W, H) / (1080 if vert else 720)
    rain = cfg.get("rain", ["🪙", "💰", "💵", "🪙"])
    for _ in range(int(W * H / (30000 * k * k))):
        e = emoji(random.choice(rain), random.randint(int(min(W, H) * .05), int(min(W, H) * .1))).rotate(random.randint(-40, 40), expand=True)
        img.alpha_composite(e, (random.randint(0, W - e.width), random.randint(0, H - e.height)))
    big = cfg.get("emoji", "🎰")
    left = cutout(cfg["left"], cache) if cfg.get("left") else None
    right = cutout(cfg["right"], cache) if cfg.get("right") else None
    st = max(8, W // 128)
    if not vert:
        if left is not None:
            p = sticker(left, int(H * .52), st); img.alpha_composite(p, (-25, H - p.height + 25))
        if right is not None:
            p = sticker(right, int(H * .56), st); img.alpha_composite(p, (W - p.width + 25, H - p.height + 25))
        t1 = fit_text(cfg.get("line1", ""), int(H * .15), int(W * .6), "white", (0, 0, 0), st); img.alpha_composite(t1, (int(W * .03), 0))
        t2 = fit_text(cfg.get("line2", ""), int(H * .21), int(W * .7), (255, 222, 40), (200, 10, 20), int(st * 1.4))
        img.alpha_composite(t2, (W - t2.width - int(W * .01), int(H * .1)))
        if big:
            e = emoji(big, int(H * .25)).rotate(10, expand=True); img.alpha_composite(e, (int(W * .05), int(H * .19)))
        if cfg.get("tag"):
            img.alpha_composite(arrow(int(W * .12), int(H * .045), 200), (int(W * .50), int(H * .42)))
            tg = fit_text(cfg["tag"], int(H * .06), int(W * .42), "white", (235, 20, 30), max(4, st // 2), -6)
            img.alpha_composite(tg, (int(W * .55), int(H * .40)))
    else:
        t1 = fit_text(cfg.get("line1", ""), int(W * .15), int(W * .92), "white", (0, 0, 0), st)
        img.alpha_composite(t1, ((W - t1.width) // 2, int(H * .14)))
        t2 = fit_text(cfg.get("line2", ""), int(W * .165), int(W * .96), (255, 222, 40), (200, 10, 20), int(st * 1.4))
        img.alpha_composite(t2, ((W - t2.width) // 2, int(H * .22)))
        if big:
            e = emoji(big, int(W * .38)).rotate(-8, expand=True); img.alpha_composite(e, ((W - e.width) // 2, int(H * .33)))
        if right is not None:
            p = sticker(right, int(H * .22), st); img.alpha_composite(p, (W - p.width - int(W * .04), int(H * .33)))
        if left is not None:
            p = sticker(left, int(H * .32), int(st * 1.2)); img.alpha_composite(p, ((W - p.width) // 2, H - p.height + 25))
        if cfg.get("tag"):
            img.alpha_composite(arrow(int(W * .22), int(W * .045), 120), (int(W * .08), int(H * .38)))
            tg = fit_text(cfg["tag"], int(W * .08), int(W * .85), "white", (235, 20, 30), max(4, st // 2), -5)
            img.alpha_composite(tg, ((W - tg.width) // 2, int(H * .48)))
    img.convert("RGB").save(out, quality=95)
    print("gespeichert:", out, f"{W}x{H}")


def main():
    cfg = json.load(open(sys.argv[1]))
    cache = {}
    render(cfg, 1280, 720, cfg["out"] + "-thumbnail.jpg", cache)
    render(cfg, 2160, 3840, cfg["out"] + "-thumbnail-hoch.jpg", cache)


if __name__ == "__main__":
    main()
