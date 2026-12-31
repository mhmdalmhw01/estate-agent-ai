"""Giriş filmini üretir: ustalar çalışır, bina kat kat yükselir (bpy gerekir).
python film.py KLASOR kare 0 470 2 0     → 0-470 arası karelerden sırası 2'ye bölününce 0 kalanlar
python film.py KLASOR son gun|aksam      → şantiyesiz bitmiş hâl
Ek ayarlar: en=1600 boy=900 ornek=14"""
import sys,math,random,os
import numpy as np
D0=os.path.dirname(os.path.abspath(__file__));KL=sys.argv[1];TUR=sys.argv[2]
ek=dict(a.split('=') for a in sys.argv[3:] if '=' in a);ar=[a for a in sys.argv[3:] if '=' not in a]
SON=TUR=='son';AKSAM=SON and ar[0]=='aksam';FPS=24
sys.argv=['bina.py','x','asama='+('12' if SON else '6'),'stil=kose','isik='+('aksam' if AKSAM else 'gun'),'en='+ek.get('en','1600'),'boy='+ek.get('boy','900'),'ornek='+ek.get('ornek','14')]
src=open(D0+'/bina.py').read();bol=lambda a,b:src[src.index(a):src.index(b)]
exec(src[:src.index('kat=max(0,min(6')])
exec(bol('def oda(','if bitmis:'))
KAT=5;isikli=AKSAM
M['komsuIsik']=mat('komsuIsik',(1,.55,.24),1,isi=.13)
for n_,c_ in(('e1',(.27,.235,.20)),('e2',(.23,.225,.215)),('e3',(.25,.195,.165)),('kiremit',(.17,.075,.045))):M[n_]=mat(n_,c_,.9,gurultu=.08,olcek=1.4,kabart=.08)
YK=Z  # malzeme -> (köşe, yüz)
ZM={}  # malzeme -> köşe başına (başlangıç, süre, biçim, dayanak, bitiş)
DUR=(-99,1,0,0,1e9);simdi=DUR
def zam(ta=-99,d=1,b=0,ref=0,td=1e9):
    global simdi
    for m,(v,f) in YK.items():
        l=ZM.setdefault(m,[]);l.extend([simdi]*(len(v)-len(l)))
    simdi=(-99,1,0,0,td) if SON else (ta,d,b,ref,td)
SABIT,YUK,ENE,INDIR,ONE,YANA=range(6)
def sil(m,a,b,r,n=18,r2=None):
    a,b=Vector(a),Vector(b);d=(b-a).normalized();u=d.orthogonal().normalized();w=d.cross(u);v,f=YK.setdefault(m,([],[]));k=len(v);r2=r if r2 is None else r2
    for p,q in((a,r),(b,r2)):v+=[tuple(p+(u*math.cos(i*2*math.pi/n)+w*math.sin(i*2*math.pi/n))*q) for i in range(n)]
    f+=[(k+i,k+(i+1)%n,k+n+(i+1)%n,k+n+i) for i in range(n)]+[tuple(k+i for i in reversed(range(n))),tuple(k+n+i for i in range(n))]

# ---- zaman planı (saniye)
KS=2.7;T0=1.2
tk=lambda k:T0+KS*k          # katın kolonları başlar
bk=lambda k:tk(k)+3.2        # duvar örülür
ck=lambda k:10.5+1.75*k      # cephe kaplanır
pq=lambda q:4.2+1.45*q       # iskele basamağı kurulur
BITIS=19.6
KX=(-7.25,-4.2,0,4.2,6.85);KY=(.05,4.2,8.6,12.4)

# ---- taşıyıcı
zam();kutu('beton',-W/2-.1,W/2+.1,-.1,D,-.4,.05)
for k in range(KAT):
    z=kz(k);t=kz(k+1);a=tk(k)
    for i,x in enumerate(KX):
        for j,y in enumerate(KY):
            g=a+.12*i+.1*j
            zam(a-1 if k else -9,.5,YUK,z,g+1.6)
            for p in(.05,.2,.35):
                for q in(.06,.4):cubuk('demir',(x+p,y+q,z),(x+p+random.uniform(-.03,.03),y+q,z+1.5),.016)
            for q in(.3,.6,.9,1.2):kutu('demir',x+.03,x+.38,y+.04,y+.42,z+q,z+q+.014)
            zam(g,.75,YUK,z);kutu('beton',x,x+.4,y,y+.45,z,t)
            zam(g,.75,YUK,z,a+2.2);e=.045
            kutu('kalip',x-e,x+.4+e,y-e,y,z,t-.35);kutu('kalip',x+.4,x+.4+e,y,y+.45,z,t-.35);kutu('kalip',x-e,x,y,y+.45,z,t-.35)
            for q in(.5,1.3,2.1):kutu('cer',x-.09,x+.49,y-.09,y-.045,z+q,z+q+.08);kutu('cer',x+.445,x+.49,y-.09,y+.5,z+q,z+q+.08)
    # kalıp tabla: parça parça iner
    for i in range(6):
        for j in range(4):
            g=a+1.0+.085*i+.04*j;x0=-W/2-.2+i*2.57;y0=-.2+j*3.3
            zam(g,.35,INDIR,0,bk(k)+.15);kutu('kalip',x0+.02,x0+2.55,y0+.02,y0+3.28,t-.37,t-.3)
            zam(g-.1,.3,YUK,z,bk(k)+.15)
            for p in(.5,1.8):
                cubuk('celik',(x0+p,y0+1,z),(x0+p,y0+1,t-.4),.035);cubuk('vinc',(x0+p,y0+2.6,z),(x0+p,y0+2.6,t-.4),.03)
            zam(g-.05,.3,INDIR,0,bk(k)+.15);kutu('ahsap',x0+.1,x0+2.4,y0+.95,y0+1.07,t-.47,t-.37)
    # hasır demir, sonra beton soldan sağa yayılır
    zam(a+1.35,.45,ENE,-W/2,a+3)
    for i in range(38):cubuk('demir',(-W/2+.2+i*.4,.1,t-.17),(-W/2+.2+i*.4,D-.1,t-.17),.012)
    for i in range(32):cubuk('demir',(-W/2+.1,.2+i*.4,t-.15),(W/2-.1,.2+i*.4,t-.15),.012)
    zam(a+1.75,.9,ENE,-W/2-.1);kutu('beton',-W/2,W/2,0,D,t-.28,t)
    for y in(0,1):
        for u0,u1,tip in BOL[y]:
            if tip=='b':yk(y,'beton',u0+.1,u1-.1,0,1.35,t-.24,t)
    zam(a+1.2,.4,INDIR);kutu('kalip',-W/2-.1,W/2+.1,-.08,-.03,t-.34,t+.04) if False else None
    # güvenlik korkuluğu
    zam(a+2.5,.3,INDIR,0,bk(k+1)+1 if k<KAT-1 else 16.4)
    for y in(0,1):
        L=W if y==0 else D
        for i in range(int(L/1.5)+1):p=YON[y](min(i*1.5,L),.02);cubuk('celik',(*p,t),(*p,t+1.1),.022)
        for q in(.55,1.08):a_=YON[y](0,.02);b_=YON[y](L,.02);cubuk('vinc',(*a_,t+q),(*b_,t+q),.022)
    # merdivenler ve iniş kapağı
    zam(a+1.5,.3,INDIR,0,bk(min(k+1,KAT))+1 if k<KAT-1 else 1e9)
    for x in(-5.5,2.2):
        kutu('mob',x-.45,x+.45,3.0,3.9,t+.004,t+.012)
        zam(a-.6 if k else -9,.4,YUK,z,bk(min(k+1,KAT-1))+1)
        for s in(-.21,.21):cubuk('vinc',(x+s,3.6,z),(x+s,3.45,t+1.15),.03)
        for q in range(int((t+1-z)/.28)):cubuk('vinc',(x-.21,3.59-q*.01,z+.25+q*.28),(x+.21,3.59-q*.01,z+.25+q*.28),.02)
        zam(a+1.5,.3,INDIR,0,1e9)
    # tuğla duvar: tek tek
    zb=z+.01;n=0
    for y in(0,1):
        for bi,(u0,u1,tip) in enumerate(BOL[y]):
            sira=[]
            a0,b0=(.6,.6) if tip=='p' else(.27,.27);h=t-.28-zb;alt=.38 if tip=='p' and k else(.13 if tip=='p' or k==0 else 0);ns=int(h/.24)
            for s in range(ns):
                zz=zb+s*h/ns
                if y==0 and k==0 and tip=='b' and 0:continue
                u=u0+.02-(s%2)*.15
                while u<u1-.02:
                    c0,c1=max(u,u0+.02),min(u+.3,u1-.02);orta=(c0+c1)/2
                    bos=u0+a0<orta<u1-b0 and zz+h/ns<t-.36 and not zz+h/ns<z+alt+.02
                    if c1-c0>.05 and not bos:sira.append((c0,c1,zz,h/ns))
                    u+=.31
            for i,(c0,c1,zz,hh) in enumerate([] if SON else sira):
                zam(bk(k)+.1*bi+1.9*i/len(sira),.12,INDIR);yk(y,'tugla',c0,c1-.012,-.3,-.08,zz,zz+hh-.012)
            if not SON:
                c=YON[y]((u0+u1)/2+.9,-1.5);zam(bk(k)-1.2,.2,INDIR,0,bk(k)+2.1);kutu('tugla',c[0]-.4,c[0]+.4,c[1]-.3,c[1]+.3,z,z+.7)
zam();kutu('tugla',-W/2,W/2,5.6,5.75,0,.02)

# ---- cephe
for k in range(KAT):
    z=kz(k);h=H0 if k==0 else H;t=z+h;DV='ahsap' if k in(0,KAT-1) else 'duvar';SS='bant' if DV=='ahsap' else 'ahsap'
    for y in(0,1):
        L=W if y==0 else D;itme=ONE if y==0 else YANA
        for bi,(u0,u1,tip) in enumerate(BOL[y]):
            random.seed(k*50+y*10+bi)
            g=ck(k)+(0 if tip=='b' else .75)+.2*y+(.12 if y==0 and bi>1 else 0)
            lit=random.choices(['lamba',None],[7,2])[0] if isikli else None
            zam(g-.3,.1);oda(y,u0,u1,z,t,lit)
            w=random.uniform(.3,.9)
            if tip=='p' or k==0:
                e=.62 if tip=='p' else .5;alt=.4 if k else .15;a,b=u0+e,u1-e
                zam(g,.45,itme);yk(y,DV,u0,a,-.25,0,z,t);zam(g+.12,.45,itme);yk(y,DV,b,u1,-.25,0,z,t)
                zam(g+.2,.4,itme);yk(y,DV,a,b,-.25,0,z,z+alt);yk(y,DV,a,b,-.25,0,t-.5,t)
                for q in range(1,int(h/.45)):   # kaplama derzleri
                    if DV=='ahsap':
                        for c,d in((u0,a),(b,u1)):yk(y,'cer',c+.01,d-.01,-.01,.003,z+q*.45,z+q*.45+.012)
                zam(g+.4,.4,itme);dograma(y,a,b,z+alt,t-.5,2 if tip=='p' else 3)
                yk(y,'bant',a-.09,a,0,.05,z+alt-.09,t-.41);yk(y,'bant',b,b+.09,0,.05,z+alt-.09,t-.41);yk(y,'bant',a,b,0,.05,z+alt-.09,z+alt);yk(y,'bant',a,b,0,.05,t-.5,t-.41)
                zam(g+.75,.1);perde(y,a,a+(b-a)*w*.5,z+alt,t-.45);perde(y,b-(b-a)*w*.4,b,z+alt,t-.45)
            else:
                a,b=u0+.3,u1-.3
                zam(g,.45,itme);yk(y,DV,u0,a,-.25,0,z,t);yk(y,DV,b,u1,-.25,0,z,t);yk(y,DV,a,b,-.25,0,t-.42,t)
                zam(g+.3,.4,itme);dograma(y,a,b,z+.06,t-.42,3)
                zam(g+.45,.4,itme);yk(y,'bant',u0+.08,u1-.08,0,1.4,z-.28,z+.04);yk(y,'ahsap',u0+.12,u1-.12,.05,1.35,z-.3,z-.282)
                if isikli:yk(y,'led',u0+.2,u1-.2,1.41,1.425,z-.21,z-.185);yk(y,'beyaz',(u0+u1)/2-.06,(u0+u1)/2+.06,.6,.72,t-.3,t-.286)
                zam(g+.7,.35,INDIR);yk(y,'korkuluk',u0+.12,u1-.12,1.34,1.36,z+.04,z+1.08);yk(y,'cer',u0+.1,u1-.1,1.32,1.38,z+1.06,z+1.1)
                for q in(u0+.12,u1-.12):yk(y,'korkuluk',q-.01,q+.01,0,1.34,z+.04,z+1.08)
                zam(g+.75,.1);perde(y,a,a+w,z+.05,t-.35);perde(y,b-w*.8,b,z+.05,t-.35)
        for i in range(5): # kat bandı
            zam(ck(k)+.95+.07*i+.2*y,.35,itme);yk(y,'bant',L*i/5,L*(i+1)/5,0,.1,t-.34,t+.08)
        if k==0 and isikli:yk(y,'led',.1,L-.1,.11,.13,t-.36,t-.34)
t=kz(KAT)
for i in range(5): # saçak
    g=17.3+.2*i;a,b=-W/2-.95+i*(W+1.9)/5,-W/2-.95+(i+1)*(W+1.9)/5
    zam(g,.45,INDIR);kutu('duvar',a,b,-.95,.35,t+.02,t+.2);kutu('bant',a,b,-1.02,.35,t+.2,t+.62)
    if isikli:kutu('led',a+.2,b-.2,-.8,-.76,t+.0,t+.02)
    zam(g+.3,.45,INDIR);y0,y1=.35+i*(D-.35)/5,.35+(i+1)*(D-.35)/5;kutu('duvar',W/2-.35,W/2+.95,y0,y1,t+.02,t+.2);kutu('bant',W/2-.35,W/2+1.02,y0,y1,t+.2,t+.62)
zam(16.2,.6,YUK,t);kutu('duvar',-2.4,2.6,6.2,D,t,t+2.6);zam(16.9,.4,INDIR);kutu('bant',-2.6,2.8,6,D,t+2.6,t+2.8)

# ---- iskele
if not SON:
    for q in range(0,9):
        z=q*2.05;g=pq(q)
        for y in(0,1):
            L=W if y==0 else D;n=int(L/2.15)+1
            for i in range(n):
                zam(g+.05*i-.5,.4,YUK,z)
                for v in(1.5,2.4):p=YON[y](min(i*2.15,L),v);cubuk('celik',(*p,z),(*p,z+2.05),.028)
                if i<n-1:
                    zam(g+.05*i,.3,INDIR)
                    for zz in(.5,1.):cubuk('vinc' if zz==1 else 'celik',(*YON[y](i*2.15,2.42),z+zz),(*YON[y](min(i*2.15+2.15,L),2.42),z+zz),.02)
                    if q:yk(y,'kalip',i*2.15+.02,min(i*2.15+2.13,L),1.52,2.36,z-.05,z)
                    if q%2==i%2:cubuk('celik',(*YON[y](i*2.15,2.44),z),(*YON[y](min(i*2.15+2.15,L),2.44),z+2.05),.016)

# ---- çevre
zam()
B_=B;B=12 if SON else 6;exec(bol('# ---- çevre','if B<12: # şantiye').replace('((-4.6,3.4,-15,-27))','(-15,-27)').replace('else(-4.6,3.4,-15,-27)','else(-15,-27)').replace('h=random.uniform(12,34)','h=random.uniform(9,21)').replace("if AK:\n        for _ in range(9)","if 1:\n        for _ in range(9)").replace("kutu('los',a+q","kutu('komsuIsik' if AK else 'mob',a+q").replace("ic='los'","ic='komsuIsik'").replace("kutu('los'","kutu('komsuIsik'"));B=B_
kutu('kaldirim',-400,400,12,500,-.5,-.21)
zam()
def cati(x0,x1,y0,y1,z): # kiremit çatı
    v,f=YK.setdefault('kiremit',([],[]));n=len(v);o=(y0+y1)/2;v+=[(x0-.4,y0-.5,z),(x1+.4,y0-.5,z),(x1+.4,y1+.5,z),(x0-.4,y1+.5,z),(x0+1.5,o,z+2.6),(x1-1.5,o,z+2.6)]
    f+=[(n,n+1,n+5,n+4),(n+1,n+2,n+5),(n+2,n+3,n+4,n+5),(n+3,n,n+4)]
x=-W/2-.05
for i,(w,n) in enumerate(((11,4),(12,5),(10,3),(13,5),(12,4),(14,5))):
    zt=3+n*2.9+.35;x0,x1=x-w,x
    if i%2:cati(x0,x1,.2,12,zt)
    else:
        kutu('beton',x0+3,x0+6,4,8,zt,zt+2.2)
        for q in range(3):kutu('celik',x0+1+q*2.7,x0+2.3+q*2.7,2,2.9,zt,zt+.9)
    x-=w
x=W/2+9.5
for i,(w,n) in enumerate(((12,5),(12,4),(13,5),(12,4))):
    zt=3+n*2.9+.35;cati(x,x+w,.2,13,zt) if i%2==0 else kutu('beton',x+3,x+6,4,8,zt,zt+2.4);x+=w
y=D+.6
for d,n in((12,4),(13,5),(12,4)):cati(-6,W/2-.2,y,y+d,3+n*2.9);y+=d
def araba(x,y,m,yan=0): # park etmiş araba
    P=lambda a,b,c,d,e,f,mm:kutu(mm,*((x+a,x+b,y+c,y+d) if not yan else(x+c,x+d,y+a,y+b)),e-.14,f-.14)
    P(-2.1,2.1,-.88,.88,.35,.85,m);P(-1.2,1.35,-.76,.76,.85,1.4,'cer');P(-1.05,1.2,-.72,.72,1.4,1.45,m)
    for a in(-1.35,1.35):
        for c in(-.8,.8):p=(x+a,y+c) if not yan else(x+c,y+a);e=(0,.12) if not yan else(.12,0);sil('mob',(p[0]-e[0],p[1]-e[1],.18),(p[0]+e[0],p[1]+e[1],.18),.32)
for x,m in((-24,'celik'),(-31,'bant'),(22,'e3'),(29,'celik')):araba(x,-5.3,m)
if SON:araba(-10,-5.3,'bant');araba(14,24,'celik',1)
def teker(x,y0,y1,r=.5):sil('mob',(x,y0,r-.14),(x,y1,r-.14),r,22);sil('celik',(x,y0-.02,r-.14),(x,y0,r-.14),r*.5,14)
if not SON:
    # çit
    for y_,(a,b) in enumerate(((-.3,W+2.3),(-2.5,D))):
        n=int((b-a)/2)
        for i in range(n):
            u=a+i*(b-a)/n;e=u+(b-a)/n;v=3.0 if y_==0 else 2.75
            yk(y_,'bant',u+.03,e-.03,v-.03,v+.03,.1,1.5);yk(y_,'vinc',u+.03,e-.03,v+.03,v+.04,1.28,1.42);p=YON[y_](u,v);cubuk('celik',(*p,0),(*p,1.65),.03)
    # beton pompası kamyonu
    x0,yk0=-7.6,-6.9
    kutu('celik',x0,x0+7.6,yk0-.45,yk0+.45,.65,.95);kutu('vinc',x0-2.3,x0-.1,yk0-1.15,yk0+1.15,.45,2.9);kutu('cer',x0-2.33,x0-1.0,yk0-1.17,yk0+1.17,1.65,2.6);kutu('vinc',x0-2.2,x0-.2,yk0-1.05,yk0+1.05,2.9,3.05)
    kutu('vinc',x0+.4,x0+2.2,yk0-.7,yk0+.7,.95,1.9);kutu('beton',x0+3,x0+7.4,yk0-1.05,yk0+1.05,.95,1.25);sil('celik',(x0+3.2,yk0-.6,1.55),(x0+7.2,yk0-.6,1.55),.26);sil('celik',(x0+3.2,yk0+.6,1.55),(x0+7.2,yk0+.6,1.55),.26);kutu('vinc',x0+6.4,x0+7.8,yk0-.9,yk0+.9,.9,1.9)
    for x in(x0-1.3,x0+1.9,x0+5,x0+6.3):teker(x,yk0-1.2,yk0-.8);teker(x,yk0+.8,yk0+1.2)
    for x in(x0+.2,x0+6.8):
        for s in(-1,1):cubuk('vinc',(x,yk0+s*.5,.8),(x,yk0+s*2.1,.75),.1);cubuk('celik',(x,yk0+s*2.1,-.13),(x,yk0+s*2.1,.85),.07)
    # mikser
    x1=1.7;kutu('celik',x1,x1+7,yk0-.45,yk0+.45,.65,.95);kutu('duvar',x1+5.6,x1+7.7,yk0-1.15,yk0+1.15,.45,2.8);kutu('cer',x1+6.5,x1+7.73,yk0-1.17,yk0+1.17,1.6,2.5)
    for x in(x1+.9,x1+2.2,x1+6.5):teker(x,yk0-1.2,yk0-.8);teker(x,yk0+.8,yk0+1.2)
    cubuk('celik',(x1-.2,yk0,1.9),(x1-1,yk0,1.5),.15);kutu('celik',x1+.1,x1+.3,yk0-.8,yk0+.8,.95,2.6);kutu('celik',x1+5.1,x1+5.3,yk0-.6,yk0+.6,.95,2.2)
    # malzeme kamyonu, yan sokak
    kutu('kalip',11.3,13.7,-1,5.6,.95,1.1);kutu('celik',12,13,-3,5.6,.6,.95);kutu('duvar',11.35,13.65,-3.6,-1.3,.45,2.8);kutu('cer',11.32,13.68,-3.63,-2.6,1.6,2.5)
    for y in(-2.7,2.6,4):
        for x in(11.35,13.35):sil('mob',(x,y,.36),(x+.3,y,.36),.5,22)
    kutu('kalip',11.5,13.5,3.2,5.4,1.1,1.8)
    for i in range(14):cubuk('demir',(10.4+i*.05,7,.04+(i%3)*.05),(10.4+i*.05,14,.04+(i%3)*.05),.03)
    # vinç gövdesi
    X,Y,T=-3.2,15.2,23.2
    for dx in(0,1.4):
        for dy in(0,1.4):cubuk('vinc',(X+dx,Y+dy,0),(X+dx,Y+dy,T),.075)
    for i in range(int(T/1.4)):
        z=i*1.4
        for a,b in(((0,0),(1.4,0)),((1.4,0),(1.4,1.4)),((0,0),(0,1.4))):cubuk('vinc',(X+a[0],Y+a[1],z),(X+b[0],Y+b[1],z+1.4),.035);cubuk('vinc',(X+a[0],Y+a[1],z),(X+b[0],Y+b[1],z),.03)
zam()

# ---- ağlar
KUME=[];ortak=[]
def nesne(ad,v,f,ms):
    me=bpy.data.meshes.new(ad);me.from_pydata(v,[],f)
    for m in ms:me.materials.append(M[m])
    o=bpy.data.objects.new(ad,me);sc.collection.objects.link(o);return o
for m,(v,f) in YK.items():
    if m not in M:continue
    z=np.array(ZM[m],float);co=np.array(v,float);dn=z[:,0]>-90
    if SON:f=[q for q in f if z[q[0],4]>1e8]
    fd=[any(dn[i] for i in q) for q in f]; 
    for hareketli in(0,1):
        q=[x for x,h in zip(f,fd) if h==hareketli]
        if not q:continue
        ids=sorted({i for x in q for i in x});es={i:n for n,i in enumerate(ids)}
        o=nesne(m+str(hareketli),co[ids].tolist(),[tuple(es[i] for i in x) for x in q],[m])
        if hareketli:KUME.append((o,co[ids],z[ids],[None]))
def kur(t):
    for o,co,z,eski in KUME:
        p=np.clip((t-z[:,0])/z[:,1],0,1);e=1-(1-p)**2;v=co.copy();b=z[:,2];r=z[:,3]
        i=b==YUK;v[i,2]=r[i]+(v[i,2]-r[i])*e[i];i=b==ENE;v[i,0]=r[i]+(v[i,0]-r[i])*p[i]
        i=b==INDIR;v[i,2]+=.7*(1-e[i]);i=b==ONE;v[i,1]-=.8*(1-e[i]);i=b==YANA;v[i,0]+=.8*(1-e[i])
        yok=(t<=z[:,0])|(t>=z[:,4]);v[yok]=(0,40,-60)
        if eski[0] is not None and np.array_equal(v,eski[0]):continue
        eski[0]=v;o.data.vertices.foreach_set('co',v.astype('f').ravel());o.data.update()

# ---- ustalar
M['yelekS']=mat('yelekS',(.78,.80,.05),.7);M['yelekT']=mat('yelekT',(.95,.20,.02),.7);M['serit']=mat('serit',(.8,.8,.78),.35);M['pantolon']=mat('pantolon',(.03,.045,.09),.85);M['pantolon2']=mat('pantolon2',(.12,.11,.10),.85)
M['ten']=mat('ten',(.45,.24,.15),.6);M['baretB']=mat('baretB',(.85,.85,.82),.25);M['baretS']=mat('baretS',(.90,.50,.02),.25);M['baretM']=mat('baretM',(.03,.12,.40),.25);M['bot']=mat('bot',(.05,.03,.02),.8);M['gomlek']=mat('gomlek',(.10,.12,.16),.9);M['alet']=mat('alet',(.10,.10,.11),.4,.6);M['sap']=mat('sap',(.35,.18,.07),.7)
IM=['yelekS','yelekT','serit','pantolon','pantolon2','ten','baretB','baretS','baretM','bot','gomlek','alet','sap','kalip'];NS=12
_a=np.arange(NS)*2*math.pi/NS;CS=np.stack([np.cos(_a),np.sin(_a)],1)
def halkalar(R):
    n=len(R)*NS;f=[(i*NS+j,i*NS+(j+1)%NS,(i+1)*NS+(j+1)%NS,(i+1)*NS+j) for i in range(len(R)-1) for j in range(NS)]
    return f+[tuple(reversed(range(NS))),tuple(range(n-NS,n))]
KP=[(-1,.05),(-.8,.6),(-.45,.89),(0,1)];
def kapsul(a,b,ra,rb,yas=1,yon=None):
    a,b=np.array(a,float),np.array(b,float);d=b-a;L=np.linalg.norm(d);d=d/L if L>1e-6 else np.array([0,0,1.]);y=np.array(yon if yon is not None else(0,1,0),float);u=y-d*np.dot(y,d);n=np.linalg.norm(u);u=u/n if n>.05 else np.cross(d,(1,0,0));w=np.cross(d,u);O=[]
    for k,s in KP:O.append(a+d*k*ra+(CS[:,:1]*u+CS[:,1:]*w*yas)*ra*s)
    for k,s in reversed(KP):O.append(b-d*k*rb+(CS[:,:1]*u+CS[:,1:]*w*yas)*rb*s)
    return np.concatenate(O)
def dik(a,b,l1,l2,yon): # iki kemikli eklem
    a,b=np.array(a,float),np.array(b,float);d=b-a;L=np.linalg.norm(d);mx=(l1+l2)*.995
    if L>mx:b=a+d/L*mx;d=b-a;L=mx
    d=d/L;x=(l1*l1-l2*l2+L*L)/(2*L);h=math.sqrt(max(0,l1*l1-x*x));y=np.array(yon,float);y=y-d*np.dot(y,d);y/=np.linalg.norm(y)+1e-9;return a+d*x+y*h,b
s_=math.sin
def durus(ad,t,yol,f): # yerel eklemler: x ileri, y sol, z yukarı
    P=dict(kal=(0,0,.93),eg=.05,aL=(0,.11,.08),aR=(0,-.11,.08),eL=(.12,.27,.88),eR=(.12,-.27,.88),bas=0,al=None)
    w=2*math.pi*t+f
    if ad in('yuru','tasi'):
        p=yol/1.45*2*math.pi+f
        P.update(kal=(0,0,.915+.02*math.cos(2*p)),eg=.1,aL=(.36*s_(p),.09,.08+.13*max(0,math.cos(p))),aR=(-.36*s_(p),-.09,.08+.13*max(0,-math.cos(p))),eL=(.08-.3*s_(p),.25,.95),eR=(.08+.3*s_(p),-.25,.95))
        if ad=='tasi':P.update(eL=(.15,.24,1.5),eR=(.3,-.18,1.15),al=((-1.3,.24,1.56),(1.5,.24,1.6),.07,.07,'kalip'))
    elif ad=='tirman':
        p=yol/.62*2*math.pi+f;a,b=.17*s_(p),-.17*s_(p);P.update(eg=.08,aL=(.2,.12,.28+a),aR=(.2,-.12,.28+b),eL=(.36,.18,1.5+b),eR=(.36,-.18,1.5+a))
    elif ad=='cekic':
        q=(.5+.5*s_(w*1.7))**1.6;h=(.42,-.12,1.15+.42*q);P.update(eg=.16-.05*q,aL=(.16,.13,.08),aR=(-.14,-.14,.08),eL=(.45,.12,1.12),eR=h,al=(h,(h[0]+.2,h[1]+.02,h[2]+.12+.1*q),.022,.03,'sap'))
    elif ad=='bagla':P.update(kal=(-.1,0,.52),eg=1.0,aL=(.18,.16,.08),aR=(-.3,-.14,.08),eL=(.5+.03*s_(w*1.3),.12,.16),eR=(.52+.05*s_(w*1.9),-.1,.2+.05*s_(w*1.5)))
    elif ad=='tirmik':
        q=s_(w*.55)*.22;P.update(kal=(q*.3,0,.88),eg=.38,aL=(.25,.13,.08),aR=(-.22,-.13,.08),eL=(.55+q,.05,.95),eR=(.2+q,-.12,1.08),al=((.02+q,-.16,1.2),(1.35+q,.1,.06),.02,.025,'sap'))
    elif ad=='hortum':
        q=s_(w*.35)*.12;P.update(kal=(0,0,.88),eg=.22,aL=(.22,.16,.08),aR=(-.2,-.16,.08),eL=(.45,.14+q,1.0),eR=(.42,-.1+q,1.2))
    elif ad=='tugla':
        q=.5+.5*s_(w*.62);q=q*q*(3-2*q);P.update(kal=(-.04,0,.86),eg=.3+.25*q,aL=(.12,.16,.08),aR=(-.1,-.15,.08),eL=(.55,.2,.95+.1*q),eR=(.5-.1*q,-.1-.35*(1-q),.75+.35*q))
    elif ad=='matkap':
        q=.02*s_(w*2.3);y=.12*s_(w*.23);h=(.46+q,-.07+y,1.32+.12*s_(w*.17));P.update(eg=.08,aL=(.15,.13,.08),aR=(-.12,-.13,.08),eL=(.5,.2+y,1.42),eR=h,al=((h[0]-.02,h[1],h[2]+.04),(h[0]+.24,h[1],h[2]+.06),.04,.02,'alet'))
    elif ad=='isaret':
        q=.12*s_(w*.55);P.update(eg=-.03,eL=(.12,.42+q,1.82),eR=(.12,-.42-q,1.82),bas=-.35)
    elif ad=='bak':P.update(eg=.02,eL=(.2,.2,1.05),eR=(.22,-.12,1.08),bas=-.15+.1*s_(w*.12))
    return P
def govde(P,boy=1):
    kal=np.array(P['kal']);e=P['eg'];y=np.array([s_(e),0,math.cos(e)]);ort=kal+y*.27;om=kal+y*.50;bn=kal+y*.60;b=e*.45+P['bas'];by=np.array([s_(b),0,math.cos(b)]);bs=bn+by*.13
    O=[]
    for s,a in((1,P['aL']),(-1,P['aR'])):
        h=kal+np.array([0,s*.095,-.02]);d,a=dik(h,a,.43,.43,(1,s*.12,0));O+=[('p',h,d,.095,.07),('p',d,a,.07,.055),('bot',a+np.array([-.05,0,-.03]),a+np.array([.13,0,-.035]),.055,.05)]
    O+=[('y',kal+y*.02,ort,.155,.165),('y',ort,om-y*.05,.165,.185),('serit',kal+y*.12,kal+y*.135,.173,.173),('serit',ort+y*.06,ort+y*.075,.186,.186)]
    for s,h in((1,P['eL']),(-1,P['eR'])):
        o=om+np.array([0,s*.2,-.01]);d,h=dik(o,h,.29,.27,(-.35,s*.6,-1));O+=[('gomlek',o,d,.065,.05),('gomlek',d,h,.05,.038),('ten',h,h+(h-d)*.15,.045,.04)]
    O+=[('ten',bn-by*.04,bn+by*.05,.055,.055),('ten',bs-by*.02,bs+by*.03,.098,.1),('k',bs+by*.055,bs+by*.075,.128,.118),('k',bs+by*.045+np.array([.04,0,0]),bs+by*.05+np.array([.06,0,0]),.02,.02)]
    al=P['al'];O.append((al[4],al[0],al[1],al[2],al[3]) if al else('sap',om,om+y*.01,.01,.01))
    return O
GENIS={'y':.68,'serit':.70}
USTA=[] # (iz, faz, renkler)
def usta(iz,ye='yelekS',ba='baretS',pa='pantolon'):USTA.append((iz,random.uniform(0,6.28),dict(y=ye,k=ba,p=pa)))
def an(iz,t):
    if t<iz[0][0] or t>iz[-1][0]:return None
    for a,b in zip(iz,iz[1:]):
        if t<=b[0]:break
    p=np.array(a[1:4],float);q=np.array(b[1:4],float);d=q-p;L=np.linalg.norm(d);yh=math.hypot(d[0],d[1])
    if L<.02:return p,a[5],a[4],0
    o=(t-a[0])/(b[0]-a[0]);ad='tirman' if abs(d[2])>yh else('tasi' if a[4]=='tasi' else 'yuru')
    return p+d*o,(a[5] if ad=='tirman' else math.atan2(d[1],d[0])),ad,L*o
def insanlar(t):
    V=[]
    for iz,f,r in USTA:
        n=an(iz,t)
        if n is None:V.append(np.tile([0,40,-60.],(21*8*NS,1)));continue
        ps=[an(iz,min(max(t+k,iz[0][0]),iz[-1][0])) for k in(-.14,-.07,0,.07,.14)];c=sum(math.cos(x[1]) for x in ps);s=sum(s_(x[1]) for x in ps);yon=math.atan2(s,c) if math.hypot(c,s)>.3 else n[1]
        if len({x[2] for x in ps})>1:
            Q=[durus(x[2],t,x[3],f) for x in ps];P=dict(Q[2])
            for k in('kal','aL','aR','eL','eR'):P[k]=tuple(np.mean([x[k] for x in Q],0))
            P['eg']=np.mean([x['eg'] for x in Q]);P['bas']=np.mean([x['bas'] for x in Q])
        else:P=durus(n[2],t,n[3],f)
        g=govde(P);v=np.concatenate([kapsul(a,b,ra,rb,GENIS.get(m,1)) for m,a,b,ra,rb in g]);v[:,2]-=.025
        c,s=math.cos(yon),s_(yon);V.append(np.stack([v[:,0]*c-v[:,1]*s,v[:,0]*s+v[:,1]*c,v[:,2]],1)*1.03+n[0])
    return np.concatenate(V)
G=lambda d:math.radians(d);ON,ARKA,SAG,SOL=G(-90),G(90),0,G(180)
if not SON:
    random.seed(21);YL=['yelekS','yelekT','yelekS','yelekT','yelekS'];BR=['baretS','baretB','baretM','baretS','baretB']
    for k in range(KAT+1):
        z=kz(k)+(.05 if k==0 else 0);a=tk(k);son=k==KAT;b=bk(k)
        def gel(x,y,mx,g=0):
            if k==0:return[(-1,x,y,z,'bagla',ON),(.6,x,y,z,'bagla',ON)],.6
            u=a-1.5+g;h=math.hypot(x-mx,y-2.9);v=u+max(.5,h/2.6);z1=kz(k-1)+(.05 if k==1 else 0);L=[(u-1.25,mx,3.95,z1,'bak',ON),(u,mx,3.95,z,'bak',ON),(v,x,y,z,'x',0)]
            if k==1:return[(-1,mx+2*g-.6,4.6+2*g,z1,'bagla' if g else 'bak',ARKA),(u-1.7,mx+2*g-.6,4.6+2*g,z1,'x',0)]+L,v
            z0=kz(k-2);return[(u-3.6,mx+.8,8.5,z0,'bak',ON),(u-3.5,mx+.8,8.5,z0,'x',0),(u-2.75,mx,3.95,z0,'bak',ON),(u-1.5,mx,3.95,z1,'bak',ON)]+L,v
        def ekle(mx,p0,i0,y0,p1,y1,duv,yd,g,i):
            iz,v=gel(*p0,mx,g);iz[-1]=(iz[-1][0],*p0,z,i0,y0);
            if son:
                iz+=[(a+.4,*p0,z,'yuru',0),(a+1.6,*p1,z,'cekic',y1),(BITIS+1,*p1,z,'cekic',y1)]
            else:
                a1=max(a-.1,v+.5);iz+=[(a1,*p0,z,'x',0),(a1+.7,*p1,z,'cekic',y1),(b-1.3+g,*p1,z,'x',0),(b-.4,*duv,z,'tugla',yd),(b+2.2,*duv,z,'x',0),(b+3.6,duv[0]*.8,5,z,'bak',ON),(b+3.8,duv[0]*.8,5,z,'bak',ON)]
            usta(iz,YL[(i+k)%5],BR[(i*2+k)%5],'pantolon' if (i+k)%3 else 'pantolon2')
        ekle(-5.5,(-5.3,1.7),'tirmik',ON,(-3.35,1.0),G(215),(-5.8,.95),ON,0,0)
        ekle(2.2,(1.6,1.9),'tirmik',G(-60),(.9,1.0),G(215),(2.3,.95),ON,.1,1)
        ekle(2.2,(4.9,2.6),'isaret' if k in(1,3,5) else 'tirmik',ARKA if k in(1,3,5) else ON,(5.1,1.0),G(215),(6.5,2.2),SAG,.35,2)
        ekle(-5.5,(-2.2,2.2),'bagla',ON,(-.75,1.05),G(-45),(-2.0,.95),ON,.4,3)
        ekle(2.2,(5.6,6.2),'bagla',SAG,(6.1,5.2),G(-50),(6.5,6.6),SAG,.2,4)
    PL=[0,2,3,5,6]
    for k in range(KAT):
        z=PL[k]*2.05+(.02 if k else 0);c=ck(k);z0=kz(k);u=max(c-2.6,bk(k)+.6)
        for i,(x,x2) in enumerate(((-2.1,-5.6),(2.1,5.6))):
            iz=[(u-1.3,x,4,z0,'yuru',ON),(u,x,.2,z0,'yuru',ON),(u+.8,x,-1.8,z,'cekic',ARKA),(c-.3,x,-1.8,z,'matkap',ARKA),(c+.7,x,-1.8,z,'yuru',0),(c+2.1,x2,-1.8,z,'matkap',ARKA),(c+4.2,x2,-1.8,z,'yuru',0),(c+6,(x+x2)/2,-1.8,z,'matkap',ARKA),(40,(x+x2)/2,-1.8,z,'matkap',ARKA)]
            usta(iz,YL[(i+k+1)%5],BR[(i+k)%5])
        X8=W/2+1.8;iz=[(u-1.1,4.5,6.5,z0,'yuru',0),(u+.1,W/2,6.5,z0,'yuru',0),(u+.9,X8,6.5,z,'cekic',SOL),(c,X8,6.5,z,'matkap',SOL),(c+.9,X8,6.5,z,'yuru',0),(c+2.6,X8,2.2,z,'matkap',SOL),(40,X8,2.2,z,'matkap',SOL)];usta(iz,YL[k%5],BR[(k+3)%5])
    # yerdekiler
    usta([(-1,-1.2,-4.0,0,'bak',ARKA),(3,-1.2,-4.0,0,'isaret',ARKA),(6,-1.2,-4.0,0,'bak',ARKA),(9,-1.2,-4,0,'yuru',0),(12,2.6,-4,0,'isaret',ARKA),(40,2.6,-4,0,'bak',ARKA)],'yelekT','baretB')
    usta([(-1,10.1,-4.2,0,'tasi',0),(3.2,3,-3.8,0,'tasi',0),(9,-7.2,-3.8,0,'tasi',0),(9.4,-7.3,-3.8,0,'tasi',0),(17,9.5,-3.8,0,'bak',ARKA),(40,9.5,-3.8,0,'bak',ARKA)],'yelekS','baretM')
    usta([(-1,12.4,2.3,1.1,'bak',SOL),(40,12.4,2.3,1.1,'isaret',SOL)],'yelekS','baretS')
    usta([(-1,-9,-4.6,-.14,'bak',G(40)),(5,-9,-4.6,-.14,'yuru',0),(8.5,-3,-4.9,-.14,'bak',ARKA),(40,-3,-4.9,-.14,'bak',ARKA)],'yelekT','baretM')
    usta([(-1,10.2,3,0,'cekic',ARKA),(4,10.2,3,0,'yuru',0),(9,10.2,11,0,'bagla',ARKA),(40,10.2,11,0,'bagla',ARKA)],'yelekT','baretS')
    fk=halkalar(range(8));yz=[];mi=[]
    g=govde(durus('bak',0,0,0))
    assert len(g)==21
    NP=len(g);say=0
    for iz,f,r in USTA:
        for j,(m,*_) in enumerate(g):
            yz+=[tuple(i+say for i in q) for q in fk];mi+=[IM.index(r.get(m,m))]*len(fk);say+=8*NS
    INS=nesne('ustalar',np.zeros((say,3)).tolist(),yz,IM);INS.data.polygons.foreach_set('material_index',mi);INS.data.polygons.foreach_set('use_smooth',[True]*len(yz))
    print('usta',len(USTA),'parca',NP)

    # ---- vinç kolu, yük, pompa kolu, mikser kazanı
    YK2=dict(YK);YK.clear()
    def topla(ad):
        o=[nesne(ad+m,v,f,[m]) for m,(v,f) in YK.items()];e=bpy.data.objects.new(ad,None);sc.collection.objects.link(e)
        for x in o:x.parent=e
        YK.clear();return e
    for s in(-.6,.6):cubuk('vinc',(-9,s,0),(25,s,0),.06)
    cubuk('vinc',(0,0,1.2),(25,0,1),.06)
    for i in range(-6,16):
        p=i*1.5
        for s in(-.6,.6):cubuk('vinc',(p,s,0),(p+.75,0,1.15),.03);cubuk('vinc',(p+.75,0,1.15),(p+1.5,s,0),.03)
        cubuk('vinc',(p,-.6,0),(p,.6,0),.025)
    cubuk('vinc',(0,-.5,0),(0,0,5),.09);cubuk('vinc',(0,.5,0),(0,0,5),.09);cubuk('celik',(0,0,5),(17,0,1.1),.035);cubuk('celik',(0,0,5),(-8.5,0,.1),.035);kutu('beton',-9,-7.2,-.7,.7,-2,-.1);kutu('duvar',-.2,1.5,.75,2,-1.9,.2);kutu('cer',.6,1.53,.73,2.03,-1.2,0)
    KOL=topla('kol');KOL.location=(X+.7,Y+.7,T+.5)
    kutu('cer',-.35,.35,-.5,.5,-.35,-.05);ARB=topla('araba');ARB.parent=KOL
    cubuk('cer',(-.1,0,0),(-.1,0,-1),.018);cubuk('cer',(.1,0,0),(.1,0,-1),.018);HAL=topla('halat');HAL.parent=KOL
    kutu('vinc',-.22,.22,-.15,.15,-.5,0);sil('cer',(0,0,-.5),(0,0,-.75),.05);KAN=topla('kanca');KAN.parent=KOL
    for i in range(4):kutu('kalip',-1.25,1.25,-.62,.62,-2.35+i*.09,-2.28+i*.09)
    for x in(-1,1):
        for y in(-.55,.55):cubuk('cer',(0,0,-.75),(x,y,-2),.014)
    YUKU=topla('yuk');YUKU.parent=KOL
    def ara(K,t):
        for a,b in zip(K,K[1:]):
            if t<=b[0]:o=min(1,max(0,(t-a[0])/(b[0]-a[0])));o=o*o*(3-2*o);return[p+(q-p)*o for p,q in zip(a[1:],b[1:])]
        return list(K[-1][1:])
    def kut(x,y):return math.degrees(math.atan2(y-Y-.7,x-X-.7)),math.hypot(x-X-.7,y-Y-.7)
    A1=kut(12.5,1.2);VK=[];YUKLU=[]
    hd=[(1,2.5),(3,3),(5,3.2)];VK=[(-1,*A1,4.2),(.6,*A1,4.2)]
    for k,y in hd:
        v=tk(k)+(.5 if k<5 else .9);A2=kut(1.5,y+1);h=kz(k)+3.0
        VK+=[(v-2.9,*A1,4.2),(v-2,*A1,h+3),(v-.9,*A2,h+2.5),(v,*A2,h),(v+.35,*A2,h),(v+1.2,*A2,h+3),(v+2.3,*A1,h+3)];YUKLU.append((v-2.9,v+.2))
    VK+=[(BITIS+2,*kut(9,-2),17)]
    for e in range(1,len(VK)):
        if VK[e][0]<=VK[e-1][0]:VK[e]=(VK[e-1][0]+.3,*VK[e][1:])
    def vinc_kur(t):
        ac,r,z=ara(VK,t);KOL.rotation_euler=(0,0,G(ac));ARB.location=(r,0,0);HAL.location=(r,0,-.3);HAL.scale=(1,1,T+.2-z);KAN.location=(r,0,z-T-.5);YUKU.location=(r,0,z-T-.5)
        g=any(a<=t<=b for a,b in YUKLU)
        for c in YUKU.children:c.hide_render=not g
    POM=nesne('pompa',np.zeros((6*8*NS,3)).tolist(),[tuple(i+j*8*NS for i in q) for j in range(6) for q in fk],['vinc','alet']);POM.data.polygons.foreach_set('material_index',[0]*len(fk)*4+[1]*len(fk)*2);POM.data.polygons.foreach_set('use_smooth',[True]*len(fk)*6)
    TB=np.array([-6.3,-6.9,1.9]);UK=[(-1,-6,3,2.2)]
    for k in range(KAT):
        z=kz(k+1)+1.1;a=tk(k)+1.65;UK+=[(a-.9,-6.4,2.4,z+2.2),(a,-6.6,2.4,z),(a+.95,6.2,2.6,z),(a+1.5,3,1,z+2.2)]
    UK+=[(17,-4,-5,17),(40,-4,-5,17)]
    def pompa_kur(t):
        u=np.array(ara(UK,t));us=u+np.array([0,0,2.6]);p1=TB+np.array([-.6,-.6,9.5+.25*max(0,u[2]-6)]);q=us-p1;n=np.linalg.norm(q);l=max(8.2,n/2*1.03);d,us=dik(p1,us,l,l,(0,-.25,1))
        v=[kapsul(TB,TB+np.array([0,0,.9]),.38,.34),kapsul(TB+np.array([0,0,.8]),p1,.24,.19),kapsul(p1,d,.18,.14),kapsul(d,us,.13,.09),kapsul(p1+np.array([.0,-.2,.1]),d+np.array([0,-.16,.1]),.06,.06),kapsul(us,u,.085,.075)]
        POM.data.vertices.foreach_set('co',np.concatenate(v).astype('f').ravel());POM.data.update()
    r=[(0,.5),(.5,.85),(1.6,1.2),(2.8,1.2),(4.4,.6),(4.7,.55)]
    for (a,p),(b,q) in zip(r,r[1:]):sil('duvar',(a,0,0),(b,0,0),p,24,q)
    for i in range(48):
        x=.5+i*.085;R_=np.interp(x,[a for a,_ in r],[b for _,b in r])+.02;g1=i*.33;kutu_=None;sil('vinc',(x,R_*math.cos(g1),R_*s_(g1)),(x+.085,R_*math.cos(g1+.33),R_*s_(g1+.33)),.05,6)
    KZN=topla('kazan');KZN.location=(x1+.4,yk0,2.35);KZN.rotation_euler=(0,G(6),0)
    YK.update(YK2)
    _e=[None]
    def hepsi(t):
        kur(t);v=insanlar(t).astype('f').ravel();INS.data.vertices.foreach_set('co',v);INS.data.update();vinc_kur(t);pompa_kur(t);KZN.rotation_euler=(t*1.6,G(6),0)
for o in sc.objects:
    if o.type=='MESH' and (SON or o.name in('kaldirim0','beton0')) and o.data.materials[0].name in('duvar','bant','beton','ahsap','kaldirim'):
        b=o.modifiers.new('b','BEVEL');b.width=.012;b.segments=2;b.limit_method='ANGLE'

# ---- gökyüzü, güneş, kamera
if AKSAM: # gece: komşular sönük, cephe alttan aydınlatılır
    for ad_,g_ in(('los',.9),('lamba',48),('led',9)):M[ad_].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=g_
    for x,y,h_ in((-5.8,-3.4,(-5.6,0,9)),(-.2,-4,(0,0,9)),(5.4,-3.4,(5.6,0,9)),(W/2+3.4,3,(W/2,3,9)),(W/2+3.4,9,(W/2,9,9))):
        l=bpy.data.lights.new('u','SPOT');l.energy=5200;l.color=(1,.72,.46);l.spot_size=1.25;l.spot_blend=1;l.shadow_soft_size=.3;o=bpy.data.objects.new('u',l);o.location=(x,y,.4);o.rotation_euler=(Vector(h_)-o.location).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(o)
_G=G;exec(bol('# ---- gökyüzü','# ---- kamera ve çıktı'));G=_G
if not AKSAM: # ikindi güneşi
    cm.color_ramp.elements[1].color=(.34,.34,.34,1);cr.elements[1].position=.07;cr.elements[2].position=.17
    for e,(p,k) in zip(cr.elements,((0,(1.0,.62,.30)),(.07,(.80,.56,.42)),(.17,(.26,.36,.52)),(1,(.03,.08,.22)))):e.color=(*k,1)
    l.energy=5.2;l.color=(1,.79,.55);l.angle=.012;o.rotation_euler=(math.radians(63),0,math.radians(-34));bg.inputs[1].default_value=.55
cd=bpy.data.cameras.new('k');cd.lens=28.5;co=bpy.data.objects.new('k',cd);co.location=(17.5,-28.5,14.2);hd_=Vector((-4.6,0,14.2));co.rotation_euler=(hd_-co.location).to_track_quat('-Z','Y').to_euler();cd.shift_y=-.125;sc.collection.objects.link(co);sc.camera=co
src2=bol("sc.render.engine='CYCLES'",'bpy.ops.render.render(write_still=True)');sys.argv[1]='x';exec(src2)
R.use_persistent_data=True;R.image_settings.quality=95;sc.view_settings.exposure=.8 if AKSAM else .55;cy.max_bounces=5;cy.diffuse_bounces=2;cy.glossy_bounces=3
if 'cekirdek' in ek:R.threads_mode='FIXED';R.threads=int(ek['cekirdek'])
if 'kirp' in ek:R.use_border=True;R.use_crop_to_border=True;R.border_min_x,R.border_max_x,R.border_min_y,R.border_max_y=map(float,ek['kirp'].split(','))
if SON:R.filepath=f'{KL}/son-{ar[0]}.jpg';bpy.ops.render.render(write_still=True)
else:
    a,b,ad,kl=map(int,ar)
    for i in range(a,b):
        if (i//int(ek.get('adim',1)))%ad!=kl or i%int(ek.get('adim',1)):continue
        p=f'{KL}/{i:04d}.jpg'
        if os.path.exists(p):continue
        hepsi(i/FPS);R.filepath=p;bpy.ops.render.render(write_still=True)
