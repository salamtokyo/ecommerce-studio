"""Vérifie un scénario avant fabrication. Usage : python controle.py episodes/x.json"""
import json, re, sys, unicodedata
from casting import CASTING
QUI = ['kenzo', 'plug', 'raplapla', 'policier', 'nuqea'] + list(CASTING); ACTIONS = ['rien', 'coffre', 'carton', 'sirene', 'live', 'dodo']; LIEUX = ['parking', 'chambre']
JEUX = ['neutre', 'parano', 'menace', 'choque', 'colere', 'vexe', 'fier', 'emerveille', 'happy', 'worried', 'laugh', 'skeptic']
SANTE = r'orthop|douleur|mal (au|de|a la) (dos|cou|nuque|tete)|soign|soulag|\bgueri|therap|\bkine|medecin|medical|cervical|torticolis|arthrose|migraine|insomni|clinique'
GROS = r'\b(putain|merde|connard|connasse|conne?s?|encul\w*|pute|batard\w*|nique\w*|ntm|fdp|tg|salope|bordel|couilles?|chier|chiant\w*|bite)\b'
SENSIBLE = r'\b(cocaine|coke|heroine|cannabis|shit|beuh|weed|drogue|flingue|kalash|dieu|allah|jesus|wallah|juif|arabe|noir de|gros lard|sexe|sexy|nude|porno)\b'
DUREES = {15: (4, 7, 34, 48), 30: (7, 12, 76, 104), 45: (11, 17, 130, 162), 60: (14, 23, 182, 226)}   # répliques min, max, mots min, max
plat = lambda t: unicodedata.normalize('NFD', t.lower().replace('’', "'")).encode('ascii', 'ignore').decode()
def verifie(ep):
    e = []; R = ep.get('repliques') or []
    if ep.get('lieu') not in LIEUX: e.append(f"lieu doit être parking ou chambre")
    rn, rx, mn, mx = DUREES.get(ep.get('duree'), (5, 12, 35, 105)); ton = ep.get('ton', 'cash')
    if not rn <= len(R) <= rx: e.append(f'il faut {rn} à {rx} répliques (ici {len(R)})')
    mots = 0; vu = set()
    for i, r in enumerate(R, 1):
        t = r.get('texte', ''); mots += len(re.findall(r'\w+', t)); a = r.get('action', 'rien')
        if r.get('qui') not in QUI: e.append(f'réplique {i} : personnage inconnu')
        if r.get('jeu') not in JEUX: e.append(f'réplique {i} : jeu inconnu')
        if a not in ACTIONS: e.append(f'réplique {i} : action inconnue')
        if a != 'rien' and a in vu: e.append(f'action {a} utilisée deux fois')
        vu.add(a)
        if len(re.findall(r'\w+', t)) > 16: e.append(f'réplique {i} trop longue (16 mots maximum)')
        if '[BIP]' in t and not re.search(r'\[BIP\]\s*[!?.…]*$', t): e.append(f'réplique {i} : [BIP] seulement en tout dernier mot de la réplique')
        if t.count('[BIP]') > 1: e.append(f'réplique {i} : un seul [BIP]')
        if '[BIP]' in t and (not r.get('propre') or 'BIP' in r['propre']): e.append(f'réplique {i} : il manque la version « propre » sans [BIP]')
    for i in range(2, len(R)):
        if R[i].get('qui') == R[i-1].get('qui') == R[i-2].get('qui'): e.append(f'réplique {i+1} : le même personnage parle trois fois de suite, il faut un dialogue'); break
    if any(re.search(r'commentaire|abonnes|\*|:\s', plat(r.get('texte', ''))) for r in R): e.append('une réplique est une phrase dite à voix haute : pas de « commentaire 1 : », pas de titre ni de deux-points')
    if sum(r.get('jeu') in ('colere', 'choque') for r in R) < 2: e.append('trop gentil : il faut au moins deux répliques en jeu colere ou choque')
    if sum('[BIP]' in r.get('texte', '') for r in R) > (6 if ep.get('duree') in (45, 60) else 4): e.append('trop de [BIP]')
    ins = [' '.join(plat(r['texte'].split('[BIP]')[0]).split()[-1:]) for r in R if '[BIP]' in r.get('texte', '')]
    if ep.get('duree') and len(set(ins)) < len(ins): e.append('insulte répétée : chaque [BIP] doit avoir une tournure différente (« espèce de [BIP] », « bande de [BIP] », « t\'es qu\'un [BIP] »...)')
    if not mn <= mots <= mx: e.append(f'il faut {mn} à {mx} mots en tout (ici {mots})')
    if ton == 'piquant' and any('[BIP]' in r.get('texte', '') for r in R): e.append('ton piquant : aucun [BIP]')
    if ton == 'trash' and sum('[BIP]' in r.get('texte', '') for r in R) < (2 if ep.get('duree') == 15 else 3): e.append('ton sans filtre : il faut plus de [BIP]')
    if ep.get('duree') == 15 and 'dodo' in vu: e.append('en 15 secondes, pas d\'action dodo')
    if ep.get('lieu') == 'parking' and 'carton' in vu: e.append('action carton : seulement dans la chambre')
    if ep.get('lieu') == 'chambre' and 'coffre' in vu: e.append('action coffre : seulement dans le parking')
    if not ({'coffre', 'carton'} & vu): e.append("l'oreiller neuf doit apparaître (action coffre au parking, carton dans la chambre)")
    ap = [i for i, r in enumerate(R) if r.get('action') in ('coffre', 'carton')]; dd = [i for i, r in enumerate(R) if r.get('action') == 'dodo']
    if any(r.get('qui') == 'nuqea' and (not ap or i < ap[0]) for i, r in enumerate(R)): e.append("nuqea ne parle qu'après être apparu")
    po = [i for i, r in enumerate(R) if r.get('action') == 'sirene']; pq = [i for i, r in enumerate(R) if r.get('qui') == 'policier']
    if pq and (not po or po[0] != pq[0]): e.append('la première réplique du policier doit porter action sirene')
    if po and not pq: e.append('action sirene : il faut un policier qui parle')
    if dd and (dd[0] != len(R) - 1 or R[-1].get('qui') not in ['raplapla', *CASTING]): e.append("action dodo : seulement sur la dernière réplique, dite par raplapla ou un personnage du casting (les autres dorment)")
    if ep.get('lieu') == 'parking' and any(r.get('qui') == 'raplapla' and r.get('action') != 'dodo' for r in R): e.append("au parking, raplapla ne parle qu'à la fin (action dodo)")
    if len({r.get('qui') for r in R} & {'raplapla', *CASTING}) > 1: e.append('un seul objet vexé par sketch : raplapla OU un personnage du casting')
    tout = plat(' '.join(str(ep.get(k, '')) for k in ('accroche', 'ellipse', 'fin', 'fin2', 'legende')) + ' ' + ' '.join(ep.get('hashtags', []) + ep.get('commentaires', [])) + ' ' + ' '.join(r.get('texte', '') + ' ' + (r.get('propre') or '') for r in R))
    for nom, rg in (('santé', SANTE), ('gros mot en clair', GROS), ('sujet interdit', SENSIBLE)):
        if m := re.search(rg, tout): e.append(f'{nom} : « {m.group(0)} » est interdit')
    ac = ep.get('accroche', '').split('|')
    if not 1 <= len(ac) <= 2 or max(map(len, ac)) > 20: e.append('accroche : 1 ou 2 lignes de 20 caractères maximum, séparées par |')
    if 'nuqea' in plat(ep.get('fin', '') + ep.get('fin2', '')): e.append("fin et fin2 : ne répète pas le nom de la marque, il est déjà affiché au-dessus")
    if max(len(ep.get('fin', '')), len(ep.get('fin2', ''))) > 30: e.append('fin et fin2 : 30 caractères maximum')
    return e
if __name__ == '__main__':
    e = verifie(json.load(open(sys.argv[1])))
    for x in e: print('::error::' + x)
    print('Scénario conforme.' if not e else f'{len(e)} point(s) à corriger dans {sys.argv[1]}'); sys.exit(bool(e))
