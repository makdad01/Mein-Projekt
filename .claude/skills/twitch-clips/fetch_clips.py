#!/usr/bin/env python3
"""Holt die Twitch-Clips seit dem letzten geplanten Lauf für die Streamer aus
tiktok/clips/config.json, filtert auf <= 59 s, blendet schon empfohlene aus und gibt sie
als JSON aus, sortiert nach Views pro Stunde. Zusätzlich werden andere deutsche Streamer
(config "neben") überflogen: von denen kommen nur Clips mit sehr vielen Views (min_views) rein. Der Zugangscode wird vom Proxy an
api.twitch.tv angehängt.

Lauf-Zeiten (deutsche Zeit) stehen in config.json unter "laufzeiten". Ohne Argument wird
das Zeitfenster automatisch bestimmt: vom vorletzten bis zum letzten Lauf-Zeitpunkt
(minus 15 min Überlappung) bis jetzt. Beispiel um 08:03 -> Clips von 01:45 bis 08:03.

Aufruf:  python3 .claude/skills/twitch-clips/fetch_clips.py          (automatisch)
         python3 .claude/skills/twitch-clips/fetch_clips.py 3       (feste Stundenzahl)
"""
import json, sys, urllib.request, urllib.parse, urllib.error, datetime as dt, pathlib
from zoneinfo import ZoneInfo

ROOT = pathlib.Path(__file__).resolve().parents[3]
cfg = json.load(open(ROOT / "tiktok/clips/config.json"))
BERLIN = ZoneInfo("Europe/Berlin")
now = dt.datetime.now(dt.timezone.utc)
fmt = lambda t: t.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def window_start():
    if len(sys.argv) > 1:
        return now - dt.timedelta(hours=float(sys.argv[1]))
    hours = sorted(cfg.get("laufzeiten", [0, 2, 8, 12, 18, 20, 22]))
    local = now.astimezone(BERLIN) + dt.timedelta(minutes=30)  # Lauf darf bis 30 min spät sein
    slots = []
    for day in (-1, 0):
        base = (local + dt.timedelta(days=day)).replace(hour=0, minute=0, second=0, microsecond=0)
        slots += [base.replace(hour=h) for h in hours]
    slots = [t for t in sorted(slots) if t <= local]
    prev_slot = slots[-2]  # der Lauf davor
    return prev_slot - dt.timedelta(minutes=15)

start = window_start()

def get(params):
    url = "https://api.twitch.tv/helix/clips?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={
        "Client-Id": cfg["twitch_client_id"],
        "Authorization": "Bearer proxy-injected",  # echter Code kommt vom Proxy
    })
    try:
        return json.load(urllib.request.urlopen(req, timeout=30))
    except urllib.error.HTTPError as e:
        if e.code == 401:
            sys.exit("FEHLER 401: Twitch-Zugangscode ungültig oder abgelaufen – siehe tiktok/clips/README.md, Abschnitt 'Code erneuern'.")
        raise

def as_clip(c, haupt):
    created = dt.datetime.fromisoformat(c["created_at"].replace("Z", "+00:00"))
    age_h = max((now - created).total_seconds() / 3600, 0.25)
    return {
        "streamer": c["broadcaster_name"],
        "hauptstreamer": haupt,
        "titel": c["title"],
        "dauer_s": round(c["duration"], 1),
        "views": c["view_count"],
        "views_pro_stunde": round(c["view_count"] / age_h),
        "erstellt": c["created_at"],
        "alter_h": round(age_h, 1),
        "sprache": c["language"],
        "geclippt_von": c["creator_name"],
        "url": c["url"],
    }

def fetch(base, max_pages=50):
    cursor = None
    for _ in range(max_pages):
        params = dict(base, started_at=fmt(start), ended_at=fmt(now), first=100)
        if cursor:
            params["after"] = cursor
        d = get(params)
        yield from d["data"]
        cursor = d.get("pagination", {}).get("cursor")
        if not cursor or not d["data"]:
            break

def helix(path, params):
    url = "https://api.twitch.tv/helix/" + path + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"Client-Id": cfg["twitch_client_id"], "Authorization": "Bearer proxy-injected"})
    return json.load(urllib.request.urlopen(req, timeout=30))

def parse_dur(t):
    import re
    h, m, s_ = (int(x or 0) for x in re.fullmatch(r"(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?", t).groups())
    return dt.timedelta(hours=h, minutes=m, seconds=s_)

def live_windows(bid):
    """Zeitfenster, in denen der Streamer wirklich live war (aus den VODs + aktuellem Stream).
    Clips außerhalb davon wurden nachträglich aus einem alten VOD geschnitten -> alter Inhalt."""
    wins = []
    try:
        for v in helix("videos", {"user_id": bid, "type": "archive", "first": 10})["data"]:
            st = dt.datetime.fromisoformat(v["created_at"].replace("Z", "+00:00"))
            wins.append((st - dt.timedelta(minutes=5), st + parse_dur(v["duration"]) + dt.timedelta(minutes=5)))
        for s_ in helix("streams", {"user_id": bid})["data"]:
            st = dt.datetime.fromisoformat(s_["started_at"].replace("Z", "+00:00"))
            wins.append((st - dt.timedelta(minutes=5), now + dt.timedelta(minutes=5)))
    except Exception:
        return None  # unbekannt -> nicht filtern
    # Streamer ohne gespeicherte VODs (oder kein VOD im Zeitfenster): unbekannt -> nicht filtern
    if not any(b >= start for a, b in wins):
        return None
    return wins

# 1) Hauptstreamer: jeden Clip <= 59 s, aber nur live geclippte (keine VOD-Clips von alten Streams)
clips = []
vod_clips = []
haupt_ids = set(cfg["streamer"].values())
for login, bid in cfg["streamer"].items():
    wins = live_windows(bid)
    for c in fetch({"broadcaster_id": bid}):
        if c["duration"] > 59:
            continue
        created = dt.datetime.fromisoformat(c["created_at"].replace("Z", "+00:00"))
        if wins is not None and not any(a <= created <= b for a, b in wins):
            vod_clips.append(as_clip(c, True)); continue
        clips.append(as_clip(c, True))
# Clipper, die nachträglich aus VODs clippen, clippen oft auch während des Streams alte Stellen -> markieren
vod_clipper = {c["geclippt_von"] for c in vod_clips}
for c in clips:
    c["clipper_macht_vod_clips"] = c["geclippt_von"] in vod_clipper

# 2) Andere deutsche Streamer: nur überfliegen, nur sehr starke Clips (Mindest-Views)
#    Quellen: Neben-Streamer-Liste + beliebte Kategorien (deutschsprachige Clips)
neben = cfg.get("neben", {})
min_views = neben.get("min_views", 100)
seen_ids = set()
gesperrt = {n.lower() for n in cfg.get("gesperrt", [])}   # Maki will von denen keine Clips mehr
def neben_ok(c):
    return (c["broadcaster_name"].lower() not in gesperrt and c["duration"] <= 59 and c["view_count"] >= min_views and c["language"] == "de"
            and c["broadcaster_id"] not in haupt_ids and c["id"] not in seen_ids)
for login, bid in neben.get("streamer", {}).items():
    for c in fetch({"broadcaster_id": bid}, max_pages=3):
        if neben_ok(c):
            seen_ids.add(c["id"]); clips.append(as_clip(c, False))
for name, gid in neben.get("kategorien", {}).items():
    for c in fetch({"game_id": gid}, max_pages=neben.get("seiten_pro_kategorie", 5)):
        if neben_ok(c):
            seen_ids.add(c["id"]); clips.append(as_clip(c, False))

# Schon empfohlene Clips rausfiltern, damit jede Stunde neue Vorschläge kommen
seen_file = ROOT / "tiktok/clips/empfohlen.txt"
seen = set(seen_file.read_text().split()) if seen_file.exists() else set()
clips = [c for c in clips if c["url"] not in seen]

clips.sort(key=lambda c: c["views_pro_stunde"], reverse=True)
print(json.dumps({"zeitraum_berlin": [start.astimezone(BERLIN).strftime("%d.%m. %H:%M"), now.astimezone(BERLIN).strftime("%d.%m. %H:%M")], "zeitraum_utc": [fmt(start), fmt(now)], "anzahl": len(clips), "schon_empfohlen_ausgeblendet": len(seen), "vod_clips_ausgeblendet": [ {k: c[k] for k in ("streamer","titel","erstellt","geclippt_von","url")} for c in vod_clips], "clips": clips}, ensure_ascii=False, indent=1))
