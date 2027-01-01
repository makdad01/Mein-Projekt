# Eligella-Livestream-Rekorder: 1080p (Quellqualität, damit die Cam scharf bleibt), 5-Minuten-Dateien, Uhrzeit (UTC) pro Datei in rec.log; Stopp: Datei STOP anlegen
import subprocess,time,urllib.request,datetime,os,glob
R='/tmp/claude-0/s/022100114657/scratchpad/elirec'; os.chdir(R)
seen=set(); out=None; idx=0; log=open('rec.log','a'); U=None; t_url=0; fails=0
def L(m): log.write(f"{datetime.datetime.utcnow():%Y-%m-%d %H:%M:%S} {m}\n"); log.flush()
def url():
    for f in ('1080p60','1080p','best[height<=1080]','best'):
        u=subprocess.run(['yt-dlp','-g','-f',f,'https://www.twitch.tv/eliasn97'],capture_output=True,text=True).stdout.strip()
        if u: return u
L('start')
while not os.path.exists('STOP'):
    try:
        if not U or time.time()-t_url>900: U=url(); t_url=time.time()
        if not U:
            if out: out.close(); out=None; L('offline')
            time.sleep(60); continue
        pl=urllib.request.urlopen(U,timeout=20).read().decode().split('\n'); pdt=''
        for i,l in enumerate(pl):
            if l.startswith('#EXT-X-PROGRAM-DATE-TIME:'): pdt=l.split(':',1)[1]
            if l.startswith('#EXTINF') and 'live' in l.lower() or (l.startswith('#EXTINF') and i+1<len(pl)):
                seg=pl[i+1].strip()
                if not seg or seg in seen or 'Amazon' in l: continue
                seen.add(seg)
                if out is None or idx>=150:
                    if out: out.close()
                    name=datetime.datetime.utcnow().strftime('rec_%m%d_%H%M%S.ts'); out=open(name,'wb'); idx=0
                    L(f'{name} pdt={pdt}')
                out.write(urllib.request.urlopen(seg,timeout=20).read()); idx+=1
        fails=0; time.sleep(2)
        for f in glob.glob('rec_*.ts'):
            if time.time()-os.path.getmtime(f)>86400: os.remove(f)
    except Exception as e:
        fails+=1; L(f'ERR {e}'); U=None; time.sleep(5 if fails<10 else 60)
L('stop')
