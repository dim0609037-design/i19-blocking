# 19-017 v3 cut. Rule: no still or document longer than 5.2 s; a narration line longer than that is spread over several pictures.
import sys, os, math, json, subprocess, numpy as np
sys.path.insert(0,'/home/claude/ilz/cut'); import build as B
B.OUT='/mnt/attach/outputs/rostik_cut/seg3/'
from build import dec, vo, SR, still, video, card, ST, SS, DC, PI, ED
OUT=B.OUT
VO3='/home/claude/ilz/v3/vo/'; NS='/home/claude/ilz/v3/st/'; RC='/mnt/attach/outputs/rostik_cut/'
LOG=[]; SUBS=[]
def a1(k): return dec(VO3+k+'.mp3') if k.startswith('v') else vo(k)
def aud(keys, lead=0.35, gap=0.45, tail=0.35):
    parts=[np.zeros(int(lead*SR),np.float32)]
    for i,k in enumerate(keys):
        parts.append(a1(k)*0.95)
        if i<len(keys)-1: parts.append(np.zeros(int(gap*SR),np.float32))
    parts.append(np.zeros(int(tail*SR),np.float32)); return np.concatenate(parts)
MOV=[(1.03,1.03,.5,.5,.5,.5),(1.12,1.12,.38,.5,.62,.5),(1.10,1.0,.5,.5,.5,.5),(1.12,1.12,.6,.45,.42,.52),(1.04,1.04,.5,.5,.5,.5),(1.12,1.12,.5,.38,.5,.6),(1.0,1.06,.5,.5,.5,.5)]
MI=[0]
def pic(p):  # 'name' or ('name', zoom, fx, fy) for a different region of the same picture
    if isinstance(p,tuple): return p[0], (p[1],p[1],p[2]-.04,p[3],p[2]+.04,p[3])
    return p, None
def G(name, pics, keys, maxs=5.2, audio=None):
    a = aud(keys) if audio is None else audio; d=len(a)/SR
    if keys: SUBS.append((name+'_0',keys,.35,.45))
    n=math.ceil(d/maxs-1e-6)
    if n>len(pics): raise SystemExit(f'{name}: {d:.1f}s needs {n} pictures, has {len(pics)}')
    seg=d/len(pics)
    for i,p in enumerate(pics):
        if isinstance(p,tuple) and p[0]=='C':
            s0=int(i*seg*SR); s1=int((i+1)*seg*SR)
            video(f'{name}_{i}', p[1], audio_over=a[s0:s1], start=p[2], dur=seg, vol=0.45)
            LOG.append((f'{name}_{i}','live',os.path.basename(p[1]),round(seg,2),1)); continue
        path,m=pic(p)
        if m is None: m=MOV[MI[0]%len(MOV)]; MI[0]+=1
        s0=int(i*seg*SR); s1=int((i+1)*seg*SR)
        still(f'{name}_{i}', path, seg, a[s0:s1], z0=m[0], z1=m[1], fx=m[2], fy=m[3], fx1=m[4], fy1=m[5])
        LOG.append((f'{name}_{i}','still',os.path.basename(path),round(seg,2),1))
def V(name, src, keys=None, at=0.0, vol=1.0):
    ov=None
    if keys:
        a=aud(keys,lead=0); ov=np.concatenate([np.zeros(int(at*SR),np.float32),a])
    video(name, src, audio_over=ov, vol=vol); LOG.append((name,'live',os.path.basename(src),0,1 if keys else 0))
def PV(name, src, keys, picd=14.0):
    # pictogram video under the start of a line; the rest of the line goes over the next pictures
    a=aud(keys); SUBS.append((name,keys,.35,.45)); n=int(picd*SR); video(name, src, audio_over=a[:n], dur=picd); LOG.append((name,'picto',os.path.basename(src),picd,1)); return a[n:]
def T(name, text, dur, sub=None): card(name, text, dur, sub=sub, size=70); LOG.append((name,'card',text,dur,0))
S=lambda f: ST+f+'.jpg'; N=lambda f: NS+f+'.jpg'; D=lambda f: DC+f+'.jpg'; Z=lambda f: SS+f+'.jpg'
P2=PI+'../../styopa/videos/ilizarov/picto/Rostik_picto_1975.mp4'
P2='/home/claude/styopa/videos/ilizarov/picto/Rostik_picto_1975.mp4'
def j_v8():
    rest=PV('10_v8p', P2, ['v8']); G('11_v8', [S('I10'), (S('I10'),1.45,.45,.55)], None, audio=rest)
def j_v23():
    V('25_G1', RC+'Rostik_G1_gas.mp4', None)
    G('26_v23', [Z('G1s'), S('I16'), N('a19'), (N('a19'),1.6,.3,.6)], ['v23'])
jobs=[
 ('00_hook', lambda: V('00_hook', ED+'hook.mp4')),
 ('01_S1', lambda: V('01_S1', ED+'L_S1.mp4')),
 ('02_title', lambda: T('02_title','OBJECT 19-017',2.6,sub='"ROSTIK"')),
 ('03_v1', lambda: G('03_v1',[('C','/mnt/attach/outputs/rostik_cut/l3/R3night_lk.mp4',2.8),N('a02'),N('a03')],['v1'])),
 ('04_v2', lambda: G('04_v2',[S('I01'),S('I02'),('C','/mnt/attach/outputs/rostik_cut/l3/a04_lk.mp4',1.5)],['v2'])),
 ('05_v3', lambda: (SUBS.append(('05_v3',['v3'],.35,.45)), video('05_v3', PI+'P1_anim.mp4', audio_over=aud(['v3'])), LOG.append(('05_v3','picto','P1',14,1)))),
 ('06_v4', lambda: G('06_v4',[N('a05'),('C','/mnt/attach/outputs/rostik_cut/l3/a06_lk.mp4',0.3),D('D_timetable'),(N('a02'),1.5,.4,.5)],['v4'])),
 ('07_v5', lambda: G('07_v5',[S('I18'),N('a08'),('C','/mnt/attach/outputs/rostik_cut/l3/R3hatch_lk.mp4',0.0)],['v5'])),
 ('08_v6', lambda: G('08_v6',[('C','/mnt/attach/outputs/rostik_cut/l3/boy_lk.mp4',4.4),S('I04'),Z('M2s')],['v6'])),
 ('09_M', lambda: V('09_M', RC+'Rostik_measure_scene.mp4')),
 ('09b_v7', lambda: G('09b_v7',[S('I03'),N('a10'),Z('V5s')],['v7'])),
 ('09c_B1', lambda: V('09c_B1', RC+'Rostik_B1_bottles.mp4')),
 ('10_v8', j_v8),
 ('12_v9', lambda: G('12_v9',[('C','/mnt/attach/outputs/rostik_cut/l3/a11_lk.mp4',1.0),N('a12'),(N('a12'),1.5,.6,.55)],['v9'])),
 ('13_v10', lambda: G('13_v10',[S('I05'),Z('S1s'),N('a13'),('C','/mnt/attach/outputs/rostik_cut/l3/I06_lk.mp4',4.5)],['v10'])),
 ('14_v11', lambda: G('14_v11',[('C','/mnt/attach/outputs/rostik_cut/l3/M3bench_lk.mp4',0.0),S('I07')],['v11'])),
 ('15_v12', lambda: G('15_v12',[D('D_intel'),(D('D_intel'),1.6,.5,.45),S('PA')],['v12','d01'])),
 ('16_d02', lambda: G('16_d02',[D('D_order'),(D('D_order'),1.6,.42,.4),(D('D_order'),1.6,.45,.6)],['d02'])),
 ('17_v13', lambda: (SUBS.append(('17_v13',['v13'],.35,.45)), video('17_v13', PI+'P3_anim.mp4', audio_over=aud(['v13'])), LOG.append(('17_v13','picto','P3',14,1)))),
 ('18_v14', lambda: G('18_v14',[S('I08'),S('I09'),Z('V2s'),N('a14')],['v14'])),
 ('19_v15', lambda: G('19_v15',[D('D_charref'),Z('S4e')],['d03','v15'])),
 ('20_v16', lambda: G('20_v16',[D('D_contract'),N('a15')],['v16'])),
 ('21_v17', lambda: G('21_v17',[S('I11'),('C','/mnt/attach/outputs/rostik_cut/l3/V3s_lk.mp4',0.0),('C','/mnt/attach/outputs/rostik_cut/l3/V3s_lk.mp4',3.9)],['v17'])),
 ('22_v18', lambda: G('22_v18',[N('a17'),Z('V4s'),S('I20')],['v18'])),
 ('23_v19', lambda: G('23_v19',[N('a18'),(N('a18'),1.5,.55,.5),Z('S4s')],['v19'])),
 ('24_v20', lambda: G('24_v20',[N('a20'),S('I15')],['v20'])),
 ('24b_v21', lambda: G('24b_v21',[S('I13'),Z('S2e')],['v21'])),
 ('24c_R1', lambda: V('24c_R1', RC+'Rostik_R1_river.mp4')),
 ('24d_v22', lambda: G('24d_v22',[S('I14e'),N('a22'),S('I14')],['v22'])),
 ('25_v23', j_v23),
 ('27_v24', lambda: G('27_v24',[(D('D_order'),1.7,.45,.68)],['v24'])),
 ('28_F1', lambda: V('28_F1', RC+'Rostik_F1_shooting.mp4')),
 ('29_v25', lambda: G('29_v25',[N('a24'),Z('S3s'),D('D_passed'),(D('D_passed'),1.6,.75,.35)],['v25'])),
 ('30_v26', lambda: G('30_v26',[N('a26'),Z('Y0ui')],['v26'])),
 ('31_C2', lambda: V('31_C2', RC+'Rostik_C2_cctv.mp4')),
 ('32_v27', lambda: G('32_v27',[N('a27'),(N('a27'),1.5,.5,.5)],['v27'])),
 ('33_A1', lambda: V('33_A1', RC+'Rostik_A1_archive.mp4')),
 ('34_v28', lambda: G('34_v28',[D('D_incident'),(D('D_incident'),1.6,.62,.68)],['v28'])),
 ('35_v29', lambda: G('35_v29',[D('D_file'),S('I19')],['v29'])),
 ('36_v30', lambda: G('36_v30',[(S('I19'),1.6,.35,.6),S('PC'),S('PB')],['v30'])),
 ('37_d04', lambda: G('37_d04',[D('D_neworder')],['d04'])),
 ('38_v31', lambda: G('38_v31',[(N('a03'),1.5,.35,.5),(N('a02'),1.6,.6,.45)],['v31'])),
 ('39_v32', lambda: G('39_v32',[N('a28'),(N('a28'),1.5,.5,.45)],['v32'])),
 ('40_v33', lambda: G('40_v33',[(Z('V5s'),1.5,.45,.4),Z('M3s'),(S('I03'),1.4,.5,.4)],['v33'])),
 ('41_v34', lambda: G('41_v34',[Z('C2s'),(Z('C2s'),1.5,.5,.35)],['v34'])),
 ('42_N1', lambda: V('42_N1', RC+'Rostik_N1_strobe.mp4')),
 ('43_end', lambda: T('43_end','INSTITUTE 19',8.0)),
]
if __name__=='__main__':
    only=sys.argv[1:]
    for k,f in jobs:
        if only and k not in only: continue
        f(); print('ok',k,flush=True)
    json.dump(SUBS,open(OUT+'subs_'+('_'.join(only) or 'all')+'.json','w'))
    json.dump(LOG,open(OUT+'log_'+('_'.join(only) or 'all')+'.json','w'))
