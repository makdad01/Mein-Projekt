# python3 add_intro.py cfg.json vo.mp3 "LABEL" "PILL_HEADER" "PILL_TEXT"  -> fügt KI-Intro als erstes Segment ein
import json, sys, subprocess, os
N = "/tmp/claude-0/s/022100114657/scratchpad"; T = "/home/user/Mein-Projekt/tiktok/reaktions/tools"
cfgp, vo, label, ph, pt = sys.argv[1:6]
c = json.load(open(cfgp)); d0 = os.path.dirname(os.path.abspath(cfgp))
segs = [s for s in c["segments"] if not s.get("_intro")]
first = dict(segs[0]); clean = dict(first)
clean.update(start=first["start"] + 0.5, end=first["start"] + 1.3, subs=False, cards=[], texts=[], sfx=[], cut=False,
             out=f"{d0}/intro_clean.mp4", title="", intro_sfx=False)
json.dump(clean, open(f"{d0}/intro_clean.json", "w"))
env = dict(os.environ, PYTHONPATH=f"{N}/py")
subprocess.run(["python3", f"{T}/make_short.py", f"{d0}/intro_clean.json"], check=True, env=env, capture_output=True)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", "0.3", "-i", f"{d0}/intro_clean.mp4", "-frames:v", "1", f"{d0}/intro.png"], check=True)
d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", vo], capture_output=True, text=True).stdout) + 0.6
nf = int(d * 30)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-loop", "1", "-i", f"{d0}/intro.png", "-i", vo, "-filter_complex",
    f"[0:v]scale=1080:1920,zoompan=z='1+0.0012*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={nf}:s=1080x1920:fps=30,"
    f"gblur=sigma=2.5,eq=brightness=-0.15:saturation=0.85,trim=0:{d}[v];[1:a]adelay=200|200,volume=1.5,apad,atrim=0:{d}[a]",
    "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "16", "-r", "30", "-c:a", "aac", "-ar", "48000", "-ac", "2", f"{d0}/intro_src.mp4"], check=True)
intro = dict(_intro=True, input=f"{d0}/intro_src.mp4", start=0, end=d, focus_x=0.5, subs=False, cut=False, grade="",
             texts=[[0.1, d, label, "", "#FFE14D"]], texts_y=640, texts_size=100,
             cards=[[0.1, d, "pill", ph, pt, 300, "🎬", 130]], sfx=[[0.05, "whoosh", None, 0.5]])
# Titel-Pille vom ersten echten Segment entfernen (steht jetzt im Intro)
segs[0] = dict(segs[0]); segs[0]["cards"] = [x for x in segs[0].get("cards", []) if x[2] != "pill"]; segs[0]["cut"] = True
c["segments"] = [intro] + segs
json.dump(c, open(cfgp, "w"), indent=1); print("intro", round(d, 1))
