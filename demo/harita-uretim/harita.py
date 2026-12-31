"""Overture Maps parquet dosyalarından demo/harita.js üretir (pyarrow ve shapely gerekir).
Kullanım: python harita.py PARQUET_KLASORU CIKTI.js
Girdi: Overture 2026-12-16.0 sürümünün segment, building, land_use, division_area türleri (Güngören çevresi)."""
import sys,json,math,pyarrow.parquet as pq,shapely
from shapely.ops import transform,linemerge
from shapely.geometry import box
K,O=sys.argv[1:3];LON,LAT=28.88,41.02;KX=111320*math.cos(math.radians(LAT));KY=110950
oku=lambda t:pq.read_table(f'{K}/{t}.parquet').to_pylist()
m=lambda g:transform(lambda x,y,z=None:((x-LON)*KX,(LAT-y)*KY),g)
cerceve=m(box(28.850,41.0005,28.9015,41.0425));ad=lambda r:(r['names'] or {}).get('primary')
bol=[(r['subtype'],ad(r),m(shapely.from_wkb(r['geometry']))) for r in oku('division_area')]
G=max((g for t,n,g in bol if n=='Güngören'),key=lambda g:g.area);yakin=G.buffer(180)
def kod(c):
    c=[(round(x),round(y)) for x,y in c];o=[*c[0]]
    for a,b in zip(c,c[1:]):
        if a!=b:o+=[b[0]-a[0],b[1]-a[1]]
    return ' '.join(map(str,o))
def parca(g):return [p for p in getattr(g,'geoms',[g]) if not p.is_empty]
bina=[]
for r in oku('building'):
    g=m(shapely.from_wkb(r['geometry']))
    if g.area>25 and yakin.intersects(g):
        for p in parca(g):bina.append(kod(p.simplify(.9).exterior.coords[:-1]))
yesil=[]
for r in oku('land_use'):
    if r['class'] in('park','grass','garden','cemetery','pitch','playground','meadow'):
        g=m(shapely.from_wkb(r['geometry'])).intersection(cerceve)
        for p in parca(g):
            if p.geom_type=='Polygon' and p.area>150:yesil.append(kod(p.simplify(1.5).exterior.coords[:-1]))
SINIF={'motorway':0,'trunk':0,'primary':0,'secondary':1,'tertiary':1,'residential':2,'living_street':2,'unclassified':2,'unknown':2,'pedestrian':2,'service':3}
yol={}
for r in oku('segment'):
    if r['subtype']!='road' or r['class'] not in SINIF:continue
    g=m(shapely.from_wkb(r['geometry'])).intersection(cerceve)
    if not g.is_empty:yol.setdefault((SINIF[r['class']],ad(r) or ''),[]).extend(p for p in parca(g) if p.geom_type=='LineString')
yollar=[]
for (s,n),l in yol.items():
    for p in parca(linemerge(l)):yollar.append([s,n,kod(p.simplify(1.2).coords)])
mah=[[n.replace(' Mahallesi',''),kod(max(parca(g.simplify(3)),key=lambda p:p.area).exterior.coords[:-1])] for t,n,g in bol if t in('macrohood','neighborhood') and n and g.intersection(G).area>.6*g.area]
json_=dict(lon=LON,lat=LAT,kx=round(KX,2),ky=KY,c=[round(v) for v in cerceve.bounds],sinir=kod(max(parca(G.simplify(3)),key=lambda p:p.area).exterior.coords[:-1]),mah=mah,yol=yollar,yesil=yesil,bina=';'.join(bina))
open(O,'w').write('/* Harita verisi: © OpenStreetMap katkıcıları, Overture Maps Foundation (ODbL) */\nwindow.HARITA='+json.dumps(json_,ensure_ascii=False,separators=(',',':'))+';\n')
print(len(bina),'bina',len(yollar),'yol',[x[0] for x in mah])
if len(sys.argv)>3: # örnek proje noktaları
    B=[m(shapely.from_wkb(r['geometry'])) for r in oku('building')]
    for q in('Haznedar','Akıncılar','Güven','Merkez'):
        g=max((g for t,n,g in bol if n==q+' Mahallesi' and g.intersection(G).area>.6*g.area),key=lambda g:g.area);c=g.representative_point()
        b=min((b for b in B if 180<b.area<420),key=lambda b:b.distance(c)).centroid;print(q,round(LAT-b.y/KY,5),round(LON+b.x/KX,5))
