import sys,subprocess,os
sys.path.insert(0,'/home/claude/ilz/shorts'); from pieces import P
OUT='/mnt/attach/outputs/rostik_cut/shorts/p/'; os.makedirs(OUT,exist_ok=True)
LOOK="fps=12,scale=760:428,scale=1280:720:flags=bilinear,rgbashift=rh=3:bh=-3,eq=saturation=0.82:contrast=1.06:brightness=0.01:gamma=1.03,noise=alls=9:allf=t,vignette=PI/5,"
ALOOK="aformat=channel_layouts=mono,highpass=f=170,lowpass=f=6500,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,aformat=channel_layouts=stereo,"
def vert(cx):
    x0=max(0,min(1280-576,cx-288)); xb=max(0,min(1280-405,cx-202))
    return (f"split=2[a][b];[a]crop=576:720:{x0}:0,scale=1080:1350:flags=lanczos[fg];"
            f"[b]crop=405:720:{xb}:0,scale=1080:1920,boxblur=28:4,eq=brightness=-0.22:saturation=0.7[bg];"
            f"[bg][fg]overlay=0:285,fps=24,format=yuv420p[v]")
def run(k):
    src,ss,d,lk,cx=P[k]; o=OUT+k+'.mp4'
    if src is None:   # tape noise burst
        cmd=['ffmpeg','-v','error','-y','-f','lavfi','-i',f'nullsrc=s=1080x1920:d={d},geq=random(1)*200:128:128,format=yuv420p',
             '-f','lavfi','-i',f'anoisesrc=color=white:amplitude=0.12:d={d}','-c:v','libx264','-crf','18','-r','24','-c:a','aac','-ar','48000','-ac','2','-shortest',o]
    elif src.endswith('.jpg'):
        fc=(f"[0:v]scale=1280:720,zoompan=z='1+0.06*on/({int(d*24)})':d={int(d*24)}:s=1280x720:fps=24,"+(LOOK if lk else '')+vert(cx))
        cmd=['ffmpeg','-v','error','-y','-loop','1','-t',str(d),'-i',src,'-f','lavfi','-i',f'anoisesrc=color=pink:amplitude=0.006:d={d}',
             '-filter_complex',fc+";[1:a]highpass=f=1000,lowpass=f=8000,aformat=channel_layouts=stereo[a]",'-map','[v]','-map','[a]','-t',str(d),
             '-c:v','libx264','-crf','18','-r','24','-c:a','aac','-ar','48000',o]
    else:
        fc=f"[0:v]scale=1280:720,"+(LOOK if lk else '')+vert(cx)
        if lk: fc+=f";[0:a]{ALOOK}volume=1[a0];[1:a]highpass=f=1000,lowpass=f=8000,aformat=channel_layouts=stereo[n];[a0][n]amix=inputs=2:duration=first:weights='1 1'[a]"
        else: fc+=";[0:a]aformat=channel_layouts=stereo[a]"
        cmd=['ffmpeg','-v','error','-y','-ss',str(ss),'-t',str(d),'-i',src,'-f','lavfi','-i','anoisesrc=color=pink:amplitude=0.006:sample_rate=48000',
             '-filter_complex',fc,'-map','[v]','-map','[a]','-t',str(d),'-c:v','libx264','-crf','18','-r','24','-c:a','aac','-ar','48000',o]
    subprocess.run(cmd,check=True); print('ok',k,flush=True)
if __name__=="__main__":
    for k in (sys.argv[1:] or P): run(k)
