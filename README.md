# Kentsel dönüşüm firmaları için web sitesi ve daire sahibi paneli

Müteahhit görüşmelerinde telefonda gösterilecek çalışan demo. Firma, belge, proje ve kişiler örnektir.

## Açmak

`demo/index.html` dosyasını tarayıcıda açın. Kurulum gerekmez.

## Görseller

`demo/gorsel/` içindeki binalar gerçek değildir, `demo/gorsel-uretim/bina.py` ile Blender kullanılarak üretildi.
Yeniden üretmek için `pip install bpy` kurup `demo/gorsel-uretim/uret.sh CIKTI_KLASORU` çalıştırın, çıkan JPEG dosyalarını WebP yapıp `demo/gorsel/` içine koyun.

## Ekranlar

- **Tanıtım sitesi:** projeler, süreç, yetki belgesi, sorular, keşif formu
- **Daire sahibi:** her proje için ayrı ekran; binanın aşaması, şantiye haberleri, firmaya soru
- **Yönetici:** fotoğraf ve not paylaşma, proje ekleme, düzenleme ve silme, görsel ekleyip çıkarma, konumu haritada seçme, vitrin sayfasını düzenleme, soruları cevaplama, keşif isteyenler, firma adını değiştirme

Panelde, daire sahibi ekranında, proje sayfasında ve pencerelerde geri düğmesi vardır.

## Hareketler

Hepsi `demo/index.html` içindedir, ek kütüphane kullanmaz.

- **Zemin:** Güngören'in gerçek sokakları eğik bir düzlemde çizilir, üstünde ışıklar gezer. Veri `demo/zemin.js`, `node demo/harita-uretim/zemin.js` ile üretilir (© OpenStreetMap katkıcıları). Siyah zeminin tonu vitrinde bölüme, proje ekranlarında inşaatın aşamasına göre değişir.
- **Giriş:** ustaların binayı kat kat yükselttiği 24 saniyelik film bir kez oynar, akşam ışıkları yanınca durur. Ziyaretçi durdurabilir; ekrandan çıkınca kendisi durur, hareket istemeyen cihazda yalnızca bitmiş bina görünür. Telefona ayrı, dikey film gider. Yönetici panelden kendi fotoğrafını koyabilir. Film `demo/gorsel-uretim/film.sh` ile üretilir (4 çekirdekte bir saatten uzun sürer).
- **Yönetici paneli** bilerek hareketsizdir.
- **Çizimden binaya:** her fotoğrafın teknik çizimi tarayıcıda çıkarılır (`planCiz`), bina çizimin üstüne temelden çatıya örülür. Panelden eklenen fotoğraflarda da çalışır.
- Cihazında hareketi azaltmayı seçenlerde kapalıdır; yavaş cihazda ışıklar kendiliğinden durur. `index.html` dosya olarak açılırsa tarayıcı fotoğrafı okutmaz, çizim yerine sade belirme olur.

## Harita

Dış harita hizmeti kullanılmaz, veri dosyaları depodadır:

- `demo/turkiye.js`: il ve ilçe sınırları, ana yollar
- `demo/iller.js`: formlardaki il ve ilçe listesi
- `demo/harita.js`: yalnızca Güngören'in sokakları, binaları ve mahalleleri

Veri: © OpenStreetMap katkıcıları, Overture Maps Foundation (ODbL); ana yollar Natural Earth. `demo/harita-uretim/` içindeki betiklerle yeniden üretilir.
Gerçek üründe bütün ülkede sokak gösteren bir harita hizmeti bağlanmalı.

## Daire sahibi girişi

Giriş ana sayfanın en altındaki küçük bağlantıdan veya kodla gönderilen mesajdaki `#giris` adresinden açılır. Adres, vitrin ayarlarındaki **Site adresi** ile kurulur. Yönetici panelindeki **Giriş kodları** her daireye 8 haneli ayrı kod verir; kod yalnızca o projeyi ve o dairenin sorularını açar.
Demoda kodlar tarayıcıda saklanır ve denetim de orada yapılır, yani gerçek bir güvenlik sağlamaz. Yayın paketinde denetim sunucudadır.

## Yönetici girişi

Panel ilk açılışta şifre belirletir, sonra şifre ister. Şifre açık yazıyla saklanmaz, oturum sekme kapanınca biter. Demoda denetim tarayıcıda olduğu için gerçek güvenlik sağlamaz; yayın paketinde sunucudadır.

## Firmaya özel sürüm

`firma-ozel/ADI/firma.json` ve `firma-ozel/ADI/gorsel/` hazırlanıp `python3 demo/firma-uret.py firma-ozel/ADI` çalıştırılır. `site/` klasörü, tek dosyalık `site.html` ve sunucuya kurulacak `yayin/` klasörü (`yayin-paketi.zip`) çıkar. `gorsel/` içinde `firma-simge-180.png`, `-192.png` ve `-512.png` de olmalı.
Firma bilgisi, logo ve fotoğraflar depoya konmaz (`.gitignore`).

## Yayın paketi

`sunucu/sunucu.js` ek paket istemeyen Node sunucusudur. Projeler, fotoğraflar, giriş kodları, sorular ve keşif istekleri orada durur; ziyaretçiye yalnızca vitrindeki bilgiler gönderilir. Kurulum adımları `sunucu/KURULUM.md` içindedir.
Denemek için: `node sunucu/test.js firma-ozel/ADI/yayin`

## Sınırlar

Demoda kayıtlar yalnızca açıldığı tarayıcıda (localStorage) durur. Yayın paketi tek sunucuda çalışır ve kayıtları dosyada tutar, bir firma için yeterlidir.
SMS ve e-posta bildirimi yoktur. KVKK metni taslaktır, yayından önce hukukçu onayı gerekir.
