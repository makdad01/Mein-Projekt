#!/usr/bin/env python3
"""Füllt eine fertige Designer-Thumbnail-Vorlage (schwarze Personen-Silhouetten) mit echten,
freigestellten und KI-hochskalierten Fotos (Maki 20.12.2026).

Aufruf:  python3 fill_template.py config.json
{
  "template": "vorlage.webp",
  "out": "/pfad/name-thumbnail-hoch.jpg",
  "size": [2160, 3840],
  "people": [   # in Reihenfolge der Silhouetten von oben nach unten
     {"frame": "a.png", "crop": [x0, y0, x1, y1], "scale": 1.08, "dx": 0, "dy": 0},
     {"frame": "b.png", "crop": [...]}
  ]
}
Silhouetten = die größten fast-schwarzen Flächen der Vorlage. Was in der Vorlage ÜBER der Silhouette liegt
(Namensschild, Pfeil, Splash) wird danach wieder obendrauf gelegt.
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if os.environ.get("CVC_PATH"):   # opencv-contrib (mit dnn_superres) zuerst laden
    sys.path.insert(0, os.environ["CVC_PATH"])
import cv2  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image, ImageFilter  # noqa: E402
import thumbnail_stack as T  # noqa: E402


def silhouettes(tpl, n):
    d = (tpl.max(2) < 45).astype(np.uint8)
    d = cv2.morphologyEx(d, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    cnt, lab, st, _ = cv2.connectedComponentsWithStats(d)
    idx = [i for i in np.argsort(-st[:, 4]) if i != 0][:n]
    idx.sort(key=lambda i: st[i][1])          # oben -> unten
    out = []
    for i in idx:
        m = (lab == i).astype(np.uint8) * 255
        k = max(15, tpl.shape[1] // 25)
        filled = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((k, k), np.uint8))   # Löcher (Overlays) schließen
        cs, _ = cv2.findContours(filled, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        hull = np.zeros_like(m); cv2.drawContours(hull, cs, -1, 255, -1)
        out.append((m, hull, st[i][:4]))
    return out


def main():
    cfg = json.load(open(sys.argv[1]))
    W, H = cfg.get("size", [2160, 3840])
    src = Image.open(cfg["template"]).convert("RGB")
    sc = W / src.width
    big = src.resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
    tpl = np.array(big)
    sils = silhouettes(tpl, len(cfg["people"]))
    # Silhouetten entfernen (Inpainting), damit nirgends Schwarz durchblitzt
    holes = np.zeros(tpl.shape[:2], np.uint8)
    for m, hull, _ in sils:
        holes |= cv2.dilate(hull, np.ones((int(22 * sc),) * 2, np.uint8))
    small = cv2.resize(tpl, (W // 4, H // 4)); hs = cv2.resize(holes, (W // 4, H // 4))
    inp = cv2.inpaint(cv2.cvtColor(small, cv2.COLOR_RGB2BGR), hs, 9, cv2.INPAINT_TELEA)
    inp = cv2.cvtColor(cv2.resize(inp, (W, H), interpolation=cv2.INTER_CUBIC), cv2.COLOR_BGR2RGB)
    inp = cv2.GaussianBlur(inp, (0, 0), 6)
    base = np.where(holes[..., None] > 0, inp, tpl).astype(np.uint8)
    img = Image.fromarray(base).convert("RGBA")
    cache = {}
    over = np.zeros(tpl.shape[:2], np.uint8)
    for (m, hull, (x, y, w, h)), p in zip(sils, cfg["people"]):
        cut = T.person(p, cache)
        ph = int(h * p.get("scale", 1.08))
        st = max(8, W // 110)
        r = T.rim(cut, ph, st)
        px = int(x + w / 2 - r.width / 2 + p.get("dx", 0) * W)
        py = int(y + h - r.height + st * 6 + p.get("dy", 0) * H)
        img.alpha_composite(r, (px, py))
    # Overlays der Vorlage (Namensschilder, Pfeile, Splash/Text) wieder obendrauf:
    #  "overlays": [{"rect": [x0,y0,x1,y1] (Vorlage-Pixel), "mode": "color" | "all"}]
    #  color = nur Knallrot / Weiß / Gelb (+ Konturen dazwischen), all = komplettes Rechteck
    R, G, B = tpl[..., 0].astype(int), tpl[..., 1].astype(int), tpl[..., 2].astype(int)
    col = ((R > 170) & (G < 90) & (B < 90)) | (np.minimum(np.minimum(R, G), B) > 185) | ((R > 200) & (G > 150) & (B < 110))
    for o in cfg.get("overlays", []):
        x0, y0, x1, y1 = [int(v * sc) for v in o["rect"]]
        if o.get("mode") == "all":
            over[y0:y1, x0:x1] = 1
        else:
            mm = col[y0:y1, x0:x1].astype(np.uint8)
            mm = cv2.morphologyEx(mm, cv2.MORPH_CLOSE, np.ones((int(7 * sc),) * 2, np.uint8))
            over[y0:y1, x0:x1] |= mm
    over = cv2.GaussianBlur(over.astype(np.float32), (0, 0), 1.2)
    a = np.clip(over * 255, 0, 255).astype(np.uint8)
    top = Image.fromarray(tpl).convert("RGBA"); top.putalpha(Image.fromarray(a))
    img.alpha_composite(top)
    img.convert("RGB").save(cfg["out"], quality=95)
    print("gespeichert:", cfg["out"], f"{W}x{H}")


if __name__ == "__main__":
    main()
