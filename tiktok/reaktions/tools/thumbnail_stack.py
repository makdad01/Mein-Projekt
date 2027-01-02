#!/usr/bin/env python3
"""Clickbait-Thumbnail im „Stack“-Stil (Makis Vorlage 18.12.2026, „COACH SIEHT DAS?!“).

Hochformat 2160x3840 (4K, 9:16) + Querformat 1280x720.
Look: eine Person groß oben, Riesen-Text in der Mitte (Zeile 1 gelb, Zeile 2 weiß + rot, kursiv,
dicke schwarze Kontur + 3D-Kante) auf gelb-rotem Farb-Splash mit Speed-Lines, darunter 1–2 Personen;
jede Person mit rotem Pinsel-Namensschild + geschwungenem roten Pfeil; Schock-Emoji + „!!“.
Personen werden per KI hochskaliert (EDSR x4, opencv-contrib) und freigestellt (rembg).

Aufruf:  python3 thumbnail_stack.py config.json
{
  "bg": "frame.png", "bg_crop": [x0, y0, x1, y1],
  "top":    {"frame": "a.png", "crop": [x0, y0, x1, y1], "name": "COACH"},
  "bottom": [{"frame": "b.png", "crop": [...], "name": "THEO"}, {"frame": "c.png", "crop": [...], "name": "FIBII"}],
  "line1": "COACH", "line2a": "SIEHT", "line2b": "DAS?!",
  "emoji": "😱",
  "out": "/pfad/name"          # -> name-thumbnail-hoch.jpg (2160x3840) + name-thumbnail.jpg (1280x720)
}
Upscaling braucht opencv-contrib (dnn_superres) + Modell EDSR_x4.pb: Pfade über Umgebungsvariablen
CVC_PATH (Ordner mit opencv-contrib) und EDSR_MODEL; ohne sie wird mit Lanczos skaliert.
"""
import json, math, os, random, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ui_cards import emoji  # noqa: E402
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont  # noqa: E402
import numpy as np  # noqa: E402

FI = "/usr/share/fonts/opentype/inter/InterDisplay-BlackItalic.otf"
YEL, RED = (255, 214, 0), (235, 25, 20)


def upscale(im):
    if max(im.size) > 560:   # EDSR ist langsam – große Ausschnitte erst verkleinern (Ergebnis bleibt >2000 px)
        f = 560 / max(im.size); im = im.resize((int(im.width * f), int(im.height * f)), Image.LANCZOS)
    model = os.environ.get("EDSR_MODEL")
    if model and os.environ.get("CVC_PATH"):
        sys.path.insert(0, os.environ["CVC_PATH"])
        try:
            import cv2
            sr = cv2.dnn_superres.DnnSuperResImpl_create(); sr.readModel(model); sr.setModel("edsr", 4)
            arr = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
            out = sr.upsample(arr)
            return Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB))
        except Exception as e:  # noqa: BLE001
            print("Upscaling fehlgeschlagen, nehme Lanczos:", e)
    return im.resize((im.width * 4, im.height * 4), Image.LANCZOS)


def person(spec, cache):
    key = json.dumps(spec, sort_keys=True)
    if key in cache:
        return cache[key]
    from rembg import new_session, remove
    sess = cache.setdefault("_s", new_session("u2net_human_seg"))
    im = Image.open(spec["frame"]).convert("RGB")
    if spec.get("crop"):
        im = im.crop(tuple(spec["crop"]))
    im = upscale(im)
    im = ImageEnhance.Contrast(im).enhance(1.08); im = ImageEnhance.Color(im).enhance(1.15)
    im = im.filter(ImageFilter.UnsharpMask(3, 80, 2))
    out = remove(im, session=sess)
    # Maske säubern: harte Kante, knallrote Flächen (Tische/Deko) raus, nur größtes Stück behalten
    rgb = np.array(out.convert("RGB")).astype(int)
    a = np.array(out.getchannel("A")).astype(np.float32)
    red = (rgb[..., 0] > 140) & (rgb[..., 1] < 75) & (rgb[..., 2] < 75)
    hard = ((a > 128) & ~red).astype(np.uint8)
    try:
        import cv2
        hard = cv2.morphologyEx(hard, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        n, lab, st, _ = cv2.connectedComponentsWithStats(hard)
        if n > 1:
            hard = (lab == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8)
        hard = cv2.morphologyEx(hard, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
        # Löcher in der Person füllen (sonst weiße Flecken im Gesicht bei hellen Stellen)
        ff = hard.copy() * 255; hh, ww = ff.shape; m2 = np.zeros((hh + 2, ww + 2), np.uint8)
        for sx, sy in ((0, 0), (ww - 1, 0), (0, hh - 1), (ww - 1, hh - 1)):
            if ff[sy, sx] == 0: cv2.floodFill(ff, m2, (sx, sy), 128)
        hard = ((ff != 128)).astype(np.uint8)
        a = cv2.GaussianBlur(hard.astype(np.float32) * 255, (0, 0), 1.5)
    except ImportError:
        a = hard.astype(np.float32) * 255
    # an den Ausschnitt-Rändern (links/rechts/unten) weich auslaufen lassen statt gerader Kante
    H, W = a.shape; f = int(min(W, H) * .1)
    ramp = np.linspace(0, 1, f)
    if spec.get("crop"):
        if hard[:, :3].any(): a[:, :f] *= ramp[None, :]
        if hard[:, -3:].any(): a[:, -f:] *= ramp[::-1][None, :]
        if hard[-3:, :].any(): a[-f:, :] *= ramp[::-1][:, None]
    out.putalpha(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
    out = out.crop(out.getbbox())
    cache[key] = out
    return out


def rim(im, h, stroke, glow=(255, 190, 60)):
    """Person mit weißem Rand, warmem Rim-Glow und Schatten."""
    im = im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
    a = im.getchannel("A").point(lambda v: 255 if v > 110 else 0)
    pad = stroke * 6
    big = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    m = Image.new("L", big.size, 0); m.paste(a, (pad, pad))
    g = m.filter(ImageFilter.MaxFilter(stroke * 4 + 1)).filter(ImageFilter.GaussianBlur(stroke * 3))
    gl = Image.new("RGBA", big.size, glow + (0,)); gl.putalpha(g.point(lambda v: int(v * .8)))
    out = Image.new("RGBA", big.size, (0, 0, 0, 0)); out.alpha_composite(gl)
    w = m.filter(ImageFilter.MaxFilter(stroke * 2 + 1))
    wh = Image.new("RGBA", big.size, (255, 255, 255, 255)); wh.putalpha(w); out.alpha_composite(wh)
    out.alpha_composite(im, (pad, pad))
    return out


def text3d(t, size, fill_top, fill_bot, sw, depth):
    f = ImageFont.truetype(FI, size)
    bb = ImageDraw.Draw(Image.new("RGBA", (1, 1))).textbbox((0, 0), t, font=f, stroke_width=sw)
    W, H = bb[2] - bb[0] + depth * 2 + 60, bb[3] - bb[1] + depth * 2 + 60
    ox, oy = 30 - bb[0], 30 - bb[1]
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k in range(depth, 0, -1):   # 3D-Kante
        d.text((ox + k, oy + k), t, font=f, fill=(20, 10, 10, 255), stroke_width=sw, stroke_fill=(20, 10, 10, 255))
    d.text((ox, oy), t, font=f, fill=(0, 0, 0, 255), stroke_width=sw, stroke_fill=(0, 0, 0, 255))
    # Verlauf in die Buchstaben
    mask = Image.new("L", (W, H), 0); ImageDraw.Draw(mask).text((ox, oy), t, font=f, fill=255)
    grad = Image.new("RGBA", (W, H))
    top, bot = np.array(fill_top, np.float32), np.array(fill_bot, np.float32)
    ys = np.linspace(0, 1, H)[:, None, None]
    arr = (top * (1 - ys) + bot * ys).repeat(W, 1)
    grad = Image.fromarray(np.concatenate([arr, np.full((H, W, 1), 255, np.float32)], 2).astype(np.uint8), "RGBA")
    im.paste(grad, (0, 0), mask)
    # Glanzlicht oben
    hl = Image.new("L", (W, H), 0); ImageDraw.Draw(hl).rectangle([0, 0, W, max(1, int(oy + bb[1] + (bb[3] - bb[1]) * .38))], fill=90)
    hl = Image.composite(hl, Image.new("L", (W, H), 0), mask)
    white = Image.new("RGBA", (W, H), (255, 255, 255, 0)); white.putalpha(hl); im.alpha_composite(white)
    return im.crop(im.getbbox())


def splash(W, H, cx, cy, rx, ry, seed=3):
    rng = random.Random(seed)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for col, sc in [((200, 10, 10, 255), 1.18), ((255, 120, 0, 255), 1.05), ((255, 214, 0, 255), .9)]:
        pts = []
        for i in range(90):
            a = i * 2 * math.pi / 90
            r = sc * (1 + (rng.uniform(.15, .55) if i % 3 == 0 else rng.uniform(-.06, .08)))
            pts.append((cx + rx * r * math.cos(a), cy + ry * r * math.sin(a)))
        d.polygon(pts, fill=col)
        for _ in range(26):   # Farbspritzer
            a = rng.uniform(0, 2 * math.pi); r = sc * rng.uniform(1.1, 1.5); s = rng.uniform(.01, .03) * W
            x, y = cx + rx * r * math.cos(a), cy + ry * r * math.sin(a)
            d.ellipse([x - s, y - s, x + s, y + s], fill=col)
    return im.filter(ImageFilter.GaussianBlur(1.2))


def speedlines(W, H, cx, cy, n=46, seed=5):
    rng = random.Random(seed)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    R = max(W, H) * 1.2
    for _ in range(n):
        a = rng.uniform(0, 2 * math.pi); w = rng.uniform(.004, .012)
        r0 = rng.uniform(.25, .45) * min(W, H)
        d.polygon([(cx + r0 * math.cos(a), cy + r0 * math.sin(a)),
                   (cx + R * math.cos(a - w), cy + R * math.sin(a - w)), (cx + R * math.cos(a + w), cy + R * math.sin(a + w))],
                  fill=(255, 40, 20, rng.randint(90, 170)))
    return im


def nametag(name, size, rot=-6, seed=1):
    rng = random.Random(seed)
    f = ImageFont.truetype(FI, size)
    tw = ImageDraw.Draw(Image.new("RGBA", (1, 1))).textbbox((0, 0), name, font=f, stroke_width=size // 9)
    w, h = tw[2] - tw[0] + size, tw[3] - tw[1] + int(size * .7)
    im = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k in range(7):   # Pinselstrich aus mehreren unregelmäßigen Bahnen
        y0 = 40 + k * h / 7
        pts = [(40 + rng.uniform(-30, 10), y0)]
        for x in np.linspace(40, w + 40, 12):
            pts.append((x, y0 + rng.uniform(-6, 6)))
        pts += [(w + 40 + rng.uniform(-10, 30), y0 + h / 7 + 4), (40, y0 + h / 7 + 4)]
        d.polygon(pts, fill=(rng.randint(200, 235), rng.randint(10, 30), 20, 255))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((40 + size // 2 - tw[0] + 6, 40 + int(size * .3) - tw[1] + 8), name, font=f, fill=(0, 0, 0, 180),
                            stroke_width=size // 9, stroke_fill=(0, 0, 0, 180))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
    ImageDraw.Draw(im).text((40 + size // 2 - tw[0], 40 + int(size * .3) - tw[1]), name, font=f, fill="white",
                            stroke_width=size // 9, stroke_fill=(15, 15, 15))
    return im.rotate(rot, expand=True, resample=Image.BICUBIC)


def curved_arrow(p0, p1, bend, th, W, H):
    """Geschwungener roter Pfeil mit weißem Rand von p0 nach p1 (Bézier)."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    (x0, y0), (x1, y1) = p0, p1
    mx, my = (x0 + x1) / 2 + bend[0], (y0 + y1) / 2 + bend[1]
    pts = [((1 - t) ** 2 * x0 + 2 * (1 - t) * t * mx + t * t * x1, (1 - t) ** 2 * y0 + 2 * (1 - t) * t * my + t * t * y1)
           for t in np.linspace(0, .86, 40)]
    ex, ey = pts[-1]; ang = math.atan2(y1 - ey, x1 - ex)
    head = [(x1, y1), (ex + th * 1.6 * math.cos(ang + math.pi / 2), ey + th * 1.6 * math.sin(ang + math.pi / 2)),
            (ex + th * 1.6 * math.cos(ang - math.pi / 2), ey + th * 1.6 * math.sin(ang - math.pi / 2))]
    for col, extra in [((255, 255, 255, 255), th * .45), (RED + (255,), 0)]:
        d.line(pts, fill=col, width=int(th + extra), joint="curve")
        hp = head if not extra else [(x1 + extra * math.cos(ang), y1 + extra * math.sin(ang))] + head[1:]
        d.polygon(hp, fill=col)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.putalpha(im.getchannel("A").point(lambda v: int(v * .5)))
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0)); out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(th / 3)), (6, 10))
    out.alpha_composite(im)
    return out


def background(cfg, W, H):
    bg = Image.open(cfg["bg"]).convert("RGB")
    if cfg.get("bg_crop"):
        bg = bg.crop(tuple(cfg["bg_crop"]))
    s = max(W / bg.width, H / bg.height); bg = bg.resize((int(bg.width * s) + 1, int(bg.height * s) + 1), Image.LANCZOS)
    bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H))
    bg = bg.filter(ImageFilter.GaussianBlur(W // 160))
    bg = ImageEnhance.Color(bg).enhance(1.4); bg = ImageEnhance.Brightness(bg).enhance(.62)
    warm = Image.new("RGB", (W, H), (255, 120, 40)); bg = Image.blend(bg, warm, .18)
    img = bg.convert("RGBA")
    v = Image.new("L", (W, H), 0); ImageDraw.Draw(v).ellipse([-W * .3, -H * .2, W * 1.3, H * 1.2], fill=255)
    dark = Image.new("RGBA", (W, H), (0, 0, 0, 170)); dark.putalpha(v.point(lambda x: 170 - int(x * .66)).filter(ImageFilter.GaussianBlur(W // 8)))
    img.alpha_composite(dark)
    return img


def render_vert(cfg, cache, W=2160, H=3840):
    img = background(cfg, W, H); st = W // 110
    top = person(cfg["top"], cache)
    p = rim(top, int(H * .33), st); img.alpha_composite(p, ((W - p.width) // 2, int(H * .075)))
    ty = int(H * .44)
    img.alpha_composite(speedlines(W, H, W / 2, ty))
    img.alpha_composite(splash(W, H, W / 2, ty, W * .44, H * .085))
    t1 = text3d(cfg["line1"], int(W * .24), (255, 236, 60), (255, 170, 0), int(W * .012), int(W * .014))
    t1 = t1.resize((min(t1.width, int(W * .92)), int(t1.height * min(1, W * .92 / t1.width))), Image.LANCZOS)
    img.alpha_composite(t1, ((W - t1.width) // 2, ty - t1.height + int(H * .01)))
    wa = text3d(cfg["line2a"] + " ", int(W * .2), (255, 255, 255), (215, 215, 215), int(W * .011), int(W * .013))
    wb = text3d(cfg["line2b"], int(W * .2), (255, 120, 20), (220, 20, 20), int(W * .011), int(W * .013))
    sc = min(1, W * .94 / (wa.width + wb.width))
    wa = wa.resize((int(wa.width * sc), int(wa.height * sc))); wb = wb.resize((int(wb.width * sc), int(wb.height * sc)))
    x0 = (W - wa.width - wb.width) // 2
    img.alpha_composite(wa, (x0, ty + int(H * .02))); img.alpha_composite(wb, (x0 + wa.width, ty + int(H * .02)))
    bots = cfg.get("bottom", [])
    hb = int(H * .40)
    pos = []
    for i, b in enumerate(bots):
        pp = rim(person(b, cache), hb, st)
        if len(bots) == 1:
            x = (W - pp.width) // 2
        else:
            x = int(-W * .04) if i == 0 else W - pp.width + int(W * .04)
        img.alpha_composite(pp, (x, H - pp.height + int(H * .02)))
        pos.append((x, pp.width))
    e = emoji(cfg.get("emoji", "😱"), int(W * .26)).rotate(-8, expand=True)
    img.alpha_composite(e, (int(W * .7), int(H * .1)))
    ex = text3d("!!", int(W * .17), (255, 60, 40), (200, 0, 0), int(W * .009), int(W * .01)).rotate(-12, expand=True)
    img.alpha_composite(ex, (int(W * .86), int(H * .05)))
    # Namensschilder + Pfeile
    tag = nametag(cfg["top"].get("name", ""), int(W * .095), -6, 1)
    img.alpha_composite(tag, (int(W * .04), int(H * .02)))
    img.alpha_composite(curved_arrow((W * .66, H * .085), (W * .55, H * .14), (W * .07, H * .02), int(W * .022), W, H))
    for i, b in enumerate(bots):
        if not b.get("name"):
            continue
        tg = nametag(b["name"], int(W * .095), 6 if i == 0 else -6, 2 + i)
        if i == 0:
            img.alpha_composite(tg, (int(W * .02), int(H * .9)))
            img.alpha_composite(curved_arrow((W * .03, H * .56), (W * .15, H * .66), (-W * .08, H * .02), int(W * .022), W, H))
        else:
            img.alpha_composite(tg, (W - tg.width - int(W * .02), int(H * .9)))
            img.alpha_composite(curved_arrow((W * .93, H * .89), (W * .86, H * .81), (W * .07, H * .0), int(W * .022), W, H))
    img.convert("RGB").save(cfg["out"] + "-thumbnail-hoch.jpg", quality=95)
    print("gespeichert:", cfg["out"] + "-thumbnail-hoch.jpg", f"{W}x{H}")


def render_horiz(cfg, cache, W=1280, H=720):
    img = background(cfg, W, H); st = W // 150
    top = person(cfg["top"], cache)
    # links groß die Haupt-Person, rechts oben Text auf Splash, rechts unten die anderen
    cx, ty = W * .7, H * .17
    img.alpha_composite(speedlines(W, H, cx, ty + H * .1, 30))
    img.alpha_composite(splash(W, H, cx, ty + H * .1, W * .27, H * .17))
    p = rim(top, int(H * .9), st); img.alpha_composite(p, (int(-W * .03), H - p.height + int(H * .03)))
    bots = cfg.get("bottom", [])
    x = W + int(W * .02)
    for i, b in enumerate(reversed(bots)):
        pp = rim(person(b, cache), int(H * .5), st); x -= int(pp.width * .85)
        img.alpha_composite(pp, (x, H - pp.height + int(H * .03)))
        if b.get("name"):
            tg = nametag(b["name"], int(H * .06), 6 if i else -6, 3 + i)
            img.alpha_composite(tg, (x + pp.width // 2 - tg.width // 2, H - tg.height))
    t1 = text3d(cfg["line1"], int(H * .2), (255, 236, 60), (255, 170, 0), 8, 9)
    t1 = t1.resize((min(t1.width, int(W * .56)), int(t1.height * min(1, W * .56 / t1.width))), Image.LANCZOS)
    img.alpha_composite(t1, (int(cx - t1.width / 2), int(ty - t1.height / 2)))
    wa = text3d(cfg["line2a"] + " ", int(H * .16), (255, 255, 255), (215, 215, 215), 7, 8)
    wb = text3d(cfg["line2b"], int(H * .16), (255, 120, 20), (220, 20, 20), 7, 8)
    sc = min(1, W * .56 / (wa.width + wb.width))
    wa = wa.resize((int(wa.width * sc), int(wa.height * sc))); wb = wb.resize((int(wb.width * sc), int(wb.height * sc)))
    x0 = int(cx - (wa.width + wb.width) / 2)
    img.alpha_composite(wa, (x0, int(ty + t1.height / 2))); img.alpha_composite(wb, (x0 + wa.width, int(ty + t1.height / 2)))
    e = emoji(cfg.get("emoji", "😱"), int(H * .2)).rotate(-8, expand=True); img.alpha_composite(e, (int(W * .3), int(H * .03)))
    img.alpha_composite(nametag(cfg["top"].get("name", ""), int(H * .07), -6, 1), (int(W * .03), int(H * .8)))
    img.convert("RGB").save(cfg["out"] + "-thumbnail.jpg", quality=95)
    print("gespeichert:", cfg["out"] + "-thumbnail.jpg", f"{W}x{H}")


if __name__ == "__main__":
    cfg = json.load(open(sys.argv[1])); cache = {}
    only = sys.argv[2] if len(sys.argv) > 2 else ""   # "hoch" oder "quer" = nur dieses Format
    if only != "quer":
        render_vert(cfg, cache)
    if only != "hoch":
        render_horiz(cfg, cache)
