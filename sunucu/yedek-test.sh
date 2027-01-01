# bash sunucu/yedek-test.sh   Dış yedeği geçici klasörde dener (restic kurulu olmalı)
B=$(mktemp -d); export VERI=$B/veri DURUM=$B/durum RESTIC_REPOSITORY=$B/depo RESTIC_PASSWORD=deneme RESTIC_CACHE_DIR=$B/o; Y=$(cd "$(dirname "$0")" && pwd)/yedek.sh
mkdir -p $VERI/yukle $VERI/yedek $DURUM; echo '{"ad":"GIZLIAD"}' >$VERI/site.json; echo foto >$VERI/yukle/a.jpg; echo olay >$VERI/gecmis.jsonl; echo GIZLIESKI >$VERI/yedek/site-x.json; chmod 600 $VERI/site.json
ok(){ [ "$2" = 1 ] && echo "GEÇTİ $1" || echo "KALDI $1"; }
sh $Y al >/dev/null; cat $DURUM/yedek.json; echo; ok 'durum yazıldı' $(grep -c '"kurulu":true,"son":[1-9][0-9]*,"hata":false' $DURUM/yedek.json)
ok 'yedek şifreli' $([ $(grep -rac GIZLIAD $RESTIC_REPOSITORY | grep -vc ':0') = 0 ] && echo 1)
ok 'iç yedekler alınmaz' $([ $(restic ls latest 2>/dev/null | grep -c site-x) = 0 ] && echo 1)
# 20 ve 5 gün önceki yedekler
restic backup $VERI --host site --time "$(date -d '20 days ago' '+%F %T')" -q; restic backup $VERI --host site --time "$(date -d '5 days ago' '+%F %T')" -q; rm $VERI/yukle/a.jpg; sh $Y al >/dev/null
ok '14 günden eskisi silinir, yenisi kalır' $([ $(restic snapshots --json 2>/dev/null | grep -o '"short_id"' | wc -l) = 3 ] && echo 1)
echo bozuk >$VERI/site.json; rm $VERI/gecmis.jsonl; HEDEF=/ sh $Y geri >/dev/null 2>&1; ok 'geri yükleme' $([ "$(cat $VERI/site.json)" = '{"ad":"GIZLIAD"}' ] && [ -f $VERI/gecmis.jsonl ] && echo 1); ok 'dosya izni korunur' $([ $(stat -c %a $VERI/site.json) = 600 ] && echo 1)
RESTIC_PASSWORD=yanlis sh $Y al >/dev/null 2>&1; r=$?; ok 'yanlış şifre hata verir, eskiye dokunmaz' $([ $r = 1 ] && grep -q '"son":[1-9][0-9]*,"hata":true' $DURUM/yedek.json && restic check -q >/dev/null 2>&1 && echo 1)
rm $VERI/site.json; sh $Y al >/dev/null 2>&1; ok 'boş klasör yedek sayılmaz' $([ $? = 1 ] && echo 1)
echo '{}' >$VERI/site.json; rm $DURUM/yedek.json; sh $Y >$B/l & P=$!; sleep 6; ok 'kendiliğinden ilk yedeği alır' $(grep -c 'yedek alındı' $B/l); n=$(date +%s); kill $P; wait $P; ok 'hemen kapanır' $([ $(( $(date +%s)-n )) -le 2 ] && echo 1)
RESTIC_REPOSITORY= sh $Y al >/dev/null; ok 'ayarsız durum' $(grep -c '"kurulu":false' $DURUM/yedek.json)
