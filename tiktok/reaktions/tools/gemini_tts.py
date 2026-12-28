"""KI-Stimme über Google Gemini TTS (kostenlose Stufe). Schlüssel kommt als Network-Secret (Header x-goog-api-key) über den Proxy.
Aufruf: python3 gemini_tts.py <modell> <stimme> <out.mp3> "<Text>" ["<Stil-Anweisung>"]
Beispiel: python3 gemini_tts.py gemini-3.8-flash-tts Fenrir intro.mp3 "Ey, das sind die besten Momente." "excited"
Stil nur als kurzes englisches Tag (wird als [excited] vor den Text gesetzt) – längere Stil-Sätze liest das Modell sonst mit vor!
Makis Lieblingsstimme (28.12.2026): Fenrir.
Stimmen u. a.: Puck, Charon, Fenrir, Orus, Kore, Zephyr. Free Tier: nur wenige Anfragen pro Minute (sonst HTTP 429)."""
import sys,json,base64,subprocess,urllib.request,urllib.error,os
model,voice,out,text=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4]
style=sys.argv[5] if len(sys.argv)>5 else ""
body={"contents":[{"parts":[{"text":(f"[{style}] {text}" if style else text)}]}],
 "generationConfig":{"responseModalities":["AUDIO"],"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":voice}}}}}
# Free Tier: pro Modell nur ~10 Anfragen/Tag → bei 429 automatisch aufs nächste TTS-Modell (gleiche Stimmen) ausweichen
models=[model]+[m for m in ("gemini-3.8-flash-tts","gemini-3.1-flash-tts-preview","gemini-2.5-flash-preview-tts","gemini-3.8-flash-lite-tts","gemini-2.5-pro-preview-tts") if m!=model]
r=None
for m in models:
    req=urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",data=json.dumps(body).encode(),headers={"Content-Type":"application/json","x-goog-api-key":"dummy"})
    try:
        r=json.load(urllib.request.urlopen(req,timeout=120)); print("Modell:",m,file=sys.stderr); break
    except urllib.error.HTTPError as e:
        if e.code not in (429,404,400): raise
if r is None: sys.exit("Alle Gemini-TTS-Modelle im Tageslimit")
pcm=base64.b64decode(r["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
subprocess.run(["ffmpeg","-loglevel","error","-y","-f","s16le","-ar","24000","-ac","1","-i","-","-af","loudnorm=I=-14",out],input=pcm,check=True)
