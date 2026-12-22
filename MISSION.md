# Mission libre : comment le studio fonctionne

Sketchs verticaux 1080x1920, 20 à 40 s. Un épisode = `episodes/<nom>.json`. Lis `studio/regles.md` (ton, interdits), `studio/produit.json` et deux exemples : `episodes/hotel.json`, `episodes/mousse.json`.

| Fichier | Rôle |
|---|---|
| `studio/scene.html` | décors 3D (Three.js) choisis par `lieu` : un bloc `if(lieu==='parking'){...}else{...}`. Aides : `M` matière, `B` boîte, `RB` boîte arrondie, `add` maillage, `tex` texture dessinée sur canvas, `spot` lampe. `upd(t,q)` anime (q.ouvert, q.police, q.flick). Unités en mètres, caméra vers z positif, sol à y=0, personnages debout vers z=0.3 à 0.8. |
| `studio/persos.py` | humains (kenzo, plug, policier) et oreillers, en SVG articulé. Pour un nouvel humain : copie la structure de `policier`, ajoute-le à `HUM`. |
| `studio/casting/*.py` | objets parlants. |
| `studio/rendu.py` | mise en scène : `pos()` place chacun selon le lieu, `cam()` choisit la caméra, `expr()` l'humeur au repos, `image()` compose une image. Presque tout y est écrit pour deux lieux (`parking`, sinon chambre) : un nouveau lieu demande d'adapter `Film.__init__`, `pos`, `cam`, `dodo` et `image`. |
| `studio/son.py` | bruitages calculés et ambiance par lieu (`ambiance`). Aucune musique. |
| `studio/voix.py` | voix. Un nouveau parlant doit pointer vers une voix existante de `studio/voix_ref/` (kenzo, plug, raplapla, policier, nuqea ; + `_crie`). Pas de voix féminine. |
| `studio/controle.py` | listes `QUI`, `LIEUX`, `ACTIONS` et règles : ajoute ce que tu crées, ne supprime pas les interdits (santé, gros mots en clair, sujets sensibles). |

## Méthode obligatoire
1. Écris un plan court, puis code.
2. Vérifie avec `python studio/apercu.py <nom>` (sans voix, moins d'une minute). Il contrôle le scénario, rend 10 images et crée `out/apercu-<nom>.png`. Si tu vois les images, regarde-la.
3. `python studio/apercu.py mousse`, `hotel` et `live` doivent encore marcher.
4. Termine seulement quand tout affiche « OK ».

## Ce qui fait un bon résultat
- Le lieu se reconnaît en une seconde : au moins 8 éléments précis, des lumières colorées, de la profondeur, un élément qui bouge.
- Les personnages ne se chevauchent pas, sont entiers dans les plans larges, et la tête de celui qui parle est au centre dans les gros plans. Rien ne cache le milieu bas (sous-titres vers y=1330).
- Dialogue : du tac au tac, cru, provocant, détails précis et honteux, vraie chute. Pas d'enseigne, de marque ou de logo existant.
