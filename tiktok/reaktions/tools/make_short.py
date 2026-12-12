#!/usr/bin/env python3
"""Baut aus einem Twitch-Clip ein TikTok-Short im ReaktionsHugo-Stil.

Aufruf:  python3 make_short.py config.json
Config (JSON):
{
  "input": "clip.mp4",            # Twitch-Clip (Querformat 1920x1080)
  "out": "short.mp4",
  "start": 3.0, "end": 21.5,      # Ausschnitt in Sekunden
  "title": "Er hat was GANZ anderes verstanden", "title_emoji": "💀",
  "focus_x": 0.5,                 # horizontale Bildmitte für den Ausschnitt (0..1)
  "zooms": [[2.1, 2.9, 0.18, 0.5, 0.55]],   # [von, bis, mitte_x, mitte_y, breite_anteil] (Zeit relativ zum Start)
  "texts": [[2.1, 2.9, "WAS?!", "😳", "#FFE14D"]],  # Reaktionstexte (Zeit relativ)
  "sfx": [[2.1, "boom"], [2.9, "whoosh"]],           # boom | whoosh | pop
  "subs": true,                   # automatische Untertitel (Wort-für-Wort)
  "credit": "Clip von zarbex (Twitch)"
}
"""
import json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = "/usr/share/fonts/opentype/inter"
W, H = 1080, 1920
FG_Y, FG_W, FG_H = 400, 1080, 1350          # Vordergrund 4:5


def run(cmd):
    subprocess.run(cmd, check=True)


def make_sfx(tmp):
    s = {}
    s["boom"] = os.path.join(tmp, "boom.wav")
    run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "sine=f=55:d=1.0", "-f", "lavfi",
         "-i", "anoisesrc=d=0.08:c=brown:a=0.9", "-filter_complex",
         "[0]volume=1.6,afade=t=out:st=0.05:d=0.9[a];[1]lowpass=f=300[b];[a][b]amix=2:normalize=0,alimiter=limit=0.95",
         "-ar", "48000", "-ac", "2", s["boom"]])
    s["whoosh"] = os.path.join(tmp, "whoosh.wav")
    run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "anoisesrc=d=0.35:c=pink:a=0.6", "-af",
         "bandpass=f=1800:w=1600,afade=t=in:d=0.18,afade=t=out:st=0.18:d=0.17,volume=0.7",
         "-ar", "48000", "-ac", "2", s["whoosh"]])
    s["pop"] = os.path.join(tmp, "pop.wav")
    run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "sine=f=900:d=0.09", "-af",
         "afade=t=out:st=0.02:d=0.07,volume=0.5", "-ar", "48000", "-ac", "2", s["pop"]])
    return s


def ass_time(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def make_subs(clip, start, dur, path):
    import numpy as np
    from faster_whisper import WhisperModel
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(start), "-t", str(dur), "-i", clip,
                          "-f", "s16le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
    m = WhisperModel("medium", device="cpu", compute_type="int8")
    segs, _ = m.transcribe(np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0,
                           language="de", word_timestamps=True)
    words = [w for s in segs for w in s.words]
    chunks, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) == 3 or w.word.strip().endswith((".", "?", "!", ",")):
            chunks.append(cur); cur = []
    if cur:
        chunks.append(cur)
    y = FG_Y + FG_H - 170
    lines = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "",
             "[V4+ Styles]",
             "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
             "Style: S,Inter Display Black,78,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,7,2,2,60,60,0,1",
             "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    for i, c in enumerate(chunks):
        a = c[0].start
        b = chunks[i + 1][0].start if i + 1 < len(chunks) else c[-1].end + 0.4
        b = min(b, c[-1].end + 0.6)
        txt = " ".join(w.word.strip() for w in c).upper()
        lines.append(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},S,,0,0,0,,{{\\pos({W//2},{y})\\fscx105\\fscy105\\t(0,90,\\fscx100\\fscy100)}}{txt}")
    open(path, "w").write("\n".join(lines) + "\n")
    return " ".join(w.word.strip() for w in words)


def main():
    cfg = json.load(open(sys.argv[1]))
    if "segments" not in cfg:
        render(cfg)
        return
    # Zusammenschnitt aus mehreren Clips (TikTok: mind. 61 Sekunden)
    tmp = tempfile.mkdtemp()
    parts = []
    for i, seg in enumerate(cfg["segments"]):
        s = dict(seg)
        s.setdefault("title", cfg.get("title", ""))
        s.setdefault("title_emoji", cfg.get("title_emoji", ""))
        s["out"] = os.path.join(tmp, f"part{i}.mp4")
        render(s)
        parts.append(s["out"])
    lst = os.path.join(tmp, "list.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst,
         "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-c:a", "aac", "-b:a", "192k",
         "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-movflags", "+faststart", cfg["out"]])
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                              cfg["out"]], capture_output=True, text=True).stdout)
    print(f"fertig: {cfg['out']} ({d:.1f} s)" + ("  ⚠️ unter 61 s!" if d < 61 else ""))


def render(cfg):
    clip, start, end = cfg["input"], float(cfg["start"]), float(cfg["end"])
    dur = end - start
    tmp = tempfile.mkdtemp()
    tp = os.path.join(HERE, "textpng.py")

    # Titel oben (zweizeilig, falls lang)
    pngs = []
    title, emo = cfg.get("title", ""), cfg.get("title_emoji", "")
    tpng = os.path.join(tmp, "title.png")
    words = title.split()
    if len(title) > 22 and len(words) > 1:
        half = len(words) // 2 + len(words) % 2
        l1, l2 = " ".join(words[:half]), " ".join(words[half:])
        run(["python3", tp, tpng + ".1.png", l1, "", "120", "70", "#FFFFFF"])
        run(["python3", tp, tpng + ".2.png", l2, emo, "215", "70", "#FFE14D"])
        from PIL import Image
        a = Image.open(tpng + ".1.png"); a.alpha_composite(Image.open(tpng + ".2.png")); a.save(tpng)
    else:
        run(["python3", tp, tpng, title, emo, "160", "76", "#FFFFFF"])
    pngs.append((0, dur, tpng))
    for i, (a, b, txt, e, col) in enumerate(cfg.get("texts", [])):
        p = os.path.join(tmp, f"t{i}.png")
        run(["python3", tp, p, txt, e, str(FG_Y + FG_H - 420), "120", col or "#FFFFFF"])
        pngs.append((a, b, p))
    if cfg.get("credit"):
        p = os.path.join(tmp, "credit.png")
        run(["python3", tp, p, cfg["credit"], "", str(FG_Y + FG_H + 40), "34", "#FFFFFFB0"])
        pngs.append((0, dur, p))

    sub_path = None
    if cfg.get("subs", True):
        sub_path = os.path.join(tmp, "subs.ass")
        print("Transkript:", make_subs(clip, start, dur, sub_path))

    sfx = make_sfx(tmp)
    fx = cfg.get("focus_x", 0.5)
    crop_w = "ih*4/5"
    crop_x = f"max(0,min(iw-{crop_w},iw*{fx}-{crop_w}/2))"

    # Zoom-Ausdruck: x,y,w des Ausschnitts aus dem 4:5-Bild je nach Zeit
    zooms = cfg.get("zooms", [])
    zw = "1"; zx = "0.5"; zy = "0.5"
    for a, b, cx, cy, frac in reversed(zooms):
        cond = f"between(t,{a},{b})"
        zw = f"if({cond},{frac},{zw})"; zx = f"if({cond},{cx},{zx})"; zy = f"if({cond},{cy},{zy})"

    inputs = ["-ss", str(start), "-t", str(dur), "-i", clip]
    for _, _, p in pngs:
        inputs += ["-i", p]
    for _, kind in cfg.get("sfx", []):
        inputs += ["-i", sfx[kind]]

    f = []
    f.append(f"[0:v]setpts=PTS-STARTPTS,fps=30,split=2[a][b]")
    f.append(f"[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=25:2,eq=brightness=-0.25[bg]")
    if zooms:
        # erst 4:5-Ausschnitt, dann zeitabhängiger Zoom über scale+crop
        f.append(f"[b]crop={crop_w}:ih:'{crop_x}':0,scale={FG_W}:{FG_H},"
                 f"scale=w='{FG_W}/({zw})':h='{FG_H}/({zw})':eval=frame,"
                 f"crop={FG_W}:{FG_H}:x='max(0,min(iw-{FG_W},iw*({zx})-{FG_W}/2))':y='max(0,min(ih-{FG_H},ih*({zy})-{FG_H}/2))'[fg]")
    else:
        f.append(f"[b]crop={crop_w}:ih:'{crop_x}':0,scale={FG_W}:{FG_H}[fg]")
    f.append(f"[bg][fg]overlay=0:{FG_Y}[v0]")
    last = "v0"
    for i, (a, b, _) in enumerate(pngs):
        f.append(f"[{last}][{i+1}:v]overlay=0:0:enable='between(t,{a},{b})'[v{i+1}]")
        last = f"v{i+1}"
    if sub_path:
        f.append(f"[{last}]subtitles={sub_path}:fontsdir={FONT_DIR},format=yuv420p[v]")
    else:
        f.append(f"[{last}]format=yuv420p[v]")
    amix = ["[0:a]asetpts=PTS-STARTPTS[o]"]
    labels = ["[o]"]
    base = 1 + len(pngs)
    for j, (t, _) in enumerate(cfg.get("sfx", [])):
        ms = int(float(t) * 1000)
        amix.append(f"[{base+j}:a]adelay={ms}|{ms}[s{j}]"); labels.append(f"[s{j}]")
    amix.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[aout]")
    fc = ";".join(f + amix)
    run(["ffmpeg", "-loglevel", "error", "-y"] + inputs + ["-filter_complex", fc, "-map", "[v]", "-map", "[aout]",
         "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
         "-movflags", "+faststart", cfg["out"]])
    print("fertig:", cfg["out"])


if __name__ == "__main__":
    main()
