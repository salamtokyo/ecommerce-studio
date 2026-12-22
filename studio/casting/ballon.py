"""Ballon de foot aigri et usé."""
import math

COULEUR = '#F4EEDD'
VOIX = 'raplapla'
HUMEUR = 'colere'
CARACTERE = "ballon de foot aigri et usé, il en veut au monde entier parce que tout le monde lui a tapé dedans toute sa vie"

def pentagone(cx, cy, r, rot):
    pts = []
    for k in range(5):
        a = math.radians(rot + k * 72)
        pts.append(f'{cx + r * math.cos(a):.1f},{cy + r * math.sin(a):.1f}')
    return ' '.join(pts)

def dessin(visage):
    creme, noir, gris, terre, sparadrap, plaie = '#F4EEDD', '#2B2621', '#45403A', '#C9AF8C', '#E8B768', '#B25A4A'
    bosse = (f'<circle cx="74" cy="-74" r="22" fill="{creme}" stroke="{noir}" stroke-width="6"/>'
             f'<path d="M56 -60 Q72 -72 86 -64" fill="none" stroke="{terre}" stroke-width="5" stroke-linecap="round"/>')
    pattes = (f'<path d="M-36 86 L-44 104 M36 86 L44 104" stroke="{noir}" stroke-width="12" stroke-linecap="round"/>'
              f'<ellipse cx="-52" cy="106" rx="17" ry="8" fill="{gris}" stroke="{noir}" stroke-width="5"/>'
              f'<ellipse cx="52" cy="106" rx="17" ry="8" fill="{gris}" stroke="{noir}" stroke-width="5"/>')
    corps = f'<circle cx="0" cy="0" r="96" fill="{creme}" stroke="{noir}" stroke-width="6"/>'
    taches = (f'<path d="M-88 -34 Q-70 -50 -56 -34 Q-50 -18 -66 -12 Q-84 -10 -90 -22Z" fill="{terre}"/>'
              f'<path d="M62 4 Q84 -8 90 10 Q86 30 68 28 Q56 22 62 4Z" fill="{terre}"/>'
              f'<path d="M-84 36 Q-68 28 -58 42 Q-56 56 -72 60 Q-86 56 -84 36Z" fill="{terre}"/>'
              f'<path d="M-6 -94 Q14 -90 20 -76 Q10 -68 -4 -74 Q-14 -84 -6 -94Z" fill="{terre}"/>')
    coutures = ''.join(
        f'<path d="M{52 * math.cos(math.radians(a)):.1f} {52 * math.sin(math.radians(a)):.1f} '
        f'L{94 * math.cos(math.radians(a)):.1f} {94 * math.sin(math.radians(a)):.1f}" '
        f'stroke="{noir}" stroke-width="5" stroke-linecap="round"/>'
        for a in (-54, 18, 90, 162, 234))
    pentagones = ''.join(
        f'<polygon points="{pentagone(74 * math.cos(math.radians(a)), 74 * math.sin(math.radians(a)), 21, a)}" '
        f'fill="{gris}" stroke="{noir}" stroke-width="5" stroke-linejoin="round"/>'
        for a in (-90, -18, 54, 126, 198))
    rayures = (f'<path d="M-74 58 l10 -8 M-64 66 l10 -8 M-54 72 l10 -8" stroke="{terre}" '
               f'stroke-width="4" stroke-linecap="round"/>')
    cicatrice = (f'<path d="M42 54 L64 68" stroke="{noir}" stroke-width="4" stroke-linecap="round"/>'
                 f'<path d="M46 48 L52 60 M54 53 L60 65 M60 59 L66 71 M66 63 L72 75" stroke="{plaie}" stroke-width="3.5" stroke-linecap="round"/>')
    pansement = (f'<g transform="rotate(24 -88 8)"><rect x="-108" y="-2" width="40" height="20" rx="5" '
                 f'fill="{sparadrap}" stroke="{noir}" stroke-width="5"/>'
                 f'<circle cx="-99" cy="8" r="2.2" fill="{terre}"/><circle cx="-77" cy="8" r="2.2" fill="{terre}"/></g>')
    bras = (f'<path d="M-92 44 Q-98 72 -64 80 L16 72" fill="none" stroke="{noir}" stroke-width="20" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M-92 44 Q-98 72 -64 80 L16 72" fill="none" stroke="{gris}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M92 44 Q98 72 64 80 L-16 72" fill="none" stroke="{noir}" stroke-width="20" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M92 44 Q98 72 64 80 L-16 72" fill="none" stroke="{gris}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<circle cx="16" cy="72" r="10" fill="{gris}" stroke="{noir}" stroke-width="5"/>'
            f'<circle cx="-16" cy="72" r="10" fill="{gris}" stroke="{noir}" stroke-width="5"/>')
    return (bosse + pattes + corps + taches + coutures + pentagones + rayures + cicatrice + pansement + bras
            + f'<g transform="translate(-105 -100) scale(1.05)">{visage}</g>')
