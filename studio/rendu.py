"""Images de la vidéo : décor 3D (Three.js) + personnages 2D articulés + sous-titres, image par image.
Usage : python rendu.py episodes/x.json work/x [début fin]"""
import base64, sys, os, json, math, asyncio, http.server, threading, functools, random
import numpy as np
from persos import *
from rigx import place, held
W, H, FPS = 1080, 1920, 30
ICI = os.path.dirname(os.path.abspath(__file__))
COUL = {'kenzo': '#FFFFFF', 'plug': '#B9A6FF', 'raplapla': '#FFD24A', 'policier': '#8FD0FF', 'nuqea': '#9BF0D0', 'vendeur': '#FF9B6A'}
def E(u): u = max(0., min(1., u)); return u * u * (3 - 2 * u)
def seg(t, a, b): return E((t - a) / (b - a))
def back(t, a, b):
    u = max(0., min(1., (t - a) / (b - a))); return 1 + 2.4 * (u - 1) ** 3 + 1.4 * (u - 1) ** 2
def L2(a, b, u): return (lerp(a[0], b[0], u), lerp(a[1], b[1], u))
def nz(t, p, f=1.): return math.sin(t * 1.3 * f + p) * .6 + math.sin(t * 2.9 * f + p * 1.7) * .3
def proj(c, p):
    pos = np.array(c[:3], float); f = np.array(c[3:6], float) - pos; f /= np.linalg.norm(f); r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f); d = np.array(p, float) - pos
    z = max(.05, d @ f); t = math.tan(math.radians(20)); return ((d @ r) / (z * t * W / H) * .5 + .5) * W, (.5 - (d @ u) / (z * t) * .5) * H, z
def ech(c, p, h, units):
    x, y, _ = proj(c, p); _, y2, _ = proj(c, (p[0], p[1] + h, p[2])); return x, y, (y - y2) / units
class Film:
    def __init__(s, ep, tl):
        s.ep, s.tl = ep, tl; s.L = tl['lignes']; s.lieu = ep['lieu']; s.T = tl['duree']
        a = lambda n: next((l['pre'] for l in s.L if l.get('action') == n), 1e9)
        s.t_ouv = min(a('coffre'), a('carton')); s.t_pol = a('sirene'); s.t_dodo = a('dodo'); s.t_live = a('live')
        s.hum = [q for q in dict.fromkeys(l['qui'] for l in s.L) if q in HUM and q != 'policier']; s.pol = any(l['qui'] == 'policier' for l in s.L)
        if s.lieu == 'parking' and 'plug' not in s.hum: s.hum.append('plug')
        if s.lieu == 'kebab' and 'vendeur' not in s.hum: s.hum.append('vendeur')
        if 'kenzo' not in s.hum: s.hum.insert(0, 'kenzo')
        s.hum.sort(key=['kenzo', 'plug', 'vendeur'].index); s.vieux = next((l['qui'] for l in s.L if l['qui'] == 'raplapla' or l['qui'] in CASTING), None); s.rap = bool(s.vieux); s.nuq_parle = any(l['qui'] == 'nuqea' for l in s.L)
    def ligne(s, t):
        k = 0
        for i, l in enumerate(s.L):
            if t >= l['pre']: k = i
        return k
    def bouche(s, q, t):
        m = s.tl['bouches'].get(q); i = int(t * FPS); return m[i] if m and 0 <= i < len(m) else 0.
    def pos(s, q, t):
        p = seg(t, s.t_pol, s.t_pol + .5)
        if s.lieu == 'parking': d = {'kenzo': (lerp(-.6, -.8, p), 0, .42), 'plug': (lerp(.6, .0, p), 0, lerp(.35, .5, p)), 'policier': (lerp(2.4, .78, back(t, s.t_pol + .1, s.t_pol + .7)), 0, .45), 'raplapla': (.0, .98, .1), 'nuqea': (0, .93, -.35)}
        elif s.lieu == 'kebab': d = {'kenzo': (-.65, 0, .65), 'vendeur': (.62, 0, -1.85), 'raplapla': (-.08, 1.02, -1.05), 'nuqea': (.05, 1.62, -1.05)}
        else: d = {'kenzo': (-.58, 0, .75), 'plug': (.62, 0, .6), 'policier': (lerp(2.4, .75, back(t, s.t_pol + .1, s.t_pol + .7)), 0, .7), 'raplapla': (.12, .86, -.5), 'nuqea': (.55, .72, .5)}
        if q in CASTING: return d['raplapla'] if s.lieu == 'chambre' else (0, .34, .95)
        return d[q]
    def cam(s, t):
        k = s.ligne(t); l = s.L[k]; u = (t - l['pre']) / max(.5, l['fin'] - l['pre'])
        fin = s.tl['carte']
        if s.t_dodo <= t:
            parle = l['qui'] == s.vieux and t >= l['deb'] - .15 and l['texte']
            if parle: return [0, 1.05, 2.5 - .25 * u, 0, .62, .1] if s.lieu == 'parking' else [0, 1.22, 2.5 - .25 * u, -.05, .9, .22] if s.lieu == 'kebab' else [0, 1.1, 2.9 - .25 * u, 0, .5, .4]
            v = (t - s.t_dodo) / 3
            return [0, 1.62, 3.1 - .15 * v, 0, .98, -.2] if s.lieu == 'parking' else [0, 1.55, 3.1 - .15 * v, 0, .85, -.1] if s.lieu == 'kebab' else [0, 2.0, 2.9 - .15 * v, 0, .75, -.8]
        gros = not (k == 0 and t < l['deb'] + .1) and not (l.get('action') and t < l['deb'] + .25)
        if gros and k and s.L[k - 1]['qui'] == l['qui'] and not l.get('action'): gros = k % 2 == 1
        if l.get('action') == 'coffre' and t < l['deb']:
            v = E((t - l['pre']) / 1.2); return [0, 1.55, 3.3 - .7 * v, 0, .98, -.3]
        if l.get('action') == 'carton' and t < l['deb']: return [.05, 1.55, 2.9 - .25 * u, .05, 1.35, -.18] if s.lieu == 'kebab' else [.35, 1.35, 3.1 - .3 * u, .6, .85, .4]
        if gros:
            x, y, z = s.pos(l['qui'], t); hh = {'kenzo': 1.42, 'plug': 1.52, 'policier': 1.46, 'vendeur': 1.46}.get(l['qui'], y)
            d = {'raplapla': 2.45, 'nuqea': 2.0}.get(l['qui'], 2.45 if l['qui'] in CASTING else 2.15); d -= .22 * u
            if l.get('jeu') in ('choque', 'colere'): d -= .3 * back(t, l['deb'], l['deb'] + .25)
            return [x * .72, hh + .02, z + d, x * .96, hh - .13, z]
        z = 6.3 if s.t_pol < 1e8 and t > s.t_pol else 5.3
        return [.12 * math.sin(t * .4), 1.45, z - .25 * u, 0, 1.12, 0]
    def expr(s, q, t, parle, l):
        base = {'kenzo': 'parano', 'plug': 'menace', 'policier': 'skeptic', 'vendeur': 'skeptic', 'raplapla': 'vexe', 'nuqea': 'fier'}.get(q) or getattr(CASTING[q], 'HUMEUR', 'colere')
        if t > s.t_ouv + .3 and q == 'kenzo': base = 'emerveille'
        if t > s.t_pol and q in ('kenzo', 'plug'): base = 'choque' if t < s.t_pol + 1.2 else 'worried'
        nom = l.get('jeu') if parle and l.get('jeu') in EX else base
        # l'humeur persiste un peu après la réplique
        e = ex(nom); ph = sum(map(ord, q)) * .13
        if (t + ph) % 3.1 < .1 and e['wide'] < .5: e['open'] *= .05
        sx = s.pos(l['qui'], t)[0]; me = s.pos(q, t)[0]
        if parle: e['lookx'] = (.0 if q == s.vieux else (-.7 if me > 0 else .7)); e['mouth'] = max(.02, s.bouche(q, t) * .95)
        else: e['lookx'] = max(-1, min(1, (sx - me) * 1.6)); e['mouth'] = e['mouth'] * .5 if nom == 'choque' else 0
        return e
    def humain(s, q, t, c, l):
        parle = l['qui'] == q and l['deb'] - .05 <= t <= l['fin'] + .1; e = s.expr(q, t, parle, l); m = s.bouche(q, t) if parle else 0
        x, y, z = s.pos(q, t); X, Y, S = ech(c, (x, y, z), HUM[q][1], 352); sx = -1 if x > 0 else 1; ph = len(q) * 1.7
        tr = 1.5 * math.sin(t * 38) if e['wide'] > .5 or (q == 'kenzo' and not parle and t < s.t_ouv) else 0
        aR, aL = (-8 + 3 * nz(t, ph), -12), (8 + 3 * nz(t, ph + 2), 12)
        rep = {'plug': ((-20, 62), (20, -62)), 'kenzo': ((-30, -125), (30, 125)) if s.t_ouv < t < s.t_pol else ((-8, -12), (8, 12))}.get(q, ((-8, -12), (8, 12)))
        if parle:
            g = min(1, (t - l['deb']) * 4); k = math.sin(t * 6.3 + ph)
            aR = (lerp(-8, -38 + 10 * k, g), lerp(-12, -95 + 22 * k, g)); aL = (lerp(8, 22 - 6 * k, g), lerp(12, 70 + 18 * k, g))
            if q == 'plug': aL = (18, 100 + 6 * k); aR = (-14, -118 + 5 * k)
            if q == 'policier': aR = (-20, -8); aL = (lerp(8, 62, g), lerp(12, 58 + 8 * k, g))
            h = E(min((t - l['deb'] + .05) * 5, (l['fin'] + .1 - t) * 5)); aR = L2(rep[0], aR, h); aL = L2(rep[1], aL, h)   # entrée et sortie de geste douces
        elif q == 'plug': aR, aL = (-20, 62), (20, -62)
        elif q == 'kenzo' and t > s.t_ouv and t < s.t_pol: aR, aL = (-30, -125 + 4 * nz(t, 1)), (30, 125)
        if s.t_pol < t < s.t_dodo and q in ('kenzo', 'plug') and not parle: r = back(t, s.t_pol + .3, s.t_pol + .6); aR, aL = (lerp(-8, -150, r), lerp(-12, -25, r)), (lerp(8, 150, r), lerp(12, 25, r))
        svg = humain(q, e, q[:2] + 'x', head=2.5 * nz(t, ph) + 4 * m * math.sin(t * 8) + (-6 if parle and l.get('jeu') == 'menace' else 0), up=1.4 * nz(t, ph, .6) + tr * .6, armR=aR, armL=aL, turn=.35 * sx, armR_front=parle, armL_front=parle or q == 'policier')
        return place(svg, X + tr, Y - 3 * abs(math.sin(t * 8)) * m * S, S, turn=.35 * sx)
    def coussin(s, q, t, c, l, p=None, larg=.62, rot=0, ecrase=0):
        parle = l['qui'] == q and l['deb'] - .05 <= t <= l['fin'] + .1; p = p or s.pos(q, t); X, Y, S = ech(c, p, larg, 280); m = s.bouche(q, t) if parle else 0
        e = s.expr(q, t, parle, l) if (q == s.vieux or s.nuq_parle) else None
        r = rot + (6 * math.sin(t * 9) * m if parle else 1.5 * nz(t, 2)); b = -30 * m * S * abs(math.sin(t * 9))
        return f'<ellipse cx="{X:.0f}" cy="{Y+66*S:.0f}" rx="{120*S:.0f}" ry="{12*S:.0f}" fill="#000" opacity=".25"/><g transform="translate({X:.1f} {Y+b:.1f}) rotate({r:.2f}) scale({S*(1-.05*m):.3f} {S*(1+.12*m):.3f})">{oreiller(q, e, ecrase)}</g>'
    def rayons(s, X, Y, R, a, t):
        g = ''.join(f'<path d="M0 0 L{R*math.cos(k):.0f} {R*math.sin(k):.0f} L{R*math.cos(k+.2):.0f} {R*math.sin(k+.2):.0f}Z"/>' for k in np.arange(12) * math.pi / 6 + t * .35)
        return f'<g transform="translate({X:.0f} {Y:.0f})" fill="#FFE9A0" opacity="{.34*a:.2f}">{g}</g><circle cx="{X:.0f}" cy="{Y:.0f}" r="{R*.62:.0f}" fill="url(#hal)" opacity="{a:.2f}"/>'
    def dodo(s, t, c, l):
        o = ''; ys = proj(c, (0, .74, .0) if s.lieu == 'parking' else (0, .72, -.1) if s.lieu == 'kebab' else (0, .72, -.45))[1]
        X, Y, S = ech(c, (0, 1.02, -.5) if s.lieu == 'parking' else (0, 1.02, -.35) if s.lieu == 'kebab' else (0, .95, -1.0), 1.5 if s.lieu == 'parking' else 1.2, 280); o += s.rayons(X, Y, 520, .55, t) + f'<g transform="translate({X:.0f} {Y-20:.0f}) scale({S:.3f})">{oreiller("nuqea", None)}</g>'
        qs = s.hum + (['policier'] if s.pol else []); n = len(qs)
        for i, q in enumerate(qs):
            x = (i - (n - 1) / 2) * (.47 if n > 2 else .6); zz = -.25 if s.lieu == 'parking' else -.1 if s.lieu == 'kebab' else -.75; br = math.sin(t * 2.1 + i * .9)
            A, B, SS = ech(c, (x, -.38 + .012 * br - (.06 if i == 1 and n > 2 else 0), zz), HUM[q][1] * .98, 352); e = ex('dodo'); e['mouth'] = .15 + .3 * max(0, br)
            o += place(humain(q, e, q[:2] + 'z', head=(14, -9, -15)[i % 3] + br * 2, up=(4, 0, -4)[i % 3]), A, B, SS)
            for j in range(3):
                u = ((t * .55 + i * .31 + j / 3) % 1); hx, hy, _ = proj(c, (x, 1.3, zz)); o += f'<text x="{hx+40+60*u:.0f}" y="{hy-60-190*u:.0f}" font-family="Pop" font-weight="900" font-size="{36+38*u:.0f}" fill="#fff" stroke="#1b1f3d" stroke-width="7" paint-order="stroke" opacity="{math.sin(math.pi*u):.2f}">Z</text>'
        o = f'<clipPath id="ck"><rect x="-400" y="-400" width="1900" height="{ys+400:.0f}"/></clipPath><g clip-path="url(#ck)">{o}</g>'
        if s.rap: o += s.coussin(s.vieux, t, c, l, (.0, .60, .3) if s.lieu == 'parking' else (0, .55, .55) if s.lieu == 'kebab' else (0, .5, .7), .52, -5, .3)
        return o
    def soustitre(s, t):
        for l in s.L:
            for m in l['mots']:
                if m['a'] <= t < m['z']:
                    mots = m['mots']; col = COUL.get(l['qui']) or CASTING[l['qui']].COULEUR; larg = sum(len(x['m']) + 1 for x in mots); fs = min(92, int(1500 / max(1, larg)) if larg > 15 else 92)
                    lig = [mots]; 
                    if larg > 15 and len(mots) > 1:
                        best = min(range(1, len(mots)), key=lambda j: abs(sum(len(x['m']) + 1 for x in mots[:j]) - larg / 2)); lig = [mots[:best], mots[best:]]; mx = max(sum(len(x['m']) + 1 for x in g) for g in lig); fs = min(92, int(1480 / max(1, mx)))
                    pop = 1 + .14 * (1 - min(1, (t - m['a']) / .1)); o = ''
                    for j, g in enumerate(lig):
                        sp = ''.join(f'<tspan fill="{"#FF4B4B" if x["m"].startswith("[BIP") else (col if t >= x["t"] else "#FFFFFF" if col != "#FFFFFF" else "#D9DCE6")}">{x["m"].replace("&","&amp;")}{" " if x is not g[-1] else ""}</tspan>' for x in g)
                        o += f'<text y="{j*fs*1.12:.0f}" text-anchor="middle" font-family="Pop" font-weight="900" font-size="{fs}" stroke="#11131B" stroke-width="{fs*.2:.0f}" stroke-linejoin="round" paint-order="stroke">{sp}</text>'
                    return f'<g transform="translate(520 1330) scale({pop:.3f})">{o}</g>'
        return ''
    def live(s, t):
        d0 = max(s.t_live, s.tl.get('titre_fin', 2.4)); a = seg(t, d0, d0 + .3); o = f'<g opacity="{a:.2f}"><rect x="60" y="250" width="170" height="66" rx="12" fill="#F0324B"/><text x="145" y="298" text-anchor="middle" font-family="Pop" font-weight="900" font-size="40" fill="#fff">LIVE</text><rect x="244" y="250" width="200" height="66" rx="12" fill="#000" opacity=".5"/><text x="344" y="297" text-anchor="middle" font-family="Pop" font-weight="700" font-size="36" fill="#fff">{int(12+ (t-s.t_live)**2*260)} vus</text>'
        com = s.ep.get('commentaires') or ['mdrrr', 'il est cramé', 'NON 😭', 'balance tout', 'la bave jpp']
        pas = max(1.2, (min(s.t_dodo, s.tl['carte']) - s.t_live - 1) / len(com))   # répartis sur tout le direct
        p = min(len(com) - 1, max(0, (t - s.t_live - .5) / pas))     # 3 commentaires visibles, sous les sous-titres
        for i, x in enumerate(com):
            d = t - s.t_live - .5 - i * pas
            if d > 0 and p - i < 2.9: o += f'<text x="60" y="{1650 - max(0, p - i) * 56:.0f}" font-family="Pop" font-weight="700" font-size="38" fill="#fff" stroke="#000" stroke-width="6" paint-order="stroke" opacity="{min(1, d*5, max(0, (2.9-(p-i))*3)):.2f}">{x.replace('&','et').replace('<','')}</text>'
        for j in range(8):
            u = (t * .5 + j * .137) % 1; o += f'<text x="{930+40*math.sin(u*9+j):.0f}" y="{1650-650*u:.0f}" font-size="{50+20*(j%3)}" fill="#ff4b6e" opacity="{(1-u):.2f}">♥</text>'
        return o + '</g>'
    def carte(s, t):
        u = t - s.tl['carte']; k = back(u, 0, .35); f = s.ep.get('fin', 'Mémoire de forme.'); p = s.ep.get('fin2', 'Casier vierge.')
        return (f'<rect width="1080" height="1920" fill="#1B1F3D"/>{s.rayons(540, 800, 1500, .5, t).split('<circle')[0]}<g transform="translate(540 800) rotate({3*math.sin(t*2):.1f}) scale({2.5*k:.3f})">{oreiller("nuqea", None)}</g>'
                f'<text x="540" y="1130" text-anchor="middle" font-family="Pop" font-weight="900" font-size="150" fill="#fff" opacity="{seg(u,.15,.35):.2f}">Nuqéa</text><text x="540" y="1230" text-anchor="middle" font-family="Pop" font-weight="800" font-size="62" fill="#FFD24A" opacity="{seg(u,.35,.55):.2f}">{f}</text><text x="540" y="1312" text-anchor="middle" font-family="Pop" font-weight="800" font-size="62" fill="#FFD24A" opacity="{seg(u,.9,1.05):.2f}">{p}</text>')
    def image(s, t):
        c = s.cam(t); k = s.ligne(t); l = s.L[k]; q = dict(ouvert=0 if t < s.t_ouv else back(t, s.t_ouv + .15, s.t_ouv + .8), police=0 if t < s.t_pol else (1 if t < s.t_dodo else 0), flick=(t < s.t_ouv or s.lieu == 'kebab'))
        o = '<radialGradient id="hal"><stop offset="0" stop-color="#FFF3C0" stop-opacity=".85"/><stop offset="1" stop-color="#FFD97A" stop-opacity="0"/></radialGradient><radialGradient id="vig" cx=".5" cy=".45" r=".8"><stop offset=".55" stop-opacity="0"/><stop offset="1" stop-opacity=".55"/></radialGradient>'
        if t >= s.tl['carte']: o += s.carte(t)
        else:
            if t >= s.t_dodo: o += s.dodo(t, c, l)
            else:
                if s.lieu == 'parking':
                    if t > s.t_ouv + .25:
                        X, Y, S = ech(c, s.pos('nuqea', t), .85, 280); ys = proj(c, (0, .70, -.2))[1]; a = seg(t, s.t_ouv + .3, s.t_ouv + .9)
                        o += f'<clipPath id="ck"><rect x="-400" y="-400" width="1900" height="{ys+400:.0f}"/></clipPath><g clip-path="url(#ck)">{s.rayons(X, Y, 900*S, a, t)}<g opacity="{a:.2f}">{s.coussin("nuqea", t, c, l, larg=.85)}</g></g>'
                elif s.lieu == 'chambre':
                    if t > s.t_ouv - .05:
                        X2, Y2, S = proj(c, s.pos('nuqea', t))[0], proj(c, s.pos('nuqea', t))[1], ech(c, s.pos('nuqea', t), .62, 200)[2]; o += s.rayons(X2, Y2, 480 * S, back(t, s.t_ouv, s.t_ouv + .5), t)
                    if s.rap: o += s.coussin(s.vieux, t, c, l, larg=.8)
                    if t > s.t_ouv - .05:
                        r = back(t, s.t_ouv, s.t_ouv + .5); x, y, z = s.pos('nuqea', t); X, Y, S = ech(c, (x, .0, z), .62, 200); bx = f'<g transform="translate({X:.0f} {Y:.0f}) scale({S:.3f})">'
                        o += bx + '<path d="M-100 -170 L-84 -196 H84 L100 -170Z" fill="#8a5f38"/></g>' + s.coussin('nuqea', t, c, l, (x, lerp(.4, y, r), z), .66) + bx + '<rect x="-100" y="-170" width="200" height="170" fill="#C8955C"/><rect x="-18" y="-170" width="36" height="170" fill="#E2B881"/><path d="M-100 -170 l-46 34 l0 14 l46 -30Z M100 -170 l46 34 l0 14 l-46 -30Z" fill="#B07E48"/></g>'
                elif s.lieu == 'kebab':
                    if t > s.t_ouv - .05:
                        x, y, z = s.pos('nuqea', t); X2, Y2, _ = proj(c, (x, y, z)); o += s.rayons(X2, Y2, 460, back(t, s.t_ouv, s.t_ouv + .5), t)
                    if s.rap: o += s.coussin(s.vieux, t, c, l, larg=.8)
                    if t > s.t_ouv - .05:
                        r = back(t, s.t_ouv, s.t_ouv + .5); x, y, z = s.pos('nuqea', t)
                        X, Y, S = ech(c, (x, 1.0, z), .44, 200); bx = f'<g transform="translate({X:.0f} {Y:.0f}) scale({S:.3f})">'
                        o += bx + '<path d="M-105 -170 L-85 -196 H85 L105 -170Z" fill="#a62622"/></g>'
                        o += s.coussin('nuqea', t, c, l, (x, lerp(1.1, y, r), z), .66)
                        o += bx + '<rect x="-100" y="-170" width="200" height="170" fill="#fff4e4"/>' + ''.join(f'<rect x="{-100+k*44}" y="-170" width="20" height="170" fill="#c83232"/>' for k in range(5)) + '<rect x="-100" y="-170" width="200" height="170" fill="none" stroke="#b52b28" stroke-width="4"/><rect x="-78" y="-96" width="156" height="46" rx="6" fill="#c83232"/><text x="0" y="-63" text-anchor="middle" font-family="Pop" font-weight="900" font-size="27" fill="#fff">FRITES XXL</text></g>'
                qs = sorted(s.hum + (['policier'] if s.pol and t > s.t_pol else []), key=lambda q: s.pos(q, t)[2])
                o += ''.join(s.humain(q, t, c, l) for q in qs)
                if s.lieu == 'parking' and s.vieux in CASTING: o += s.coussin(s.vieux, t, c, l, larg=.75)
            o += '<rect width="1080" height="1920" fill="url(#vig)"/>'
            if t > s.t_live and t < s.t_dodo: o += s.live(t)
            if s.t_dodo <= t < s.t_dodo + 1.5:
                r = back(t, s.t_dodo, s.t_dodo + .2); o += f'<g transform="translate(540 420) rotate(-4) scale({r:.3f})"><rect x="-370" y="-80" width="740" height="150" rx="20" fill="#FFD24A"/><text y="36" text-anchor="middle" font-family="Pop" font-weight="900" font-size="92" fill="#15181F">{s.ep.get("ellipse","3 H PLUS TARD")}</text></g>'
            if t < s.tl.get('titre_fin', 2.4) and s.ep.get('accroche'):
                r = 1.0 if t < .05 else 1 + .05 * math.sin(min(1, t / .25) * math.pi); a = 1 - seg(t, s.tl.get('titre_fin', 2.4) - .15, s.tl.get('titre_fin', 2.4)); lg = s.ep['accroche'].split('|'); fs = min(88, int(1500 / max(map(len, lg))))
                o += f'<g transform="translate(540 330) scale({r:.3f})" opacity="{a:.2f}">' + ''.join(f'<rect x="{-len(x)*fs*.33-34:.0f}" y="{i*fs*1.42-fs*.98:.0f}" width="{len(x)*fs*.66+68:.0f}" height="{fs*1.36:.0f}" rx="18" fill="#fff"/><text y="{i*fs*1.42:.0f}" text-anchor="middle" font-family="Pop" font-weight="900" font-size="{fs}" fill="#15181F">{x}</text>' for i, x in enumerate(lg)) + '</g>'
            o += s.soustitre(t)
            for l2 in s.L:
                if 0 <= t - l2['pre'] < .1 and l2.get('action') in ('sirene', 'dodo'): o += f'<rect width="1080" height="1920" fill="#fff" opacity="{.8*(1-(t-l2["pre"])/.1):.2f}"/>'
        return c, q, f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1920" width="1080" height="1920">{o}</svg>'
async def rendre(ep, tl, out, images):
    from playwright.async_api import async_playwright
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(s, *a): pass
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=ICI)); threading.Thread(target=srv.serve_forever, daemon=True).start()
    os.makedirs(out, exist_ok=True); F = Film(ep, tl)
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-accelerated-2d-canvas', '--disable-gpu-rasterization'])
        g = await b.new_page(viewport=dict(width=W, height=H)); g.on('pageerror', lambda e: print('ERREUR PAGE', e)); g.on('console', lambda m: print('CONSOLE', m.text[:300]) if m.type == 'error' else None)
        await g.goto(f'http://127.0.0.1:{srv.server_port}/scene.html?lieu={ep["lieu"]}'); await g.wait_for_function('window.READY===true', timeout=45000)
        for i in images:
            c, q, o = F.image(i / FPS); u = await g.evaluate('([t,c,q,o])=>window.R(t,c,q,o)', [i / FPS, c, q, o]); open(f'{out}/f{i:05d}.jpg', 'wb').write(base64.b64decode(u.split(',', 1)[1]))
        await b.close()
if __name__ == '__main__':
    ep = json.load(open(sys.argv[1])); d = sys.argv[2]; tl = json.load(open(f'{d}/chrono.json')); n = int(round(tl['duree'] * FPS))
    im = [int(float(x) * FPS) for x in sys.argv[4].split(',')] if len(sys.argv) > 4 and sys.argv[3] == 'test' else range(int(sys.argv[3]), min(n, int(sys.argv[4]))) if len(sys.argv) > 4 else range(n)
    asyncio.run(rendre(ep, tl, f'{d}/' + ('test' if len(sys.argv) > 3 and sys.argv[3] == 'test' else 'img'), im))
