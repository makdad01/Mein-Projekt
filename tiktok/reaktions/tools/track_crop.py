#!/usr/bin/env python3
"""Autofokus (Maki 01.01.2027): 9:16-Ausschnitt folgt dem Gesicht des Sprechers.

python3 track_crop.py in.mp4 out.mp4 [start] [dauer] [--region x,y,w,h]

- erkennt ~4x pro Sekunde das Gesicht (OpenCV, frontal + Profil), nimmt das größte
- glättet die Bewegung (kein Zittern), hält die letzte Position, wenn kein Gesicht da ist
- schneidet per ffmpeg (crop + sendcmd) einen 9:16-Ausschnitt, der mitschwenkt -> 1080x1920
- --region: nur in diesem Bildbereich suchen/schneiden (Anteile 0..1, z. B. die Cam-Ecke)
"""
import sys, subprocess, json, os, tempfile
import numpy as np, cv2

a = [x for x in sys.argv[1:] if not x.startswith("--")]
src, out = a[0], a[1]
ss = float(a[2]) if len(a) > 2 else 0.0
dur = float(a[3]) if len(a) > 3 else None
reg = None
if "--region" in sys.argv:
    reg = [float(v) for v in sys.argv[sys.argv.index("--region") + 1].split(",")]
    a = [x for x in a if x != sys.argv[sys.argv.index("--region") + 1]]

cap = cv2.VideoCapture(src)
W0, H0 = cap.get(cv2.CAP_PROP_FRAME_WIDTH), cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
fps = cap.get(cv2.CAP_PROP_FPS) or 30
rx, ry, rw, rh = (reg if reg else [0, 0, 1, 1])
RX, RY, RW, RH = int(rx * W0), int(ry * H0), int(rw * W0), int(rh * H0)
cw = int(RH * 9 / 16) // 2 * 2            # Breite des 9:16-Ausschnitts (volle Höhe der Region)
if cw > RW: cw = RW // 2 * 2
fr = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
pr = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_profileface.xml")

step = 0.25; t = 0.0; pts = []
end = dur if dur else (cap.get(cv2.CAP_PROP_FRAME_COUNT) / fps - ss)
while t <= end:
    cap.set(cv2.CAP_PROP_POS_MSEC, (ss + t) * 1000)
    ok, f = cap.read()
    if not ok: break
    g = cv2.cvtColor(f[RY:RY + RH, RX:RX + RW], cv2.COLOR_BGR2GRAY)
    ms = max(24, RH // 12)
    faces = list(fr.detectMultiScale(g, 1.15, 5, minSize=(ms, ms)))
    faces += list(pr.detectMultiScale(g, 1.15, 5, minSize=(ms, ms)))
    gf = cv2.flip(g, 1)
    faces += [(RW - x - w, y, w, h) for (x, y, w, h) in pr.detectMultiScale(gf, 1.15, 5, minSize=(ms, ms))]
    if faces:
        x, y, w, h = max(faces, key=lambda b: b[2] * b[3])
        pts.append((t, x + w / 2))
    t += step

if not pts:
    pts = [(0, RW / 2)]
ts = np.arange(0, end + step, step)
xs = np.interp(ts, [p[0] for p in pts], [p[1] for p in pts])
# Ausreißer + Zittern glätten
k = 9
xs = np.convolve(np.pad(xs, (k // 2, k // 2), mode="edge"), np.ones(k) / k, mode="valid")
left = np.clip(xs - cw / 2, 0, RW - cw)

fd, cmdf = tempfile.mkstemp(suffix=".txt"); os.close(fd)
with open(cmdf, "w") as o:
    ft = np.arange(0, end, 1 / fps)
    lx = np.interp(ft, ts[:len(left)], left)
    for tt, v in zip(ft[::2], lx[::2]):
        o.write(f"{tt:.3f} crop x {int(RX + v)};\n")
vf = (f"sendcmd=f={cmdf},crop={cw}:{RH}:{int(RX + left[0])}:{RY},"
      f"scale=1080:1920:flags=lanczos,setsar=1")
cmd = ["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-ss", str(ss)] + (["-t", str(dur)] if dur else []) + \
      ["-i", src, "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-c:a", "aac", "-ar", "48000", out]
subprocess.run(cmd, check=True)
os.remove(cmdf)
print(json.dumps({"out": out, "faces": len(pts), "samples": int(end / step) + 1, "crop_w": cw}))
