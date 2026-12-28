"""Animierter Münzregen (Bitcoins, Goldmünzen, 💸) über ein fertiges Video legen.

Aufruf: python3 coin_rain.py <in.mp4> <out.mp4> <start_s> <dauer_s> [anzahl]
Die Münzen fallen von oben, drehen sich (Spin = Breite pulsiert) und taumeln leicht seitlich.
"""
import math, os, random, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
import ui_cards

W, H, FPS = 1080, 1920, 30


def bitcoin(size):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([0, 0, size - 1, size - 1], fill=(247, 147, 26, 255))               # Bitcoin-Orange
    d.ellipse([size * .07, size * .07, size * .93, size * .93], outline=(255, 196, 90, 255), width=max(2, size // 22))
    # ₿ selbst zeichnen (Schrift hat das Zeichen nicht): fettes B + zwei Striche oben/unten
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", int(size * .56))
    bb = d.textbbox((0, 0), "B", font=f); tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x0, y0 = (size - tw) / 2 - bb[0], (size - th) / 2 - bb[1]
    d.text((x0, y0), "B", font=f, fill="white")
    lw = max(2, size // 18)
    for fx in (.38, .56):
        x = (size - tw) / 2 + tw * fx
        d.line([x, (size - th) / 2 - size * .09, x, (size - th) / 2 + 2], fill="white", width=lw)
        d.line([x, (size + th) / 2 - 2, x, (size + th) / 2 + size * .09], fill="white", width=lw)
    return im


def gold(size):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([0, 0, size - 1, size - 1], fill=(240, 190, 40, 255))
    d.ellipse([size * .12, size * .12, size * .88, size * .88], outline=(255, 230, 120, 255), width=max(2, size // 18))
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", int(size * .55))
    bb = d.textbbox((0, 0), "€", font=f)
    d.text(((size - bb[2] - bb[0]) / 2, (size - bb[3] - bb[1]) / 2), "€", font=f, fill=(170, 110, 10, 255))
    return im


def frames(dur, n, tmp):
    random.seed(7)
    sprites = []
    for i in range(n):
        s = random.randint(90, 170)
        kind = random.random()
        img = bitcoin(s) if kind < .55 else gold(s) if kind < .85 else ui_cards.emoji("💸", s)
        sprites.append(dict(img=img, x=random.uniform(60, W - 60), t0=random.uniform(0, dur * .55),
                            v=random.uniform(900, 1500), spin=random.uniform(4, 9), sway=random.uniform(20, 60),
                            ph=random.uniform(0, 6.28), coin=kind < .85))
    nf = int(dur * FPS)
    for k in range(nf):
        t = k / FPS
        fr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for sp in sprites:
            dt = t - sp["t0"]
            if dt < 0:
                continue
            y = -200 + sp["v"] * dt
            if y > H + 50:
                continue
            img = sp["img"]
            if sp["coin"]:   # Drehung um die senkrechte Achse
                w = max(6, int(img.width * abs(math.cos(sp["spin"] * dt + sp["ph"]))))
                img = img.resize((w, img.height))
            x = sp["x"] + sp["sway"] * math.sin(3 * dt + sp["ph"]) - img.width / 2
            a = 1.0 if t < dur - .4 else max(0, (dur - t) / .4)
            if a < 1:
                img = img.copy(); img.putalpha(img.getchannel("A").point(lambda v: int(v * a)))
            fr.alpha_composite(img, (int(x), int(y)))
        fr.save(os.path.join(tmp, f"{k:04d}.png"))


def main():
    src, out, start, dur = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
    n = int(sys.argv[5]) if len(sys.argv) > 5 else 26
    tmp = tempfile.mkdtemp(); frames(dur, n, tmp)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-framerate", str(FPS), "-i", os.path.join(tmp, "%04d.png"),
                    "-filter_complex", f"[1:v]setpts=PTS+{start}/TB[r];[0:v][r]overlay=0:0:eof_action=pass[v]",
                    "-map", "[v]", "-map", "0:a?", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-c:a", "copy", out], check=True)


if __name__ == "__main__":
    main()
