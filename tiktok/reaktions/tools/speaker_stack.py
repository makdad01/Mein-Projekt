"""Videocall-Grid (z. B. Coachs „Pop the Balloon“) → Hochformat 1080×1920.

Erkennt pro Moment die Kachel mit grünem Sprecher-Rahmen und zeigt sie groß oben (4:3),
darunter einen Streifen mit der oberen Reihe (Coach & Jungs) als Reaktion, Hintergrund unscharf.

Aufruf: python3 speaker_stack.py <clip.mp4> <start> <ende> <out.mp4> [--prefer-bottom] [--fix x,y,w,h]
  --fix   feste Kachel statt automatischer Erkennung (Pixel in der 1920×1080-Quelle)
"""
import subprocess, sys, json
import numpy as np

W, H = 1080, 1920
TOP_Y, TOP_H = 200, 810          # große Sprecher-Kachel (4:3)
STRIP_Y, STRIP_H = 1030, 207     # Reaktions-Streifen (obere Reihe)
WROW = (15, 384, 1893, 264)      # Kandidatinnen-Reihe in der Quelle
WSTRIP_Y, WSTRIP_H = 1255, 151
ROW = (240, 84, 1440, 276)       # x, y, w, h der oberen Reihe in der Quelle


def frames(clip, a, b, fps=4):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(a), "-t", str(b - a), "-i", clip,
                          "-vf", f"fps={fps},scale=1920:1080", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True).stdout
    n = len(raw) // (1920 * 1080 * 3)
    return np.frombuffer(raw[:n * 1920 * 1080 * 3], np.uint8).reshape(n, 1080, 1920, 3)


def tiles(img):
    a = img.astype(int)
    g = (a[:, :, 1] > 130) & (a[:, :, 1] - a[:, :, 0] > 50) & (a[:, :, 2] < 160)
    runs = []
    for y in np.nonzero(g.sum(1) > 200)[0]:
        row = np.concatenate([[0], g[y].astype(int), [0]])
        d = np.diff(row); s = np.nonzero(d == 1)[0]; e = np.nonzero(d == -1)[0]
        for x0, x1 in zip(s, e):
            if x1 - x0 > 250:
                runs.append((x0, x1, y))
    out = []
    for x0, x1, y in runs:
        for u0, u1, v in runs:
            if abs(u0 - x0) < 6 and abs(u1 - x1) < 6 and 230 < v - y < 300:
                t = (int(x0), int(y), int(x1 - x0), int(v - y))
                if not any(abs(t[0] - o[0]) < 10 and abs(t[1] - o[1]) < 10 for o in out):
                    out.append(t)
    return out


def track(clip, a, b, prefer_bottom=True, fps=4):
    fr = frames(clip, a, b, fps)
    picks, last, canon = [], None, {}
    for f in fr:
        ts = [canon.setdefault((round(t[0] / 60), round(t[1] / 60)), t) for t in tiles(f)]
        low = [t for t in ts if t[1] > 300]
        c = (low or ts or [None])[0] if prefer_bottom else (ts or [None])[0]
        picks.append(c or last)
        last = picks[-1]
    # Lücken am Anfang füllen, kurze Wechsel (< 0,75 s) glätten
    first = next((p for p in picks if p and p[1] > 300), None) or next((p for p in picks if p), (724, 384, 471, 264))
    picks = [p or first for p in picks]
    minrun = int(0.75 * fps)
    sm, i = [], 0
    while i < len(picks):
        j = i
        while j < len(picks) and picks[j] == picks[i]:
            j += 1
        if sm and j - i < minrun:
            sm += [sm[-1]] * (j - i)
        else:
            sm += [picks[i]] * (j - i)
        i = j
    ivs, s = [], 0
    for k in range(1, len(sm) + 1):
        if k == len(sm) or sm[k] != sm[s]:
            ivs.append((a + s / fps, a + k / fps, sm[s])); s = k
    ivs[-1] = (ivs[-1][0], b, ivs[-1][2])
    return ivs


def render_iv(clip, a, b, t, out):
    x, y, w, h = t
    x, y, w, h = x + 4, y + 4, w - 8, h - 8
    cw = int(h * 4 / 3); cx = x + (w - cw) // 2
    rx, ry, rw, rh = ROW
    wx, wy, ww, wh = WROW
    f = (f"[0:v]split=4[b][s][r][w];"
         f"[b]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:2,eq=brightness=-0.3[bg];"
         f"[s]crop={cw}:{h}:{cx}:{y},scale={W}:{TOP_H}[sp];"
         f"[r]crop={rw}:{rh}:{rx}:{ry},scale={W}:{STRIP_H}[rw];"
         f"[w]crop={ww}:{wh}:{wx}:{wy},scale={W}:{WSTRIP_H}[wr];"
         f"[bg][sp]overlay=0:{TOP_Y}[v1];[v1][rw]overlay=0:{STRIP_Y}[v2];[v2][wr]overlay=0:{WSTRIP_Y}[v]")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(a), "-t", str(b - a), "-i", clip,
                    "-filter_complex", f, "-map", "[v]", "-map", "0:a?", "-r", "30", "-c:v", "libx264", "-crf", "16",
                    "-preset", "veryfast", "-c:a", "aac", "-ar", "48000", "-ac", "2", out], check=True)


def main():
    clip, a, b, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
    fix = None
    if "--fix" in sys.argv:
        fix = tuple(int(v) for v in sys.argv[sys.argv.index("--fix") + 1].split(","))
    ivs = [(a, b, fix)] if fix else track(clip, a, b, "--prefer-top" not in sys.argv)
    import tempfile, os
    tmp = tempfile.mkdtemp(); parts = []
    for i, (s, e, t) in enumerate(ivs):
        p = os.path.join(tmp, f"p{i}.mp4"); render_iv(clip, s, e, t, p); parts.append(p)
    lst = os.path.join(tmp, "l.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out], check=True)
    print(json.dumps([(round(s, 2), round(e, 2), t) for s, e, t in ivs]))


if __name__ == "__main__":
    main()
