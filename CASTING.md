# Consignes pour le développeur IA du studio

Ta seule mission : créer UN fichier `studio/casting/<nom>.py` qui dessine un nouveau personnage-objet parlant (SVG écrit en Python). Ne modifie aucun autre fichier.

1. Lis `studio/casting/reveil.py` : c'est le modèle exact à suivre (COULEUR, VOIX, HUMEUR, CARACTERE, dessin(visage)).
2. Écris `studio/casting/<nom>.py`. Code simple : seul `import math` est permis, pas de fichier, pas de réseau. Aucun nom ne commence par « _ », pas de lambda ni de classe.
3. Lance `python studio/planche.py <nom>` et corrige jusqu'à obtenir « OK ».
4. Si tu peux voir les images, regarde `out/planche-<nom>.png` et améliore le dessin une fois.

## Qualité du dessin
- On doit reconnaître l'objet au premier coup d'œil, même sans visage : forme juste, 2 ou 3 détails typiques placés avec exactitude.
- Style : formes pleines, contours épais (5 à 6 px) d'une teinte plus foncée, 4 à 6 couleurs, pas de dégradé.
- Le caractère se voit : usure, pansement, bosse, cicatrice, petits bras croisés ou sur les hanches...
- Le visage est ajouté par le studio (yeux, sourcils, bouche, noirs) : ne dessine ni yeux ni bouche. Laisse au centre (x -60 à 60, y -45 à 45) une surface claire et sans motif sombre, sinon le visage devient illisible. Si le motif réel de l'objet est sombre à cet endroit, déplace-le sur les bords.
- Pas de marque, de logo, de texte, de vraie personne, ni de symbole religieux ou politique.
