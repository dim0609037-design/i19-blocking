import json,re,subprocess
OUT='/mnt/attach/outputs/rostik_cut/seg3/'
rows=json.load(open(OUT+'timeline.json'))
live=re.compile(r'^(00_hook|01_S1|09_M|09c_B1|24c_R1|25_G1|28_F1|31_C2|33_A1|42_N1|22w_W1)\.mp4$')
picto=re.compile(r'^(05_v3|17_v13|10_v8p)\.mp4$')
import glob
LV=set()
for f in glob.glob(OUT+'log_*.json'):
    for x in json.load(open(f)):
        if x[1]=='live' and re.search(r'_\d+$',x[0]): LV.add(x[0]+'.mp4')
isl=lambda n: live.match(n) or n in LV
tot=sum(d for _,d,_ in rows); L=sum(d for _,d,n in rows if isl(n)); P=sum(d for _,d,n in rows if picto.match(n))
st=[(round(t,1),round(d,2),n) for t,d,n in rows if not isl(n) and not picto.match(n)]
vo=0
for i in range(1,35): vo+=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'/home/claude/ilz/v3/vo/v{i}.mp3'],capture_output=True,text=True).stdout)
vo+=7.1+11.5+3.1+2.8
m=lambda s:f'{int(s//60)}:{s%60:04.1f}'
print('total',m(tot)); print('live',round(L,1),f'{100*L/tot:.0f}%'); print('picto',round(P,1)); print('narrator+doc voice',round(vo,1),f'{100*vo/tot:.0f}%')
print('longest still/doc', max(st,key=lambda x:x[1])); print('stills over 5.2:',[x for x in st if x[1]>5.25])

print('live gaps >45s:',[ (round(a,1),round(b-a,1)) for a,b in zip([0]+[t+d for t,d,n in rows if isl(n)],[t for t,d,n in rows if isl(n)]+[tot]) if b-a>45])
