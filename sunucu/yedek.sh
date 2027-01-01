#!/bin/sh
# Her gece bütün kayıtları ve fotoğrafları şifreleyip sunucunun dışına kopyalar. Son 14 günü tutar.
#   yedek.sh        sürekli çalışır, her gün 03:30'dan sonra bir kez alır, olmazsa saatte bir yeniden dener
#   yedek.sh al     hemen bir yedek alır
#   yedek.sh geri   en son yedeği geri yükler (önce site durdurulmalı)
set -u
export TZ=TR-3
V=${VERI:-/veri}; D=${DURUM:-/durum}/yedek.json
durum() { printf '{"kurulu":%s,"son":%s,"hata":%s}' "$1" "$2" "$3" > "$D.gecici" && mv "$D.gecici" "$D"; }
son() { [ -f "$D" ] && sed -n 's/.*"son":\([0-9]*\).*/\1/p' "$D" | grep . || echo 0; }
al() {
  [ -s "$V/site.json" ] || { echo 'Kayıt dosyası bulunamadı.'; return 1; }
  restic cat config >/dev/null 2>&1 || restic init || return 1
  restic unlock >/dev/null 2>&1
  # içerideki eski kopyalar alınmaz, yoksa silinen kişisel bilgiler 14 günden uzun kalır
  restic backup "$V" --exclude "$V/yedek" --exclude '*.gecici' --host site --quiet || return 1
  restic forget --host site --group-by host --keep-within 14d --prune --quiet || return 1
  [ "$(date +%u)" != 7 ] || restic check --quiet || return 1
}
calis() {
  if al; then durum true "$(date +%s)" false; echo "$(date '+%F %T') yedek alındı"; [ -z "${YEDEK_BILDIRIM:-}" ] || wget -qO /dev/null "$YEDEK_BILDIRIM" || true
  else durum true "$(son)" true; echo "$(date '+%F %T') YEDEK ALINAMADI"; return 1; fi
}
if [ -z "${RESTIC_REPOSITORY:-}" ]; then
  durum false 0 false; echo 'Dış yedek kapalı: .env içinde YEDEK_ADRES yok.'; [ $# = 0 ] || exit 1
  while :; do sleep 3600 & wait $!; done
fi
trap 'exit 0' TERM INT
case "${1:-}" in
  al) calis; exit ;;
  geri) restic restore latest --host site --target "${HEDEF:-/}"; exit ;;
esac
while :; do
  s=$(son); b=600
  if [ "$s" = 0 ] || { [ "$(date +%H%M)" -ge 0330 ] && [ "$(date +%F)" != "$(date -d "@$s" +%F)" ]; }; then calis || b=3600; fi
  sleep $b & wait $!
done
