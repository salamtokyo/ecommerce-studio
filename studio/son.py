"""Chronologie + mixage : voix, bips, ambiance et bruitages fabriqués par calcul (aucune musique). Écrit chrono.json et son.wav"""
import sys, json, re, os, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
from voix import texte
SR = 24000; FPS = 30; BIP = .42
rng = np.random.default_rng(5)
def bruit(n): return rng.standard_normal(n)
def filt(y, a, b, o=2): return sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), y)
def T(d): return np.arange(int(d * SR)) / SR
def env(n, a, r): t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / r)
def bip(): t = T(BIP); y = np.sin(2 * np.pi * 1000 * t) * .16; k = 120; y[:k] *= np.linspace(0, 1, k); y[-k:] *= np.linspace(1, 0, k); return y
def boum(): t = T(1.1); return np.sin(2 * np.pi * (46 * t + 34 * (1 - np.exp(-t * 14)) / 14 * 2)) * np.exp(-t * 3.4) * .6 + filt(bruit(len(t)), 80, 700) * np.exp(-t * 26) * .5
def whoosh(d=.4): n = int(d * SR); return filt(bruit(n), 300, 2600) * np.sin(np.linspace(0, np.pi, n)) ** 2 * .35
def clonk(): n = int(.35 * SR); return filt(bruit(n), 150, 1200) * env(n, .001, .04) * 1.3 + np.sin(2 * np.pi * 95 * T(.35)) * env(n, .001, .09) * .5
def lueur(): t = T(1.5); return filt(bruit(len(t)), 5000, 9500) * np.sin(np.pi * t / 1.5) ** 2 * .16 * (1 + .6 * np.sin(2 * np.pi * 9 * t))
def sirene(d): t = T(d); f = np.where((t % .9) < .45, 435., 580.); y = np.sin(2 * np.pi * np.cumsum(f) / SR); y = np.tanh(2.2 * y) * .075; return y * np.minimum(1, t / .05) * np.exp(-t * .55)
def ronfle(d, p, h):
    t = T(d); c = ((t + p) % 3.0) / 3.0; e = np.where(c < .42, np.abs(np.sin(np.pi * c / .42)) ** 1.5, 0); s = np.where((c > .5) & (c < .85), np.sin(np.pi * (c - .5) / .35) ** 2, 0)
    trem = .5 + .5 * np.sign(np.sin(2 * np.pi * h * t + 1.5 * np.sin(2 * np.pi * 3 * t))); return filt(bruit(len(t)), 90, 620) * e * trem * .75 + filt(bruit(len(t)), 900, 2600) * s * .05
def grillon(d): t = T(d); return np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 21 * t) > 0) * ((t % .95) < .38) * .012
def grille(d): t = T(d); return filt(bruit(len(t)), 1800, 8500) * (.5 + .5 * np.sin(2 * np.pi * 6.3 * t)) * .021
def ambiance(lieu, d):
    t = T(d); b = np.cumsum(bruit(len(t))); b = filt(b, 45, 300); b = b / (np.std(b) + 1e-9)
    if lieu == 'parking': return b * .011 + sum(np.sin(2 * np.pi * f * t) * a for f, a in ((100, .006), (200, .004), (400, .0016))) * (1 + .3 * (np.sin(t * 37) * np.sin(t * 13.3) > .55))
    if lieu == 'kebab': return b * .006 + grille(d) + np.sin(2 * np.pi * 100 * t) * .005 + np.sin(2 * np.pi * 50 * t) * .004 * (1 + .3 * (np.sin(t * 37) * np.sin(t * 13.3) > .55))
    return b * .007 + grillon(d) * .5
def bouche(tr, n):
    h = SR // FPS; v = np.array([np.sqrt(np.mean(tr[i * h:(i + 1) * h] ** 2)) if (i + 1) * h <= len(tr) else 0 for i in range(n)]); p = np.percentile(v[v > 1e-3], 88) if (v > 1e-3).any() else 1; m = np.clip(v / p, 0, 1) ** .7; m[v < p * .1] = 0
    o = []; x = 0
    for a in m: x = a if a > x else x * .45 + a * .55; o.append(round(float(x), 3))
    return o
def main(epf, d, version):
    ep = json.load(open(epf)); L = []; t = .25; ev = []; pistes = {}; PRE = {'coffre': 1.15, 'sirene': .85, 'dodo': 3.0, 'carton': .8, 'live': .5}
    for i, r in enumerate(ep['repliques']):
        y, _ = sf.read(f'{d}/voix/{i}.wav'); txt = texte(r, version).strip(); a = r.get('action', 'rien'); pre = t; deb = t + PRE.get(a, 0); nb = txt.count('[BIP]') if version != 'propre' else 0
        dv = len(y) / SR; fin = deb + dv + nb * (BIP - .06) + 0
        mots = re.sub(r'\[BIP\]\s*[!?.…]*', '[BIP]', txt); mots = re.sub(r'\s+([!?:;»])', '\u00a0\\1', mots).split(' '); pd = [0 if m == '[BIP]' else len(re.sub(r'\W', '', m)) + 1.6 + (2.2 if re.search(r'[.,!?…]$', m) else 0) for m in mots]
        tw = []; c = deb; tot = sum(pd) or 1
        for m, p in zip(mots, pd): tw.append(dict(m=m, t=round(c, 3))); c += (BIP if m == '[BIP]' else dv * p / tot)
        gr = []; g = []
        for j, m in enumerate(tw):
            g.append(m); nx = tw[j + 1] if j + 1 < len(tw) else None
            if nx is None or sum(len(x['m']) + 1 for x in g) + len(nx['m']) > 24 or (re.search(r'[.,!?…]$', m['m']) and sum(len(x['m']) for x in g) > 7): gr.append(g); g = []
        gr = [dict(a=x[0]['t'] - .03, z=(gr[k + 1][0]['t'] - .03 if k + 1 < len(gr) else fin + .18), mots=x) for k, x in enumerate(gr)]
        bp = next((m['t'] for m in tw if m['m'] == '[BIP]'), None) if nb else None
        L.append(dict(qui=r['qui'], texte=txt, jeu=r.get('jeu'), action=a, pre=round(pre, 3), deb=round(deb, 3), fin=round(fin, 3), mots=gr))
        ev.append((deb, y, r['qui'], bp)); suiv = ep['repliques'][i + 1] if i + 1 < len(ep['repliques']) else {}
        t = fin + (.34 if suiv.get('action', 'rien') != 'rien' else .1 if suiv.get('qui') == r['qui'] else .16)
    carte = t + .25; duree = carte + 2.3; n = int(duree * SR) + SR; mix = np.zeros(n); vx = np.zeros(n)
    def pose(y, a, b=mix, g=1.): i = int(a * SR); k = min(n - i, len(y)); b[i:i + k] += y[:k] * g
    for deb, y, q, bp in ev:
        z = pistes.setdefault(q, np.zeros(n)); pose(y, deb, vx); pose(y, deb, z)
        if bp: pose(bip(), bp); pose(np.full(int(BIP * SR), .07), bp, z)
    fond = np.zeros(n); pose(ambiance(ep['lieu'], carte), 0, fond); td = next((l['pre'] for l in L if l['action'] == 'dodo'), None)
    for l in L:
        p = l['pre']
        if l['action'] == 'coffre': pose(clonk(), p + .1); pose(whoosh(.6), p + .15, g=.7); pose(lueur(), p + .35); pose(boum(), p + .4, g=.5)
        if l['action'] == 'carton': pose(whoosh(.3), p); pose(clonk(), p + .12, g=.6); pose(lueur(), p + .2); pose(grille(.9), p, g=1.2) if ep['lieu'] == 'kebab' else None
        if l['action'] == 'sirene': pose(sirene((td or carte) - p), p); pose(boum(), p, g=.6)
        if l['action'] == 'live': pose(clonk(), p, g=.3)
        if l['action'] == 'dodo': pose(boum(), p, g=.7); [pose(ronfle(carte - p - .1, x, h), p + .1, g=.6) for x, h in ((0, 27), (1.3, 34))]
    pose(whoosh(.35), carte - .12); pose(boum(), carte + .05, g=.55)
    e = np.convolve(np.abs(vx), np.ones(2400) / 2400, 'same'); duck = 1 - .55 * np.clip(e / .04, 0, 1); out = vx + (mix * duck) + fond * duck
    out = out[:int(duree * SR)]; out[-2400:] *= np.linspace(1, 0, 2400); out = np.tanh(out * 1.5) ; out *= .92 / np.abs(out).max(); sf.write(d + '/son.wav', out, SR)
    F = int(duree * FPS) + 2; json.dump(dict(duree=round(duree, 3), carte=round(carte, 3), titre_fin=min(2.6, L[1]['fin'] if len(L) > 1 else 2.4), lignes=L, bouches={q: bouche(z, F) for q, z in pistes.items()}), open(d + '/chrono.json', 'w'), ensure_ascii=False); print('durée', round(duree, 1), 's')
    if s := os.environ.get('GITHUB_STEP_SUMMARY'): open(s, 'a').write(f'Durée de la vidéo : {duree:.1f} s\n')
if __name__ == '__main__': main(*sys.argv[1:4])
