# Kentsel dönüşüm firmaları için web sitesi ve daire sahibi paneli

Müteahhit görüşmelerinde telefonda gösterilecek çalışan demo. Firma, belge, proje ve kişiler örnektir.

## Açmak

`demo/index.html` dosyasını tarayıcıda açın. Kurulum gerekmez.

## Görseller

`demo/gorsel/` içindeki binalar gerçek değildir, `demo/gorsel-uretim/bina.py` ile Blender kullanılarak üretildi.
Yeniden üretmek için `pip install bpy` kurup `demo/gorsel-uretim/uret.sh CIKTI_KLASORU` çalıştırın, çıkan JPEG dosyalarını WebP yapıp `demo/gorsel/` içine koyun.

## Ekranlar

- **Tanıtım sitesi:** projeler, süreç, yetki belgesi, sorular, keşif formu
- **Daire sahibi:** binanın aşaması, şantiye haberleri, firmaya soru
- **Şantiye:** fotoğraf ve not paylaşma, soruları cevaplama, keşif isteyenler, firma adını değiştirme

## Sınırlar

Bu bir demodur. Kayıtlar yalnızca açıldığı tarayıcıda (localStorage) durur, başka telefona gitmez.
Gerçek üründe sunucu, kullanıcı girişi, bildirim ve KVKK metinleri gerekir.
