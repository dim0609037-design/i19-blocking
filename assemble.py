import json,re,subprocess,sys,textwrap,numpy as np,os
SR=48000; P='/mnt/attach/outputs/rostik_cut/shorts/p/'; OUTD='/mnt/attach/outputs/rostik_cut/shorts/'
VO='/home/claude/ilz/v3/vo/'; MU='/home/claude/ilz/v3/mus/'
T=json.load(open('/home/claude/ilz/v3/subtext.json'))
OCR=[tuple(e) for e in json.load(open('/mnt/attach/outputs/rostik_cut/seg3/ocr_live.json'))]
FIX={'| love':'I love','.:ARoOstik?':'...Rostik?'}
def dur(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
def dec(f,flt=None,ss=0,t=None):
    cmd=['ffmpeg','-v','error','-ss',str(ss)]+(['-t',str(t)] if t else [])+['-i',f]+(['-af',flt] if flt else [])+['-ac','2','-ar',str(SR),'-f','f32le','-']
    return np.frombuffer(subprocess.run(cmd,capture_output=True).stdout,np.float32).reshape(-1,2).copy()
def lufs_arr(a):
    o=subprocess.run(['ffmpeg','-v','info','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','ebur128','-f','null','-'],input=a.astype(np.float32).tobytes(),capture_output=True).stderr.decode()
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',o)[-1])
def norm(a,target): return a*10**((target-lufs_arr(a))/20)
DFLT='highpass=f=40,equalizer=f=90:t=q:w=1:g=-3,equalizer=f=400:t=q:w=1.2:g=4,equalizer=f=1500:t=q:w=1.5:g=4'
def ocr_between(t0,t1,shift):
    out=[]
    for a,b,t in OCR:
        if a>=t0-0.01 and a<t1:
            for k,v in FIX.items(): t=t.replace(k,v)
            out.append((a-t0+shift,min(b,t1)-t0+shift,t))
    return out
def build(name,pieces,narr,ocr,music,clipduck=0.45,asrc=None):
    offs=[];t=0
    for p in pieces: offs.append(t); t+=dur(P+p+'.mp4')
    total=t
    # video concat
    open(OUTD+name+'_list.txt','w').write(''.join(f"file '{P}{p}.mp4'\n" for p in pieces))
    # clip audio
    clip=np.concatenate([dec(P+p+'.mp4')[:int(round(dur(P+p+'.mp4')*SR))] for p in pieces]); N=len(clip)
    if asrc:  # take the cleaned clip sound the long film used (raw clips speak 'Mother:'/'Staff:' labels)
        a=dec(asrc[0],ss=asrc[1],t=total+0.2)[:N]; clip=np.zeros_like(clip); clip[:len(a)]=a
    g=np.ones(N,np.float32); nar=np.zeros_like(clip); subs=[]
    for key,ss,ee,at in narr:
        full=dec(VO+key+'.mp3'); a=full[int(ss*SR):(int(ee*SR) if ee else len(full))]*0.95
        i=int(at*SR); a=a[:max(0,N-i)]; nar[i:i+len(a)]+=a
        g[i:i+len(a)]=clipduck
        txt=T[key] if ss==0 and ee is None else narr_text(key,ss,ee)
        d=len(a)/SR; parts=[x for x in re.split(r'(?<=[.!?:,])\s+',txt) if x]
        # merge tiny parts
        ch=[];cur=''
        for x in parts:
            if cur and len(cur)+len(x)>34: ch.append(cur); cur=x
            else: cur=(cur+' '+x).strip()
        if cur: ch.append(cur)
        tot=sum(len(x) for x in ch); c=at
        for x in ch: dd=d*len(x)/tot; subs.append((c,c+dd-0.04,x)); c+=dd
    k=int(.3*SR); cs=np.cumsum(np.concatenate([[0],g])); gs=(cs[k:]-cs[:-k])/k; g=np.concatenate([gs,np.full(N-len(gs),gs[-1])])
    clip*=g[:,None]
    for (t0,t1,shift) in ocr: subs+=ocr_between(t0,t1,shift)
    # music
    mus=np.zeros_like(clip)
    dread=norm(dec(MU+'dread.mp3',DFLT,ss=20,t=170),-23)
    for kind,a0,a1,gain in music:
        s=int(a0*SR); e=min(N,int(a1*SR))
        src=norm(dec(MU+'march.mp3'),-23) if kind=='march' else dread
        seg=src[:e-s]*10**(gain/20)
        f=int(.03*SR) if kind=='march' else int(.3*SR); seg[-f:]*=np.linspace(1,0,f)[:,None]
        if kind!='march': seg[:int(.02*SR)]*=np.linspace(0,1,int(.02*SR))[:,None]
        mus[s:s+len(seg)]+=seg
    # music lower where only clip audio (no narration): use narration mask
    nm=(np.abs(nar).max(1)>1e-4).astype(np.float32); cs=np.cumsum(np.concatenate([[0],nm])); k=int(1.0*SR)
    m=(cs[k:]-cs[:-k])/k; m=np.concatenate([m,np.zeros(N-len(m))]); m=np.clip(m*3,0,1)
    mus*=(10**(-5/20)+(1-10**(-5/20))*m)[:,None]
    mix=clip+nar+mus; mix=norm(mix,-14.5); pk=np.abs(mix).max()
    if pk>0.97: mix*=0.97/pk
    # subs
    def ts(x): h=int(x//3600); mi=int(x%3600//60); s=x%60; return f'{h}:{mi:02d}:{s:05.2f}'
    A=['[Script Info]','ScriptType: v4.00+','PlayResX: 1080','PlayResY: 1920','','[V4+ Styles]',
       'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
       'Style: S,DejaVu Sans,56,&H00FFFFFF,&H00FFFFFF,&H10000000,&H00000000,-1,0,0,0,100,100,0,0,1,4,0,2,70,70,420,1','','[Events]','Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
    for a,b,x in sorted(subs): A.append(f'Dialogue: 0,{ts(a)},{ts(max(b,a+0.5))},S,,0,0,0,,'+'\\N'.join(textwrap.wrap(x,30)))
    open(OUTD+name+'.ass','w').write('\n'.join(A))
    out=OUTD+name+'.mp4'
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',OUTD+name+'_list.txt','-f','f32le','-ar',str(SR),'-ac','2','-i','-',
        '-map','0:v','-map','1:a','-vf','ass='+OUTD+name+'.ass','-c:v','libx264','-crf','19','-preset','medium','-pix_fmt','yuv420p','-r','24',
        '-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',out],input=mix.astype(np.float32).tobytes(),check=True)
    print(name,round(total,2),'s', len(subs),'subs'); return offs
NT={('v25',5.17):"Under fire he went down on one knee, then got up again. The report says that all tests were passed. It does not say that after each test he cried until the evening.",
    ('v28',0):"The technician was transferred to another department, and the turn was completed by the next shift.",
    ('v33',8.69):"Tomorrow he will be one millimetre taller."}
def narr_text(k,ss,ee): return NT[(k,ss)]
if __name__=='__main__':
    which=sys.argv[1]
    if which=='A':
        build('Short_A_school',['A3','A4','A5','A6','A7'],[],[(14.144,51.67,0)],[('march',0,21.394,-10),('dread',21.394,60,-5)],asrc=('/home/claude/ilz/edit/hook.mp4',14.144))
    if which=='B':
        o=[0,12.06,24.06,31.48]
        build('Short_B_tests',['B1','B2','B3','B4'],[('v25',5.17,None,12.06+3.2),('v26',0,None,24.06+1.4)],
              [(374.79,386.87,0),(429.25,441.25,12.06)],[('dread',0,60,-3)])
    if which=='C':
        build('Short_C_night',['C1','C2','C3','CN','C4','C5'],[('v27',0,None,0.15),('v28',0,5.39,9.45+8.0+0.3+0.2),('v33',8.69,None,9.45+8.3+5.6+3.0)],
              [(483.97,492.1,9.45),(151.9,154.6,23.37)],[('dread',0,60,-3)])
