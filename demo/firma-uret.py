"""Genel demodan firmaya özel sürüm üretir.

python3 demo/firma-uret.py firma-ozel/ADI
Girdi: ADI/firma.json ve ADI/gorsel/. Çıktı: ADI/site/ ve tek dosyalık ADI/site.html
firma-ozel/ depoya eklenmez; içinde gerçek firma bilgisi bulunur.
"""
import base64, html, json, pathlib, shutil, sys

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
for n in ('harita.js', 'turkiye.js', 'iller.js'):
    shutil.copy(demo / n, s / n)
(s / 'index.html').write_text(t.replace(iller, ayar + '\n' + iller))

g = {f'gorsel/{p.name}': 'data:image/webp;base64,' + base64.b64encode(p.read_bytes()).decode() for p in sorted((s / 'gorsel').glob('*.webp'))}
gom = f'''<script>{{const G={js(g)},c=m=>{{const s=m.getAttribute('src');if(G[s])m.src=G[s]}};
new MutationObserver(l=>l.forEach(x=>{{if(x.type==='attributes')c(x.target);x.addedNodes.forEach(n=>{{if(n.tagName==='IMG')c(n);else n.querySelectorAll?.('img').forEach(c)}})}})).observe(document,{{subtree:true,childList:true,attributes:true,attributeFilter:['src']}})}}</script>'''
ic = '\n'.join(f'<script>{(demo / n).read_text()}</script>' for n in ('harita.js', 'turkiye.js', 'iller.js'))
tek = t.replace('<title>', gom + '\n<title>', 1).replace(iller, ayar + '\n' + ic)
(k / 'site.html').write_text(tek)
print('tamam', round(len(tek) / 1e6, 1), 'MB')
