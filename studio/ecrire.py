"""Idée en une phrase -> episodes/<nom>.json. IA gratuite : Gemini si la clé GEMINI_API_KEY existe, sinon Gemma 4 sur la machine GitHub (sans clé)."""
import json, os, re, sys, time, subprocess, urllib.request, unicodedata, pathlib
from controle import *
ICI = pathlib.Path(__file__).resolve().parent; EPI = ICI.parent / 'episodes'
S = lambda **k: dict(type='string', **k)
SCHEMA = dict(type='object', additionalProperties=False, required=['lieu', 'accroche', 'repliques', 'ellipse', 'fin', 'fin2', 'legende', 'hashtags', 'commentaires'], properties=dict(
    lieu=S(enum=LIEUX), accroche=S(), repliques=dict(type='array', minItems=4, maxItems=23, items=dict(type='object', additionalProperties=False, required=['qui', 'texte', 'propre', 'jeu', 'action'], properties=dict(qui=S(enum=QUI), texte=S(), propre=S(), jeu=S(enum=JEUX), action=S(enum=ACTIONS)))),
    ellipse=S(), fin=S(), fin2=S(), legende=S(), hashtags=dict(type='array', items=S(), minItems=2, maxItems=3), commentaires=dict(type='array', items=S(), minItems=0, maxItems=5)))
REG = {}      # réglages de l'appli : duree, format, lieu, vedette, ton
TONS = {'piquant': 'Ton PIQUANT : provocant et moqueur mais sans aucun gros mot, donc aucun [BIP].', 'cash': 'Ton CASH : insultes bipées, 1 à 3 [BIP].', 'trash': 'Ton SANS FILTRE : très agressif, humiliant et absurde, 3 ou 4 [BIP] (2 si la vidéo dure 15 secondes), sans jamais franchir les interdits absolus.'}
def consigne():
    rn, rx, mn, mx = DUREES[REG.get('duree', 30)]
    ex = '\n\n'.join((EPI / f'{n}.json').read_text() for n in ('mousse', 'hotel') if (EPI / f'{n}.json').exists())
    return f"""Tu écris des sketchs de {REG.get('duree', 30)} secondes environ, en français, pour une boutique d'oreillers.
{(ICI / 'regles.md').read_text()}
## Le produit (seuls faits permis)
{(ICI / 'produit.json').read_text()}
## Personnages ajoutés au casting (à utiliser seulement si l'idée parle d'eux, à la place de raplapla)
{chr(10).join(f'- {n} : {m.CARACTERE}' for n, m in CASTING.items()) or '- aucun'}
## Mise en scène disponible
- lieu "parking" : kenzo et plug devant une voiture. L'oreiller neuf est dans le coffre (action "coffre").
- lieu "chambre" : kenzo et raplapla (sur le lit). L'oreiller neuf sort d'un carton (action "carton"). plug peut aussi être là.
- action "sirene" : gyrophares, le policier débarque (sur sa première réplique). "live" : la scène devient un direct avec commentaires (remplis le champ "commentaires" avec 5 réactions courtes du public, affichées à l'écran, jamais lues dans les répliques).
- action "dodo" : coupe, tout le monde ronfle sur l'oreiller neuf ; seulement sur la DERNIÈRE réplique, dite par raplapla, vexé. "ellipse" est l'écriteau de cette coupe (ex. 3 H PLUS TARD).
- Chaque action sert une seule fois. Les autres répliques ont action "rien".
- "propre" : la même réplique sans gros mot si elle contient [BIP], sinon chaîne vide.
- C'est un dialogue : les personnages se répondent du tac au tac, jamais trois répliques de suite pour le même.
- LONGUEUR OBLIGATOIRE : {rn} à {rx} répliques, 16 mots maximum chacune, {mn} à {mx} mots en tout. Compte-les. Vise le milieu de la fourchette.{' Pas d action dodo : trop long pour 15 secondes.' if REG.get('duree') == 15 else ''}
- {TONS[REG.get('ton', 'cash')]}
- "accroche" : titre choc affiché dès la première image, 2 lignes de 20 caractères maximum séparées par |.
- "fin" et "fin2" : deux phrases très courtes sur l'écran final (30 caractères maximum), fin2 est la vanne.
- "legende" : une phrase drôle qui donne envie de taguer quelqu'un.
## Deux exemples du niveau attendu (ne les recopie pas, et ne copie pas leur longueur)
{ex}
Réponds uniquement avec le JSON."""
RELIT = ("Tu es l'auteur le plus drôle et le plus sévère de l'équipe. Réécris ce sketch en gardant la structure et l'idée : "
 "1) remplace chaque réplique molle ou explicative par une attaque, un aveu honteux ou une mauvaise foi, avec un détail ultra précis et visuel ; "
 "2) la première réplique doit accuser ou menacer, jamais saluer ; 3) la dernière réplique est une vraie chute, inattendue, qui retourne la situation ; "
 "4) français parlé impeccable, zéro faute de genre ou d'accord, y compris dans l'accroche ; 5) aucune phrase de publicité ; fin2 est une vanne liée au sketch. "
 "Garde les mêmes règles, contraintes et actions. Réponds uniquement avec le JSON complet.")
def par_opencode(modele, msgs, delai):
    """Modèles gratuits d'OpenCode, utilisés à travers OpenCode, dans un dossier vide et sans outil."""
    import tempfile; d = tempfile.mkdtemp(); t = '\n\n'.join(('' if m['role'] == 'system' else 'DEMANDE : ' if m['role'] == 'user' else 'TA VERSION PRÉCÉDENTE : ') + m['content'] for m in msgs)
    r = subprocess.run(['opencode', 'run', '-m', modele, t + "\n\nN'utilise aucun outil. Réponds uniquement avec l'objet JSON complet : lieu, accroche, repliques (qui, texte, propre, jeu, action), ellipse, fin, fin2, legende, hashtags, commentaires."], cwd=d, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=delai)
    o = re.sub(r'\x1b\[[0-9;]*m', '', r.stdout); i = o.find('{')
    if i < 0: raise RuntimeError((o + r.stderr)[-160:].replace('\n', ' '))
    ep = json.JSONDecoder().raw_decode(o[i:])[0]
    for k in SCHEMA['required']: ep.setdefault(k, [] if k in ('hashtags', 'commentaires', 'repliques') else '')
    for x in ep['repliques']: x.setdefault('action', 'rien'); x.setdefault('jeu', 'neutre')
    return {k: ep[k] for k in SCHEMA['required']}
def appel(url, cle, modele, msgs, schema, delai):
    if url == 'opencode': return par_opencode(modele, msgs, delai)
    b = dict(model=modele, messages=msgs, temperature=.9, response_format=dict(type='json_schema', json_schema=dict(name='sketch', schema=SCHEMA, strict=True)) if schema else dict(type='json_object'))
    if not cle: b.update(max_tokens=1800, chat_template_kwargs=dict(enable_thinking=False))
    q = urllib.request.Request(url + '/chat/completions', json.dumps(b).encode(), {'Content-Type': 'application/json', **({'Authorization': 'Bearer ' + cle} if cle else {})})
    t = json.load(urllib.request.urlopen(q, timeout=delai))['choices'][0]['message']['content']; return json.loads(t[t.find('{'):t.rfind('}') + 1])
def fournisseurs():
    k = os.environ.get('GEMINI_API_KEY')
    if k:
        for m in ('gemini-flash-latest', 'gemini-3-flash-preview'): yield m, 'https://generativelanguage.googleapis.com/v1beta/openai', k, 240
    import shutil
    if shutil.which('opencode') and not os.environ.get('LLAMA'):
        for m in ('big-pickle', 'deepseek-v4.1-flash-free', 'glm-5.3-flash-free', 'mimo-v2.6-flash-free'): yield 'opencode/' + m, 'opencode', '', 240
    if os.environ.get('LLAMA'):
        p = subprocess.Popen([os.environ['LLAMA'], '-m', os.environ['MODELE_LLM'], '--port', '8099', '-c', '9000', '-t', str(os.cpu_count()), '-np', '1', '--jinja'], stdout=open('/tmp/llama.log', 'w'), stderr=subprocess.STDOUT)
        for _ in range(180):
            try: urllib.request.urlopen('http://127.0.0.1:8099/health', timeout=3); break
            except Exception:
                if p.poll() is not None: print(open('/tmp/llama.log').read()[-1500:]); return
                time.sleep(2)
        yield 'gemma-4 (local)', 'http://127.0.0.1:8099/v1', '', 2400
def lit_reglages():
    try: r = json.loads(os.environ.get('REGLAGES') or '{}')
    except ValueError: r = {}
    REG['duree'] = r.get('duree') if r.get('duree') in DUREES else 30
    REG['format'] = r.get('format') if r.get('format') in ('vertical', 'carre', 'horizontal') else 'vertical'
    REG['ton'] = r.get('ton') if r.get('ton') in TONS else 'cash'
    REG['soustitres'] = r.get('soustitres') is not False
    if r.get('lieu') in LIEUX: REG['lieu'] = r['lieu']
    if r.get('vedette') in QUI: REG['vedette'] = r['vedette']
def main(idee, nom):
    lit_reglages()
    slug = lambda t: re.sub(r'[^a-z0-9]+', '-', plat(t)).strip('-'); nom = slug(nom) or slug(idee)[:28].strip('-') or 'video'; base = nom; k = 2
    while (EPI / f'{nom}.json').exists(): nom = f'{base}-{k}'; k += 1
    best = None
    for m, url, cle, delai in fournisseurs():
        sys_ = dict(role='system', content=consigne()); dem = dict(role='user', content='Idée : ' + idee[:600] + (f'\nLieu imposé : {REG["lieu"]}.' if REG.get('lieu') else '') + (f'\nPersonnage vedette imposé : {REG["vedette"]}, il doit parler le plus possible selon les règles du lieu.' if REG.get('vedette') else '') + ('\nUtilise l\'action "live" et remplis "commentaires".' if re.search(r'\b(live|direct)\b', plat(idee)) else ''))
        for passe in (1, 2):          # 1 = premier jet, 2 = réécriture plus drôle
            if passe == 2 and not best: break
            msgs = [sys_, dem] + ([dict(role='assistant', content=json.dumps(best, ensure_ascii=False)), dict(role='user', content=RELIT)] if passe == 2 else [])
            for essai in range(4 if passe == 1 else 2):
                try: ep = appel(url, cle, m, msgs, True, delai)
                except Exception as x: print(m, 'indisponible :', type(x).__name__, str(x)[:160], flush=True); break
                for r in ep['repliques']:
                    if not r.get('propre') or r['propre'] == r['texte']: r.pop('propre', None)
                ep = {**ep, **{k: REG[k] for k in ('duree', 'format', 'ton', 'soustitres')}}; e = verifie(ep)
                if REG.get('lieu') and ep['lieu'] != REG['lieu']: e.append('lieu imposé : ' + REG['lieu'])
                if REG.get('vedette') and not any(r.get('qui') == REG['vedette'] for r in ep['repliques']): e.append(REG['vedette'] + ' doit parler')
                if re.search(r'\b(live|direct)\b', plat(idee)) and not any(r['action'] == 'live' for r in ep['repliques']): e.append('mets action live sur la réplique où le direct commence')
                print(m, 'passe', passe, 'essai', essai + 1, e or 'conforme', flush=True)
                if not e: best = ep; break
                msgs = [sys_, dem, dict(role='assistant', content=json.dumps(ep, ensure_ascii=False)), dict(role='user', content='Corrige ces points et renvoie tout le JSON : ' + ' ; '.join(e))]
        if best: break
    if not best and not os.environ.get('LLAMA') and not os.environ.get('GEMINI_API_KEY'): print('Aucun modèle rapide disponible, on passe à l\'IA locale.'); sys.exit(3)
    if not best: raise SystemExit("::error::L'IA n'a pas réussi à écrire un scénario conforme. Relance avec une idée formulée autrement.")
    ep = dict(id=nom, idee=idee, **best); (EPI / f'{nom}.json').write_text(json.dumps(ep, ensure_ascii=False, indent=1)); (EPI / 'dernier.txt').write_text(nom); print(json.dumps(ep, ensure_ascii=False, indent=1))
    if o := os.environ.get('GITHUB_OUTPUT'): open(o, 'a').write(f'nom={nom}\n')
    if s := os.environ.get('GITHUB_STEP_SUMMARY'):
        open(s, 'a').write(f'## Scénario « {nom} »\n_Écrit par {m}_\n\n' + ''.join(f"- **{r['qui']}** : {r['texte']}\n" for r in ep['repliques']) + f"\nÉcran final : {ep['fin']} {ep['fin2']}\n\nÇa te plaît ? Lance le bouton 2. Sinon, corrige `episodes/{nom}.json` ou relance le bouton 1.\n")
    print(nom)
if __name__ == '__main__': main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else '')
