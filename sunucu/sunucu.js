'use strict';
/* Firma sitesinin sunucusu. Ek paket gerekmez, Node 20 ve üstü yeter.
   node sunucu.js          siteyi açar
   node sunucu.js sifre    yeni yönetici şifresi üretir ve ekrana yazar
   Ayarlar: PORT, VERI (kayıt klasörü), ADRES (https://firma.com), VEKIL=1 (önünde vekil sunucu varsa),
   YAYIN=1 (arama motorlarına aç), YONETICI_SIFRE (yalnızca ilk açılışta okunur) */
const http = require('http'), fs = require('fs'), path = require('path'), crypto = require('crypto'), zlib = require('zlib'), net = require('net');
const { promisify } = require('util');
const scrypt = promisify(crypto.scrypt);

const PORT = +process.env.PORT || 3000, VERI = path.resolve(process.env.VERI || path.join(__dirname, 'veri')), SITE = path.join(__dirname, 'site');
const ADRES = (process.env.ADRES || '').replace(/\/+$/, ''), GUVENLI = ADRES.startsWith('https://'), VEKIL = process.env.VEKIL === '1', YAYIN = process.env.YAYIN === '1';
const YUKLE = path.join(VERI, 'yukle'), YEDEK = path.join(VERI, 'yedek'), DOSYA = path.join(VERI, 'site.json'), SIFRE = path.join(VERI, 'sifre.json');
const GECMIS = require(path.join(SITE, 'gecmis.js')), GECMIS_DOSYA = path.join(VERI, 'gecmis.jsonl'), DURUM = process.env.DURUM || '/durum';
const SAAT = 3600e3, GUN = 24 * SAAT, ENAZ = 10, YEDEK_GUN = 14;
for (const k of [VERI, YUKLE, YEDEK]) fs.mkdirSync(k, { recursive: true, mode: 0o700 });

const yaz = (dosya, veri) => { // yarım kalan yazma eski dosyayı bozmaz
  const g = dosya + '.gecici', f = fs.openSync(g, 'w', 0o600);
  try { fs.writeFileSync(f, veri); fs.fsyncSync(f); } finally { fs.closeSync(f); }
  fs.renameSync(g, dosya);
};
const ozet = x => crypto.createHash('sha256').update(x).digest('hex');
const esit = (a, b) => a.length === b.length && crypto.timingSafeEqual(Buffer.from(a), Buffer.from(b));

/* ---- şifre: ayrı dosyada, sunucu çalışırken de değiştirilebilir */
const sifreKoy = async s => { const t = crypto.randomBytes(16).toString('hex'); yaz(SIFRE, JSON.stringify({ t, h: (await scrypt(s, t, 64)).toString('hex') })); };
const sifreOku = () => JSON.parse(fs.readFileSync(SIFRE, 'utf8'));
const sifreDogru = async s => { const { t, h } = sifreOku(); return esit((await scrypt(s, t, 64)).toString('hex'), h); };
const kolaySifre = s => /^\d+$/.test(s) || new Set(s.toLowerCase()).size < 5; // yalnız rakam veya birkaç harfin tekrarı
const rastgeleSifre = () => crypto.randomBytes(12).toString('base64url');

/* ---- kayıtlar */
let V;
const yedekle = () => { // günde bir yedek; süresi dolan yedek silinir, içindeki kişisel bilgiler de gider
  const gun = z => new Date(z).toISOString().slice(0, 10), y = path.join(YEDEK, `site-${gun(Date.now())}.json`), sinir = `site-${gun(Date.now() - YEDEK_GUN * GUN)}.json`;
  if (fs.existsSync(DOSYA) && !fs.existsSync(y)) { fs.copyFileSync(DOSYA, y); fs.chmodSync(y, 0o600); }
  fs.readdirSync(YEDEK).filter(x => /^site-\d{4}-\d\d-\d\d\.json$/.test(x) && x < sinir).forEach(x => fs.unlinkSync(path.join(YEDEK, x)));
};
const kaydet = () => yaz(DOSYA, JSON.stringify(V));
/* ---- geçmiş: her olay dosyanın sonuna eklenir, proje silinse de durur */
let G = [];
const gecmisOku = () => { if (fs.existsSync(GECMIS_DOSYA)) for (const s of fs.readFileSync(GECMIS_DOSYA, 'utf8').split('\n')) if (s) try { G.push(JSON.parse(s)); } catch { console.error('Geçmişte okunamayan bir satır atlandı.'); } };
const gecmiseEkle = l => {
  if (!l.length) return; let no = G.reduce((a, o) => Math.max(a, o.id), 0); const y = l.map(o => ({ id: ++no, z: Date.now(), ...o }));
  const f = fs.openSync(GECMIS_DOSYA, 'a', 0o600); try { fs.writeSync(f, '\n' + y.map(o => JSON.stringify(o)).join('\n')); fs.fsyncSync(f); } finally { fs.closeSync(f); } // satır başı önce: yarım kalmış bir satıra yapışmaz
  G.push(...y);
};
const disYedek = () => { try { const x = JSON.parse(fs.readFileSync(path.join(DURUM, 'yedek.json'), 'utf8')); return { kurulu: !!x.kurulu, son: x.son * 1000, hata: !!x.hata }; } catch { return { kurulu: false, son: 0, hata: false }; } };
const temizlik = () => { // 1 yıldan eski keşif istekleri, biten oturumlar, silinen projelerin soruları, 30 gündür kullanılmayan görseller
  const s = Date.now(), once = JSON.stringify(V), var_ = new Set(V.icerik.proje.map(p => p.id));
  V.bas = V.bas.filter(x => s - x.z < 365 * GUN);
  for (const [k, o] of Object.entries(V.oturum)) if (!(o.son > s)) delete V.oturum[k];
  for (const q of V.soru) if (var_.has(q.p)) delete q.yok; else q.yok ||= s; // proje geri alınabilir, 30 gün beklenir
  V.soru = V.soru.filter(q => !q.yok || s - q.yok < 30 * GUN);
  if (once !== JSON.stringify(V)) kaydet();
  yedekle();
  const kullanilan = JSON.stringify(V.icerik) + JSON.stringify(G); // geçmişte görünen fotoğraf silinmez
  for (const d of fs.readdirSync(YUKLE)) { const y = path.join(YUKLE, d); if (!kullanilan.includes(d) && s - fs.statSync(y).mtimeMs > 30 * GUN) fs.unlinkSync(y); }
};

/* ---- gelen içeriği denetler, tanımadığı alanı almaz */
class Hata extends Error { constructor(durum, m) { super(m); this.durum = durum; } }
const yazi = (x, n) => { if (x === undefined || x === null) return ''; if (typeof x !== 'string' && typeof x !== 'number') throw new Hata(400, 'Geçersiz bilgi.'); return String(x).slice(0, n); };
const sayi = (x, a, b) => { const n = Math.round(+x || 0); if (n < a || n > b) throw new Hata(400, 'Geçersiz sayı.'); return n; };
const liste = (x, n) => { if (!Array.isArray(x) || x.length > n) throw new Hata(400, 'Liste çok uzun veya geçersiz.'); return x; };
const KIMLIK = /^[a-z0-9]{1,40}$/i, GORSEL = /^(yukle\/[a-f0-9]{64}\.(jpg|png|webp)|gorsel\/[a-z0-9-]{1,60}\.webp)$/;
const kimlik = x => { if (typeof x !== 'string' || !KIMLIK.test(x) || x in {}) throw new Hata(400, 'Geçersiz kimlik.'); return x; };
const gorsel = x => { if (!x) return ''; if (typeof x !== 'string' || !GORSEL.test(x)) throw new Hata(400, 'Geçersiz görsel.'); return x; };
const VIT = { kvkk: 8000, slogan: 80, hizmet: 160, insta: 60, bas: 70, metin: 260, tel: 24, posta: 60, adres: 140, hak: 900, site: 80, grup: 12, no: 24 };
function denetle(i) { try { return denetim(i); } catch (e) { throw e instanceof TypeError ? new Hata(400, 'Geçersiz içerik.') : e; } }
function denetim(i) {
  if (!i || typeof i !== 'object') throw new Hata(400, 'Geçersiz içerik.');
  const v = i.vit || {}, vit = { gor: gorsel(v.gor), kapali: liste(v.kapali || [], 20).map(x => yazi(x, 30)), gizli: liste(v.gizli || [], 500).map(kimlik), sss: liste(v.sss || [], 40).map(q => ({ s: yazi(q.s, 120), c: yazi(q.c, 600) })) };
  for (const [k, n] of Object.entries(VIT)) if (v[k] !== undefined) vit[k] = yazi(v[k], n);
  const proje = liste(i.proje, 500).map(p => ({ id: kimlik(p.id), ad: yazi(p.ad, 80), il: yazi(p.il, 40), ilce: yazi(p.ilce, 40), mah: yazi(p.mah, 80), daire: sayi(p.daire, 0, 999), dukkan: sayi(p.dukkan, 0, 99), bitti: sayi(p.bitti, 1, 12), bas: yazi(p.bas, 40), tes: yazi(p.tes, 40), n: yazi(p.n, 2000), yazi: yazi(p.yazi, 40), gal: liste(p.gal || [], 12).map(gorsel).filter(Boolean) }));
  if (!proje.length) throw new Hata(400, 'En az bir proje kalmalı.');
  const var_ = new Set(proje.map(p => p.id));
  if (var_.size !== proje.length) throw new Hata(400, 'Aynı proje iki kez gönderildi.');
  const konum = {}, kod = {}, gorulen = new Set();
  for (const [k, x] of Object.entries(i.konum || {})) if (var_.has(k) && x) { const e = +x.e, b = +x.b; if (!(e > 35 && e < 43 && b > 25 && b < 46)) throw new Hata(400, 'Konum Türkiye dışında.'); konum[k] = { e, b, a: yazi(x.a, 200) }; }
  for (const [k, o] of Object.entries(i.kod || {})) if (var_.has(k)) {
    const n = Math.max(1, proje.find(p => p.id === k).daire); kod[k] = {};
    for (const [d, c] of Object.entries(o || {})) { if (!/^[1-9]\d{0,2}$/.test(d) || typeof c !== 'string' || !/^\d{8}$/.test(c) || gorulen.has(c)) throw new Hata(400, 'Geçersiz giriş kodu.'); if (+d <= n) { gorulen.add(c); kod[k][d] = c; } }
  }
  const kayit = liste(i.kayit || [], 5000).filter(k => var_.has(k.p)).map(k => ({ p: k.p, t: yazi(k.t, 30), a: sayi(k.a, 1, 12), n: yazi(k.n, 500), f: gorsel(k.f), ...(k.y ? { y: 1 } : {}) }));
  return { firma: yazi(i.firma, 32), vit, proje, konum, kayit, kod };
}

/* ---- kim ne görür */
const herkes = () => { const { firma, vit, proje, konum } = V.icerik, a = proje.filter(p => !vit.gizli.includes(p.id)); return { firma, vit: { ...vit, gizli: [] }, proje: a, konum: Object.fromEntries(Object.entries(konum).filter(([k]) => a.some(p => p.id === k))) }; };
const kodSahibi = kod => { for (const p of V.icerik.proje) for (const [d, c] of Object.entries(V.icerik.kod[p.id] || {})) if (esit(c, kod)) return { p, d: +d }; return null; };
/* daire el değiştirip kod yenilenince eski sahibin yazışması yeni sahibe açılmaz */
const kodIzi = (p, d) => { const c = V.icerik.kod[p]?.[d]; return c ? ozet(p + '/' + d + '/' + c).slice(0, 16) : ''; };
const sorusu = ({ p, d }) => q => q.p === p.id && q.d === d && q.k === kodIzi(p.id, d);
const sahipVerisi = s => ({ p: s.p, d: s.d, kayit: V.icerik.kayit.filter(k => k.p === s.p.id), soru: V.soru.filter(sorusu(s)).map(({ id, m, c }) => ({ id, m, c })) });
/* sitedeki görselleri herkes, şantiye fotoğraflarını yalnızca o binanın sahipleri ve yönetici görür */
const gorselIzni = (i, ad) => {
  const { vit, proje, kayit } = V.icerik;
  if (vit.gor === ad || proje.some(p => !vit.gizli.includes(p.id) && p.gal.includes(ad))) return 'herkes';
  if (yonetici(i)) return 'ozel';
  const s = sahip(i); return s && (s.p.gal.includes(ad) || kayit.some(k => k.p === s.p.id && k.f === ad)) ? 'ozel' : '';
};

/* ---- oturum */
const cerez = (i, ad) => (i.headers.cookie || '').split(/;\s*/).find(x => x.startsWith(ad + '='))?.slice(ad.length + 1) || '';
const cerezYaz = (c, ad, deger, sn) => c.appendHeader('Set-Cookie', `${ad}=${deger}; Path=/; HttpOnly; SameSite=Lax; Max-Age=${sn}${GUVENLI ? '; Secure' : ''}`);
const oturumAc = (c, ad, bilgi, sure) => { const t = crypto.randomBytes(32).toString('base64url'); V.oturum[ozet(t)] = { ...bilgi, son: Date.now() + sure };
  Object.entries(V.oturum).filter(([, o]) => o.tur === bilgi.tur && o.kod === bilgi.kod).slice(0, -10).forEach(([k]) => delete V.oturum[k]); // aynı kodla en çok 10 cihaz
  kaydet(); cerezYaz(c, ad, t, sure / 1000); };
const oturum = (i, ad) => { const t = cerez(i, ad), o = t && V.oturum[ozet(t)]; return o && o.son > Date.now() ? o : null; };
const yonetici = i => { const o = oturum(i, 'yonetici'); return !!o && o.tur === 'yonetici' && o.h === sifreOku().h.slice(0, 16); };
const sahip = i => { const o = oturum(i, 'sahip'); return o && o.tur === 'sahip' ? kodSahibi(o.kod) : null; };

/* ---- deneme sınırı */
const sayac = new Map();
const ag = ip => { // bir ev veya telefon hattı IPv6'da milyarlarca adres kullanabilir, hepsi tek sayılır
  ip = ip.replace(/^::ffff:(?=\d+\.)/i, ''); if (!net.isIPv6(ip)) return ip;
  const [a, b] = ip.split('::'), x = a ? a.split(':') : [], y = b ? b.split(':') : []; return (b === undefined ? x : [...x, ...Array(Math.max(0, 8 - x.length - y.length)).fill('0'), ...y]).slice(0, 4).map(k => parseInt(k, 16).toString(16)).join(':');
};
const kimden = i => ag((VEKIL && String(i.headers['x-forwarded-for'] || '').split(',').pop().trim()) || i.socket.remoteAddress || '');
const say = (k, n, sure, ekle = true) => { const s = Date.now(); let x = sayac.get(k); if (!x || x.son < s) sayac.set(k, x = { n: 0, son: s + sure }); if (x.n >= n) throw new Hata(429, `Çok fazla deneme. ${Math.ceil((x.son - s) / 60000)} dakika sonra yeniden deneyin.`); if (ekle) x.n++; };
const geriAl = k => { const x = sayac.get(k); if (x && x.n) x.n--; };
setInterval(() => { const s = Date.now(); for (const [k, x] of sayac) if (x.son < s) sayac.delete(k); }, 10 * 60e3).unref();

const govde = (i, enCok) => new Promise((ok, no) => {
  if (+i.headers['content-length'] > enCok) return no(new Hata(413, 'Gönderilen bilgi çok büyük.'));
  const p = []; let n = 0; i.on('data', d => { n += d.length; if (n > enCok) { no(new Hata(413, 'Gönderilen bilgi çok büyük.')); i.destroy(); } else p.push(d); }); i.on('end', () => ok(Buffer.concat(p))); i.on('error', no);
});
const json = async (i, n = 20e3) => { let v; try { v = JSON.parse((await govde(i, n)).toString('utf8')); } catch (e) { if (e instanceof Hata) throw e; throw new Hata(400, 'Geçersiz bilgi.'); } if (!v || typeof v !== 'object') throw new Hata(400, 'Geçersiz bilgi.'); return v; };
const zorunlu = i => { if (!yonetici(i)) throw new Hata(401, 'Yönetici girişi gerekiyor.'); };
const bugun = () => new Date().toLocaleDateString('tr-TR', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'Europe/Istanbul' });

const YOL = {
  'GET panel': i => { zorunlu(i); const v = new Set(V.icerik.proje.map(p => p.id)); return { surum: V.surum, icerik: V.icerik, soru: V.soru.filter(q => v.has(q.p)).map(({ k, yok, ...q }) => ({ ...q, ...(k === kodIzi(q.p, q.d) ? {} : { eski: 1 }) })), bas: V.bas.map(({ z, ...x }) => x), yedek: disYedek() }; },
  'PUT panel': async i => { zorunlu(i); const g = await json(i, 4e6); if (g.surum !== V.surum) throw new Hata(409, 'Panel başka bir cihazda değişmiş.'); const y = denetle(g.icerik); if (g.surum !== V.surum) throw new Hata(409, 'Panel başka bir cihazda değişmiş.'); gecmiseEkle(GECMIS.fark(V.icerik, y)); V.icerik = y; V.surum++; kaydet(); return { surum: V.surum }; },
  'POST gorsel': async i => {
    zorunlu(i); const b = await govde(i, 5e6), x = b.toString('latin1', 0, 12);
    const u = x.startsWith('\xff\xd8\xff') ? 'jpg' : x.startsWith('\x89PNG\r\n\x1a\n') ? 'png' : x.startsWith('RIFF') && x.endsWith('WEBP') ? 'webp' : ''; if (!u) throw new Hata(400, 'Yalnızca JPEG, PNG veya WebP görsel yüklenebilir.');
    const d = `${ozet(b)}.${u}`, y = path.join(YUKLE, d); if (!fs.existsSync(y)) yaz(y, b); else fs.utimesSync(y, new Date(), new Date()); return { url: 'yukle/' + d };
  },
  'POST giris': async (i, c) => { const { sifre } = await json(i), k = 'g' + kimden(i); say(k, 10, 15 * 60e3); say('G' + k, 50, GUN); say('g*', 200, SAAT); if (typeof sifre !== 'string' || sifre.length > 200 || !await sifreDogru(sifre)) throw new Hata(403, 'Şifre yanlış.'); geriAl(k); geriAl('G' + k); geriAl('g*'); oturumAc(c, 'yonetici', { tur: 'yonetici', h: sifreOku().h.slice(0, 16) }, 12 * SAAT); return {}; },
  'POST sifre': async (i, c) => { zorunlu(i); const { eski, yeni } = await json(i), k = 'g' + kimden(i); if (typeof yeni !== 'string' || yeni.length < ENAZ || yeni.length > 200) throw new Hata(400, `Yeni şifre en az ${ENAZ} karakter olmalı.`); if (kolaySifre(yeni)) throw new Hata(400, 'Bu şifre kolay tahmin edilir. Harf ve rakamları karıştırın.'); say(k, 10, 15 * 60e3); if (typeof eski !== 'string' || !await sifreDogru(eski)) throw new Hata(403, 'Şimdiki şifre yanlış.'); geriAl(k); await sifreKoy(yeni); for (const [a, o] of Object.entries(V.oturum)) if (o.tur === 'yonetici') delete V.oturum[a]; oturumAc(c, 'yonetici', { tur: 'yonetici', h: sifreOku().h.slice(0, 16) }, 12 * SAAT); return {}; },
  'POST cikis': async (i, c) => { const { tur } = await json(i); if (tur !== 'sahip' && tur !== 'yonetici') throw new Hata(400, 'Geçersiz bilgi.'); const t = cerez(i, tur); if (t && V.oturum[ozet(t)]) { delete V.oturum[ozet(t)]; kaydet(); } cerezYaz(c, tur, '', 0); return {}; },
  'POST sahip': async (i, c) => { const { kod } = await json(i), k = 's' + kimden(i); say(k, 10, 15 * 60e3); say('S' + k, 40, GUN); say('s*', 200, SAAT); const s = typeof kod === 'string' && /^\d{8}$/.test(kod) ? kodSahibi(kod) : null; if (!s) throw new Hata(403, 'Bu kod geçerli değil. Rakamları kontrol edip yeniden deneyin.'); geriAl(k); geriAl('S' + k); geriAl('s*'); oturumAc(c, 'sahip', { tur: 'sahip', kod }, 90 * GUN); return sahipVerisi(s); },
  'GET sahip': i => { const s = sahip(i); if (!s) throw new Hata(401, 'Giriş kodunuzu yazın.'); return sahipVerisi(s); },
  'POST soru': async i => { const s = sahip(i); if (!s) throw new Hata(401, 'Giriş kodunuzu yazın.'); const m = yazi((await json(i)).m, 400).trim(); if (!m) throw new Hata(400, 'Sorunuzu yazın.'); say(`q${s.p.id}/${s.d}`, 20, GUN); V.soru.push({ id: ++V.no, p: s.p.id, d: s.d, k: kodIzi(s.p.id, s.d), m, c: '', z: Date.now() }); kaydet(); return sahipVerisi(s); },
  'POST cevap': async i => { zorunlu(i); const { id, c } = await json(i), q = V.soru.find(x => x.id === id), m = yazi(c, 400).trim(); if (!q || !m) throw new Hata(400, 'Soru bulunamadı.'); q.c = m; kaydet(); return {}; },
  'POST soru-sil': async i => { // yönetici hepsini, daire sahibi yalnızca kendi sorusunu siler
    const y = yonetici(i), s = sahip(i); if (!y && !s) throw new Hata(401, 'Giriş kodunuzu yazın.');
    const { id } = await json(i), q = V.soru.find(x => x.id === id); if (!q || !(y || sorusu(s)(q))) throw new Hata(404, 'Soru bulunamadı.');
    V.soru = V.soru.filter(x => x !== q); kaydet(); return {};
  },
  'POST kesif': async i => { const g = await json(i), y = { ad: yazi(g.ad, 60).trim(), tel: yazi(g.tel, 30).trim(), mah: yazi(g.mah, 90).trim(), d: yazi(g.d, 4).trim() }; if (!y.ad || (y.tel.match(/\d/g) || []).length < 7) throw new Hata(400, 'Adınızı ve telefon numaranızı kontrol edin.'); say('k' + kimden(i), 5, SAAT); say('k*', 200, GUN); V.bas.unshift({ id: ++V.no, ...y, t: bugun(), z: Date.now() }); gecmiseEkle([GECMIS.kesif(y)]); kaydet(); return {}; },
  'POST gecmis': async i => { // sorular ayrı tutulur: sahibi silerse geçmişten de kalkar
    zorunlu(i); const { p = '', yil = 0, atla = 0, adet = 50 } = await json(i), simdi = new Map(V.icerik.proje.map(x => [x.id, x.ad])), ad = new Map();
    for (const o of G) if (o.p) ad.set(o.p, o.ad || ad.get(o.p) || ''); for (const [k, a] of simdi) ad.set(k, a);
    const hepsi = [...G, ...V.soru.map(q => ({ id: 's' + q.id, tur: 'soru', z: q.z || 0, p: q.p, d: q.d, s: q.m, c: q.c }))].map(o => o.p ? { ...o, ad: ad.get(o.p) || o.ad || '' } : o).sort((a, b) => b.z - a.z || (+b.id || 0) - (+a.id || 0)), yilOf = o => o.z ? new Date(o.z + 3 * SAAT).getUTCFullYear() : 0;
    const l = hepsi.filter(o => (!p || o.p === p) && (!yil || yilOf(o) === yil)), a = Math.max(0, +atla || 0);
    return { olay: l.slice(a, a + Math.min(500, Math.max(1, +adet || 50))), toplam: l.length, yillar: [...new Set(hepsi.map(yilOf))].filter(Boolean), proje: [...ad].map(([id, a]) => ({ id, ad: a, silindi: !simdi.has(id) })) };
  },
  'POST gecmis-sil': async i => { // kalıcı silme: aynı kayıt her yerden gider, yerine içeriksiz bir iz kalır
    zorunlu(i); const { id } = await json(i), o = G.find(x => x.id === id); if (!o || !o.tur.startsWith('kayit')) throw new Hata(404, 'Kayıt bulunamadı.');
    const ayni = k => k.p === o.p && k.t === o.t && k.a === o.a && k.n === o.n && (k.f || '') === (o.f || '');
    const g = G.map(x => x.tur.startsWith('kayit') && ayni(x) ? { id: x.id, z: x.z, tur: 'silindi', p: x.p, ad: x.ad } : x); yaz(GECMIS_DOSYA, g.map(x => JSON.stringify(x)).join('\n')); G = g;
    const n = V.icerik.kayit.length; V.icerik.kayit = V.icerik.kayit.filter(k => !ayni(k)); if (n !== V.icerik.kayit.length) { V.surum++; kaydet(); }
    if (o.f?.startsWith('yukle/') && !(JSON.stringify(V.icerik) + JSON.stringify(G)).includes(o.f)) fs.rmSync(path.join(YUKLE, o.f.slice(6)), { force: true });
    return {};
  },
  'POST kesif-sil': async i => { zorunlu(i); const { id } = await json(i); V.bas = V.bas.filter(x => x.id !== id); kaydet(); return {}; },
};

/* ---- dosyalar */
const TUR = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.json': 'application/json; charset=utf-8', '.webmanifest': 'application/manifest+json; charset=utf-8', '.webp': 'image/webp', '.mp4': 'video/mp4', '.png': 'image/png', '.jpg': 'image/jpeg', '.woff2': 'font/woff2', '.txt': 'text/plain; charset=utf-8' };
const DOSYALAR = new Map(), dolas = (k, o = '') => fs.readdirSync(k, { withFileTypes: true }).forEach(d => { const y = path.join(k, d.name); if (d.isDirectory()) return dolas(y, o + d.name + '/'); const b = fs.readFileSync(y), u = path.extname(d.name); DOSYALAR.set(o + d.name, { b, tur: TUR[u] || 'application/octet-stream', et: `"${ozet(b).slice(0, 20)}"`, gz: /js|css|html|json|text/.test(TUR[u] || '') ? zlib.gzipSync(b) : null }); });
dolas(SITE);
const SAYFA = DOSYALAR.get('index.html').b.toString('utf8').replaceAll('%ADRES%', ADRES); DOSYALAR.delete('index.html');
if (!SAYFA.includes('<!--VERI-->')) throw new Error('site/index.html bu sunucu için üretilmemiş.');
const BETIK = [...SAYFA.matchAll(/<script(?![^>]*\bsrc=)[^>]*>([\s\S]*?)<\/script>/g)].map(m => `'sha256-${crypto.createHash('sha256').update(m[1]).digest('base64')}'`).join(' ');
const BASLIK = {
  'Content-Security-Policy': `default-src 'none'; script-src 'self' ${BETIK}; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; media-src 'self'; font-src 'self'; connect-src 'self'; manifest-src 'self'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'`,
  'X-Content-Type-Options': 'nosniff', 'X-Frame-Options': 'DENY', 'Cross-Origin-Opener-Policy': 'same-origin', 'Cross-Origin-Resource-Policy': 'same-origin', 'Referrer-Policy': 'strict-origin-when-cross-origin', 'Permissions-Policy': 'geolocation=(), microphone=(), camera=()',
  ...(GUVENLI ? { 'Strict-Transport-Security': 'max-age=31536000' } : {}), ...(YAYIN ? {} : { 'X-Robots-Tag': 'noindex, nofollow' }),
};

async function cevapla(i, c) {
  for (const [k, v] of Object.entries(BASLIK)) c.setHeader(k, v);
  let u; try { u = new URL(i.url, 'http://x'); } catch { throw new Hata(400, 'Geçersiz adres.'); }
  const ad = u.pathname.slice(1), sikistir = /\bgzip\b/.test(i.headers['accept-encoding'] || '');
  if (ad.startsWith('api/')) {
    c.setHeader('Content-Type', 'application/json; charset=utf-8'); c.setHeader('Cache-Control', 'no-store');
    const f = YOL[`${i.method} ${ad.slice(4)}`]; if (!f) throw new Hata(404, 'Bulunamadı.');
    if (i.headers['x-istek'] !== '1') throw new Hata(403, 'İstek bu siteden gelmiyor.'); // başka siteler bu başlığı gönderemez
    return c.end(JSON.stringify(await f(i, c)));
  }
  if (i.method !== 'GET' && i.method !== 'HEAD') throw new Hata(405, 'Desteklenmiyor.');
  if (ad === '' || ad === 'index.html') {
    const v = JSON.stringify({ icerik: herkes(), yonetici: yonetici(i), sahip: !!sahip(i) }).replace(/</g, '\\u003c');
    let b = Buffer.from(SAYFA.replace('<!--VERI-->', () => `<script type="application/json" id="veri">${v}</script>`));
    c.setHeader('Content-Type', TUR['.html']); c.setHeader('Cache-Control', 'no-store'); c.setHeader('Vary', 'Accept-Encoding');
    if (sikistir) { b = zlib.gzipSync(b); c.setHeader('Content-Encoding', 'gzip'); }
    return c.end(b);
  }
  if (ad === 'saglik') return c.end('tamam');
  if (ad === 'robots.txt') { c.setHeader('Content-Type', TUR['.txt']); return c.end(YAYIN ? `User-agent: *\nDisallow: /api/\nDisallow: /yukle/\n${ADRES ? `Sitemap: ${ADRES}/sitemap.xml\n` : ''}` : 'User-agent: *\nDisallow: /\n'); }
  if (ad === 'sitemap.xml' && ADRES) { c.setHeader('Content-Type', 'application/xml'); return c.end(`<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>${ADRES}/</loc></url></urlset>`); }
  if (/^yukle\/[a-f0-9]{64}\.(jpg|png|webp)$/.test(ad)) {
    const y = path.join(YUKLE, ad.slice(6)), izin = gorselIzni(i, ad); if (!izin || !fs.existsSync(y)) throw new Hata(404, 'Bulunamadı.');
    c.setHeader('Content-Type', TUR[path.extname(y)]); c.setHeader('Cache-Control', izin === 'herkes' ? 'private, max-age=86400' : 'private, no-store'); c.setHeader('X-Robots-Tag', 'noindex');
    return fs.createReadStream(y).on('error', () => c.destroy()).pipe(c);
  }
  const d = DOSYALAR.get(ad); if (!d) throw new Hata(404, 'Sayfa bulunamadı.');
  c.setHeader('Content-Type', d.tur); c.setHeader('ETag', d.et); c.setHeader('Cache-Control', 'public, max-age=3600'); if (d.gz) c.setHeader('Vary', 'Accept-Encoding');
  if (i.headers['if-none-match'] === d.et) { c.statusCode = 304; return c.end(); }
  if (d.gz && sikistir) { c.setHeader('Content-Encoding', 'gzip'); return c.end(d.gz); }
  if (d.tur === 'video/mp4') { // iPhone filmi ancak parça parça isteyerek oynatır
    c.setHeader('Accept-Ranges', 'bytes'); const m = /^bytes=(\d*)-(\d*)$/.exec(i.headers.range || ''), n = d.b.length;
    if (m && (m[1] || m[2])) {
      const a = m[1] ? +m[1] : Math.max(0, n - +m[2]), z = m[1] && m[2] ? Math.min(+m[2], n - 1) : n - 1;
      if (a > z) { c.statusCode = 416; c.setHeader('Content-Range', `bytes */${n}`); return c.end(); }
      c.statusCode = 206; c.setHeader('Content-Range', `bytes ${a}-${z}/${n}`); return c.end(d.b.subarray(a, z + 1));
    }
  }
  c.end(d.b);
}

(async () => {
  if (process.argv[2] === 'sifre') { const s = rastgeleSifre(); await sifreKoy(s); console.log('Yeni yönetici şifresi: ' + s); return; }
  if (fs.existsSync(DOSYA)) V = JSON.parse(fs.readFileSync(DOSYA, 'utf8')); // bozuksa açılmaz, üstüne yazmaz
  else { V = { surum: 1, no: 0, icerik: denetle(JSON.parse(fs.readFileSync(path.join(__dirname, 'baslangic.json'), 'utf8'))), soru: [], bas: [], oturum: {} }; kaydet(); }
  gecmisOku(); if (!fs.existsSync(GECMIS_DOSYA)) gecmiseEkle(GECMIS.tohum(V.icerik));
  if (!fs.existsSync(SIFRE)) {
    const s = process.env.YONETICI_SIFRE; if (s && s.length < ENAZ) throw new Error(`YONETICI_SIFRE en az ${ENAZ} karakter olmalı.`); if (s && kolaySifre(s)) throw new Error('YONETICI_SIFRE kolay tahmin edilir, harf ve rakamları karıştırın.');
    const y = s || rastgeleSifre(); await sifreKoy(y); if (!s) console.log('İlk yönetici şifresi: ' + y + '\nPanele girip değiştirin.');
  }
  temizlik(); setInterval(temizlik, GUN).unref();
  const s = http.createServer((i, c) => cevapla(i, c).catch(e => {
    if (!(e instanceof Hata)) console.error(new Date().toISOString(), i.method, i.url.split('?')[0], e);
    if (c.headersSent) return c.destroy(); const api = i.url.startsWith('/api/'), m = e instanceof Hata ? e.message : 'Sunucuda bir sorun oldu.';
    c.statusCode = e.durum || 500; c.setHeader('Content-Type', api ? TUR['.json'] : TUR['.txt']); c.end(api ? JSON.stringify({ hata: m }) : m);
  }));
  s.requestTimeout = 60e3; s.headersTimeout = 20e3;
  s.listen(PORT, () => console.log(`Site hazır: http://localhost:${PORT}${ADRES ? ' (' + ADRES + ')' : ''}`));
  for (const x of ['SIGTERM', 'SIGINT']) process.on(x, () => { s.close(() => process.exit(0)); setTimeout(() => process.exit(0), 5000).unref(); });
})().catch(e => { console.error(e.message); process.exit(1); });
