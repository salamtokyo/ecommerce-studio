#!/bin/bash
# 3e argument facultatif : voix, images ou montage pour ne faire qu'une étape.
# Fabrique out/<nom>[-propre].mp4 à partir de episodes/<nom>.json. Usage : bash studio/fabriquer.sh <nom> bipee|propre
set -e
cd "$(dirname "$0")/.."; N=$1; V=${2:-bipee}; EP=episodes/$N.json; D=work/$N-$V; S=$([ "$V" = propre ] && echo "-propre" || true); mkdir -p out "$D"; E=${3:-tout}
if [ $E = tout ] || [ $E = voix ]; then
python studio/controle.py "$EP"
echo "== voix"; python studio/voix.py "$EP" "$D" "$V"
echo "== son"; python studio/son.py "$EP" "$D" "$V"
fi
F=$(python -c "import json;print(round(json.load(open('$D/chrono.json'))['duree']*30))"); P=$(nproc); Q=$(( (F+P-1)/P ))
if [ $E = tout ] || [ $E = images ]; then rm -rf "$D/img"
echo "== $F images"; for k in $(seq 0 $((P-1))); do python studio/rendu.py "$EP" "$D" $((k*Q)) $(((k+1)*Q)) & done; wait
[ "$(ls "$D/img" | wc -l)" -eq "$F" ] || { echo "::error::Il manque des images"; exit 1; }
fi
if [ $E = tout ] || [ $E = montage ]; then
ffmpeg -loglevel error -y -framerate 30 -i "$D/img/f%05d.jpg" -i "$D/son.wav" -c:v libx264 -preset medium -crf 22 -pix_fmt yuv420p -af loudnorm=I=-14:TP=-1.5 -ar 48000 -c:a aac -b:a 160k -movflags +faststart -shortest "out/$N$S.mp4"
python studio/legendes.py "$EP" "out/$N-legendes.txt"
ffmpeg -loglevel error -y -ss 1.2 -i "out/$N$S.mp4" -frames:v 1 -vf "scale='min(640,iw)':-2" -q:v 4 -update 1 "out/$N$S.jpg"; cp "$EP" "out/$N.json"; ls -la "out/$N$S.mp4"
fi
