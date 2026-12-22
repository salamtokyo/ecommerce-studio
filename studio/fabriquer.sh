#!/bin/bash
# Fabrique out/<nom>[-propre].mp4 à partir de episodes/<nom>.json. Usage : bash studio/fabriquer.sh <nom> bipee|propre
set -e
cd "$(dirname "$0")/.."; N=$1; V=${2:-bipee}; EP=episodes/$N.json; D=work/$N-$V; S=$([ "$V" = propre ] && echo "-propre" || true); mkdir -p out "$D"; rm -rf "$D/img"
python studio/controle.py "$EP"
echo "== voix"; python studio/voix.py "$EP" "$D" "$V"
echo "== son"; python studio/son.py "$EP" "$D" "$V"
F=$(python -c "import json;print(round(json.load(open('$D/chrono.json'))['duree']*30))"); P=$(nproc); Q=$(( (F+P-1)/P ))
echo "== $F images"; for k in $(seq 0 $((P-1))); do python studio/rendu.py "$EP" "$D" $((k*Q)) $(((k+1)*Q)) & done; wait
[ "$(ls "$D/img" | wc -l)" -eq "$F" ] || { echo "::error::Il manque des images"; exit 1; }
ffmpeg -loglevel error -y -framerate 30 -i "$D/img/f%05d.jpg" -i "$D/son.wav" -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -af loudnorm=I=-14:TP=-1.5 -ar 48000 -c:a aac -b:a 160k -movflags +faststart -shortest "out/$N$S.mp4"
python studio/legendes.py "$EP" "out/$N-legendes.txt"; ls -la "out/$N$S.mp4"
