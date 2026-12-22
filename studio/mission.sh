#!/bin/bash
# Mission libre pour le développeur IA gratuit. Usage : bash studio/mission.sh <nom> "<mission>"
N=$1; D=$2; : > /tmp/bilan.md; OEIL=${OEIL:-opencode/nemotron-3.5-super-vl-free}
M=${MODELES:-"opencode/big-pickle opencode/deepseek-v4.1-flash-free opencode/glm-5.3-flash-free opencode/mimo-v2.6-flash-free"}
juge() { for x in $N mousse hotel live; do timeout 240 python studio/apercu.py $x 2>&1 | tail -12 || true; done; }
bon() { [ "$(grep -c '^OK ' <<<"$1")" = 4 ]; }
sauve() { rm -rf /tmp/bon; mkdir /tmp/bon; git add -A -- . ':!work' ':!node_modules'; git diff --cached --binary HEAD -- . ':!.github' ':!out' > /tmp/bon/mission.patch; cp out/apercu-$N.png /tmp/bon/ 2>/dev/null; }
vas() { timeout "$1" opencode run --auto -m "$m" ${3:+-c} "$2" </dev/null 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | tail -40; }
for m in $M; do
  echo "::group::$m"; T0=$(date +%s)
  P=$(timeout 120 opencode run --print-logs --log-level WARN -m "$m" "Réponds seulement : PRET" </dev/null 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | tail -25)
  grep -qi "^ *pr[eê]t" <<<"$P" || { echo "$P" | cut -c1-600; echo "- $m : ne répond pas" >> /tmp/bilan.md; echo "::endgroup::"; continue; }
  vas 2700 "Mission libre. Lis AGENTS.md puis MISSION.md, et réalise la mission de bout en bout, sans poser de question. L'épisode doit s'appeler episodes/$N.json (id \"$N\"). MISSION : $D"
  R=$(juge); echo "$R"
  for k in 1 2 3 4; do bon "$R" && break; echo "== correction $k"; vas 1200 "La vérification échoue. Corrige puis relance les aperçus jusqu'à « OK » pour $N, mousse, hotel et live. Résultat actuel : $R" suite; R=$(juge); echo "$R"; done
  if bon "$R"; then
    sauve; echo "- **$m** : version 1 prête en $(( ($(date +%s)-T0)/60 )) min" >> /tmp/bilan.md
    for k in 1 2; do     # une autre IA regarde les images et critique
      C=$(timeout 240 opencode run -m "$OEIL" -f "out/apercu-$N.png" -- "Tu es directeur artistique, sévère et concret. Voici 10 images d'un sketch vertical, dans l'ordre. Mission : $D. Liste au plus 6 défauts visuels réels et leur correction : lieu reconnaissable ou non, personnages coupés, trop petits, qui se chevauchent ou flottent, visage caché, objets qui passent devant, vide, éclairage. Si tout est bon, réponds RIEN." 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | tail -40); echo "== critique $k"; echo "$C"
      [ ${#C} -lt 60 ] && break
      vas 1500 "Un directeur artistique a regardé out/apercu-$N.png. Corrige ce qui est juste dans sa critique (ignore ce qui est faux), puis vérifie les quatre aperçus. Critique : $C" suite
      R=$(juge); echo "$R"; if bon "$R"; then sauve; echo "- retouches $k faites après critique" >> /tmp/bilan.md; else vas 900 "Tes retouches ont cassé quelque chose : $R. Répare." suite; R=$(juge); bon "$R" && sauve && echo "- retouches $k faites après critique" >> /tmp/bilan.md; fi
    done
    echo "::endgroup::"; exit 0
  fi
  echo "- $m : a échoué" >> /tmp/bilan.md; git reset -q --hard HEAD; git clean -fdq -e node_modules -e work; echo "::endgroup::"
done
exit 1
