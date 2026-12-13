# Render a text line with color emoji to a transparent 1080x1920 PNG.
# usage: textpng.py out.png "TEXT" "EMOJI" y size [fill] [bg]
import sys
from PIL import Image, ImageDraw, ImageFont

out, text, emoji, y, size = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
fill = sys.argv[6] if len(sys.argv) > 6 else "#FFFFFF"
box = sys.argv[7] if len(sys.argv) > 7 else ""
cx = int(sys.argv[8]) if len(sys.argv) > 8 else 540   # horizontale Mitte (z. B. 450 = weg von TikTok-Buttons)

W, H = 1080, 1920
MAXW = 980 if cx == 540 else max(300, 2 * min(cx - 40, 880 - cx))   # nicht unter die Buttons
img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
# Schrift automatisch verkleinern, bis Text + Emoji in die Breite passen
while True:
    font = ImageFont.truetype(FONT, size)
    st = max(4, size // 10)
    tw0 = (d.textbbox((0, 0), text, font=font, stroke_width=st)[2] if text else 0)
    ew0 = int(size * 1.05 * 1.2) * max(1, len(emoji)) if emoji else 0
    if tw0 + ew0 + (int(size * 0.25) if text and emoji else 0) <= MAXW or size <= 30:
        break
    size -= 4

# emoji: Noto Color Emoji only renders at 109px, then scale
emo = None
if emoji:
    ef = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
    tmp = Image.new("RGBA", (160 * len(emoji), 160), (0, 0, 0, 0))
    ImageDraw.Draw(tmp).text((0, 0), emoji, font=ef, embedded_color=True)
    tmp = tmp.crop(tmp.getbbox())
    s = int(size * 1.05) / tmp.height
    emo = tmp.resize((int(tmp.width * s), int(tmp.height * s)), Image.LANCZOS)

stroke = max(4, size // 10)
tb = d.textbbox((0, 0), text, font=font, stroke_width=stroke) if text else (0, 0, 0, 0)
tw, th = tb[2] - tb[0], tb[3] - tb[1]
gap = int(size * 0.25) if (text and emo) else 0
total = tw + gap + (emo.width if emo else 0)
x0 = max(20, min(W - 20 - total, cx - total // 2))

if box:
    pad = int(size * 0.35)
    hh = max(th, emo.height if emo else 0)
    d.rounded_rectangle((x0 - pad, y - pad // 2, x0 + total + pad, y + hh + pad // 2),
                        radius=int(size * 0.35), fill=box)
if text:
    d.text((x0 - tb[0], y - tb[1]), text, font=font, fill=fill,
           stroke_width=0 if box else stroke, stroke_fill="#000000")
if emo:
    ey = y + (th - emo.height) // 2 if text else y
    img.alpha_composite(emo, (x0 + tw + gap, max(0, ey)))
img.save(out)
