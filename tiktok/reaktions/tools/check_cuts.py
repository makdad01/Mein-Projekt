"""Schnitt-Check vor dem Abschicken (Maki 28.12.2026: „immer am Ende nochmal angucken“).

Transkribiert das fertige Video und meldet
  1. doppelte Sätze/Wortfolgen (z. B. weil sich zwei Clips überschneiden),
  2. harte Enden (letzte 0,1 s noch laut, kein Ausblenden),
  3. Länge unter 61 s.
Aufruf: python3 check_cuts.py video.mp4
"""
import subprocess, sys, re
import numpy as np

v = sys.argv[1]
raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", v, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
dur = len(a) / 16000
from faster_whisper import WhisperModel
m = WhisperModel("small", device="cpu", compute_type="int8")
segs, _ = m.transcribe(a, language="de", word_timestamps=True)
words = [(w.start, re.sub(r"[^\wäöüß]", "", w.word.lower())) for s in segs for w in s.words]
words = [(t, w) for t, w in words if w]
probs = []
n = 5
seen = {}
for i in range(len(words) - n + 1):
    key = " ".join(w for _, w in words[i:i + n])
    t = words[i][0]
    if key in seen and 1.0 < t - seen[key] < 25:
        probs.append(f"DOPPELT bei {seen[key]:.1f}s und {t:.1f}s: „{key}“")
    seen.setdefault(key, t)
tail = a[-1600:]   # letzte 0,1 s
if len(tail) and np.sqrt((tail ** 2).mean()) > 0.03:
    probs.append(f"HARTES ENDE: letzte 0,1 s noch laut (RMS {np.sqrt((tail**2).mean()):.3f}) – ausblenden!")
if dur < 61:
    probs.append(f"ZU KURZ: {dur:.1f} s (Maki will ≥ 61 s)")
print(f"Länge {dur:.1f} s")
print("\n".join(dict.fromkeys(probs)) or "OK – keine Doppelungen, Ende weich, Länge passt")
