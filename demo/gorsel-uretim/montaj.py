"""Film karelerini birleştirir: şantiye → bitmiş bina → akşam ışıkları.
python montaj.py KARELER son-gun.jpg son-aksam.jpg ILK-TAM-KARE.jpg CIKTI_KLASORU"""
import sys,glob,subprocess
import numpy as np
from PIL import Image
K,GUN,AK,TAM,C=sys.argv[1:6];FPS=24
oku=lambda p:np.asarray(Image.open(p).convert('RGB')).astype('f')/255
tam=oku(TAM);H,W=tam.shape[:2]
def renk(a): # hafif kontrast ve canlılık
    a=np.clip(a*1.06-.012,0,1);a=a+(a*a*(3-2*a)-a)*.45;g=a@np.array([.3,.59,.11],'f');return np.clip(g[...,None]+(a-g[...,None])*1.14,0,1)
def kare(p):
    a=oku(p);w=a.shape[1]
    if w==W:return a
    x=W-w;t=tam.copy();m=np.clip((np.arange(w)-4)/48,0,1)[None,:,None];t[:,x:]=t[:,x:]*(1-m)+a*m;return t
f=sorted(glob.glob(K+'/*.jpg'));gun,ak=renk(oku(GUN)),renk(oku(AK))
def yaz(ad,vf,crf):
    return subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf',vf,'-an','-c:v','libx264','-profile:v','high','-preset','slow','-crf',str(crf),'-g','48','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart',f'{C}/{ad}.mp4'],stdin=subprocess.PIPE)
bt='scale=out_color_matrix=bt709:out_range=tv'
P=[yaz('insaat',bt,25),yaz('insaat-dar',f'crop={H*8//9}:{H}:{int(W*.655-H*4/9)}:0,scale=720:810:flags=lanczos:out_color_matrix=bt709:out_range=tv',26)]
def ver(a):
    b=(np.clip(a,0,1)*255+.5).astype('u1').tobytes()
    for p in P:p.stdin.write(b)
yum=lambda o:o*o*(3-2*o)
G=int(FPS*1.1)
for i,p in enumerate(f):
    a=renk(kare(p))
    if i==0:Image.fromarray((a*255).astype('u1')).save(C+'/insaat-ilk.webp',quality=82,method=6)
    o=yum(max(0,(i-len(f)+G)/G));ver(a*(1-o)+gun*o)
for i in range(int(FPS*.5)):ver(gun)
n=int(FPS*2)
for i in range(n):o=yum((i+1)/n);ver(gun*(1-o)+ak*o)
for i in range(FPS):ver(ak)
for p in P:p.stdin.close();assert p.wait()==0
Image.fromarray((ak*255).astype('u1')).save(C+'/insaat-son.webp',quality=84,method=6)
print(len(f)+int(FPS*.5)+n+FPS,'kare')
