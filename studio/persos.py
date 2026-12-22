"""Personnages : même moteur que Salam Tokyo (visages paramétriques, bras articulés), nouveaux looks."""
import math
from rigx import generic, pose, face, ex, mix, lerp, ik, arm_to, EX, GEO, BASE
GEO['g'].update(my=113)
EX.update(dodo=dict(open=.05, brow=-.2, smile=.3, mouth=.25, blush=.6), parano=dict(open=1.2, brow=.5, tilt=1, smile=-.7, sweat=1, blush=0),
  menace=dict(open=.6, brow=-.6, tilt=-1.2, smile=-.4, blush=0), choque=dict(wide=1, brow=1.2, smile=0, mouth=.9, blush=0), colere=dict(open=.85, brow=-.8, tilt=-1.5, smile=-.8, mouth=.6, blush=.2),
  vexe=dict(open=.55, brow=-.2, tilt=.8, smile=-.9, blush=0), fier=dict(open=.7, brow=.3, tilt=-.4, smile=.9, blush=.3), emerveille=dict(open=1.2, brow=.9, tilt=.4, smile=.8, mouth=.7, blush=.8), neutre=dict(open=.8, brow=0, smile=-.1, blush=0))
HUMEURS = ['neutre', 'parano', 'menace', 'choque', 'colere', 'vexe', 'fier', 'emerveille', 'happy', 'worried', 'laugh', 'skeptic', 'dodo']
from casting import CASTING
INK = '#1E1A17'
def _add(svg, avant='', apres=''): return svg.replace('<g id="FACE"></g>', avant + '<g id="FACE"></g>' + apres)
def kenzo(p):
    t = '#F28C38'
    ext = (f'<path d="M66 150 Q100 176 134 150 Q138 138 122 134 L78 134 Q62 138 66 150Z" fill="#D9742A"/><path d="M90 158 v26 M110 158 v26" stroke="#fff" stroke-width="4" stroke-linecap="round"/>'
           '<path d="M74 212 h52 l8 34 h-68z" fill="#D9742A"/><path d="M66 146 L132 226" stroke="#23262F" stroke-width="7"/><rect x="104" y="212" width="38" height="30" rx="8" fill="#23262F"/><rect x="110" y="219" width="26" height="4" rx="2" fill="#555B6B"/>')
    s = generic(p, skin='#D9A27A', hair='#211815', top=t, pants='#3A3F4C', shoe='#F4F4F0', hairstyle='bald', extra=ext)
    curls = ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#211815"/>' for x, y, r in [(68,58,13),(82,46,15),(100,41,16),(118,46,15),(132,58,13),(76,62,11),(92,57,12),(108,57,12),(124,62,11)])
    fade = '<path d="M60 88 Q58 66 70 58 L70 78 Q64 80 63 92Z M140 88 Q142 66 130 58 L130 78 Q136 80 137 92Z" fill="#3a2b25"/>'
    bags = ''.join(f'<path d="M{x-8} 101 q8 7 16 0" stroke="#8A5C74" stroke-width="3.2" fill="none" stroke-linecap="round"/>' for x in (85, 115))
    return _add(s, fade + curls, bags)
def plug(p):
    k = '#24262F'
    ext = ('<path d="M100 140 V262" stroke="#4A4E5C" stroke-width="3"/><path d="M74 208 h52 l8 36 h-68z" fill="#1A1C23"/><path d="M80 146 Q100 186 120 146" stroke="#F2C14E" stroke-width="6" fill="none"/><circle cx="100" cy="170" r="8" fill="#F2C14E"/><text x="100" y="174" text-anchor="middle" font-family="Pop" font-weight="900" font-size="10" fill="#7a5410">z</text>')
    s = generic(p, skin='#EBC5A8', hair='#3b2a20', top=k, pants='#1B1D24', shoe='#8B1E2B', hairstyle='bald', extra=ext)
    s = s.replace(f'<g id="{p}Head">', f'<g id="{p}Head"><path d="M46 132 Q36 34 100 30 Q164 34 154 132 Q128 152 100 150 Q72 152 46 132Z" fill="#1A1C23"/>', 1)
    hood = f'<path fill-rule="evenodd" d="M46 126 Q38 34 100 30 Q162 34 154 126 Q140 142 126 138 Q140 116 137 88 Q134 58 100 56 Q66 58 63 88 Q60 116 74 138 Q60 142 46 126Z" fill="{k}"/><path d="M66 70 Q100 46 134 70 Q126 58 100 56 Q74 58 66 70Z" fill="#1E1A17" opacity=".5"/>'
    beard = '<path d="M68 104 Q72 134 100 137 Q128 134 132 104 Q126 118 114 119 L86 119 Q74 118 68 104Z" fill="#5b4030" opacity=".55"/>'
    sun = '<path d="M68 84 H132 L129 99 Q116 106 104 96 L100 91 L96 96 Q84 106 71 99Z" fill="#0E0F14"/><path d="M75 88 l9 0 l-6 9z M110 88 l9 0 l-6 9z" fill="#fff" opacity=".22"/>'
    return _add(s, beard, sun + hood)
def policier(p):
    ext = ('<rect x="62" y="244" width="76" height="13" fill="#11151F"/><rect x="92" y="243" width="16" height="15" rx="2" fill="#C9B06A"/><rect x="108" y="164" width="26" height="12" rx="2" fill="#fff"/><text x="121" y="173.5" text-anchor="middle" font-family="Pop" font-weight="800" font-size="7.6" fill="#1D2F5E">POLICE</text><path d="M74 160 l7 -4 l7 4 l-2 13 l-5 4 l-5 -4z" fill="#F2C14E"/><ellipse cx="100" cy="222" rx="42" ry="30" fill="#2B4580"/>')
    s = generic(p, skin='#F0BFA0', hair='#5a3a22', top='#2B4580', pants='#1D2B4F', shoe='#111', hairstyle='bald', extra=ext, tie='#11151F')
    cap = '<path d="M58 70 Q52 34 100 30 Q148 34 142 70 Q100 56 58 70Z" fill="#1D2F5E"/><path d="M58 70 Q100 54 142 70 L142 79 Q100 64 58 79Z" fill="#11151F"/><path d="M62 78 Q100 62 138 78 Q124 88 100 86 Q76 88 62 78Z" fill="#0B0E16"/><circle cx="100" cy="50" r="8" fill="#F2C14E"/>'
    mou = '<path d="M100 105 q-13 -6 -24 8 q13 5 24 -2 q11 7 24 2 q-11 -14 -24 -8Z" fill="#5a3a22"/>'
    return _add(s, '', cap + mou)
def vendeur(p):
    ext = ('<rect x="88" y="214" width="24" height="22" rx="2" fill="#DCD4C4" stroke="#B8AEA0" stroke-width="2"/>'
           '<path d="M74 226 q12 8 20 -2 q12 -12 26 -4" stroke="#C83232" stroke-width="3" fill="none"/>'
           '<ellipse cx="120" cy="242" rx="8" ry="5" fill="#D94A38" opacity=".85"/>'
           '<path d="M62 266 h76" stroke="#C83232" stroke-width="5"/>')
    s = generic(p, skin='#C68E68', hair='#2A211B', top='#2E2A28', pants='#1F2229', shoe='#15161B', hairstyle='bald', extra=ext, apron='#F2EDE2', headband='#C83232')
    cap = ('<path d="M56 62 Q60 30 100 24 Q140 30 144 62 L132 70 Q100 58 68 70Z" fill="#F7F4EC" stroke="#CFC8B8" stroke-width="3"/>'
           '<path d="M56 62 L44 74 L72 78 M144 62 L156 74 L128 78" fill="#E6E0D2" stroke="#CFC8B8" stroke-width="2.5"/>'
           '<path d="M74 50 Q100 40 126 50" stroke="#D94A38" stroke-width="4" fill="none"/>')
    mou = '<path d="M100 126 q-9 -4 -17 3 q9 3 17 -1 q8 4 17 -3 q-8 -7 -17 1Z" fill="#2A211B"/>'
    return _add(s, '', cap + mou)
HUM = {'kenzo': (kenzo, 1.74), 'plug': (plug, 1.86), 'policier': (policier, 1.8), 'vendeur': (vendeur, 1.78)}
def humain(nom, e, uid, **k):
    s = pose(HUM[nom][0](uid), uid, 'g', e, **k)
    return s
def oreiller(nom, e, ecrase=0.0):
    """Repère : largeur ~280, centre (0,0)."""
    sy = 1 - .25 * ecrase
    if nom in CASTING: return f'<g transform="scale(1 {sy:.3f})">{CASTING[nom].dessin(face("g", e) if e else "")}</g>'
    if nom == 'raplapla':
        b = ('<path d="M-120 -34 Q-150 -62 -112 -58 Q0 -30 108 -62 Q148 -66 124 -30 Q108 10 128 44 Q144 72 104 62 Q0 36 -106 66 Q-146 70 -124 38 Q-108 0 -120 -34Z" fill="#EFE3C4" stroke="#B9A67E" stroke-width="5"/>'
             '<ellipse cx="78" cy="20" rx="24" ry="14" fill="#D6C08A" opacity=".8"/><ellipse cx="-74" cy="30" rx="17" ry="10" fill="#D6C08A" opacity=".7"/><path d="M-98 -36 q20 14 8 30 M92 -42 q-16 14 -4 26 M-84 46 q20 -14 34 -6 M60 47 q14 -14 30 -8" stroke="#B9A67E" stroke-width="4" fill="none" stroke-linecap="round"/>'
             '<rect x="-96" y="-18" width="27" height="23" rx="3" fill="#C98F6B" transform="rotate(-12 -82 -6)"/><path d="M-92 -10 l18 6 M-88 2 l16 -12" stroke="#7a4f35" stroke-width="2.5"/>')
    else:
        b = ('<path d="M0 -46 Q-60 -80 -130 -60 Q-162 -48 -142 0 Q-162 54 -126 62 Q-60 76 0 46 Q60 76 126 62 Q162 54 142 0 Q162 -48 130 -60 Q60 -80 0 -46Z" fill="#fff" stroke="#BFD0E4" stroke-width="5"/>'
             '<path d="M-108 -40 q-16 40 0 80 M108 -40 q16 40 0 80" stroke="#D3DFEC" stroke-width="6" fill="none" stroke-linecap="round"/><ellipse cx="0" cy="4" rx="62" ry="36" fill="#E9F0F8"/>')
    f = '' if e is None else f'<g transform="translate(-122 -122) scale(1.22)">{face("g", e)}</g>'
    return f'<g transform="scale(1 {sy:.3f})">{b}{f}</g>'
