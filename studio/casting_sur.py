"""Garde-fou : refuse un personnage dont le code fait autre chose que dessiner. Usage : python studio/casting_sur.py fichier.py"""
import ast, sys
OK = {'range', 'len', 'min', 'max', 'round', 'abs', 'int', 'float', 'str', 'enumerate', 'zip', 'sum', 'list', 'tuple', 'reversed', 'sorted', 'map'}
MATH = {'sin', 'cos', 'tan', 'pi', 'radians', 'sqrt', 'hypot', 'atan2', 'degrees', 'tau'}; TXT = {'join', 'format', 'append', 'extend', 'items', 'values', 'keys', 'strip', 'replace'}
def verifie(src):
    t = ast.parse(src); loc = {n.name for n in ast.walk(t) if isinstance(n, ast.FunctionDef)}; e = []
    for n in t.body:
        if not isinstance(n, (ast.FunctionDef, ast.Assign, ast.Import, ast.ImportFrom)) and not (isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant)): e.append(f'ligne {n.lineno} : instruction non permise')
    for n in ast.walk(t):
        if isinstance(n, ast.Import) and any(a.name != 'math' or a.asname for a in n.names): e.append('seul « import math » est permis')
        if isinstance(n, ast.ImportFrom): e.append('« from ... import » interdit')
        if isinstance(n, ast.Name) and n.id.startswith('_'): e.append('nom interdit ' + n.id)
        if isinstance(n, ast.Attribute) and not ((isinstance(n.value, ast.Name) and n.value.id == 'math' and n.attr in MATH) or n.attr in TXT): e.append('attribut interdit .' + n.attr)
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id not in OK | loc: e.append('fonction interdite ' + n.func.id)
        if isinstance(n, (ast.While, ast.With, ast.Try, ast.ClassDef, ast.Global, ast.AsyncFunctionDef, ast.Lambda)): e.append('structure interdite ' + type(n).__name__)
    if len(src) > 20000: e.append('fichier trop long')
    return sorted(set(e))
if __name__ == '__main__':
    e = verifie(open(sys.argv[1]).read()); print('Code sûr.' if not e else 'ERREUR : ' + ' ; '.join(e)); sys.exit(bool(e))
