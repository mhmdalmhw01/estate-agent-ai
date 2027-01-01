"""Genel demodan firmaya özel sürüm üretir.

python3 demo/firma-uret.py firma-ozel/ADI
Girdi: ADI/firma.json ve ADI/gorsel/. Çıktı: ADI/site/ ve tek dosyalık ADI/site.html (demo),
ADI/yayin/ (gerçek sunucuya kurulacak paket)
firma-ozel/ depoya eklenmez; içinde gerçek firma bilgisi bulunur.
"""
import base64, html, json, pathlib, re, shutil, sys

demo = pathlib.Path(__file__).parent
k = pathlib.Path(sys.argv[1])
f = json.loads((k / 'firma.json').read_text())
js = lambda x: json.dumps(x, ensure_ascii=False).replace('<', '\\u003c')
t = (demo / 'index.html').read_text()
bas = '<title>Kentsel dönüşüm demosu</title>'
iller = '<script src="iller.js"></script>'
assert t.count(bas) == 1 and t.count(iller) == 1
t = t.replace(bas, f'<title>{html.escape(f["baslik"])}</title>\n<meta name="robots" content="noindex">')
ayar = f'<script>window.FIRMA={js(f)}</script>'

s = k / 'site'
shutil.rmtree(s, ignore_errors=True)
shutil.copytree(demo / 'gorsel', s / 'gorsel')
shutil.copytree(k / 'gorsel', s / 'gorsel', dirs_exist_ok=True)
for n in ('harita.js', 'turkiye.js', 'iller.js', 'zemin.js', 'gecmis.js'):
    shutil.copy(demo / n, s / n)
(s / 'index.html').write_text(t.replace(iller, ayar + '\n' + iller))

g = {f'gorsel/{p.name}': 'data:image/webp;base64,' + base64.b64encode(p.read_bytes()).decode() for p in sorted((s / 'gorsel').glob('*.webp'))}
film = {f'gorsel/{p.name}': base64.b64encode(p.read_bytes()).decode() for p in sorted((s / 'gorsel').glob('*.mp4'))}
gom = f'''<script>{{const G={js(g)},F={js(film)},c=m=>{{const s=m.getAttribute('src');if(F[s])m.src=URL.createObjectURL(new Blob([Uint8Array.from(atob(F[s]),x=>x.charCodeAt(0))],{{type:'video/mp4'}}));else if(G[s])m.src=G[s]}};
new MutationObserver(l=>l.forEach(x=>{{if(x.type==='attributes')c(x.target);x.addedNodes.forEach(n=>{{if(n.tagName==='IMG'||n.tagName==='VIDEO')c(n);else n.querySelectorAll?.('img').forEach(c)}})}})).observe(document,{{subtree:true,childList:true,attributes:true,attributeFilter:['src']}})}}</script>'''
ic = '\n'.join(f'<script>{(demo / n).read_text()}</script>' for n in ('harita.js', 'turkiye.js', 'iller.js'))
tek = t.replace('<title>', gom + '\n<title>', 1).replace(iller, ayar + '\n' + ic).replace('<script src="zemin.js"></script>', f"<script>{(demo / 'zemin.js').read_text()}</script>").replace('<script src="gecmis.js"></script>', f"<script>{(demo / 'gecmis.js').read_text()}</script>")
(k / 'site.html').write_text(tek)

# ---- gerçek site: kayıtlar sunucuda
sunucu = demo.parent / 'sunucu'
y = k / 'yayin'
shutil.rmtree(y, ignore_errors=True)
shutil.copytree(s, y / 'site')
shutil.copytree(sunucu / 'yazi', y / 'site' / 'yazi')
for n in ('sunucu.js', 'yedek.sh', 'Dockerfile', 'docker-compose.yml', 'Caddyfile', 'KURULUM.md'):
    shutil.copy(sunucu / n, y / n)
v = f['veri']
asil = [p for p in v['proje'] if not p.get('or')]
(y / 'baslangic.json').write_text(json.dumps({'firma': f['ad'], 'vit': f['vit'], 'proje': asil, 'konum': {}, 'kayit': [], 'kod': {}}, ensure_ascii=False, indent=1))
acik = {a: f[a] for a in ('ad', 'logo', 'hakGor', 'vit', 'imza') if a in f}
acik['not'] = f.get('yayinNot', '')
e = html.escape
bas = f"""<title>{e(f['ad'])}</title>
<meta name="description" content="{e(f['vit']['metin'])}">
<link rel="canonical" href="%ADRES%/">
<meta property="og:type" content="website"><meta property="og:locale" content="tr_TR"><meta property="og:url" content="%ADRES%/">
<meta property="og:title" content="{e(f['ad'])}"><meta property="og:description" content="{e(f['vit']['metin'])}"><meta property="og:image" content="%ADRES%/{e(f['vit']['gor'] or f['hakGor'])}">
<link rel="manifest" href="site.webmanifest"><link rel="icon" href="gorsel/firma-simge-192.png"><link rel="apple-touch-icon" href="gorsel/firma-simge-180.png">
<meta name="apple-mobile-web-app-title" content="{e(f['ad'])}">"""
g = (demo / 'index.html').read_text()
g, n1 = re.subn(r'<title>.*?</title>\n<meta name="claude:search"[^\n]*', lambda m: bas, g)
g, n2 = re.subn(r'<link rel="stylesheet" href="https://fonts[^\n]*', '<link rel="stylesheet" href="yazi/yazi.css">', g)
g, n3 = re.subn(r'<!-- Yayınlanan sayfa[^\n]*\n<script type="module">.*?</script>\n', '', g, flags=re.S)
assert n1 == n2 == n3 == 1
g = g.replace(iller, f'<!--VERI-->\n<script>window.SUNUCU=1;window.FIRMA={js(acik)}</script>\n{iller}')
(y / 'site' / 'index.html').write_text(g)
(y / 'site' / 'site.webmanifest').write_text(json.dumps({'name': f['ad'], 'short_name': f.get('kisa', f['ad']), 'lang': 'tr', 'start_url': '/', 'display': 'standalone', 'background_color': '#0b0a08', 'theme_color': '#0b0a08', 'icons': [{'src': f'gorsel/firma-simge-{b}.png', 'sizes': f'{b}x{b}', 'type': 'image/png'} for b in (192, 512)]}, ensure_ascii=False))
shutil.make_archive(str(k / 'yayin-paketi'), 'zip', k, 'yayin')
# ---- telefonda göstermek için önizleme: herhangi bir ücretsiz barındırmaya olduğu gibi yüklenir
o = k / 'onizleme'
shutil.rmtree(o, ignore_errors=True)
shutil.copytree(s, o)
shutil.copytree(sunucu / 'yazi', o / 'yazi')
for p in (k / 'onizleme-film').glob('*.mp4'):  # varsa küçültülmüş filmler
    shutil.copy(p, o / 'gorsel' / p.name)
g = (s / 'index.html').read_text()
g, n1 = re.subn(r'<meta name="claude:search"[^\n]*', lambda m: f'<meta name="description" content="{e(f["vit"]["metin"])}">\n<meta property="og:title" content="{e(f["ad"])}"><meta property="og:description" content="Web sitesi taslağı">\n<link rel="icon" href="gorsel/firma-simge-192.png"><link rel="apple-touch-icon" href="gorsel/firma-simge-180.png">', g)
g, n2 = re.subn(r'<link rel="stylesheet" href="https://fonts[^\n]*', '<link rel="stylesheet" href="yazi/yazi.css">', g)
g, n3 = re.subn(r'<!-- Yayınlanan sayfa[^\n]*\n<script type="module">.*?</script>\n', '', g, flags=re.S)
g, n4 = re.subn(r"\n const ind=!SRV&&await window\.claude[^\n]*", '', g)
assert n1 == n2 == n3 == n4 == 1
(o / 'gorsel' / 'firma-simge-512.png').unlink(missing_ok=True)  # yalnızca yayın sürümü kullanır
(o / 'index.html').write_text(g)
shutil.make_archive(str(k / 'onizleme'), 'zip', o)
print('tamam', round(len(tek) / 1e6, 1), 'MB')
