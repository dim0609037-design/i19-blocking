# concat all v3 segments in edit order + gate report
import sys, json, glob, os, re, subprocess
sys.path.insert(0,'/home/claude/ilz/v3')
OUT='/mnt/attach/outputs/rostik_cut/seg3/'
src=open('/home/claude/ilz/v3/edl3.py').read()
keys=re.findall(r"^ \('([^']+)'",src,re.M)
extra=json.load(open(OUT+'order_extra.json')) if os.path.exists(OUT+'order_extra.json') else {}
segs=[]
for k in keys:
    for x in extra.get('before_'+k,[]): segs.append(OUT+x+'.mp4')
    fs=sorted(glob.glob(OUT+k+'.mp4')+glob.glob(OUT+k+'_[0-9].mp4')+glob.glob(OUT+k[:2]+'_*.mp4')) if False else None
    names=[k] if os.path.exists(OUT+k+'.mp4') else []
    names+= sorted([os.path.basename(f)[:-4] for f in glob.glob(OUT+k+'_*.mp4') if re.fullmatch(re.escape(k)+r'_\d+',os.path.basename(f)[:-4])], key=lambda n:int(n.rsplit('_',1)[1]))
    if k=='10_v8': names=['10_v8p']+sorted([os.path.basename(f)[:-4] for f in glob.glob(OUT+'11_v8_*.mp4')])
    if k=='25_v23': names=['25_G1']+sorted([os.path.basename(f)[:-4] for f in glob.glob(OUT+'26_v23_*.mp4')])
    for x in extra.get('replace_'+k,[None]) if ('replace_'+k) in extra else [None]:
        if x: names=x
    if not names: print('MISSING',k); sys.exit(1)
    segs+= [OUT+n+'.mp4' for n in names]
    for x in extra.get('after_'+k,[]): segs.append(OUT+x+'.mp4')
def dur(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
rows=[]; t=0
for f in segs: d=dur(f); rows.append((t,d,os.path.basename(f))); t+=d
open(OUT+'list.txt','w').write(''.join(f"file '{f}'\n" for f in segs))
# ---- narrator subtitles (burned), same look as the live-clip subtitles
import glob as _g, numpy as np, textwrap
sys.argv_=sys.argv; T=json.load(open('/home/claude/ilz/v3/subtext.json'))
starts={n[:-4]:t for t,d,n in rows}
SUBS=[]
for f in _g.glob(OUT+'subs_*.json'): SUBS+= [tuple(x[:1])+tuple(x[1:]) for x in json.load(open(f))]
SUBS.append(('22w_v18_0',['v18'],.35,.45))
seen=set(); ev=[]
def adur(k):
    p=('/home/claude/ilz/v3/vo/'+k+'.mp3') if k.startswith('v') else ('/home/claude/styopa/videos/ilizarov/v1/vo/'+k+'.mp3')
    return dur(p)
for seg,keys,lead,gap in SUBS:
    if seg not in starts or (seg,tuple(keys)) in seen: continue
    seen.add((seg,tuple(keys))); t=starts[seg]+lead
    for k in keys:
        d=adur(k); txt=T[k]
        parts=re.split(r'(?<=[.!?:])\s+',txt); out=[]
        for p in parts:
            if len(p)>95:
                q=re.split(r'(?<=,)\s+',p); cur=''
                for x in q:
                    if cur and len(cur)+len(x)>95: out.append(cur); cur=x
                    else: cur=(cur+' '+x).strip()
                if cur: out.append(cur)
            else: out.append(p)
        tot=sum(len(x) for x in out); c=t
        for x in out:
            dd=d*len(x)/tot; ev.append((c,c+dd-0.05,x)); c+=dd
        t+=d+gap
def ts(x): h=int(x//3600); m=int(x%3600//60); s_=x%60; return f'{h}:{m:02d}:{s_:05.2f}'
ass=['[Script Info]','ScriptType: v4.00+','PlayResX: 1280','PlayResY: 720','','[V4+ Styles]',
 'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
 'Style: D,DejaVu Sans,32,&H00FFFFFF,&H00FFFFFF,&H1A000000,&H00000000,-1,0,0,0,100,100,0,0,1,3,0,2,80,80,46,1','','[Events]','Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
for a,b,x in sorted(ev): ass.append(f'Dialogue: 0,{ts(a)},{ts(b)},D,,0,0,0,,'+'\\N'.join(textwrap.wrap(x,50)))
open(OUT+'narr.ass','w').write('\n'.join(ass)); print('subtitle events',len(ev))
fin=sys.argv[1] if len(sys.argv)>1 else '/mnt/attach/outputs/rostik_cut/Rostik_long_v3.mp4'
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',OUT+'list.txt','-vf','ass='+OUT+'narr.ass','-c:v','libx264','-crf','20','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',fin],check=True)
json.dump(rows,open(OUT+'timeline.json','w'))
print('total',round(t,1), 'segments',len(segs)); print('final',fin, round(dur(fin),1))
