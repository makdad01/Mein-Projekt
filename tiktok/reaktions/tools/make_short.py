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
FG_Y, FG_W, FG_H = 0, 1080, 1920            # Vordergrund: Vollbild 9:16 (Maki 22.12.2026 – gegen TikTok-„nicht original“-Sperren)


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
    # weitere Sounds mit numpy synthetisieren
    import numpy as np, wave
    sr = 48000

    def save(name, x):
        x = np.clip(x, -1, 1)
        st = (np.stack([x, x], 1) * 32767).astype(np.int16)
        path = os.path.join(tmp, name + ".wav")
        with wave.open(path, "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(st.tobytes())
        s[name] = path

    def tone(f0, f1, d, vol=0.5, decay=30.0):
        t = np.arange(int(sr * d)) / sr
        f = f0 + (f1 - f0) * t / d
        return vol * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-decay * t)

    # pop: kurzer „Blubb“ (Tonhöhe springt nach oben) – für Texte
    save("pop", tone(300, 1100, 0.12, 0.6, 28))
    # ding: Erfolgs-Glöckchen
    t = np.arange(int(sr * 0.9)) / sr
    save("ding", 0.35 * (np.sin(2*np.pi*1320*t) + 0.5*np.sin(2*np.pi*2640*t)) * np.exp(-5 * t))
    # error: Fehler-Buzzer (2× tiefes Brummen)
    t = np.arange(int(sr * 0.22)) / sr
    b = 0.35 * np.sign(np.sin(2*np.pi*140*t)) * np.exp(-3 * t)
    save("error", np.concatenate([b, np.zeros(int(sr*0.06)), b]))
    # loading: Computer „rechnet“ – Piep-Folge + leises Summen, 6 s (wird beim Text-Ende abgeschnitten)
    rng = np.random.default_rng(3)
    d = 6.0; n = int(sr * d)
    x = 0.05 * np.sin(2*np.pi*95*np.arange(n)/sr)
    for k in range(int(d / 0.14)):
        bl = tone(rng.choice([900, 1200, 1500, 1800]), 0, 0.05, 0.18, 60)
        bl = 0.18 * np.sin(2*np.pi*rng.choice([900, 1200, 1500, 1800])*np.arange(int(sr*0.05))/sr) * np.exp(-60*np.arange(int(sr*0.05))/sr)
        i = int(k * 0.14 * sr); x[i:i+len(bl)] += bl
    save("loading", x)
    # weitere Sounds für die Bausteine
    # Discord-Sounds (nachempfunden): Nachricht-Ping, Sprachkanal betreten (aufsteigend) / verlassen (absteigend)
    def soft(f0, d, vol=0.3, dec=14):
        t = np.arange(int(sr * d)) / sr
        return vol * (np.sin(2 * np.pi * f0 * t) + 0.3 * np.sin(4 * np.pi * f0 * t)) * np.exp(-dec * t) * np.clip(t / 0.004, 0, 1)
    save("discord", np.concatenate([soft(1046, 0.07, 0.3, 30), soft(1568, 0.22, 0.32, 16)]))
    save("discord_join", np.concatenate([soft(587, 0.09, 0.3, 20), soft(784, 0.09, 0.3, 20), soft(1175, 0.25, 0.3, 12)]))
    save("discord_leave", np.concatenate([soft(1175, 0.09, 0.3, 20), soft(784, 0.09, 0.3, 20), soft(523, 0.28, 0.3, 12)]))
    save("discord_mute", soft(440, 0.12, 0.3, 30))
    save("notify", np.concatenate([tone(1568, 1568, 0.12, 0.3, 20), tone(1319, 1319, 0.12, 0.3, 20), tone(1047, 1047, 0.22, 0.3, 12)]))
    save("levelup", np.concatenate([tone(f, f, 0.09, 0.3, 8) for f in (523, 659, 784, 1047)] + [tone(1319, 1319, 0.35, 0.3, 6)]))
    save("coin", np.concatenate([tone(988, 988, 0.07, 0.3, 10), tone(1319, 1319, 0.3, 0.3, 9)]))
    t = np.arange(int(sr * 1.4)) / sr
    save("mission", 0.18 * sum(np.sin(2 * np.pi * fq * t) for fq in (392, 494, 587, 784)) * np.exp(-1.8 * t))
    save("wasted", tone(220, 70, 1.2, 0.4, 2.5))
    t = np.arange(int(sr * 1.6)) / sr                     # „Mission failed“: absteigender Moll-Akkord + dumpfer Schlag
    fail = 0.16 * sum(np.sin(2 * np.pi * fq * (1 - 0.12 * t) * t) for fq in (220, 262, 311)) * np.exp(-1.6 * t)
    fail[:int(sr * 0.25)] += tone(60, 40, 0.25, 0.45, 9)
    save("failed", fail)
    # ORIGINAL-Soundeffekte (assets/sounds/*.mp3) haben Vorrang vor den nachgebauten Tönen (Maki-Regel)
    snd = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "sounds")
    orig = {"pop": "pop", "boom": "vine_boom", "whoosh": "whoosh", "ding": "xbox_achievement", "error": "windows_error",
            "discord": "discord_ping", "discord_join": "discord_join", "discord_leave": "discord_leave",
            "notify": "iphone_notify", "whatsapp": "whatsapp", "levelup": "minecraft_level", "coin": "mario_coin",
            "mission": "gta_mission_passed", "failed": "gta_wasted", "wasted": "gta_wasted",
            "bruh": "bruh", "rizz": "rizz", "sad_violin": "sad_violin", "slap": "slap", "scan": "scan", "scan_beep": "scan_beep", "slot_spin": "slot_spin", "slot_jackpot": "slot_jackpot",
            "click": "click", "synthhit": "synthhit", "faaah": "faaah", "typing": "typing", "swipe": "swipe",
            "thuglife": "thuglife", "bass_drop": "bass_drop",
            "boxbell": "boxing_bell", "youwin": "sf_you_win", "tekken_win": "tekken_you_win"}
    maxlen = {"failed": 5.0, "notify": 1.5, "sad_violin": 4.6, "synthhit": 2.5, "swipe": 0.8, "whoosh": 0.9,
              "typing": 1.2, "click": 0.35, "thuglife": 6.0, "bass_drop": 3.0, "faaah": 2.0, "boxbell": 2.6}
    for key, name in orig.items():
        src = os.path.join(snd, name + ".mp3")
        if os.path.exists(src):
            dst = os.path.join(tmp, f"orig_{key}.wav")
            af = "loudnorm=I=-16:TP=-2"
            if key in maxlen:
                fd = min(0.4, maxlen[key] / 3)
                af = f"atrim=0:{maxlen[key]},afade=t=out:st={maxlen[key] - fd:.3f}:d={fd:.3f}," + af
            run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-af", af, "-ar", "48000", "-ac", "2", dst])
            s[key] = dst
    return s


def make_smoke(tmp, w, h, k):
    """Weicher, grüner Gift-Rauch (vertikal kachelbar, doppelt so hoch zum Hochscrollen), sehr transparent."""
    import numpy as np
    from PIL import Image, ImageFilter
    rng = np.random.default_rng(7 + k)
    a = np.zeros((h, w), np.float32)
    for _ in range(int(w * h / 9000)):
        cx, cy, r = rng.uniform(0, w), rng.uniform(0, h), rng.uniform(25, 80)
        yy, xx = np.ogrid[:h, :w]
        for dy in (-h, 0, h):   # vertikal nahtlos
            a += np.exp(-(((xx - cx) ** 2) + ((yy - cy - dy) ** 2)) / (2 * r * r)) * rng.uniform(0.3, 1)
    a = np.clip(a / a.max(), 0, 1) ** 1.6
    # zur Mitte hin (Kopf) etwas mehr, Ränder weich ausblenden
    xx = np.linspace(-1, 1, w)[None, :]
    a *= np.clip(1.2 - np.abs(xx) ** 2, 0, 1)
    al = (a * 105).astype(np.uint8)   # max ~40 % Deckkraft = „ganz leicht“
    img = np.zeros((h, w, 4), np.uint8)
    img[..., 0], img[..., 1], img[..., 2], img[..., 3] = 110, 210, 70, al
    im = Image.fromarray(img, "RGBA").filter(ImageFilter.GaussianBlur(6))
    tall = Image.new("RGBA", (w, h * 2)); tall.paste(im, (0, 0)); tall.paste(im, (0, h))
    path = os.path.join(tmp, f"smoke{k}.png"); tall.save(path)
    return path


def make_toxic(tmp, w, h, hx, hy, dur, k):
    """Realistischer Giftrauch: verwirbelte Rauchfahne (fBm-Rauschen + Domain-Warp), die aus dem Kopf
    (hx, hy relativ zur Box) aufsteigt und sich nach oben verbreitert. Ergebnis: .mov mit Alpha."""
    import numpy as np
    from PIL import Image
    rng = np.random.default_rng(21 + k)
    fps, n = 30, int(dur * 30)
    H3 = h * 3

    def fbm(hh, ww, oct=6, base=6):
        out = np.zeros((hh, ww), np.float32); amp, tot = 1.0, 0.0
        for o in range(oct):
            gs = base * 2 ** o
            g = rng.random((max(2, int(gs * hh / ww)), gs)).astype(np.float32)
            up = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((ww, hh), Image.BICUBIC), np.float32) / 255
            out += up * amp; tot += amp; amp *= 0.55
        return out / tot

    base = fbm(H3, w)
    wx, wy = fbm(H3, w, 4, 3), fbm(H3, w, 4, 3)          # Verwirbelung
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = os.path.join(tmp, f"tox{k}"); os.makedirs(d, exist_ok=True)
    for fi in range(n):
        t = fi / fps
        off = t * 140                                       # Rauch steigt
        sy = (yy + H3 - off - (wy[:h] - 0.5) * 90 * (1 + t)) % H3
        sx = (xx + (wx[:h] - 0.5) * 120 + 18 * np.sin(t * 2 + yy / 60)) % w
        nz = base[np.clip(sy.astype(int), 0, H3 - 1), np.clip(sx.astype(int), 0, w - 1)]
        nz = np.clip((nz - 0.42) * 2.6, 0, 1) ** 1.3       # Fetzen statt Brei
        up = hy - yy                                        # Höhe über dem Kopf
        reach = min(1.0, t / 0.9) * (hy + 40)               # Fahne wächst nach oben
        sigma = 40 + np.clip(up, 0, None) * 0.55            # nach oben breiter
        plume = np.exp(-((xx - hx) ** 2) / (2 * sigma ** 2))
        plume *= np.clip((up + 40) / 60, 0, 1) * np.clip((reach - up) / 80, 0, 1)
        plume *= np.clip(yy / (h * 0.25), 0, 1)             # oben weich auslaufen
        plume *= np.clip(np.minimum(xx, w - 1 - xx) / (w * 0.15), 0, 1)   # seitlich weich
        dens = nz * plume
        fade = min(1.0, t / 0.3) * min(1.0, (dur - t) / 0.4)
        a = np.clip(dens * 1.6, 0, 1) * 0.85 * fade
        glow = np.clip(dens * 1.8 - 0.4, 0, 1)
        img = np.zeros((h, w, 4), np.uint8)
        img[..., 0] = (55 + 110 * glow).astype(np.uint8)
        img[..., 1] = (150 + 100 * glow).astype(np.uint8)
        img[..., 2] = (45 + 60 * glow).astype(np.uint8)
        img[..., 3] = (a * 255).astype(np.uint8)
        Image.fromarray(img, "RGBA").save(os.path.join(d, f"{fi:04d}.png"))
    out = os.path.join(tmp, f"tox{k}.mov")
    run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(fps), "-i", os.path.join(d, "%04d.png"),
         "-c:v", "qtrle", "-pix_fmt", "argb", out])
    return out


def make_mask(tmp, w, h, k, strength=1.0):
    import numpy as np
    from PIL import Image
    yy = np.linspace(-1, 1, h)[:, None]; xx = np.linspace(-1, 1, w)[None, :]
    m = np.clip((1 - (xx ** 2 + yy ** 2)) * 1.6, 0, 1) ** 1.5 * strength
    path = os.path.join(tmp, f"mask{k}.png"); Image.fromarray((m * 255).astype(np.uint8), "L").save(path)
    return path


def ass_time(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


SUBS_Y = [None]   # wird pro Segment über "subs_y" gesetzt
SUBS_STYLE = [78, W // 2, False, 0, False]   # + Wörter pro Einblendung (0 = ganzer Satz), Groß/klein beibehalten   # Schriftgröße, x-Mitte, Schlüsselwort gelb ("subs_size", "subs_x", "subs_highlight")


def make_subs(clip, start, dur, path, only=None, fix=None):
    import numpy as np
    from faster_whisper import WhisperModel
    # mit Vorlauf transkribieren – sonst erkennt Whisper Sätze, die mitten drin anfangen, oft gar nicht
    ctx = min(start, 8.0)
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(start - ctx), "-t", str(dur + ctx), "-i", clip,
                          "-f", "s16le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
    m = WhisperModel("medium", device="cpu", compute_type="int8")
    segs, _ = m.transcribe(np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0,
                           language="de", word_timestamps=True)
    import re
    words = []
    for sg in segs:
        for w in sg.words:
            w.start -= ctx; w.end -= ctx
            # nur Wörter im Ausschnitt, keine Whisper-Halluzinationen mit fremden Schriftzeichen
            if 0 <= w.start < dur and not re.search(r"[^\x00-\u024F’„“…]", w.word):
                words.append(w)
    chunks, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) == 3 or w.word.strip().endswith((".", "?", "!", ",")):
            chunks.append(cur); cur = []
    if cur:
        chunks.append(cur)
    items = []
    for i, c in enumerate(chunks):
        a = c[0].start
        # "subs_only": nur in diesen Zeitfenstern (Sek. ab Segmentstart) Untertitel zeigen
        if only and not any(x <= a < y for x, y in only):
            continue
        b = chunks[i + 1][0].start if i + 1 < len(chunks) else c[-1].end + 0.4
        b = min(b, c[-1].end + 0.6)
        txt = " ".join(w.word.strip() for w in c).upper()
        for k, v in (fix or {}).items():   # "subs_fix": Whisper-Fehler korrigieren
            txt = txt.replace(k.upper(), v.upper())
        items.append((a, b, txt))
    write_ass(path, items, SUBS_Y[0])
    return " ".join(w.word.strip() for w in words)


def write_ass(path, items, y=None):
    y = y or FG_Y + FG_H - 170
    lines = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "",
             "[V4+ Styles]",
             "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
             f"Style: S,Inter Display Black,{SUBS_STYLE[0]},&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,7,2,2,60,60,0,1",
             "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    import re
    stop = {"ICH", "DU", "ER", "SIE", "ES", "WIR", "IHR", "UND", "ODER", "ABER", "DANN", "DAS", "DIE", "DER", "DEN",
            "DEM", "EIN", "EINE", "EINEN", "EINFACH", "ICH,", "SO", "JA", "NICHT", "AUCH", "MAL", "IST", "BIN", "HABE", "ZU"}
    chunk = SUBS_STYLE[3] if len(SUBS_STYLE) > 3 else 0
    if chunk:   # ghgott-Stil: 2–3 Wörter pro Einblendung, Zeit nach Wortlänge verteilt
        out = []
        for a, b, txt in items:
            ws = txt.split()
            parts = [" ".join(ws[i:i + chunk]) for i in range(0, len(ws), chunk)] or [txt]
            tot = sum(len(p) + 2 for p in parts); t = a
            for p_ in parts:
                d = (b - a) * (len(p_) + 2) / tot
                out.append((t, t + d, p_)); t += d
        items = out
    for n, (a, b, txt) in enumerate(items):
        txt = txt.rstrip(",") if (len(SUBS_STYLE) > 4 and SUBS_STYLE[4]) else txt.upper().rstrip(",")
        if SUBS_STYLE[2]:   # „ghgott“-Stil: wichtigstes Wort gelb
            ws = txt.split()
            cand = [w for w in ws if re.sub(r"[^\wÄÖÜ]", "", w).upper() not in stop]
            if cand and len(ws) > 1:
                k = max(cand, key=lambda w: len(w))
                col = "&HFFDC50&" if (chunk and n % 3 == 2) else "&H4DE1FF&"   # ghgott: meist gelb, ab und zu türkis
                i = ws.index(k); ws[i] = "{\\c" + col + "}" + k + "{\\c&HFFFFFF&}"
                txt = " ".join(ws)
        lines.append(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},S,,0,0,0,,{{\\pos({SUBS_STYLE[1]},{y})\\fscx105\\fscy105\\t(0,90,\\fscx100\\fscy100)}}{txt}")
    open(path, "w").write("\n".join(lines) + "\n")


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
        for k in ("fg_y", "fg_h", "fg_w", "fg_x", "title_y", "title_size", "subs_y", "subs_size", "subs_x", "texts_y", "texts_size", "texts_x", "sfx_vol", "subs_highlight", "label", "label_y", "grade", "bar", "subs", "subs_chunk", "subs_case"):   # Layout vom Ganzen erben
            if k in cfg:
                s.setdefault(k, cfg[k])
        s["out"] = os.path.join(tmp, f"part{i}.mp4")
        s["segment_index"] = i
        if i > 0:
            s.setdefault("intro_sfx", False)   # Synth-Hit nur ganz am Anfang
        render(s)
        parts.append(s["out"])
    lst = os.path.join(tmp, "list.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst,
         "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-c:a", "aac", "-b:a", "192k",
         "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-movflags", "+faststart", cfg["out"]])
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                              cfg["out"]], capture_output=True, text=True).stdout)
    print(f"fertig: {cfg['out']} ({d:.1f} s)" + ("  ⚠️ unter 61 s!" if d < 61 else ""))


def render(cfg):
    # Layout pro Segment anpassbar (TikTok-Safe-Zone!): "fg_y" = Oberkante Bild, "fg_h" = Bildhöhe
    global FG_Y, FG_H, FG_W
    FG_Y, FG_H = cfg.get("fg_y", 0), cfg.get("fg_h", 1920)   # Standard Vollbild: kein kleiner Streifen mit Blur = sieht nicht nach Reupload aus
    FG_W = cfg.get("fg_w", 1080)            # schmaler + "fg_x" = Bild weg von der rechten TikTok-Button-Spalte
    fg_x = cfg.get("fg_x", (1080 - FG_W) // 2)
    clip, start, end = cfg["input"], float(cfg["start"]), float(cfg["end"])
    dur_in = end - start
    hold = float(cfg.get("hold_end", 0))      # Ende verlängern (z. B. damit Karte/Sound ausklingen)
    # Maki 16.12.2026: NIE ein eingefrorenes Ende (TikTok sperrt sonst wegen „Static/Frozen“)!
    # -> Video läuft im Halte-Bereich einfach weiter; nur wenn die Quelle zu Ende ist, wird der Rest
    #    mit langsamem Zoom überbrückt (Bewegung statt Standbild).
    pad = 0.0
    if hold:
        try:
            src_len = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                            clip], capture_output=True, text=True).stdout)
        except ValueError:
            src_len = end
        more = max(0.0, min(hold, src_len - end - 0.05))
        pad = round(hold - more, 2) if hold - more > 0.05 else 0.0
        dur_in += more
        hold = pad
    dur = dur_in + hold
    tmp = tempfile.mkdtemp()
    tp = os.path.join(HERE, "textpng.py")

    # Titel oben (zweizeilig, falls lang)
    pngs = []
    title, emo = cfg.get("title", ""), cfg.get("title_emoji", "")
    tpng = os.path.join(tmp, "title.png")
    words = title.split()
    if "|" in title or (len(title) > 22 and len(words) > 1):
        if "|" in title:   # Zeilenumbruch selbst festlegen: "Zeile 1|Zeile 2"
            l1, l2 = [x.strip() for x in title.split("|", 1)]
        else:
            half = len(words) // 2 + len(words) % 2
            l1, l2 = " ".join(words[:half]), " ".join(words[half:])
        ty, ts = cfg.get("title_y", 120), cfg.get("title_size", 70)
        run(["python3", tp, tpng + ".1.png", l1, "", str(ty), str(ts), "#FFFFFF"])
        run(["python3", tp, tpng + ".2.png", l2, emo, str(ty + int(ts * 1.35)), str(ts), "#FFE14D"])
        from PIL import Image
        a = Image.open(tpng + ".1.png"); a.alpha_composite(Image.open(tpng + ".2.png")); a.save(tpng)
    else:
        run(["python3", tp, tpng, title, emo, str(cfg.get("title_y", 160)), str(cfg.get("title_size", 76)), "#FFFFFF"])
    pngs.append((0, dur, tpng))
    for i, (a, b, txt, e, col) in enumerate(cfg.get("texts", [])):
        p = os.path.join(tmp, f"t{i}.png")
        run(["python3", tp, p, txt, e, str(cfg.get("texts_y", FG_Y + FG_H - 420)), str(cfg.get("texts_size", 120)), col or "#FFFFFF",
             "", str(cfg.get("texts_x", 540))])
        pngs.append((a, b, p))
    import ui_cards
    if cfg.get("bar"):                     # [y, links, rechts] – lila Namensbalken im Split
        p = os.path.join(tmp, "bar.png"); y, l, r = cfg["bar"][:3]; ui_cards.bar(p, y, l, r, *cfg["bar"][3:4]); pngs.append((0, dur, p))
    if cfg.get("watermark") is not None:   # y – kleines „🦊 TWITCHMAINI“
        p = os.path.join(tmp, "wm.png"); ui_cards.watermark(p, cfg["watermark"]); pngs.append((0, dur, p))
    if cfg.get("watermark_center", False):  # seit 22.12.2026 AUS: TikTok wertet Wasserzeichen im Bild als „nicht original“ – Name steckt jetzt in der Titel-Pille
        p = os.path.join(tmp, "wm_c.png"); ui_cards.watermark(p, cfg.get("watermark_center_y", 1160), 150, 28); pngs.append((0, dur, p))
    if cfg.get("label"):                   # Themen-Label oben links
        p = os.path.join(tmp, "label.png"); ui_cards.card(p, "label", cfg["label"], "", cfg.get("label_y", 262)); pngs.append((0, dur, p))
    # Automatische Sound-Regeln (Vorlage: „Soundeffekte, die deine Videos sofort besser machen“):
    # Anfang → Synth-Hit, Überschrift/Label → Typing, Segmentwechsel → Swipe, Text-Kärtchen → Click
    auto_sfx = cfg.setdefault("sfx", [])
    def free(t):
        return not any(abs(e[0] - t) < 0.12 for e in auto_sfx)
    if cfg.get("intro_sfx", True) and cfg.get("title") and free(0.0):
        auto_sfx.append([0.0, "synthhit", None, 0.35])
    if cfg.get("label") and free(0.15):
        auto_sfx.append([0.15, "typing", None, 0.25])
    if cfg.get("segment_index", 0) > 0 and not cfg.get("cut") and free(0.0):   # "cut": true = harter Kamera-Schnitt im selben Clip, kein Swipe
        auto_sfx.append([0.0, "swipe", None, 0.35])
    for fb in cfg.get("flashback", []):              # Label zur Rückblende
        cfg.setdefault("cards", []).append([fb[0], fb[1], "flashback", fb[2] if len(fb) > 2 else "<< VORHIN", "", fb[3] if len(fb) > 3 else 440])
    for i, c in enumerate(cfg.get("cards", [])):   # [von, bis, art, text1, text2, y(, header)]
        p = os.path.join(tmp, f"card{i}.png")
        ui_cards.card(p, c[2], c[3], c[4], c[5] if len(c) > 5 else 420, x=c[7] if len(c) > 7 else 140,
                      header=c[6] if len(c) > 6 else "CHAT")
        pngs.append((c[0], c[1], p))
        auto = {"discord": "discord", "discord_join": "discord_join", "discord_leave": "discord_leave",
                "iphone": "notify", "whatsapp": "whatsapp", "levelup": "levelup", "mission": "mission", "failed": "failed", "wasted": "wasted",
                "minecraft": "levelup", "achievement": "ding", "error": "error", "poll": "pop", "flashback": "whoosh", "slap": "slap", "sticker": "pop"}.get(c[2])
        if not auto and c[2] in ("chat", "chatstack", "twitchchat", "badge", "thought", "quest", "rating", "profile", "calc", "label", "google", "avatar", "rule", "sticker", "pill"):
            auto = "click"
        if auto and not any(abs(e[0] - c[0]) < 0.05 for e in cfg.get("sfx", [])):   # passender Sound automatisch
            cfg.setdefault("sfx", []).append([c[0], auto, None, 0.3 if auto.startswith("discord") or auto in ("notify", "click") else 0.2])
    if cfg.get("credit"):
        p = os.path.join(tmp, "credit.png")
        run(["python3", tp, p, cfg["credit"], "", str(FG_Y + FG_H + 40), "34", "#FFFFFFB0"])
        pngs.append((0, dur, p))

    # "scan": [[von, bis, x, y, w, h], ...] – grünes Scan-Raster über einem Objekt (Ausgabe-Koordinaten),
    #  Scan-Balken läuft hoch/runter, „SCANNING…“ blinkt, danach Piep (Maki: Kühlschrank scannen)
    for k, (a, b, sx, sy, sw, sh) in enumerate(cfg.get("scan", [])):
        from PIL import Image, ImageDraw
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rectangle([sx, sy, sx + sw, sy + sh], fill=(0, 255, 120, 28))
        for gx in range(sx, sx + sw, 26): d.line([gx, sy, gx, sy + sh], fill=(0, 255, 120, 90), width=2)
        for gy in range(sy, sy + sh, 26): d.line([sx, gy, sx + sw, gy], fill=(0, 255, 120, 90), width=2)
        L = 46
        for cx, cy, dx, dy in [(sx, sy, 1, 1), (sx + sw, sy, -1, 1), (sx, sy + sh, 1, -1), (sx + sw, sy + sh, -1, -1)]:
            d.line([cx, cy, cx + dx * L, cy], fill=(0, 255, 120, 255), width=8); d.line([cx, cy, cx, cy + dy * L], fill=(0, 255, 120, 255), width=8)
        pth = os.path.join(tmp, f"scan{k}.png"); im.save(pth)
        pngs.append((a, b, pth))
        cfg.setdefault("sfx", []).append([a, "scan", round(b - a, 2), 0.45])
        cfg["sfx"].append([b - 0.05, "scan_beep", 0.6, 0.35])

    sub_path = None
    if cfg.get("subs", True):
        sub_path = os.path.join(tmp, "subs.ass")
        SUBS_Y[0] = cfg.get("subs_y")
        SUBS_STYLE[:] = [cfg.get("subs_size", 78), cfg.get("subs_x", W // 2), cfg.get("subs_highlight", False),
                         cfg.get("subs_chunk", 0), cfg.get("subs_case", False)]
        if cfg.get("subs_manual"):   # [[a, b, "TEXT"], ...] – eigene Untertitel, wenn Whisper danebenliegt
            write_ass(sub_path, cfg["subs_manual"], cfg.get("subs_y"))
        else:
          print("Transkript:", make_subs(clip, start, dur_in, sub_path, cfg.get("subs_only"), cfg.get("subs_fix")))

    sfx = make_sfx(tmp)
    fx = cfg.get("focus_x", 0.5)
    crop_w = f"ih*{FG_W / FG_H:.5f}"   # Ausschnitt passend zum Bildformat (4:5, Vollbild 9:16, …)
    crop_x = f"max(0,min(iw-{crop_w},iw*{fx}-{crop_w}/2))"

    # Zoom-Ausdruck: x,y,w des Ausschnitts aus dem 4:5-Bild je nach Zeit
    zooms = cfg.get("zooms", [])
    zw = "1"; zx = "0.5"; zy = "0.5"
    for a, b, cx, cy, frac in reversed(zooms):
        cond = f"between(t,{a},{b})"
        zw = f"if({cond},{frac},{zw})"; zx = f"if({cond},{cx},{zx})"; zy = f"if({cond},{cy},{zy})"

    inputs = ["-ss", str(start), "-t", str(dur_in), "-i", clip]
    for _, _, p in pngs:
        inputs += ["-i", p]
    for e in cfg.get("sfx", []):
        inputs += ["-i", sfx[e[1]]]

    f = []
    # Eingebrannte Untertitel/Overlays des Streams loswerden (sonst Doppel-Untertitel!):
    #  "src_crop": [x, y, w, h]  -> Quelle zuschneiden (Anteile 0..1), z. B. Untertitel-Leiste unten weg
    #  "hide": [[x, y, w, h], ...] -> diese Bereiche stark verwischen
    pre = "setpts=PTS-STARTPTS,fps=30"
    if hold:   # Quelle zu Ende -> letztes Bild verlängern, aber mit Zoom, damit es nie stillsteht
        try:
            sw, sh = [int(v) for v in subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                      "stream=width,height", "-of", "csv=p=0", clip], capture_output=True, text=True).stdout.strip().split(",")[:2]]
        except ValueError:
            sw, sh = 1920, 1080
        n0 = int(dur_in * 30)
        pre += (f",tpad=stop_mode=clone:stop_duration={hold},"
                f"zoompan=z='if(gte(in,{n0}),1+0.004*(in-{n0}),1)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={sw}x{sh}:fps=30")
    src = "[0:v]"
    cam = cfg.get("cam")   # [x, y, w, h] der Webcam in der Originalquelle -> Split-Layout: Cam oben, Spiel unten
    if cam:
        f.append(f"[0:v]{pre},split=2[src][camsrc]")
        pre, src = "null", "[src]"
    if cfg.get("src_crop"):
        x, y, w, h = cfg["src_crop"]
        pre += f",crop=iw*{w}:ih*{h}:iw*{x}:ih*{y}"
    hides = cfg.get("hide", [])
    if hides:
        f.append(f"{src}{pre},split={len(hides)+1}[h0]" + "".join(f"[hs{k}]" for k in range(len(hides))))
        cur = "h0"
        for k, hd in enumerate(hides):   # [x, y, w, h] oder [x, y, w, h, von, bis] (nur in diesem Zeitfenster)
            x, y, w, h = hd[:4]
            en = f":enable='between(t,{hd[4]},{hd[5]})'" if len(hd) == 6 else ""
            f.append(f"[hs{k}]crop=iw*{w}:ih*{h}:iw*{x}:ih*{y},boxblur=lr='min(30,min(w,h)/2-1)':lp=3:cr='min(15,min(cw,ch)/2-1)':cp=3[hb{k}]")
            f.append(f"[{cur}][hb{k}]overlay=W*{x}:H*{y}{en}[h{k+1}]")
            cur = f"h{k+1}"
        f.append(f"[{cur}]split=2[a][b]")
    else:
        f.append(f"{src}{pre},split=2[a][b]")
    f.append(f"[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=25:2,eq=brightness=-0.25[bg]")
    if cam:
        iw, ih = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                     "stream=width,height", "-of", "csv=p=0", clip], capture_output=True, text=True).stdout.split(",")[:2])
        cx, cy, cw, chh = cam
        CH = int(FG_W * (chh * ih) / (cw * iw)) // 2 * 2
        CH = min(CH, int(FG_H * 0.6)) // 2 * 2
        GH = FG_H - CH
        gw = f"ih*{FG_W / GH:.4f}"
        gx = f"max(0,min(iw-{gw},iw*{fx}-{gw}/2))"
        f.append(f"[camsrc]crop=iw*{cw}:ih*{chh}:iw*{cx}:ih*{cy},scale={FG_W}:{CH}[camv]")
        f.append(f"[b]crop={gw}:ih:'{gx}':0,scale={FG_W}:{GH}[gv]")
        f.append(f"[camv][gv]vstack,drawbox=x=0:y={CH-3}:w={FG_W}:h=6:color=black@0.9:t=fill[fg]")
    elif zooms:
        # erst 4:5-Ausschnitt, dann zeitabhängiger Zoom über scale+crop
        f.append(f"[b]crop={crop_w}:ih:'{crop_x}':0,scale={FG_W}:{FG_H},"
                 f"scale=w='{FG_W}/({zw})':h='{FG_H}/({zw})':eval=frame,"
                 f"crop={FG_W}:{FG_H}:x='max(0,min(iw-{FG_W},iw*({zx})-{FG_W}/2))':y='max(0,min(ih-{FG_H},ih*({zy})-{FG_H}/2))'[fg]")
    else:
        f.append(f"[b]crop={crop_w}:ih:'{crop_x}':0,scale={FG_W}:{FG_H}[fg]")
    # "grade": Color-Grading nur fürs Hauptbild (Maki: „professionell, hochwertig“)
    #  cinematic = Kontrast + Teal/Orange + Schärfe + Vignette, punchy = knalliger für Gaming
    GRADES = {
        "cinematic": "eq=contrast=1.10:brightness=0.015:saturation=1.16:gamma=1.04,"
                     "colorbalance=rs=-0.04:bs=0.05:rm=0.02:bm=-0.02:rh=0.05:gh=0.01:bh=-0.04,"
                     "unsharp=5:5:0.8:5:5:0,vignette=angle=PI/7",
        "punchy": "eq=contrast=1.12:saturation=1.30:gamma=0.98,unsharp=5:5:0.9:5:5:0,vignette=angle=PI/6",
    }
    g = cfg.get("grade")
    if g:
        f.append(f"[fg]{GRADES.get(g, g)}[fgg]")
    f.append(f"[bg][{'fgg' if g else 'fg'}]overlay={fg_x}:{FG_Y}[v0]")
    last = "v0"
    # "boxes": [[x, y, w, h, farbe], ...] (Pixel im fertigen Bild) – deckende Balken, z. B. über fremde Titel-Kästen
    #  von Clip-Kanälen (gegen „nicht original“), darauf kommt dann unser eigener Text
    for k, bx in enumerate(cfg.get("boxes", [])):
        x, y, w, h = bx[:4]; col = bx[4] if len(bx) > 4 else "black@0.92"
        f.append(f"[{last}]drawbox=x={x}:y={y}:w={w}:h={h}:color={col}:t=fill[bx{k}]")
        last = f"bx{k}"
    # "flashback": [[von, bis, "<< VORHIN"], ...] – Schwarz-Weiß-Rückblende mit Label + Rausch-Look
    for k, fb in enumerate(cfg.get("flashback", [])):
        a, b = fb[0], fb[1]
        f.append(f"[{last}]hue=s=0:enable='between(t,{a},{b})',eq=contrast=1.15:enable='between(t,{a},{b})',"
                 f"noise=alls=12:allf=t:enable='between(t,{a},{b})'[fb{k}]")
        last = f"fb{k}"
    # "toxic": [[von, bis, x, y, w, h, kopf_x, kopf_y], ...] – kurzer „Giftgas“-Look (Maki-Vorlage Gasmaske):
    # Bereich dunkel + giftgrün eingefärbt, Neon-Rauch quillt aus dem Kopf (Kopf relativ zur Box)
    for k, (a, b, x, y, w, h, hx, hy) in enumerate(cfg.get("toxic", [])):
        tox = make_toxic(tmp, w, h, hx, hy, b - a, k)
        mask = make_mask(tmp, w, h, 100 + k, 0.6)   # nur 60 % – natürlich kränklich statt Neon
        fi = "alpha=1"
        f.append(f"movie={mask}:loop=0,setpts=N/30/TB,trim=end={dur},format=gray[tx{k}k]")
        f.append(f"[{last}]split=2[tx{k}m][tx{k}c]")
        f.append(f"[tx{k}c]crop={w}:{h}:{x}:{y},colorchannelmixer=rr=0.55:rg=0.15:rb=0.02:gr=0.15:gg=0.85:gb=0.05:br=0.05:bg=0.15:bb=0.45,"
                 f"eq=contrast=1.15:brightness=-0.06:saturation=0.8,format=rgba[tx{k}g];[tx{k}g][tx{k}k]alphamerge,"
                 f"fade=t=in:st={a}:d=0.25:{fi},fade=t=out:st={b-0.35}:d=0.35:{fi}[tx{k}t]")
        f.append(f"movie={tox},setpts=PTS+{a}/TB,format=rgba,fade=t=out:st={b-0.35}:d=0.35:{fi}[tx{k}s]")
        f.append(f"[tx{k}m][tx{k}t]overlay={x}:{y}:enable='between(t,{a},{b})'[tx{k}a]")
        f.append(f"[tx{k}a][tx{k}s]overlay={x}:{y}:eof_action=pass:enable='between(t,{a},{b})'[tx{k}]")
        last = f"tx{k}"
    # "sick": [[von, bis, x, y, w, h], ...] (Pixel im fertigen Bild) – Person sieht „vergiftet“ aus:
    # leicht grünlich + dezenter giftiger Rauch, weich ein-/ausgeblendet
    for k, (a, b, x, y, w, h) in enumerate(cfg.get("sick", [])):
        smoke = make_smoke(tmp, w, h, k)
        fi = f"alpha=1"
        f.append(f"[{last}]split=2[sk{k}m][sk{k}c]")
        mask = make_mask(tmp, w, h, k)   # weicher Rand – keine sichtbare Kante
        f.append(f"movie={mask}:loop=0,setpts=N/30/TB,trim=end={dur},format=gray[sk{k}k]")
        f.append(f"[sk{k}c]crop={w}:{h}:{x}:{y},colorchannelmixer=rr=0.78:rg=0.12:gg=1.08:gb=0.04:bb=0.72:bg=0.12,"
                 f"eq=saturation=0.85:brightness=-0.02,format=rgba[sk{k}g];[sk{k}g][sk{k}k]alphamerge,"
                 f"fade=t=in:st={a}:d=0.5:{fi},fade=t=out:st={b-0.5}:d=0.5:{fi}[sk{k}t]")
        f.append(f"movie={smoke}:loop=0,setpts=N/30/TB,trim=end={dur},format=rgba,"
                 f"crop={w}:{h}:0:'{h}-mod(t*55,{h})',"
                 f"fade=t=in:st={a}:d=0.6:{fi},fade=t=out:st={b-0.6}:d=0.6:{fi}[sk{k}s]")
        f.append(f"[sk{k}m][sk{k}t]overlay={x}:{y}:enable='between(t,{a},{b})'[sk{k}a]")
        f.append(f"[sk{k}a][sk{k}s]overlay={x}:{y}:shortest=0:eof_action=pass:enable='between(t,{a},{b})'[sk{k}]")
        last = f"sk{k}"
    for i, (a, b, _) in enumerate(pngs):
        f.append(f"[{last}][{i+1}:v]overlay=0:0:enable='between(t,{a},{b})'[v{i+1}]")
        last = f"v{i+1}"
    for k, (a, b, sx, sy, sw, sh) in enumerate(cfg.get("scan", [])):
        font = os.path.join(FONT_DIR, "Inter-Black.otf")
        yy = f"{sy}+abs(mod((t-{a})*{sh/1.1:.1f},{2*sh})-{sh})"   # Balken pendelt hoch/runter
        f.append(f"color=c=0x00FF78@0.45:s={sw}x18:d={b + 1},format=rgba[scb{k}];color=c=0xCCFFE0@0.95:s={sw}x4:d={b + 1},format=rgba[scl{k}];"
                 f"[{last}][scb{k}]overlay=x={sx}:y='{yy}-9':enable='between(t,{a},{b})'[sca{k}];"
                 f"[sca{k}][scl{k}]overlay=x={sx}:y='{yy}-2':enable='between(t,{a},{b})',"
                 f"drawtext=fontfile={font}:expansion=none:text='SCANNING…':fontsize=34:fontcolor=0x00FF78:borderw=3:bordercolor=black:"
                 f"x={sx}+10:y={sy}-48:enable='between(t,{a},{b})*lt(mod(t,0.6),0.4)'[sc{k}]")
        last = f"sc{k}"
    # "loadbar": [von, bis, mitte_x, y] – animierter Ladebalken (z. B. über dem Kopf: „Gehirn lädt…“),
    # füllt sich und bleibt bei 99 % hängen
    if cfg.get("loadbar"):
        a, b, cx, y = cfg["loadbar"]
        bw, bh, d = 440, 58, b - a
        font = os.path.join(FONT_DIR, "Inter-Black.otf")
        prog = f"min(0.99,t/{d}*0.99)"   # erreicht 99 % genau am Ende (= wenn die Antwort kommt)
        f.append(f"color=c=0x222222:s={bw}x{bh}:d={d}[lb0];color=c=0x3DDC84:s={bw}x{bh}:d={d}[lb1];"
                 f"[lb0][lb1]overlay=x='-{bw}+{bw}*{prog}',"
                 f"drawtext=fontfile={font}:expansion=none:text='GEHIRN LÄDT…':fontsize=28:fontcolor=white:"
                 f"borderw=3:bordercolor=black:x=18:y=(h-text_h)/2,"
                 f"drawtext=fontfile={font}:text='%{{eif\\:min(99\\,t/{d}*99)\\:d}}':fontsize=28:fontcolor=white:"
                 f"borderw=3:bordercolor=black:x=w-text_w-48:y=(h-text_h)/2,"
                 f"drawtext=fontfile={font}:expansion=none:text='%':fontsize=28:fontcolor=white:"
                 f"borderw=3:bordercolor=black:x=w-42:y=(h-text_h)/2,"
                 f"pad=w={bw+12}:h={bh+12}:x=6:y=6:color=white,setpts=PTS+{a}/TB[lbv]")
        f.append(f"[{last}][lbv]overlay=x={int(cx - bw/2 - 6)}:y={y}:enable='between(t,{a},{b})'[lb]")
        last = "lb"
    # "timer": [start, stopp, sichtbar_bis, x, y, "LABEL"] – Stoppuhr zählt ab start hoch, bleibt bei stopp
    # stehen und wird rot (z. B. „wie lange ohne Unfall?“)
    if cfg.get("timer"):
        a, b, c, x, y = cfg["timer"][:5]
        lab = cfg["timer"][5] if len(cfg["timer"]) > 5 else "TIMER"
        font = os.path.join(FONT_DIR, "Inter-Black.otf")
        dt = b - a
        sec, dec = int(dt), int(round((dt - int(dt)) * 10)) % 10
        run_t = "%{eif\\:t-" + str(a) + "\\:d},%{eif\\:mod((t-" + str(a) + ")*10\\,10)\\:d} s"
        f.append(f"[{last}]drawbox=x={x}:y={y}:w=300:h=130:color=0x1A1230@0.88:t=fill:enable='between(t,{a},{c})',"
                 f"drawbox=x={x}:y={y}:w=300:h=130:color=0xD6AA50:t=4:enable='between(t,{a},{b})',"
                 f"drawbox=x={x}:y={y}:w=300:h=130:color=0xE0302A:t=6:enable='between(t,{b},{c})',"
                 f"drawtext=fontfile={font}:expansion=none:text='{lab}':fontsize=26:fontcolor=0xD6AA50:x={x+22}:y={y+16}:enable='between(t,{a},{c})',"
                 f"drawtext=fontfile={font}:text='{run_t}':fontsize=64:fontcolor=white:x={x+22}:y={y+52}:enable='between(t,{a},{b})',"
                 f"drawtext=fontfile={font}:expansion=none:text='{sec},{dec} s':fontsize=64:fontcolor=0xFF3B30:x={x+22}:y={y+52}:enable='between(t,{b},{c})'[tm]")
        last = "tm"
    if sub_path:
        f.append(f"[{last}]subtitles={sub_path}:fontsdir={FONT_DIR},format=yuv420p[v]")
    else:
        f.append(f"[{last}]format=yuv420p[v]")
    amix = [f"[0:a]asetpts=PTS-STARTPTS{f',apad=pad_dur={hold}' if hold else ''}[o]"]
    labels = ["[o]"]
    base = 1 + len(pngs)
    for j, e in enumerate(cfg.get("sfx", [])):   # [zeit, art] / [zeit, art, dauer] / [zeit, art, dauer, lautstärke]
        ms = int(float(e[0]) * 1000)
        cut = f"atrim=0:{e[2]},afade=t=out:st={max(0, e[2]-0.15)}:d=0.15," if len(e) > 2 and e[2] else ""
        vol = e[3] if len(e) > 3 else cfg.get("sfx_vol", 0.5)   # Sounds dezent unter dem Originalton (Maki: „ein bisschen leiser“)
        amix.append(f"[{base+j}:a]{cut}volume={vol},adelay={ms}|{ms}[s{j}]"); labels.append(f"[s{j}]")
    amix.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[aout]")
    fc = ";".join(f + amix)
    run(["ffmpeg", "-loglevel", "error", "-y"] + inputs + ["-filter_complex", fc, "-map", "[v]", "-map", "[aout]",
         "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
         "-movflags", "+faststart", cfg["out"]])
    print("fertig:", cfg["out"])


if __name__ == "__main__":
    main()
