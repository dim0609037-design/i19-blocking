# music bed: march under the school part of the hook, hard switch to the dread theme at the first chained shot,
# dread loops to the end; full level under narration/stills, lower under live clips (0.5 s ramps)
import json,re,glob,subprocess,numpy as np,sys
SR=48000; OUT='/mnt/attach/outputs/rostik_cut/seg3/'
SRC=sys.argv[1]; DST=sys.argv[2]
def dec(f,flt=None):
    cmd=['ffmpeg','-v','error','-i',f]+(['-af',flt] if flt else [])+['-ac','2','-ar',str(SR),'-f','f32le','-']
    return np.frombuffer(subprocess.run(cmd,capture_output=True).stdout,np.float32).reshape(-1,2).copy()
def lufs(f,flt=None):
    o=subprocess.run(['ffmpeg','-v','info','-i',f,'-af',(flt+',' if flt else '')+'ebur128','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',o)[-1])
dflt='highpass=f=40,equalizer=f=90:t=q:w=1:g=-3,equalizer=f=400:t=q:w=1.2:g=4,equalizer=f=1500:t=q:w=1.5:g=4'
M='/home/claude/ilz/v3/mus/march.mp3'; D='/home/claude/ilz/v3/mus/dread.mp3'
lm=lufs(M); ld=lufs(D,dflt)
march=dec(M)*10**((-23-lm)/20); dread=dec(D,dflt)*10**((-23-ld)/20)
dread=dread[:int(176*SR)]  # drop the tail fade
vid=dec(SRC); N=len(vid); T=N/SR
CUT=35.583
# loop dread with 4 s crossfades
need=int((T-CUT+5)*SR); xf=int(4*SR); bed=dread.copy()
while len(bed)<need:
    r=np.linspace(0,1,xf)[:,None]
    bed=np.concatenate([bed[:-xf], bed[-xf:]*(1-r)+dread[:xf]*r, dread[xf:]])
mus=np.zeros_like(vid)
m=march[:int(CUT*SR)].copy(); f=int(.03*SR); m[-f:]*=np.linspace(1,0,f)[:,None]; m[:int(.4*SR)]*=np.linspace(0,1,int(.4*SR))[:,None]
mus[:len(m)]+=m*10**(-13/20)   # march: quiet background under the school dialogue
s=int(CUT*SR); mus[s:]+=bed[:N-s]
# gain curve: live clips lower
rows=json.load(open(OUT+'timeline.json'))
live=re.compile(r'^(00_hook|01_S1|09_M|09c_B1|24c_R1|25_G1|28_F1|31_C2|33_A1|42_N1|22w_W1)\.mp4$')
LV=set()
for fl in glob.glob(OUT+'log_*.json'):
    for x in json.load(open(fl)):
        if x[1]=='live' and re.search(r'_\d+$',x[0]): LV.add(x[0]+'.mp4')
g=np.full(N,10**(2/20),np.float32)       # under narrator: about -24 LUFS
low=10**(-6/20)
for t,d,n in rows:
    if live.match(n) or n in LV:
        a=int(t*SR); b=min(N,int((t+d)*SR)); g[a:b]=low
# hook: march level already set; keep dread inside the hook at the live level
g[:int(CUT*SR)]=1.0
g[int(CUT*SR):int(51.7*SR)]=10**(-10/20)
# smooth 0.5 s
k=int(.5*SR); c=np.cumsum(np.concatenate([[0],g])); gs=(c[k:]-c[:-k])/k; gs=np.concatenate([gs,np.full(N-len(gs),gs[-1])])
gs[:int(CUT*SR)]=1.0
mus*=gs[:,None]
mix=vid+mus
pk=np.abs(mix).max()
if pk>0.98: mix*=0.98/pk
subprocess.run(['ffmpeg','-v','error','-y','-i',SRC,'-f','f32le','-ar',str(SR),'-ac','2','-i','-','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',DST],input=mix.astype(np.float32).tobytes(),check=True)
print('march',lm,'dread',ld,'peak',pk)
