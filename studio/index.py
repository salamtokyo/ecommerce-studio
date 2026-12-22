"""Écrit out/index.json : la liste des vidéos affichée par l'appli."""
import json, pathlib, struct, time
def secondes(f):
    """Durée lue dans l'en-tête mp4 (évite d'installer ffmpeg juste pour ça)."""
    b = f.read_bytes(); i = b.rfind(b'mvhd')
    if i < 0: return 0
    u, d = struct.unpack('>IQ', b[i+24:i+36]) if b[i+4] else struct.unpack('>II', b[i+16:i+24])
    return d / u if u else 0
O = pathlib.Path(__file__).resolve().parent.parent / 'out'; anc = {}
try: anc = {v['id']: v for v in json.loads((O / 'index.json').read_text())}
except Exception: pass
L = []
for f in O.glob('*.mp4'):
    n = f.stem; base = n.removesuffix('-propre')
    try: e = json.loads((O / f'{base}.json').read_text())
    except Exception: continue
    d = secondes(f) or anc.get(n, {}).get('duree', 0)
    a = anc.get(n, {}); taille = f.stat().st_size
    L.append(dict(id=n, titre=e.get('accroche', n).replace('|', ' '), idee=e.get('idee', ''), format=e.get('format', 'vertical'), duree=round(d) or a.get('duree', 0), propre=n != base, legende=e.get('legende', ''), hashtags=e.get('hashtags', []), date=a.get('date') if a.get('taille') == taille else int(time.time()), taille=taille, essai=bool(e.get('essai')), script=[[r['qui'], r['texte'] if n == base else r.get('propre') or r['texte']] for r in e['repliques']]))
L.sort(key=lambda v: -v['date']); (O / 'index.json').write_text(json.dumps(L, ensure_ascii=False)); print(len(L), 'vidéos')
