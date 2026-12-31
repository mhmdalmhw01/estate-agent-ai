#!/bin/bash
# Giriş filmini üretir. Kullanım: PY=python ./film.sh ARA_KLASOR   (yarıda kalırsa aynı komut kaldığı yerden sürer)
cd "$(dirname "$0")"; k=$1; p=${PY:-python3}; mkdir -p "$k/kare" "$k/tam"; b="en=1600 boy=900"
for q in 0 1; do "$p" film.py "$k/kare" kare 0 472 2 $q $b ornek=8 cekirdek=2 kirp=.2,1,0,1 & done; wait
"$p" film.py "$k" son gun $b ornek=40; "$p" film.py "$k" son aksam $b ornek=72; "$p" film.py "$k/tam" kare 0 1 1 0 $b ornek=40
"$p" montaj.py "$k/kare" "$k/son-gun.jpg" "$k/son-aksam.jpg" "$k/tam/0000.jpg" ../gorsel
