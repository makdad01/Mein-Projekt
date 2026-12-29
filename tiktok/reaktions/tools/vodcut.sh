# vodcut.sh <vod_id> <von_s> <bis_s> <dir>  -> dir/part.mp4 (+start.txt), a.words
N=/tmp/claude-0/s/022100114657/scratchpad; mkdir -p $4; cd $4
U=$(yt-dlp -g -f 'best[height<=1080]' https://www.twitch.tv/videos/$1 2>/dev/null); curl -s "$U" -o v.m3u8; base=${U%/*}
python3 - "$base" $2 $3 <<'PY'
import sys,subprocess
from concurrent.futures import ThreadPoolExecutor
base,A,B=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); L=open('v.m3u8').read().split('\n'); t=0; segs=[]
for i,l in enumerate(L):
    if l.startswith('#EXTINF'):
        d=float(l[8:].rstrip(',')); segs.append((t,d,L[i+1])); t+=d
need=[s for s in segs if s[0]+s[1]>A and s[0]<B]
open('start.txt','w').write(str(need[0][0]))
list(ThreadPoolExecutor(8).map(lambda s:subprocess.run(['curl','-s','-o',s[2],base+'/'+s[2]]),need))
open('list.txt','w').write(''.join(f"file '{s[2]}'\n" for s in need))
PY
ffmpeg -nostdin -loglevel error -y -f concat -safe 0 -i list.txt -c copy part.mp4; rm -f *.ts
ffmpeg -nostdin -loglevel error -y -i part.mp4 -ac 1 -ar 16000 a.wav; rm -f a.words; PYTHONPATH=$N/py python3 $N/tools/batchwords.py a.wav
awk '{if($1-t>5||NR==1){printf "\n%6.1f ",$1;t=$1} printf "%s ",$3}' a.words; echo
