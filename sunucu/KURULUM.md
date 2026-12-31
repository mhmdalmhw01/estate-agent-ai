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
5. `https://firmaadi.com/#yonetim` adresinden girip şifreyi değiştirin.
6. Kontrol listesi bitince `.env` içinde `YAYIN=1` yapıp 3. adımı tekrarlayın. O zamana kadar arama motorları siteyi listelemez.

## Yayından önce

- Firma bilgileri, projeler, yetki belgesi ve bütün metinler firma tarafından onaylandı
- KVKK metni bir hukukçu tarafından kontrol edildi
- Logo ve fotoğraflar için yazılı izin alındı
- Telefonda ve bilgisayarda giriş, fotoğraf ekleme ve keşif formu denendi
- Yedek alındı ve geri yüklenip denendi

## Sonrası

- Şifre unutulursa: `docker compose exec site node sunucu.js sifre`
- Yedek: `docker compose cp site:/veri ./yedek-$(date +%F)`. Sunucu her gün kendi içinde de yedek tutar (son 14 gün, `/veri/yedek`), ama sunucu bozulursa o da gider. Düzenli olarak başka yere kopyalayın.
- Docker olmadan: `ADRES=https://firmaadi.com VEKIL=1 node sunucu.js` (Node 20 ve üstü), önüne HTTPS sağlayan bir vekil sunucu koyun.
- `VEKIL=1` yalnızca önünde vekil sunucu varken kullanılmalı.
