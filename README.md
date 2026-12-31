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

## Harita

Dış harita hizmeti kullanılmaz, veri dosyaları depodadır:

- `demo/turkiye.js`: il ve ilçe sınırları, ana yollar
- `demo/iller.js`: formlardaki il ve ilçe listesi
- `demo/harita.js`: yalnızca Güngören'in sokakları, binaları ve mahalleleri

Veri: © OpenStreetMap katkıcıları, Overture Maps Foundation (ODbL); ana yollar Natural Earth. `demo/harita-uretim/` içindeki betiklerle yeniden üretilir.
Gerçek üründe bütün ülkede sokak gösteren bir harita hizmeti bağlanmalı.

## Daire sahibi girişi

Giriş ana sayfanın en altındaki küçük bağlantıdan veya kodla gönderilen mesajdaki `#giris` adresinden açılır. Adres, vitrin ayarlarındaki **Site adresi** ile kurulur. Yönetici panelindeki **Giriş kodları** her daireye 8 haneli ayrı kod verir; kod yalnızca o projeyi ve o dairenin sorularını açar.
Demoda kodlar tarayıcıda saklanır ve denetim de orada yapılır, yani gerçek bir güvenlik sağlamaz. Gerçek üründe kod denetimi, deneme sınırı ve yönetici şifresi sunucuda olmalı.

## Yönetici girişi

Panel ilk açılışta şifre belirletir, sonra şifre ister. Şifre açık yazıyla saklanmaz, oturum sekme kapanınca biter. Denetim tarayıcıda olduğu için gerçek güvenlik sağlamaz.

## Firmaya özel sürüm

`firma-ozel/ADI/firma.json` ve `firma-ozel/ADI/gorsel/` hazırlanıp `python3 demo/firma-uret.py firma-ozel/ADI` çalıştırılır. `site/` klasörü ve tek dosyalık `site.html` çıkar.
Firma bilgisi, logo ve fotoğraflar depoya konmaz (`.gitignore`).

## Sınırlar

Bu bir demodur. Kayıtlar yalnızca açıldığı tarayıcıda (localStorage) durur, başka telefona gitmez.
Gerçek üründe sunucu, kullanıcı girişi, bildirim ve KVKK metinleri gerekir.
