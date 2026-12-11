# per-frame virtual camera: keyframes (t, cx, cy, z) on the 1280x720 source, handheld sway, blurred fill
import sys,subprocess,numpy as np,cv2
sys.path.insert(0,'/home/claude/ilz/shorts'); from pieces import P
from render import LOOK, ALOOK, OUT
W,H=1280,720; OW,OH=1080,1920; FW,FH=576,720
def interp(kf,t):
    ts=[k[0] for k in kf]
    if t<=ts[0]: return kf[0][1:]
    if t>=ts[-1]: return kf[-1][1:]
    i=max(j for j in range(len(ts)) if ts[j]<=t); a,b=kf[i],kf[i+1]; u=(t-a[0])/(b[0]-a[0]); u=u*u*(3-2*u)
    return tuple(a[j]+(b[j]-a[j])*u for j in (1,2,3))
def sway(n,amp,seed):
    rng=np.random.default_rng(seed); t=np.arange(n)/24
    x=sum(np.sin(2*np.pi*f*t+rng.uniform(0,6))*a for f,a in [(0.13,1),(0.31,.6),(0.71,.35),(1.1,.2)])
    y=sum(np.sin(2*np.pi*f*t+rng.uniform(0,6))*a for f,a in [(0.17,1),(0.43,.6),(0.83,.3)])
    w=np.cumsum(rng.normal(0,1,n)); w=np.convolve(w-w.mean(),np.ones(24)/24,'same')*0.05
    return x*amp+w*amp, y*amp*0.7
def run(k,kf,amp=0.0,seed=1):
    src,ss,d,lk,cx=P[k]; o=OUT+k+'.mp4'; n=int(round(d*24))
    dec=subprocess.Popen(['ffmpeg','-v','error','-ss',str(ss),'-t',str(d),'-i',src,'-vf','scale=1280:720,'+(LOOK if lk else '')+'fps=24,format=bgr24','-f','rawvideo','-'],stdout=subprocess.PIPE)
    enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{OW}x{OH}','-r','24','-i','-','-ss',str(ss),'-t',str(d),'-i',src,
        '-f','lavfi','-i','anoisesrc=color=pink:amplitude=0.006:sample_rate=48000',
        '-filter_complex',(f"[1:a]{ALOOK}volume=1[a0];[2:a]highpass=f=1000,lowpass=f=8000,aformat=channel_layouts=stereo[nn];[a0][nn]amix=inputs=2:duration=first:weights='1 1'[a]" if lk else "[1:a]aformat=channel_layouts=stereo[a]"),
        '-map','0:v','-map','[a]','-t',str(d),'-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-ar','48000',o],stdin=subprocess.PIPE)
    sx,sy=sway(n,amp,seed)
    for i in range(n):
        b=dec.stdout.read(W*H*3)
        if len(b)<W*H*3: break
        f=np.frombuffer(b,np.uint8).reshape(H,W,3)
        cx_,cy_,z=interp(kf,i/24); cx_+=sx[i]; cy_+=sy[i]
        fw,fh=FW/z,FH/z; x0=min(max(cx_-fw/2,0),W-fw); y0=min(max(cy_-fh/2,0),H-fh)
        M=np.float32([[OW/fw,0,-x0*OW/fw],[0,1350/fh,-y0*1350/fh]])
        fg=cv2.warpAffine(f,M,(OW,1350),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE)
        bw=405/z; bx=min(max(cx_-bw/2,0),W-bw)
        bg=cv2.resize(f[:,int(bx):int(bx+bw)],(OW,OH)); bg=cv2.GaussianBlur(cv2.resize(bg,(270,480)),(0,0),6); bg=cv2.resize(bg,(OW,OH))
        bg=(bg*0.62).astype(np.uint8); bg[285:285+1350]=fg
        enc.stdin.write(bg.tobytes())
    enc.stdin.close(); enc.wait(); dec.stdout.close(); print('ok',k,flush=True)
if __name__=='__main__':
    which=sys.argv[1]
    if which=='A5':   # push in on the boy at the board so his mask lands where the giant's mask is in the next shot
        run('A5',[(0,640,360,1.0),(6.9,640,360,1.0),(8.06,538.7,332.5,1.18)],amp=0)
    if which=='B1':   # start on the officer who speaks, then the camera swings back to Rostik and follows him
        run('B1',[(0,992,360,1.0),(2.3,992,360,1.0),(3.6,650,360,1.0),(8,600,360,1.0),(12.06,520,360,1.0)],amp=9,seed=7)
