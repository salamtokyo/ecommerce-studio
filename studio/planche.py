"""Contrôle et planche d'un personnage du casting, sans voix ni 3D (quelques secondes).
Usage : python studio/planche.py <nom>   ->  out/planche-<nom>.png"""
import sys, os, re, asyncio, xml.dom.minidom
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
def main(nom):
    from casting import CASTING; pb = []
    if nom not in CASTING: raise SystemExit(f'ERREUR : studio/casting/{nom}.py introuvable')
    m = CASTING[nom]
    for k in ('COULEUR', 'VOIX', 'HUMEUR', 'CARACTERE', 'dessin'):
        if not hasattr(m, k): pb.append(f'il manque {k}')
    if pb: raise SystemExit('ERREUR : ' + ' ; '.join(pb))
    from persos import oreiller, ex, EX, HUMEURS
    if m.VOIX not in ('kenzo', 'plug', 'raplapla', 'policier', 'nuqea'): pb.append('VOIX inconnue')
    if m.HUMEUR not in HUMEURS: pb.append('HUMEUR inconnue, choix : ' + ', '.join(HUMEURS))
    if not re.fullmatch(r'#[0-9A-Fa-f]{6}', m.COULEUR): pb.append('COULEUR doit être du type #RRGGBB')
    marque = '<g id="VISAGE"/>'
    if marque not in m.dessin(marque): pb.append("dessin(visage) n'insère pas le visage")
    brut = m.dessin('')
    if re.search(r'<(script|image|foreignObject)|href|url\(http', brut): pb.append('balise interdite (script, image, lien)')
    try: xml.dom.minidom.parseString(f'<svg xmlns="http://www.w3.org/2000/svg">{brut}</svg>')
    except Exception as e: pb.append(f'SVG invalide : {e}')
    if pb: raise SystemExit('ERREUR : ' + ' ; '.join(pb))
    vues = [('au repos', m.HUMEUR, 0), ('colère', 'colere', .8), ('choqué', 'choque', .9), ('vexé', 'vexe', 0), ('fier', 'fier', .5), ('dodo', 'dodo', .1)]; g = ''
    for i, (t, h, b) in enumerate(vues):
        e = ex(h); e['mouth'] = b; g += f'<g transform="translate({250+(i%3)*500} {260+(i//3)*480}) scale(1.6)">{oreiller(nom, e)}</g><text x="{250+(i%3)*500}" y="{478+(i//3)*480}" text-anchor="middle" font-family="sans-serif" font-size="34" font-weight="700" fill="#fff">{t}</text>'
    page = f'<body style="margin:0"><svg xmlns="http://www.w3.org/2000/svg" width="1500" height="980" viewBox="0 0 1500 980"><rect width="1500" height="980" fill="#3B3F78"/>{g}</svg>'
    nu = f'<body style="margin:0;background:#0f0"><svg xmlns="http://www.w3.org/2000/svg" width="600" height="600" viewBox="-300 -300 600 600">{brut}</svg>'
    async def go():
        from playwright.async_api import async_playwright
        async with async_playwright() as p:
            b = await p.chromium.launch(); q = await b.new_page(viewport=dict(width=1500, height=980)); await q.set_content(page); os.makedirs('out', exist_ok=True); await q.screenshot(path=f'out/planche-{nom}.png')
            await q.set_viewport_size(dict(width=600, height=600)); await q.set_content(nu); d = await q.screenshot(type='png'); await b.close(); return d
    d = asyncio.run(go()); import io, matplotlib.image as mi
    a = mi.imread(io.BytesIO(d))[:, :, :3]; plein = ~((a[..., 0] < .05) & (a[..., 1] > .95) & (a[..., 2] < .05)); ys, xs = np.where(plein)
    if len(xs) < 9000: raise SystemExit('ERREUR : le dessin est vide ou beaucoup trop petit')
    x0, x1, y0, y1 = xs.min() - 300, xs.max() - 300, ys.min() - 300, ys.max() - 300; print(f'Boîte du dessin : x {x0} à {x1}, y {y0} à {y1}')
    if x0 < -165 or x1 > 165 or y0 < -135 or y1 > 135: pb.append('le dessin dépasse le cadre (x -140 à 140, y -110 à 110)')
    if x1 - x0 < 150 or y1 - y0 < 130: pb.append('le dessin est trop petit, remplis le cadre')
    if abs(x0 + x1) > 60 or abs(y0 + y1) > 60: pb.append("le dessin n'est pas centré sur (0,0)")
    vx = plein[250:340, 250:350].mean()
    if vx < .95: pb.append('il faut une surface pleine derrière le visage (zone centrale)')
    fond = a[270:330, 255:345].reshape(-1, 3).mean(0) @ [.3, .59, .11]
    if fond < .42: pb.append(f'zone du visage trop sombre ({fond:.2f}) : les yeux et la bouche sont noirs, il faut un fond clair au centre')
    if pb: raise SystemExit('ERREUR : ' + ' ; '.join(pb))
    print(f'OK : planche dans out/planche-{nom}.png')
if __name__ == '__main__': main(sys.argv[1])
