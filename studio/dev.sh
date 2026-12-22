#!/bin/bash
# Fait travailler le développeur IA gratuit (OpenCode) sur un personnage. Usage : bash studio/dev.sh <nom> "<demande>"
N=$1; D=$2; F=studio/casting/$N.py; J=/tmp/dev.log; : > /tmp/bilan.md
# du plus fort au plus léger ; ceux qui ne répondent pas sont sautés
M=${MODELES:-"opencode/big-pickle opencode/deepseek-v4.1-flash-free opencode/glm-5.3-flash-free opencode/nemotron-3.5-super-vl-free opencode/mimo-v2.6-flash-free"}
controle() { [ -f "$F" ] || { echo "ERREUR : le fichier $F n'existe pas"; return 1; }; python studio/casting_sur.py "$F" && python studio/planche.py "$N"; }
for m in $M; do
  echo "::group::$m"; T0=$(date +%s)
  R=$(timeout 90 opencode run -m "$m" "Réponds seulement : PRET" 2>&1 | tail -3); echo "$R"
  if ! grep -qi "pret\|prêt" <<<"$R"; then echo "- $m : ne répond pas" >> /tmp/bilan.md; echo "::endgroup::"; continue; fi
  MSG="Lis CASTING.md et suis-le à la lettre. Le fichier à créer est $F et le nom du personnage est « $N ». Personnage demandé : $D"
  for k in 1 2 3; do
    timeout 600 opencode run --auto -m "$m" "$MSG" 2>&1 | tail -60
    if E=$(controle 2>&1); then echo "$E"; echo "- **$m** : réussi à l'essai $k ($(( $(date +%s)-T0 )) s)" >> /tmp/bilan.md; echo "::endgroup::"; echo "$m" > /tmp/modele; exit 0; fi
    echo "essai $k : $E"; MSG="Le contrôle de $F a échoué : $E. Lis CASTING.md, corrige uniquement ce fichier, puis relance python studio/planche.py $N jusqu'à OK. Rappel du personnage : $D"
  done
  echo "- $m : a échoué après 3 essais" >> /tmp/bilan.md; rm -f "$F"; echo "::endgroup::"
done
exit 1
