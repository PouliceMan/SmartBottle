import os,shutil,subprocess,sys
SRC,OUT=sys.argv[1],sys.argv[2]
fr=sorted(f for f in os.listdir(SRC) if f.endswith('.jpg'));tmp=OUT+'_tmp';shutil.rmtree(tmp,ignore_errors=True);os.makedirs(tmp)
seq=fr+[fr[-1]]*24
for j,f in enumerate(seq): shutil.copy(os.path.join(SRC,f),os.path.join(tmp,'g%05d.jpg'%j))
r=subprocess.run(['ffmpeg','-y','-r','30','-i',os.path.join(tmp,'g%05d.jpg'),'-c:v','libx264','-preset','slow','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',OUT],capture_output=True,text=True)
if r.returncode: print(r.stderr[-600:]);sys.exit(1)
shutil.rmtree(tmp);print(OUT,len(seq),os.path.getsize(OUT)//1024,'KB')
