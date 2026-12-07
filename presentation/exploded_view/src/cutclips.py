"""Cut the captured frame sequence into one MP4 per slide click (+ the full film).
Clip k spans CUTS[k]..CUTS[k+1] (inclusive end frame), plus a short hold on the end frame,
so each clip ends on the exact frame the next one starts on."""
import os,shutil,subprocess,sys
from PIL import Image
SRC=sys.argv[1];OUT=sys.argv[2];FPS=30;HOLD=12
CUTS=[0,6.5,10.5,16,20.6]
os.makedirs(OUT,exist_ok=True)
frames=sorted(f for f in os.listdir(SRC) if f.endswith('.jpg'))
N=len(frames);print('frames',N,Image.open(os.path.join(SRC,frames[0])).size)
def enc(seq,name):
    tmp=os.path.join(OUT,'_tmp');shutil.rmtree(tmp,ignore_errors=True);os.makedirs(tmp)
    for j,i in enumerate(seq):
        im=Image.open(os.path.join(SRC,frames[min(i,N-1)])).convert('RGB').resize((1920,796),Image.LANCZOS)
        im.save(os.path.join(tmp,'g%05d.png'%j))
    out=os.path.join(OUT,name)
    r=subprocess.run(['ffmpeg','-y','-r',str(FPS),'-i',os.path.join(tmp,'g%05d.png'),'-c:v','libx264','-preset','slow','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',out],capture_output=True,text=True)
    if r.returncode: print(r.stderr[-800:]);sys.exit(1)
    shutil.rmtree(tmp);print(name,len(seq),'frames',os.path.getsize(out)//1024,'KB')
for k in range(len(CUTS)-1):
    a=round(CUTS[k]*FPS);b=min(round(CUTS[k+1]*FPS),N-1)
    enc(list(range(a,b+1))+[b]*HOLD,'step%d.mp4'%(k+1))
enc(list(range(N))+[N-1]*HOLD,'full_film.mp4')
