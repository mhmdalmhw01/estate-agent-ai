#!/bin/bash
# Bütün demo görsellerini üretir. Kullanım: PY=python ./uret.sh CIKTI_KLASORU
cd "$(dirname "$0")"; c=$1; mkdir -p "$c"; p=${PY:-python3}
u(){ [ -f "$c/$1.jpg" ] || "$p" bina.py "$c/$1.jpg" "${@:2}" >/dev/null 2>&1; }
u acilis asama=12 en=2000 boy=1200 ornek=72
u cinar asama=6 isik=gun kamera=kose en=1200 boy=900 ornek=48
u yonca asama=9 stil=yonca isik=gun kamera=kose en=1200 boy=900 ornek=48
u defne stil=defne kamera=kose en=1200 boy=900 ornek=56
u zeytin asama=5 stil=defne isik=gun kamera=kose en=1200 boy=900 ornek=48
u ladin stil=yonca kamera=cephe en=1200 boy=900 ornek=56
u mercan stil=mercan isik=gun kamera=kose en=1200 boy=900 ornek=48
u kat6 asama=6 isik=gun kamera=yakin en=1200 boy=800 ornek=40
u kat5 asama=5 kamera=yakin en=1200 boy=800 ornek=48
u kat4 asama=4 isik=gun kamera=yakin en=1200 boy=800 ornek=40
for i in 1 2 3 4 5 6 7 8 9 10 11 12; do u asama$i asama=$i en=1280 boy=768 ornek=48; done
