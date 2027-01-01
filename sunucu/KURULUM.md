# Siteyi yayına alma

Gerekenler: Docker kurulu bir sunucu (1 GB bellek yeter) ve alan adı. KVKK açısından Türkiye'deki bir sunucu işleri kolaylaştırır.

1. Alan adının DNS ayarında `@` ve `www` için A kaydını sunucunun IP adresine yönlendirin.
2. Bu klasörü sunucuya kopyalayın ve içinde `.env` dosyası açın:

   ```
   ALAN_ADI=firmaadi.com
   YAYIN=0
   ```
3. Başlatın: `docker compose up -d --build`
4. İlk yönetici şifresini görün: `docker compose logs site`
5. `https://firmaadi.com/#yonetim` adresinden girip şifreyi değiştirin. İlk şifre kayıtlarda göründüğü için bu adımı atlamayın.
6. Kontrol listesi bitince `.env` içinde `YAYIN=1` yapıp 3. adımı tekrarlayın. O zamana kadar arama motorları siteyi listelemez.

## Yayından önce

- Firma bilgileri, projeler, yetki belgesi ve bütün metinler firma tarafından onaylandı
- KVKK metni bir hukukçu tarafından kontrol edildi
- Logo ve fotoğraflar için yazılı izin alındı
- Telefonda ve bilgisayarda giriş, fotoğraf ekleme ve keşif formu denendi
- `node sunucu/guvenlik-test.js PAKET_KLASÖRÜ` ve `node sunucu/test.js PAKET_KLASÖRÜ` hatasız bitti (geliştirme bilgisayarında, canlı sitede değil)
- Yedek alındı ve geri yüklenip denendi

## Sonrası

- Şifre unutulursa: `docker compose exec site node sunucu.js sifre`
- Sunucu içinde de son 14 günün kayıtları durur (`/veri/yedek`, fotoğraflar hariç). Asıl yedek aşağıdaki dış yedektir.
- Docker olmadan: `ADRES=https://firmaadi.com VEKIL=1 node sunucu.js` (Node 20 ve üstü), önüne HTTPS sağlayan bir vekil sunucu koyun.
- `VEKIL=1` yalnızca önünde vekil sunucu varken kullanılmalı.

## Dış yedek (her gün, şifreli)

Kayıtlar, geçmiş ve fotoğraflar her gece 03:30'dan sonra sunucunun dışına kopyalanır. Son 14 günün kopyası durur, eskisi silinir.

1. Firmanın adına S3 uyumlu bir depolama hesabı açın (örnek: Cloudflare R2, Backblaze B2 veya Türkiye'deki bir sağlayıcı), içinde yalnızca bu siteye ait bir depo ve ona özel bir erişim anahtarı oluşturun.
2. `.env` dosyasına ekleyin:

   ```
   YEDEK_ADRES=s3:https://DEPOLAMA_ADRESI/DEPO_ADI
   YEDEK_KULLANICI=erişim anahtarı kimliği
   YEDEK_ANAHTAR=gizli erişim anahtarı
   YEDEK_SIFRE=uzun ve rastgele bir şifre
   ```
3. `docker compose up -d` ve ardından `docker compose logs yedek`. "yedek alındı" yazmalı. Panelde Geçmiş başlığının altında da son yedeğin zamanı görünür.
4. **`YEDEK_SIFRE` değerini sunucunun dışında da saklayın. Kaybolursa yedekler bir daha açılamaz.**

- Hemen yedek al: `docker compose run --rm yedek al`
- Geri yükle: `docker compose stop site`, `docker compose run --rm geri`, `docker compose start site`. Yeni bir sunucuda önce siteyi kurup bir kez açın. Yayından önce bunu bir kez deneyin.
- İsterseniz `YEDEK_BILDIRIM` satırına healthchecks.io gibi bir hizmetin adresini yazın: yedek gelmezse size e-posta atar.

## Geçmiş

Panelde Geçmiş bölümü bütün şantiye kayıtlarını ve değişiklikleri ilk günden beri gösterir, Excel için indirilebilir. Proje silinse de geçmişi durur. Kişi adı, telefon ve giriş kodu içermez. Yanlış paylaşılan bir fotoğraf "Kalıcı sil" ile tamamen kaldırılır.

## Kişisel bilgiler

- Keşif istekleri 1 yıl sonra, silinen projelerin soruları 30 gün sonra kendiliğinden silinir. Günlük yedekler 14 gün tutulur.
- Biri bilgisinin silinmesini isterse: keşif isteği ve sorular panelden silinir. Kendi bilgisayarınıza aldığınız yedekleri siz silmelisiniz.
- Daire el değiştirirse panelden o dairenin kodunu yenileyin. Eski kod kapanır, yeni sahip eski yazışmaları görmez.
- Aldığınız yedeklerde ad, telefon ve giriş kodları açık durur. Şifreli bir diskte saklayın, e-posta veya WhatsApp ile göndermeyin.
- Sunucunun güncellemelerini açık tutun ve 3. adımı ayda bir `docker compose build --pull && docker compose pull caddy && docker compose up -d` ile tekrarlayın.
