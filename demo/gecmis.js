/* Firma geçmişi: iki kayıt arasındaki farkı olaylara çevirir. Hem demo sayfası hem gerçek sunucu kullanır.
   Olaylarda kişi adı, telefon, giriş kodu ve soru metni bulunmaz. */
const GECMIS=(()=>{
const AY=['ocak','şubat','mart','nisan','mayıs','haziran','temmuz','ağustos','eylül','ekim','kasım','aralık'];
const zaman=t=>{const m=/^(\d{1,2}) (\S+) (\d{4})$/.exec(t||''),a=m?AY.indexOf(m[2].toLocaleLowerCase('tr')):-1;return a<0?0:Date.UTC(+m[3],a,+m[1],9)};
const iz=k=>JSON.stringify([k.p,k.t,k.a,k.n,k.f||'',k.g||'']),yer=p=>[p.ilce,p.il].filter(Boolean).join(', ');
const PRJ={ad:'Ad',il:'İl',ilce:'İlçe',mah:'Mahalle',daire:'Daire sayısı',dukkan:'Dükkân sayısı',bas:'Başlangıç',tes:'Teslim',yazi:'Durum yazısı',n:'Tanıtım'};
const VT={bas:'Başlık',metin:'Açıklama',slogan:'Slogan',hizmet:'Çalışma alanları',hak:'Hakkımızda',tel:'Telefon',posta:'E-posta',adres:'Adres',insta:'Instagram',site:'Site adresi',grup:'Yetki belgesi grubu',no:'Belge numarası',kvkk:'KVKK metni'};
const bos=x=>x===undefined||x===null||x===''?'boş':String(x),degis=(ad,a,b)=>(bos(a)+bos(b)).length>160?ad+' değişti':`${ad}: ${bos(a)} → ${bos(b)}`;
const ayni=(a,b)=>JSON.stringify(a??null)===JSON.stringify(b??null);
function fark(e,y){const o=[],ep=new Map(e.proje.map(p=>[p.id,p])),yp=new Map(y.proje.map(p=>[p.id,p])),ad=id=>(yp.get(id)||ep.get(id)||{}).ad||'';
 const say=l=>{const m=new Map;for(const k of l){const i=iz(k);m.set(i,[...(m.get(i)||[]),k])}return m},ek=say(e.kayit),yk=say(y.kayit),paylasan=new Set;
 for(const[id,p]of yp)if(!ep.has(id))o.push({tur:'proje-ekle',p:id,ad:p.ad,yer:yer(p),daire:p.daire});
 for(const[i,l]of yk)for(const k of l.slice((ek.get(i)||[]).length)){paylasan.add(k.p);o.push({tur:'kayit',p:k.p,ad:ad(k.p),t:k.t,a:k.a,n:k.n,f:k.f||(k.g?`gorsel/${k.g}.webp`:'')})}
 for(const[i,l]of ek)for(const k of l.slice((yk.get(i)||[]).length)){paylasan.add(k.p);o.push({tur:'kayit-sil',p:k.p,ad:ad(k.p),t:k.t,a:k.a,n:k.n,f:k.f||(k.g?`gorsel/${k.g}.webp`:'')})}
 for(const[id,p]of ep)if(!yp.has(id))o.push({tur:'proje-sil',p:id,ad:p.ad,yer:yer(p),daire:p.daire,gor:[...(p.gal||[])]});
 for(const[id,p]of yp){const x=ep.get(id);if(!x)continue;
  const m=Object.entries(PRJ).filter(([k])=>!ayni(x[k]||'',p[k]||'')&&!(k==='yazi'&&paylasan.has(id))).map(([k,a])=>degis(a,x[k],p[k]));if(x.bitti!==p.bitti&&!paylasan.has(id))m.push(`Biten aşama: ${x.bitti} → ${p.bitti}`);if(m.length)o.push({tur:'proje',p:id,ad:p.ad,m});
  const g=(p.gal||[]).filter(f=>!(x.gal||[]).includes(f)),c=(x.gal||[]).filter(f=>!(p.gal||[]).includes(f));if(g.length||c.length)o.push({tur:'gorsel',p:id,ad:p.ad,m:[g.length&&`${g.length} görsel eklendi`,c.length&&`${c.length} görsel çıkarıldı`].filter(Boolean),gor:[...g,...c]});
  const k1=(e.konum||{})[id],k2=(y.konum||{})[id];if(!ayni(k1,k2))o.push({tur:'konum',p:id,ad:p.ad,m:[k2?'Yeni konum: '+(k2.a||`${k2.e}, ${k2.b}`):'Konum kaldırıldı']});
  const a=(e.kod||{})[id]||{},b=(y.kod||{})[id]||{},d=Object.keys(b).filter(n=>a[n]&&a[n]!==b[n]);if(d.length)o.push({tur:'kod',p:id,ad:p.ad,m:[`Daire ${d.join(', ')}`]})}
 const v=e.vit||{},w=y.vit||{},m=Object.entries(VT).filter(([k])=>v[k]!==undefined&&!ayni(v[k]||'',w[k]||'')).map(([k,a])=>degis(a,v[k],w[k]));
 if(e.firma!==y.firma)m.unshift(degis('Firma adı',e.firma,y.firma));if(!ayni(v.gor||'',w.gor||''))m.push('Açılış görseli değişti');if(!ayni(v.sss||[],w.sss||[]))m.push('Sık sorulan sorular değişti');if(!ayni(v.kapali||[],w.kapali||[]))m.push('Görünen bölümler değişti');
 for(const[id,p]of yp)if(ep.has(id)&&(v.gizli||[]).includes(id)!==(w.gizli||[]).includes(id))m.push(p.ad+((w.gizli||[]).includes(id)?' vitrinden gizlendi':' vitrinde gösterildi'));
 if(m.length)o.push({tur:'vitrin',m,...(v.gor&&v.gor!==w.gor?{gor:[v.gor]}:{})});
 return o}
/* geçmiş ilk kez açılırken eldeki şantiye kayıtları da içine girer */
const tohum=d=>fark({proje:d.proje,kayit:[],konum:d.konum,kod:d.kod,vit:d.vit,firma:d.firma},d).map(o=>({...o,z:zaman(o.t)}));
const kesif=b=>({tur:'kesif',m:[String(b.mah||'').replace(/\d/g,'').trim(),b.d&&b.d+' daire'].filter(Boolean)});
const BAS={kayit:'Şantiye kaydı','kayit-sil':'Şantiye kaydı silindi','proje-ekle':'Proje eklendi','proje-sil':'Proje silindi',proje:'Proje bilgisi değişti',gorsel:'Proje görselleri değişti',konum:'Konum değişti',kod:'Giriş kodu yenilendi',vitrin:'Vitrin değişti',kesif:'Keşif isteği geldi',soru:'Daire sahibi sorusu',silindi:'Kalıcı olarak silinmiş kayıt'};
const yaz=(o,ASAMA)=>({b:BAS[o.tur]||o.tur,s:[o.tur.startsWith('kayit')&&ASAMA[o.a-1],o.tur==='kayit-sil'&&o.t&&'Paylaşıldığı gün: '+o.t,o.n,o.tur.startsWith('proje-')&&[o.yer,o.daire&&o.daire+' daire'].filter(Boolean).join(', '),...(o.m||[]),o.d&&'Daire '+o.d,o.s,o.tur==='soru'&&(o.c?'Cevap: '+o.c:'Cevap bekleniyor')].filter(Boolean)});
return{fark,tohum,kesif,yaz,zaman}})();
if(typeof module!=='undefined')module.exports=GECMIS;
