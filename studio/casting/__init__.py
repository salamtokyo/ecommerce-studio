"""Un personnage-objet = un fichier dans ce dossier. Voir CASTING.md à la racine."""
import importlib, pathlib
CASTING = {}
for _f in sorted(pathlib.Path(__file__).parent.glob('[a-z]*.py')):
    CASTING[_f.stem] = importlib.import_module('casting.' + _f.stem)
