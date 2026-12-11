import sys; sys.argv=['x']; sys.path.insert(0,'/home/claude/ilz/v3')
import edl3 as E, numpy as np, json
a=E.aud(['v18']); n=int(10.4*E.SR)
E.G('22w_v18',[E.N('a17'),E.S('I20')],None,audio=a[:n])
E.video('22w_W1','/mnt/attach/outputs/rostik_cut/Rostik_W1_gate.mp4',audio_over=a[n:],dur=6.3,vol=0.6)
json.dump({'replace_22_v18':[['22w_v18_0','22w_v18_1','22w_W1']]},open(E.OUT+'order_extra.json','w'))
print(len(a)/E.SR)
