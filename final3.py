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
fin=sys.argv[1] if len(sys.argv)>1 else '/mnt/attach/outputs/rostik_cut/Rostik_long_v3.mp4'
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',OUT+'list.txt','-c:v','libx264','-crf','20','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',fin],check=True)
json.dump(rows,open(OUT+'timeline.json','w'))
print('total',round(t,1), 'segments',len(segs)); print('final',fin, round(dur(fin),1))
