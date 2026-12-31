"""Demo görsellerini üretir (Blender'ın bpy paketi gerekir).
Kullanım: python bina.py CIKTI.jpg asama=12 kamera=ana stil=cinar isik=aksam en=1600 boy=1000 ornek=64"""
import bpy, sys, math, random
from mathutils import Vector
A=dict(asama='12',kamera='ana',stil='cinar',isik='aksam',en='1600',boy='1000',ornek='64')
A.update(a.split('=') for a in sys.argv[2:]); B=int(A['asama']); AK=A['isik']=='aksam'
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene

# ---- malzemeler
def mat(n,renk,ruh=.6,metal=0,isi=0,gurultu=0,olcek=4,kabart=0,ruhg=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;p=t.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value=(*renk,1);p.inputs['Roughness'].default_value=ruh;p.inputs['Metallic'].default_value=metal
    if isi:p.inputs['Emission Color'].default_value=(*renk,1);p.inputs['Emission Strength'].default_value=isi
    if gurultu or kabart or ruhg:
        c=t.nodes.new('ShaderNodeTexCoord');k=t.nodes.new('ShaderNodeTexNoise');k.inputs['Scale'].default_value=olcek;k.inputs['Detail'].default_value=8
        t.links.new(c.outputs['Object'],k.inputs['Vector'])
        if gurultu:
            r=t.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.3;r.color_ramp.elements[1].position=.72
            r.color_ramp.elements[0].color=(*[x*(1-gurultu) for x in renk],1);r.color_ramp.elements[1].color=(*[min(1,x*(1+gurultu)) for x in renk],1)
            t.links.new(k.outputs[0],r.inputs['Fac']);t.links.new(r.outputs[0],p.inputs['Base Color'])
        if ruhg:
            r=t.nodes.new('ShaderNodeMapRange');r.inputs['From Min'].default_value=.35;r.inputs['From Max'].default_value=.65
            r.inputs['To Min'].default_value=ruh-ruhg;r.inputs['To Max'].default_value=ruh+ruhg
            k2=t.nodes.new('ShaderNodeTexNoise');k2.inputs['Scale'].default_value=.35;t.links.new(c.outputs['Object'],k2.inputs['Vector'])
            t.links.new(k2.outputs[0],r.inputs['Value']);t.links.new(r.outputs[0],p.inputs['Roughness'])
        if kabart:
            b=t.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=kabart;b.inputs['Distance'].default_value=.02
            t.links.new(k.outputs[0],b.inputs['Height']);t.links.new(b.outputs[0],p.inputs['Normal'])
    return m
STIL={'cinar':((.045,.047,.052),(.62,.57,.49),(.30,.155,.075)),'defne':((.60,.56,.49),(.07,.065,.06),(.24,.13,.07)),
      'mercan':((.16,.165,.17),(.70,.68,.64),(.36,.14,.075)),'yonca':((.30,.26,.21),(.72,.70,.65),(.05,.05,.055)),
      'kose':((.60,.59,.56),(.045,.05,.06),(.40,.135,.04))}[A['stil']]
M=dict(duvar=mat('duvar',STIL[0],.55,gurultu=.12,olcek=2,kabart=.05),bant=mat('bant',STIL[1],.5,gurultu=.06,olcek=3),ahsap=mat('ahsap',STIL[2],.5,gurultu=.3,olcek=6),
 cer=mat('cer',(.015,.015,.017),.35,.6),beton=mat('beton',(.36,.35,.33),.85,gurultu=.22,olcek=1.6,kabart=.25),tugla=mat('tugla',(.42,.15,.075),.9,gurultu=.3,olcek=9,kabart=.4),
 ic=mat('ic',(.68,.62,.54),.9),parke=mat('parke',(.28,.15,.08),.4),perde=mat('perde',(.75,.70,.62),.95),mob=mat('mob',(.12,.09,.07),.7),
 lamba=mat('lamba',(1,.66,.36),1,isi=34 if AK else 5),los=mat('los',(1,.62,.32),1,isi=1.1 if AK else .5),led=mat('led',(1,.64,.32),1,isi=9 if AK else .6),beyaz=mat('beyaz',(1,.86,.68),1,isi=30),
 asfalt=mat('asfalt',(.035,.036,.04),.34 if AK else .75,gurultu=.3,olcek=60,kabart=.12,ruhg=.2),kaldirim=mat('kaldirim',(.24,.23,.22),.7,gurultu=.2,olcek=3,kabart=.1),cizgi=mat('cizgi',(.6,.6,.58),.6),
 demir=mat('demir',(.17,.075,.035),.7,.5),kalip=mat('kalip',(.42,.26,.12),.7,gurultu=.25,olcek=5),celik=mat('celik',(.35,.36,.37),.4,.8),vinc=mat('vinc',(.62,.33,.03),.5),
 pano=mat('pano',(.05,.055,.065),.5),toprak=mat('toprak',(.13,.085,.05),.95,gurultu=.4,olcek=1.2,kabart=.7),yaprak=mat('yaprak',(.045,.085,.025),.7,gurultu=.4,olcek=2),govde=mat('govde',(.08,.055,.04),.9),
 e1=mat('e1',(.44,.35,.24),.9,gurultu=.06,olcek=1.4,kabart=.08),e2=mat('e2',(.36,.36,.31),.9,gurultu=.06,olcek=1.4,kabart=.08),e3=mat('e3',(.46,.28,.21),.9,gurultu=.06,olcek=1.4,kabart=.08),kiremit=mat('kiremit',(.27,.09,.045),.85,gurultu=.3,olcek=8),
 fark=mat('fark',(1,.8,.5),1,isi=7),stop=mat('stop',(1,.05,.015),1,isi=6))
def cam(n,koyu):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');x=t.nodes.new('ShaderNodeMixShader')
    w=t.nodes.new('ShaderNodeLayerWeight');w.inputs[0].default_value=.5;e=t.nodes.new('ShaderNodeMath');e.operation='POWER';e.inputs[1].default_value=3.2;t.links.new(w.outputs['Facing'],e.inputs[0])
    f=t.nodes.new('ShaderNodeMapRange');f.inputs['To Min'].default_value=.07;f.inputs['To Max'].default_value=.85;t.links.new(e.outputs[0],f.inputs['Value']);s=t.nodes.new('ShaderNodeBsdfTransparent');s.inputs[0].default_value=(*koyu,1);g=t.nodes.new('ShaderNodeBsdfGlossy');g.inputs['Roughness'].default_value=.01
    t.links.new(f.outputs[0],x.inputs[0]);t.links.new(s.outputs[0],x.inputs[1]);t.links.new(g.outputs[0],x.inputs[2]);t.links.new(x.outputs[0],o.inputs[0]);return m
def tul():
    m=bpy.data.materials.new('perde');m.use_nodes=True;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');x=t.nodes.new('ShaderNodeMixShader');x.inputs[0].default_value=.6
    a=t.nodes.new('ShaderNodeBsdfDiffuse');b=t.nodes.new('ShaderNodeBsdfTranslucent');a.inputs[0].default_value=b.inputs[0].default_value=(.8,.72,.6,1)
    t.links.new(a.outputs[0],x.inputs[1]);t.links.new(b.outputs[0],x.inputs[2]);t.links.new(x.outputs[0],o.inputs[0]);return m
M['perde']=tul();M['cam']=cam('cam',(.86,.88,.87));M['korkuluk']=cam('korkuluk',(.72,.78,.78))

# ---- geometri: malzeme başına tek ağ
Z={}
def kutu(m,x0,x1,y0,y1,z0,z1):
    v,f=Z.setdefault(m,([],[]));n=len(v);x0,x1=sorted((x0,x1));y0,y1=sorted((y0,y1));z0,z1=sorted((z0,z1))
    v+=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
    f+=[tuple(n+i for i in q) for q in((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))]
def cubuk(m,a,b,r):
    a,b=Vector(a),Vector(b);d=(b-a).normalized();u=d.orthogonal().normalized()*r;w=d.cross(u);v,f=Z.setdefault(m,([],[]));n=len(v)
    for p in(a,b):v+=[tuple(p+u),tuple(p+w),tuple(p-u),tuple(p-w)]
    f+=[(n+i,n+(i+1)%4,n+4+(i+1)%4,n+4+i) for i in range(4)]
W,D,H0,H=15.,13.,4.2,3.15
YON=[lambda u,v:(u-W/2,-v),lambda u,v:(W/2+v,u)]
def yk(y,m,u0,u1,v0,v1,z0,z1):
    a=YON[y](u0,v0);b=YON[y](u1,v1);kutu(m,a[0],b[0],a[1],b[1],z0,z1)
kz=lambda k:0 if k==0 else H0+(k-1)*H
BOL=[[(0,3.3,'p'),(3.3,7.5,'b'),(7.5,11.7,'b'),(11.7,15,'p')],[(0,4.1,'p'),(4.1,8.9,'b'),(8.9,13,'p')]]

kat=max(0,min(6,B-2)); bitmis=B>=10; isikli=B>=12
if B<=1:
    kutu('toprak',-W/2,W/2,0,D,-.6,-.25)
    for _ in range(260):
        x,y,s=random.uniform(-7,7),random.uniform(.5,12),random.uniform(.12,.75);z=-.3+1.5*max(0,1-math.hypot(x+1,y-7)/6.5)*random.random()
        kutu(random.choice(['beton','tugla','beton','toprak']),x,x+s,y,y+s*random.uniform(.4,1.2),z,z+s*.5)
if B>=2: kutu('beton',-W/2-.1,W/2+.1,-.1,D,-.4,.05)
def kolon(k,mt='beton'):
    z=kz(k);h=H0 if k==0 else H
    for x in(-7.25,-4.2,0,4.2,6.85):
        for y in(.05,4.2,8.6,12.4):kutu(mt,x,x+.4,y,y+.45,z,z+h)
for k in range(kat):
    z=kz(k);h=H0 if k==0 else H;t=z+h
    kutu('beton',-W/2,W/2,0,D,t-.28,t)
    kolon(k)
    if not bitmis:
        for y in(0,1):
            for u0,u1,tip in BOL[y]:
                if tip=='b':yk(y,'beton',u0+.1,u1-.1,0,1.35,t-.24,t)
        kutu('beton',-1.6,1.8,6.2,6.45,z,t);kutu('beton',-1.6,-1.35,6.2,10,z,t)
    if B>=9 and not bitmis:
        for y in(0,1):
            for u0,u1,tip in BOL[y]:
                a,b=(.75,.75) if tip=='p' else(.55,.55)
                yk(y,'tugla',u0+.2,u0+a,-.3,-.1,z,t-.28);yk(y,'tugla',u1-b,u1-.2,-.3,-.1,z,t-.28);yk(y,'tugla',u0+a,u1-b,-.3,-.1,t-.62,t-.28)
                if tip=='p' and k:yk(y,'tugla',u0+a,u1-b,-.3,-.1,z,z+.85)
        kutu('tugla',-W/2,W/2,5.4,5.6,z,t)
if 3<=B<=8: # son katta kalıp, dikme, filiz demir
    k=kat-1;z=kz(k);t=kz(k+1)
    for x in range(-14,15):
        for y in(.9,2.4,3.9):cubuk('celik',(x*.5,y,z),(x*.5,y,t-.28),.03)
    kutu('kalip',-W/2-.25,W/2+.25,-.25,D,t-.36,t-.29)
    kutu('kalip',-W/2-.12,W/2+.12,-.14,-.09,t-.3,t+.12);kutu('kalip',W/2+.09,W/2+.14,-.1,D,t-.3,t+.12)
if 2<=B<=8:
    t=kz(kat) if kat else .05
    for x in(-7.25,-4.2,0,4.2,6.85):
        for y in(.05,4.2,8.6,12.4):
            for i in(.05,.2,.35):
                for j in(.05,.4):cubuk('demir',(x+i,y+j,t),(x+i+random.uniform(-.03,.03),y+j,t+1.25),.016)
            for q in(.25,.5,.75):kutu('demir',x+.03,x+.37,y+.03,y+.05,t+q,t+q+.015)
    if kat:
        for y in(0,1):
            L=W if y==0 else D
            for i in range(int(L/1.5)+1):p=YON[y](i*1.5,.1);cubuk('celik',(*p,t),(*p,t+1.1),.022)
            for q in(.55,1.08):a=YON[y](0,.1);b=YON[y](L,.1);cubuk('vinc',(*a,t+q),(*b,t+q),.02)
if B in(9,10,11): # iskele
    ust=kz(6)+1.2
    for y in(0,1):
        L=W if y==0 else D
        for i in range(int(L/2.1)+1):
            for v in(1.55,2.4):p=YON[y](min(i*2.1,L),v);cubuk('celik',(*p,0),(*p,ust),.027)
        for q in range(1,12):
            z=q*2.05
            if z>ust:break
            for v in(1.55,2.4):cubuk('celik',(*YON[y](0,v),z),(*YON[y](L,v),z),.02)
            cubuk('celik',(*YON[y](0,2.4),z+1),(*YON[y](L,2.4),z+1),.018)
            if B<11 or q<4:yk(y,'kalip',0,L,1.6,2.35,z-.04,z)
            for i in range(0,int(L/2.1),2):cubuk('celik',(*YON[y](i*2.1,2.42),z-2.05),(*YON[y](i*2.1+2.1,2.42),z),.016)

def oda(y,u0,u1,z,t,lit):
    if y==1 and u0==0:return
    derin=4;kose=y==0 and u1==W;u0=max(u0,.3);u1=min(u1,(W if y==0 else D)-.3)
    yk(y,'ic',u0,u1,-derin-.1,-derin,z,t);yk(y,'parke',u0,u1,-derin,-.25,z,z+.02);yk(y,'ic',u0,u1,-derin,-.25,t-.31,t-.29)
    yk(y,'ic',u0-.05,u0+.05,-derin,-.25,z,t);kose or yk(y,'ic',u1-.05,u1+.05,-derin,-.25,z,t)
    c=(u0+u1)/2
    if lit:yk(y,lit,c-.5,c+.5,-2.6,-1.8,t-.62,t-.58)
    yk(y,'mob',c-1,c+.9,-derin+.05,-derin+.75,z,z+random.uniform(.7,1.9))
    if random.random()<.7:yk(y,'bant',c-.6,c+.7,-derin+.01,-derin+.04,z+1.3,z+2.1)
def perde(y,u0,u1,z0,z1):
    v,f=Z.setdefault('perde',([],[]));n=len(v);N=max(8,int((u1-u0)*26))
    for i in range(N+1):
        u=u0+(u1-u0)*i/N;p=YON[y](u,-.55+.05*math.sin(i*1.25));v+=[(*p,z0),(*p,z1)]
    f+=[(n+2*i,n+2*i+2,n+2*i+3,n+2*i+1) for i in range(N)]
def dograma(y,a,b,z0,z1,bol,v=-.12):
    yk(y,'cam',a,b,v-.012,v+.012,z0,z1)
    for u in[a+(b-a)*i/bol for i in range(bol+1)]:yk(y,'cer',u-.035,u+.035,v-.06,v+.06,z0,z1)
    for z in(z0,z1):yk(y,'cer',a,b,v-.06,v+.06,z-.035,z+.035)
if bitmis:
    for k in range(6):
        z=kz(k);h=H0 if k==0 else H;t=z+h
        for y in(0,1):
            L=W if y==0 else D
            if k==0:
                yk(y,'bant',0,L,-.05,.28,t-.75,t+.1)
                if isikli:yk(y,'led',.1,L-.1,.02,.06,t-.80,t-.76)
                for u0,u1,_ in BOL[y]:
                    yk(y,'ahsap' if u0 else 'duvar',u0,u0+.45,-.25,.16,0,t-.75);dograma(y,u0+.45,u1-.02,.12,t-.8,3);oda(y,u0,u1,0,t,'lamba' if isikli else None)
                yk(y,'duvar',L-.4,L,-.25,.16,0,t-.75)
                continue
            for j,(u0,u1,tip) in enumerate(BOL[y]):
                lit=None
                if isikli:lit=random.choices(['lamba','los',None],[5,3,2 if AK else 5])[0]
                oda(y,u0,u1,z,t,lit)
                if tip=='p':
                    a,b=u0+.62,u1-.62;yk(y,'duvar',u0,a,-.25,0,z,t);yk(y,'duvar',b,u1,-.25,0,z,t);yk(y,'duvar',a,b,-.25,0,z,z+.4);yk(y,'duvar',a,b,-.25,0,t-.5,t)
                    dograma(y,a,b,z+.4,t-.5,2)
                    yk(y,'ahsap',b+.06,u1-.12,0,.05,z+.12,t-.02)
                    for q in range(7):yk(y,'ahsap',b+.07+q*.065,b+.1+q*.065,.05,.11,z+.12,t-.02)
                    w=random.uniform(.25,.95)
                    if B>=11:perde(y,a,a+(b-a)*w*.5,z+.05,t-.35);perde(y,b-(b-a)*w*.4,b,z+.05,t-.35)
                else:
                    a,b=u0+.3,u1-.3;yk(y,'duvar',u0,a,-.25,0,z,t);yk(y,'duvar',b,u1,-.25,0,z,t);yk(y,'duvar',a,b,-.25,0,t-.42,t);dograma(y,a,b,z+.06,t-.42,3)
                    yk(y,'bant',u0+.08,u1-.08,0,1.4,z-.26,z+.04);yk(y,'ahsap',u0+.12,u1-.12,.05,1.35,z-.28,z-.262)
                    if isikli:yk(y,'led',u0+.2,u1-.2,1.41,1.425,z-.21,z-.185);yk(y,'beyaz',(u0+u1)/2-.06,(u0+u1)/2+.06,.6,.72,t-.29,t-.283)
                    yk(y,'korkuluk',u0+.12,u1-.12,1.34,1.36,z+.04,z+1.08);yk(y,'cer',u0+.1,u1-.1,1.32,1.38,z+1.06,z+1.1)
                    for q in(u0+.12,u1-.12):yk(y,'korkuluk',q-.01,q+.01,0,1.34,z+.04,z+1.08)
                    if B>=11:perde(y,a,a+random.uniform(.4,1.3),z+.05,t-.35);perde(y,b-random.uniform(.4,1.2),b,z+.05,t-.35)
                    if B==12 and random.random()<.7:
                        c=random.uniform(u0+.6,u1-1);yk(y,'mob',c,c+.5,.5,.95,z+.04,z+.5)
            yk(y,'bant',0,L,0,.09,t-.16,t+.06)
    t=kz(6)
    kutu('bant',-W/2-.1,W/2+.25,-.25,.12,t,t+.95);kutu('bant',W/2-.1,W/2+.25,-.25,D,t,t+.95);kutu('duvar',-W/2,W/2-3.2,3.4,D,t,t+2.9)
    kutu('cam',-W/2+.6,W/2-4,3.33,3.36,t+.3,t+2.5);kutu('cer',-W/2-.2,W/2-2.9,3,D,t+2.9,t+3.08)
    if isikli:kutu('led',-W/2+.6,W/2-4,3.1,3.14,t+2.84,t+2.88);kutu('los',-W/2+.8,W/2-4.2,4.6,5.2,t+2.6,t+2.65)

# ---- çevre
def komsu(x0,x1,y0,y1,n,m,yan=False):
    h=3+n*2.9;kutu(m,x0,x1,y0,y1,0,h);kutu('e2',x0-.2,x1+.2,y0-.2,y1,h,h+.35)
    q=int((x1-x0)/2.6)
    for k in range(n+1):
        z=.4 if k==0 else 3+(k-1)*2.9+.85
        for i in range(q):
            c=x0+(i+.5)*(x1-x0)/q;hh=2.2 if k==0 else 1.55
            r=random.random();ic='los' if (r<.36 and AK) else 'mob'
            kutu('cer',c-.75,c+.75,y0-.03,y0+.02,z,z+hh);kutu('perde' if r>.6 else ic,c-.68,c+.68,y0-.05,y0-.03,z+.06,z+hh-.06);kutu('cam',c-.68,c+.68,y0-.075,y0-.07,z+.06,z+hh-.06);kutu('cer',c-.025,c+.025,y0-.09,y0-.05,z,z+hh);kutu('bant',c-.85,c+.85,y0-.22,y0,z-.1,z-.02)
            if k and i%2==0:kutu('beton',c-1.2,c+1.2,y0-1.05,y0,z-1,z-.85);[cubuk('cer',(c-1.2+s*.2,y0-1.02,z-.85),(c-1.2+s*.2,y0-1.02,z+.1),.012) for s in range(13)];cubuk('cer',(c-1.2,y0-1.02,z+.1),(c+1.2,y0-1.02,z+.1),.025)
        if yan:
            for i in range(4):
                c=y0+(i+.5)*(y1-y0)/4;kutu('cer',x1-.02,x1+.03,c-.7,c+.7,z,z+1.5);kutu('los' if random.random()<.4 and AK else 'mob',x1+.03,x1+.05,c-.62,c+.62,z+.07,z+1.43)
x=-W/2-.05
for w,n,m in((11,4,'e1'),(12,5,'e3'),(10,3,'e2'),(13,5,'e1'),(12,4,'e3'),(14,5,'e2')):komsu(x-w,x,0.2,12,n,m);x-=w
x=W/2+9.5
for w,n,m in((12,5,'e2'),(12,4,'e1'),(13,5,'e3'),(12,4,'e2')):komsu(x,x+w,.2,13,n,m);x+=w
y=D+.6
for d,n,m in((12,4,'e3'),(13,5,'e1'),(12,4,'e2')):
    kutu(m,-6,W/2-.2,y,y+d,0,3+n*2.9)
    for k in range(n+1):
        for i in range(4):
            c=y+(i+.5)*d/4;z=1+k*2.9;kutu('cer',W/2-.22,W/2-.16,c-.7,c+.7,z,z+1.5);kutu('los' if random.random()<.4 and AK else 'mob',W/2-.16,W/2-.13,c-.6,c+.6,z+.08,z+1.4)
    y+=d
for i in range(70):
    a=random.uniform(-150,150);b=random.uniform(55,150);h=random.uniform(12,34);kutu(random.choice(['e1','e2','e3']),a,a+random.uniform(9,18),b,b+12,0,h)
    if AK:
        for _ in range(9):q=random.uniform(0,9);z=random.uniform(2,h-1);kutu('los',a+q,a+q+1,b-.1,b,z,z+1.3)
kutu('asfalt',-160,160,-70,-4.2,-.2,-.14);kutu('asfalt',W/2+2.6,W/2+7.4,-5,80,-.2,-.139)
kutu('kaldirim',-160,W/2+2.6,-4.2,.3,-.3,0);kutu('kaldirim',W/2,W/2+2.6,.2,80,-.3,0);kutu('kaldirim',W/2+7.4,160,-4.2,80,-.3,0)
kutu('beton',-160,W/2+2.75,-4.35,-4.2,-.3,.015);kutu('beton',W/2+7.25,160,-4.35,-4.2,-.3,.015)
for i in range(-30,30):kutu('cizgi',i*5,i*5+2.4,-10.1,-9.97,-.139,-.136)
for i in range(7):kutu('cizgi',W/2+2.9+i*.65,W/2+3.25+i*.65,-7.4,-4.8,-.138,-.135)
def lamba(x,y):
    cubuk('cer',(x,y,0),(x,y,6.2),.06);cubuk('cer',(x,y,6.2),(x,y-1.5,6.5),.04);kutu('cer',x-.14,x+.14,y-1.9,y-1.2,6.45,6.56)
    if AK:
        kutu('beyaz',x-.1,x+.1,y-1.8,y-1.3,6.43,6.45);l=bpy.data.lights.new('s','SPOT');l.energy=900;l.color=(1,.67,.38);l.spot_size=2.2;l.spot_blend=.8;l.shadow_soft_size=.2;o=bpy.data.objects.new('s',l);o.location=(x,y-1.55,6.35);sc.collection.objects.link(o)
for x in(-34,-20,12.6+W/2-7.5+2,30):lamba(x,-3.7)
def agac(x,y,h=5.2,n=5200):
    cubuk('govde',(x,y,0),(x+.1,y,h*.55),.09);v,f=Z.setdefault('yaprak',([],[]))
    dal=[(x+random.gauss(0,.75),y+random.gauss(0,.7),h*.72+random.gauss(0,.75),random.uniform(.55,1)) for _ in range(13)]
    for d in dal:cubuk('govde',(x+.1,y,h*.5),d[:3],.03)
    for _ in range(n):
        d=random.choice(dal);q=Vector((random.gauss(0,1),random.gauss(0,1),random.gauss(0,1))).normalized()*d[3]*random.uniform(.55,1);p=Vector(d[:3])+q
        a=Vector((random.gauss(0,1),random.gauss(0,1),random.gauss(0,1))).normalized()*.085;b=a.orthogonal().normalized()*.05;k=len(v);v+=[tuple(p-a),tuple(p+b),tuple(p+a),tuple(p-b)];f.append((k,k+1,k+2,k+3))
for x in((-15,-27) if B<12 else(-4.6,3.4,-15,-27)):agac(x,-3.1,random.uniform(4.6,5.6))
agac(W/2+9.2,-2.6,5.5)
if B<12: # şantiye perdesi ve vinç
    for y,(a,b) in enumerate(((-.3,W+2.3),(-2.5,D))):
        n=int((b-a)/2)
        for i in range(n):
            u=a+i*(b-a)/n;yk(y,'pano',u+.02,u+(b-a)/n-.02,2.5 if y==0 else 2.35,2.56 if y==0 else 2.41,0,2.3);yk(y,'vinc',u+.02,u+(b-a)/n-.02,2.565 if y==0 else 2.415,2.575 if y==0 else 2.42,2.12,2.2)
    X,Y,T=-3.2,9.6 if B<3 else 14.8,31.
    if B<10:
        for dx in(0,1.4):
            for dy in(0,1.4):cubuk('vinc',(X+dx,Y+dy,0),(X+dx,Y+dy,T),.075)
        for i in range(int(T/1.4)):
            z=i*1.4
            for a,b in(((0,0),(1.4,0)),((1.4,0),(1.4,1.4)),((0,0),(0,1.4))):cubuk('vinc',(X+a[0],Y+a[1],z),(X+b[0],Y+b[1],z+1.4),.035);cubuk('vinc',(X+a[0],Y+a[1],z),(X+b[0],Y+b[1],z),.03)
        dv=Vector((-.93,-.37,0));o=Vector((X+.7,Y+.7,T+.6));yv=Vector((.37,-.93,0))*.6
        for s in(-1,1):cubuk('vinc',o-dv*11+yv*s,o+dv*30+yv*s,.055)
        cubuk('vinc',o+Vector((0,0,1.2)),o+dv*30+Vector((0,0,1.0)),.055)
        for i in range(-7,20):
            p=o+dv*i*1.5;q=p+dv*.75+Vector((0,0,1.15));[cubuk('vinc',p+yv*s,q,.028) for s in(-1,1)];[cubuk('vinc',q,p+dv*1.5+yv*s,.028) for s in(-1,1)]
        tp=o+Vector((0,0,6));cubuk('vinc',o,tp,.12);cubuk('celik',tp,o+dv*22+Vector((0,0,1)),.03);cubuk('celik',tp,o-dv*10,.03);p=o-dv*9.5;kutu('beton',p.x-1,p.x+1,p.y-.6,p.y+.6,p.z-2.2,p.z)
        kutu('pano',o.x-.9,o.x+.9,o.y-2,o.y-.8,T-1.8,T+.4);h=o+dv*15;cubuk('cer',h,h-Vector((0,0,7)),.02);kutu('kalip',h.x-1.2,h.x+1.2,h.y-.3,h.y+.3,h.z-7.5,h.z-7)
    if AK:
        for k in(range(kat) if kat else[0]):
            for q in((-3.4,3),(3.2,3.4)):
                l=bpy.data.lights.new('i','POINT');l.energy=95 if k==kat-1 else 55;l.color=(1,.72,.42);l.shadow_soft_size=.12;o=bpy.data.objects.new('i',l);o.location=(q[0],q[1],kz(k)+(H0 if k==0 else H)-.7);sc.collection.objects.link(o)
        l=bpy.data.lights.new('p','SPOT');l.energy=2600;l.color=(1,.82,.6);l.spot_size=1.5;l.shadow_soft_size=.3;o=bpy.data.objects.new('p',l);o.location=(-9,-3,9);o.rotation_euler=(Vector((2,5,kz(kat)))-o.location).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(o)
if AK: # uzun pozlama ışık izleri
    for m,yy,zz in(('stop',-7.3,.62),('stop',-7.95,.6),('stop',-7.5,.95),('fark',-12.4,.62),('fark',-13.1,.6)):
        P=[(x,yy+.25*math.sin(x*.045+zz*9),zz+.03*math.sin(x*.2)) for x in range(-150,151,4)]
        for a,b in zip(P,P[1:]):cubuk(m,a,b,.012)

for m,(v,f) in Z.items():
    me=bpy.data.meshes.new(m);me.from_pydata(v,[],f);me.materials.append(M[m]);o=bpy.data.objects.new(m,me);sc.collection.objects.link(o)
    if m in('duvar','bant','beton','ahsap','kaldirim'):
        b=o.modifiers.new('b','BEVEL');b.width=.012;b.segments=2;b.limit_method='ANGLE'

# ---- gökyüzü
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;t=w.node_tree;bg=t.nodes['Background'];c=t.nodes.new('ShaderNodeTexCoord');s=t.nodes.new('ShaderNodeSeparateXYZ');r=t.nodes.new('ShaderNodeValToRGB')
n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=2.2;n.inputs['Detail'].default_value=9;mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1,1,5);t.links.new(c.outputs['Generated'],mp.inputs[0]);t.links.new(mp.outputs[0],n.inputs['Vector'])
t.links.new(c.outputs['Generated'],s.inputs[0]);t.links.new(s.outputs['Z'],r.inputs[0]);cr=r.color_ramp
G=[(0,(.62,.25,.10)),(.09,(.44,.21,.17)),(.22,(.13,.12,.21)),(.5,(.028,.045,.12)),(1,(.010,.018,.06))] if AK else [(0,(.72,.78,.84)),(.2,(.42,.60,.82)),(.6,(.16,.34,.66)),(1,(.09,.22,.52))]
cr.elements[0].color=(*G[0][1],1);cr.elements[1].color=(*G[-1][1],1)
for p,k in G[1:-1]:cr.elements.new(p).color=(*k,1)
cm=t.nodes.new('ShaderNodeValToRGB');cm.color_ramp.elements[0].position=.5;cm.color_ramp.elements[1].position=.78;cm.color_ramp.elements[0].color=(0,0,0,1);k=.55 if AK else .75;cm.color_ramp.elements[1].color=(k,k,k,1);t.links.new(n.outputs[0],cm.inputs[0])
mx=t.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.inputs[7].default_value=(.30,.15,.13,1) if AK else (.95,.95,.95,1);t.links.new(cm.outputs[0],mx.inputs[0]);t.links.new(r.outputs[0],mx.inputs[6]);t.links.new(mx.outputs[2],bg.inputs[0]);bg.inputs[1].default_value=.8 if AK else .75
l=bpy.data.lights.new('g','SUN');l.energy=.16 if AK else 3.6;l.angle=.25 if AK else .009;l.color=(1,.55,.32) if AK else (1,.93,.82);o=bpy.data.objects.new('g',l);o.rotation_euler=(math.radians(66 if AK else 48),0,math.radians(-58 if AK else 38));sc.collection.objects.link(o)

# ---- kamera ve çıktı
KAM={'ana':((17.5,-27,1.75),(-4.2,0),24,.235),'kose':((17.5,-23,1.7),(.8,3),24,.285),'cephe':((3,-26,1.7),(-.6,0),26,.23),
     'yakin':((14,-15,kz(max(kat,1))+3.4),(-.5,3),30,-.1),'icten':((5.6,1.6,kz(max(kat,1)-1)+1.6),(-6,3.4),20,0)}[A['kamera']]
cd=bpy.data.cameras.new('k');cd.lens=KAM[2];cd.shift_y=KAM[3];co=bpy.data.objects.new('k',cd);co.location=KAM[0]
d=Vector((KAM[1][0],KAM[1][1],KAM[0][2]-(1.5 if A['kamera']=='yakin' else 0)))-Vector(KAM[0]);co.rotation_euler=d.to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(co);sc.camera=co
sc.render.engine='CYCLES';cy=sc.cycles;cy.device='CPU';cy.samples=int(A['ornek']);cy.use_adaptive_sampling=True;cy.adaptive_threshold=.03;cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.max_bounces=7;cy.transparent_max_bounces=14;cy.sample_clamp_indirect=4;cy.caustics_reflective=False;cy.caustics_refractive=False
R=sc.render;R.resolution_x=int(A['en']);R.resolution_y=int(A['boy']);R.image_settings.file_format='JPEG';R.image_settings.quality=90;R.filepath=sys.argv[1]
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.9 if AK else .1
bpy.ops.render.render(write_still=True)
