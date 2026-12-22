"""Aperçu rapide d'un épisode, sans voix : contrôle le scénario, simule les durées, rend 10 images.
Usage : python studio/apercu.py <nom>  ->  out/apercu-<nom>.png"""
import sys, os, json, re, asyncio, glob
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); os.chdir(os.path.dirname(ICI))
import numpy as np, soundfile as sf
def main(n):
    from controle import verifie
    f = f'episodes/{n}.json'
    if not os.path.exists(f): raise SystemExit(f'ERREUR : {f} introuvable')
    ep = json.load(open(f)); e = verifie(ep)
    if e: raise SystemExit('ERREUR scénario : ' + ' ; '.join(e))
    from voix import texte, voix_de
    d = f'work/apercu-{n}'; os.makedirs(d + '/voix', exist_ok=True); rng = np.random.default_rng(1)
    for i, r in enumerate(ep['repliques']):
        z = voix_de(r)
        if not os.path.exists(f'{ICI}/voix_ref/{z}.wav'): raise SystemExit(f"ERREUR voix : studio/voix_ref/{z}.wav n'existe pas (réplique {i+1}, {r['qui']})")
        k = int(24000 * (.3 + .27 * len(re.findall(r'\w+', texte(r, 'bipee').replace('[BIP]', ''))))); sf.write(f'{d}/voix/{i}.wav', rng.standard_normal(k) * .08 * np.abs(np.sin(np.arange(k) / 2600)), 24000)
    import son; son.main(f, d, 'bipee'); c = json.load(open(d + '/chrono.json')); L = c['lignes']; ts = [.3] + [l['deb'] + .5 * (l['fin'] - l['deb']) for l in L] + [l['pre'] + .7 for l in L if l['action'] not in (None, 'rien')]
    ts = sorted(ts); ts = [ts[int(i)] for i in np.linspace(0, len(ts) - 1, min(10, len(ts)))]
    for x in glob.glob(d + '/test/*'): os.remove(x)
    import rendu; asyncio.run(rendu.rendre(ep, c, d + '/test', [int(t * 30) for t in ts]))
    import cv2; im = [cv2.resize(cv2.imread(x), (324, 576), interpolation=cv2.INTER_AREA) for x in sorted(glob.glob(d + '/test/*.jpg'))]
    if not im: raise SystemExit('ERREUR : aucune image')
    if min(x.std() for x in im) < 12: raise SystemExit('ERREUR : une image est presque vide')
    while len(im) % 5: im.append(im[0] * 0)
    os.makedirs('out', exist_ok=True); cv2.imwrite(f'out/apercu-{n}.png', cv2.vconcat([cv2.hconcat(im[i:i + 5]) for i in range(0, len(im), 5)])); print(f'OK {n} : {c["duree"]} s, planche dans out/apercu-{n}.png')
if __name__ == '__main__': main(sys.argv[1])
