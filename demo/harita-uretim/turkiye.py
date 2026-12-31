"""Türkiye il/ilçe sınırları ve ana yollardan demo/turkiye.js ile demo/iller.js üretir.
Kullanım: python turkiye.py TR.parquet ne_10m_roads.geojson CIKTI_KLASORU
Girdi: Overture division_area (region+county, TR) ve Natural Earth 10m yolları."""
import sys,json,math,pyarrow.parquet as pq,shapely,collections
P,N,O=sys.argv[1:4];LON,LAT=28.88,41.02;KX=111320*math.cos(math.radians(LAT));KY=110950
m=lambda g:shapely.transform(g,lambda c:__import__('numpy').c_[(c[:,0]-LON)*KX,(LAT-c[:,1])*KY])
r=[x for x in pq.read_table(P).to_pylist() if x['class']=='land']
il={x['region']:x['names']['primary'].replace('â','a').replace('Elâzığ','Elazığ') for x in r if x['subtype']=='region'}
c=[x for x in r if x['subtype']=='county' and x['region'] in il];g=shapely.coverage_simplify([m(shapely.from_wkb(x['geometry'])) for x in c],600)
def kod(k):
    k=[(round(x/50),round(y/50)) for x,y in k];o=[*k[0]]
    for a,b in zip(k,k[1:]):
        if a!=b:o+=[b[0]-a[0],b[1]-a[1]]
    return ' '.join(map(str,o))
parca=lambda g:list(getattr(g,'geoms',[g]))
ilce=[];L=collections.defaultdict(set)
for x,q in zip(c,g):
    if q.is_empty:continue
    i=il[x['region']];n=x['names']['primary']
    if n==i or n==i+' Merkez':n='Merkez'
    hal=[p for p in parca(q) if p.area>4e5] or [max(parca(q),key=lambda p:p.area)]
    b=max(hal,key=lambda p:p.area).representative_point();ilce.append([i,n,round(b.x),round(b.y),[kod(p.exterior.coords[:-1]) for p in hal]]);L[i].add(n)
ulke=shapely.union_all([shapely.make_valid(q) for q in g])
illar=[]
for i in sorted(L):
    q=shapely.union_all([shapely.make_valid(a) for x,a in zip(c,g) if il[x['region']]==i]);h=sorted(parca(q),key=lambda p:-p.area);b=h[0].representative_point()
    illar.append([i,round(b.x),round(b.y),[kod(p.exterior.coords[:-1]) for p in h if p.area>2e6 and p.geom_type=='Polygon']])
yol=[[],[]]
for f in json.load(open(N))['features']:
    p=f['properties'];q=f['geometry']
    if not q:continue
    q=shapely.geometry.shape(q)
    if q.bounds[2]<25.5 or q.bounds[0]>45 or q.bounds[3]<35.7 or q.bounds[1]>42.3 or 'Ferry' in (p.get('type') or '') or p.get('featurecla')=='Ferry':continue
    q=m(q).intersection(ulke)
    for k in parca(q):
        if k.geom_type=='LineString' and k.length>300:yol[0 if p['type'] in('Major Highway','Beltway') else 1].append(kod(k.simplify(300).coords))
b=ulke.bounds
T=dict(b=50,c=[round(v) for v in b],il=illar,ilce=ilce,yol=yol)
w=lambda f,n,d:open(f'{O}/{f}','w').write(f'/* © OpenStreetMap katkıcıları, Overture Maps Foundation (ODbL); yollar: Natural Earth */\nwindow.{n}='+json.dumps(d,ensure_ascii=False,separators=(',',':'))+';\n')
A='AaBbCcÇçDdEeFfGgĞğHhIıİiJjKkLlMmNnOoÖöPpRrSsŞşTtUuÜüVvYyZz ';sira=lambda s:[A.find(h) for h in s]
w('turkiye.js','TURKIYE',T);w('iller.js','ILLER',{i:sorted(L[i],key=sira) for i in sorted(L,key=sira)})
print(len(illar),len(ilce),sum(map(len,L.values())),[len(y) for y in yol],[ (i,n) for i in('Amasya','İzmir','Afyonkarahisar') for n in sorted(L[i],key=sira)][:20]);print([k for k,v in collections.Counter((x[0],x[1]) for x in ilce).items() if v>1])
