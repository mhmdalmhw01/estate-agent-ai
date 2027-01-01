'use strict';
/* node sunucu/guvenlik-test.js firma-ozel/ADI/yayin   Paketi geçici klasörde açıp saldırgan gibi dener */
const { spawn } = require('child_process'), fs = require('fs'), os = require('os'), path = require('path'), net = require('net');
const P = path.resolve(process.argv[2]), VERI = fs.mkdtempSync(path.join(os.tmpdir(), 'site-')), PORT = 5000 + Math.floor(Math.random() * 900), U = `http://127.0.0.1:${PORT}`, DOSYA = path.join(VERI, 'site.json');
let n = 0, kotu = 0, s; const ok = (ad, v, x = '') => { n++; if (!v) kotu++; console.log(v ? 'GEÇTİ' : 'KALDI', ad, v ? '' : x); };
const env = { ...process.env, PORT, VERI, YONETICI_SIFRE: 'deneme-sifresi', VEKIL: '1', DURUM: VERI };
const ac = async () => { s = spawn('node', [path.join(P, 'sunucu.js')], { env, stdio: ['ignore', 'ignore', 'ignore'] }); for (let i = 0; i < 60; i++) { try { if ((await fetch(U + '/saglik')).ok) return; } catch { } await new Promise(r => setTimeout(r, 100)); } throw new Error('açılmadı'); };
const kapat = () => new Promise(r => { s.once('exit', r); s.kill('SIGTERM'); });
const is = ip => { const c = {}; return { c, bas: () => ({ 'x-istek': '1', 'x-forwarded-for': ip, cookie: Object.entries(c).map(x => x.join('=')).join('; ') }),
  async g(yol, veri, y = 'POST', ek = {}) { const r = await fetch(U + '/api/' + yol, { method: veri === undefined ? 'GET' : y, headers: { ...this.bas(), ...ek }, body: veri === undefined ? undefined : Buffer.isBuffer(veri) ? veri : JSON.stringify(veri) }); for (const x of r.headers.getSetCookie()) { const [a, b] = x.split(';')[0].split('='); b ? c[a] = b : delete c[a]; } return { d: r.status, j: await r.json().catch(() => ({})) }; },
  al(yol) { return fetch(U + '/' + yol, { headers: this.bas() }); } }; };
const ham = metin => new Promise(r => { let y = ''; const k = net.connect(PORT, '127.0.0.1', () => k.end(metin)); k.on('data', d => y += d); k.on('close', () => r(y)); k.on('error', () => r(y)); });
(async () => {
  await ac(); const y = is('1.1.1.1'); await y.g('giris', { sifre: 'deneme-sifresi' });
  let r = await y.g('panel'), d = r.j.icerik, sr = r.j.surum; const id = d.proje[0].id; d.proje[0].daire = 6;
  const jpg = b => Buffer.concat([Buffer.from([0xff, 0xd8, 0xff, 0xe0]), Buffer.alloc(300, b)]), f1 = (await y.g('gorsel', jpg(1))).j.url, f2 = (await y.g('gorsel', jpg(2))).j.url, f3 = (await y.g('gorsel', jpg(3))).j.url;
  d.proje.push({ ...d.proje[0], id: 'ikinci', ad: 'İkinci' }); d.proje[0].gal = [f1]; d.kayit = [{ p: id, t: 'bugün', a: 6, n: 'not', f: f2 }];
  d.kod = { [id]: { 1: '11112222', 2: '33334444' }, ikinci: { 1: '55556666' } };
  const koy = async () => { const r = await y.g('panel', { surum: sr, icerik: d }, 'PUT'); if (r.d === 200) sr = r.j.surum; return r; }; await koy();
  const a = is('2.2.2.2'), b = is('3.3.3.3'), yab = is('9.9.9.9'); await a.g('sahip', { kod: '11112222' }); await b.g('sahip', { kod: '55556666' });

  // şantiye fotoğrafları
  ok('herkese açık görsel açılır', (await yab.al(f1)).status === 200); ok('şantiye fotoğrafını yabancı göremez', (await yab.al(f2)).status === 404); ok('başka binanın sahibi göremez', (await b.al(f2)).status === 404);
  ok('kendi binasının sahibi görür', (await a.al(f2)).status === 200); ok('yönetici kaydetmeden önce görür', (await y.al(f3)).status === 200); ok('özel fotoğraf cihazda saklanmaz', /no-store/.test((await a.al(f2)).headers.get('cache-control')));

  // yazışmalar
  await a.g('soru', { m: 'eski sahibin sorusu' }); r = await y.g('panel'); const q = r.j.soru.find(x => x.m === 'eski sahibin sorusu'); await y.g('cevap', { id: q.id, c: 'özel cevap' });
  d.kod[id][1] = '77778888'; await koy(); const yeni = is('4.4.4.4'); r = await yeni.g('sahip', { kod: '77778888' }); ok('yeni sahip eski sahibin yazışmasını görmez', r.d === 200 && !JSON.stringify(r.j).includes('eski sahibin'));
  await yeni.g('soru', { m: 'silinecek soru' }); r = await yeni.g('sahip'); const qs = r.j.soru.find(x => x.m === 'silinecek soru');
  ok('başkası soruyu silemez', (await b.g('soru-sil', { id: qs.id || 2 })).d >= 400 && (await yeni.g('sahip')).j.soru.length >= 1); ok('sahip kendi sorusunu siler', (await yeni.g('soru-sil', { id: qs.id })).d === 200 && !JSON.stringify((await yeni.g('sahip')).j).includes('silinecek') && !fs.readFileSync(DOSYA, 'utf8').includes('silinecek'));
  r = await y.g('soru-sil', { id: q.id }); ok('yönetici soruyu siler', r.d === 200 && !fs.readFileSync(DOSYA, 'utf8').includes('eski sahibin')); ok('girişsiz soru silinmez', (await yab.g('soru-sil', { id: 1 })).d === 401);

  // geçmiş
  const gec = (x = {}) => y.g('gecmis', { adet: 500, ...x }), yeniKayit = { p: 'ikinci', t: 'bugün', a: 4, n: 'silinecek projenin notu', f: f3 };
  d.kayit.unshift(yeniKayit); await koy(); d.proje = d.proje.filter(p => p.id !== 'ikinci'); d.kayit = d.kayit.filter(k => k.p !== 'ikinci'); delete d.kod.ikinci; await koy();
  r = await gec({ p: 'ikinci' }); ok('silinen projenin geçmişi durur', r.j.olay.some(o => o.tur === 'proje-sil') && r.j.olay.some(o => o.tur === 'kayit-sil' && o.n === yeniKayit.n && o.f === f3) && r.j.proje.some(p => p.id === 'ikinci' && p.silindi)); ok('silinen kaydın fotoğrafını yönetici görür, yabancı göremez', (await y.al(f3)).status === 200 && (await yab.al(f3)).status === 404);
  await is('5.5.5.1').g('kesif', { ad: 'Gizli Kişi', tel: '0555 999 88 77', mah: 'Güngören 05559998877', d: '8' }); const gm = fs.readFileSync(path.join(VERI, 'gecmis.jsonl'), 'utf8'); ok('geçmişte ad, telefon, kod, soru metni yok', gm.includes('"kesif"') && !/Gizli Kişi|999|77778888|11112222|eski sahibin|silinecek soru/.test(gm)); ok('kod yenileme geçmişte görünür', /"kod"/.test(gm));
  r = await gec(); const ks = r.j.olay.find(o => o.tur === 'kayit' && o.n === yeniKayit.n); await y.g('gecmis-sil', { id: ks.id }); ok('kalıcı silme her yerden siler', !fs.readFileSync(path.join(VERI, 'gecmis.jsonl'), 'utf8').includes(yeniKayit.n) && (await y.al(f3)).status === 404 && (await gec()).j.olay.some(o => o.tur === 'silindi'));
  const once = (await gec()).j; ok('sayfalama', (await gec({ adet: 2, atla: 1 })).j.olay.map(o => o.id).join() === once.olay.slice(1, 3).map(o => o.id).join()); await kapat(); fs.appendFileSync(path.join(VERI, 'gecmis.jsonl'), '\n{"yarım'); await ac(); d.firma = 'Yeni Ad'; r = await y.g('panel'); sr = r.j.surum; await koy(); await kapat(); await ac(); r = await gec(); ok('yeniden başlatınca ve yarım satırda geçmiş durur', r.j.toplam === once.toplam + 1 && r.j.olay[0].tur === 'vitrin', r.j.toplam + '/' + once.toplam);
  ok('yedek durumu panelde', (await y.g('panel')).j.yedek.kurulu === false); d.proje.push({ ...d.proje[0], id: 'ikinci', ad: 'İkinci', gal: [] }); d.kod.ikinci = { 1: '55556666' }; await koy(); await b.g('sahip', { kod: '55556666' });

  // yetki: girişsiz ve daire sahibi olarak yönetici işleri
  const isler = [['panel', { surum: sr, icerik: d }, 'PUT'], ['gorsel', jpg(9)], ['cevap', { id: 1, c: 'x' }], ['kesif-sil', { id: 1 }], ['sifre', { eski: 'x', yeni: 'yepyeni-sifre' }], ['panel'], ['gecmis', {}], ['gecmis-sil', { id: 1 }]]; let hep = true; for (const kim of [yab, a, b]) for (const [yol, v, m] of isler) hep &&= (await kim.g(yol, v, m)).d === 401; ok('yönetici işleri başkasına kapalı', hep);
  ok('uydurma çerez', (await (async () => { const u = is('9.9.9.8'); u.c.yonetici = 'a'.repeat(43); return u.g('panel'); })()).d === 401); ok('sahip çerezi yönetici olmaz', (await (async () => { const u = is('9.9.9.7'); u.c.yonetici = yeni.c.sahip; return u.g('panel'); })()).d === 401);
  ok('başka siteden istek', (await fetch(U + '/api/cikis', { method: 'POST', headers: { ...y.bas(), 'x-istek': '', origin: 'https://kotu.example' }, body: '{"tur":"yonetici"}' })).status === 403); ok('tarayıcı izni verilmez', !(await fetch(U + '/api/panel', { method: 'OPTIONS', headers: { origin: 'https://kotu.example' } })).headers.get('access-control-allow-origin'));

  // tahmin saldırısı
  let son, kac = 0; for (let i = 0; i < 25; i++) { son = await is('2001:db8:1:2::' + (i + 1).toString(16)).g('sahip', { kod: String(i).padStart(8, '0') }); if (son.d === 403) kac++; } ok('IPv6 adres değiştirerek kod denenemez', kac <= 10, kac + ' deneme');
  for (const z of ['1234567890', 'aaaaaaaaaaaa']) ok('kolay şifre reddedilir: ' + z, (await y.g('sifre', { eski: 'deneme-sifresi', yeni: z })).d === 400);
  if ((await y.g('panel')).d !== 200) for (const z of ['deneme-sifresi', '1234567890', 'aaaaaaaaaaaa']) if ((await y.g('giris', { sifre: z })).d === 200) break;

  // bozuk istekler
  const c1 = await ham('GET http://[ HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n'), c2 = await ham('GET //[ HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n'); ok('bozuk adres hata üretmez', / 400 /.test(c1) && / 400 /.test(c2), (c1 + c2).slice(0, 60));
  r = await y.g('panel', { surum: (await y.g('panel')).j.surum, icerik: { ...d, vit: { sss: [null] } } }, 'PUT'); ok('bozuk içerik 400 döner', r.d === 400, r.d); ok('kod yalnızca metin olur', (await y.g('panel', { surum: (await y.g('panel')).j.surum, icerik: { ...d, kod: { [id]: { 1: ['11112222'] } } } }, 'PUT')).d === 400);
  ok('kodda dizi/nesne', (await is('8.8.8.1').g('sahip', { kod: { length: 8 } })).d === 403); ok('sunucu ayakta', (await fetch(U + '/saglik')).ok);

  // başlıklar
  const h = (await fetch(U)).headers; ok('koruma başlıkları', h.get('x-frame-options') === 'DENY' && h.get('cross-origin-opener-policy') === 'same-origin' && h.get('cross-origin-resource-policy') === 'same-origin' && h.get('x-content-type-options') === 'nosniff');

  // oturum birikmesi ve saklama süresi
  for (let i = 0; i < 14; i++) await is('7.7.7.' + i).g('sahip', { kod: '55556666' }); ok('oturumlar birikmez', Object.values(JSON.parse(fs.readFileSync(DOSYA)).oturum).filter(o => o.kod === '55556666').length <= 10);
  await kapat(); const v = JSON.parse(fs.readFileSync(DOSYA)), G = 864e5, z = Date.now(), gun = g => new Date(z - g * G).toISOString().slice(0, 10);
  v.bas = [{ id: 900, ad: 'eski istek', tel: '05550000000', z: z - 366 * G }, { id: 901, ad: 'yeni istek', tel: '05550000000', z: z - 5 * G }]; v.soru.push({ id: 902, p: 'silinmisproje', d: 1, m: 'sahipsiz soru', c: '', yok: z - 31 * G }); fs.writeFileSync(DOSYA, JSON.stringify(v));
  fs.writeFileSync(path.join(VERI, 'yedek', `site-${gun(40)}.json`), '{}'); fs.writeFileSync(path.join(VERI, 'yedek', `site-${gun(3)}.json`), '{}'); await ac(); await new Promise(r => setTimeout(r, 300));
  const m = fs.readFileSync(DOSYA, 'utf8'), yd = fs.readdirSync(path.join(VERI, 'yedek')); ok('1 yılı geçen istek silinir', !m.includes('eski istek') && m.includes('yeni istek')); ok('silinen projenin soruları silinir', !m.includes('sahipsiz')); ok('eski yedek silinir, yenisi kalır', !yd.some(x => x.includes(gun(40))) && yd.some(x => x.includes(gun(3))), yd.join());
  await kapat(); fs.rmSync(VERI, { recursive: true }); console.log(`${n - kotu}/${n}`); process.exit(kotu ? 1 : 0);
})().catch(e => { console.error('Error', e); s?.kill(); process.exit(1); });
