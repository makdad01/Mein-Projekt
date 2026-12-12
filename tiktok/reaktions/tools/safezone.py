"""TikTok-Safe-Zone prüfen: legt die Sperrbereiche (rot) über Standbilder eines Videos.

Aufruf: python3 safezone.py video.mp4 ausgabe.png 2 10 20   (Sekunden der Standbilder)

Safe Zone bei 1080x1920 (Makis Vorlage tiktok/reaktions/tiktok-safezone.jpg, dort in 540x960):
  oben 252 px (For You / Following / Live), links 120 px, rechts 120 px,
  rechts ab y=600 sogar 240 px (Like/Kommentar/Teilen-Leiste),
  unten 812 px (Name, Caption, Hashtags, Musik).
  => Titel, Untertitel, Reaktionstexte und Gesichter IMMER in x 120–960 / y 252–1108
     (unterhalb y=600 nur bis x 840).
"""
import subprocess, sys, os, tempfile
from PIL import Image, ImageDraw

TOP, SIDE, RIGHT_LOW, RIGHT_LOW_Y, BOTTOM = 252, 120, 240, 600, 812


def overlay(im):
    w, h = im.size
    o = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    red = (255, 0, 0, 80)
    d.rectangle([0, 0, w, TOP], fill=red)
    d.rectangle([0, h - BOTTOM, w, h], fill=red)
    d.rectangle([0, TOP, SIDE, h - BOTTOM], fill=red)
    d.rectangle([w - SIDE, TOP, w, RIGHT_LOW_Y], fill=red)
    d.rectangle([w - RIGHT_LOW, RIGHT_LOW_Y, w, h - BOTTOM], fill=red)
    return Image.alpha_composite(im.convert("RGBA"), o)


def main():
    video, out, times = sys.argv[1], sys.argv[2], sys.argv[3:] or ["1"]
    tmp = tempfile.mkdtemp(); frames = []
    for t in times:
        p = os.path.join(tmp, f"{t}.png")
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", t, "-i", video, "-frames:v", "1", p], check=True)
        frames.append(overlay(Image.open(p)).resize((540, 960)))
    sheet = Image.new("RGBA", (540 * len(frames), 960))
    for i, f in enumerate(frames):
        sheet.paste(f, (540 * i, 0))
    sheet.convert("RGB").save(out); print("gespeichert:", out)


if __name__ == "__main__":
    main()
