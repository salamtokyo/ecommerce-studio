# Studio vidéo de la boutique

Des sketchs verticaux avec Kenzo, Raplapla, le Plug et le policier. Tout tourne sur GitHub, gratuitement, sans Claude et sans carte bancaire.

## Les 2 boutons (onglet **Actions**)
1. **1. Écrire un sketch** → Run workflow → tape ton idée en une phrase. Le script s'affiche dans le résumé du run et se range dans `episodes/`.
2. **2. Fabriquer la vidéo** → Run workflow. Nom vide = le dernier sketch écrit. La vidéo arrive dans `out/`, avec les légendes pour TikTok, Reels, Shorts et Facebook.

Pour tout faire d'un coup : coche « Fabriquer la vidéo tout de suite après » dans le bouton 1.

## Versions
- **bipée** : pour tes publications normales.
- **propre** : sans gros mot ni bip, pour une pub payante (Meta refuse les gros mots même masqués).

## Changer quelque chose
- Une réplique : modifie `episodes/<nom>.json`, puis bouton 2.
- Le ton et les interdits : `studio/regles.md`. Les faits sur le produit : `studio/produit.json`.
- Le contrôle automatique (`studio/controle.py`) refuse les promesses de santé, les gros mots en clair et les sujets interdits.

## Outils
Scénario : Gemma 4 12B (Apache 2.0), sur la machine GitHub, sans clé. Si tu ajoutes un secret `GEMINI_API_KEY`, Gemini gratuit écrit à la place, plus vite.
Voix : Qwen3-TTS (Apache 2.0) avec cinq voix inventées. Images : Three.js + personnages du studio Salam Tokyo. Bruitages fabriqués par calcul, aucune musique.
