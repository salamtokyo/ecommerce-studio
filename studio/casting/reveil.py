"""Exemple : le réveil sadique."""
COULEUR = '#FF9D9D'      # couleur de ses sous-titres (claire)
VOIX = 'policier'        # une voix existante : kenzo, plug, raplapla, policier, nuqea
HUMEUR = 'fier'          # humeur au repos
CARACTERE = "réveil sadique, il adore gâcher les nuits et se croit indispensable"
def dessin(visage):
    # Repère : centre (0,0), l'objet tient dans x de -140 à 140 et y de -110 à 110. L'ordre compte : le fond d'abord, le visage à la fin.
    pieds = '<path d="M-62 78 L-84 108 M62 78 L84 108" stroke="#8E1F2F" stroke-width="14" stroke-linecap="round"/>'
    cloches = '<circle cx="-56" cy="-76" r="30" fill="#F2C14E" stroke="#B98A22" stroke-width="5"/><circle cx="56" cy="-76" r="30" fill="#F2C14E" stroke="#B98A22" stroke-width="5"/><rect x="-7" y="-108" width="14" height="28" rx="6" fill="#8E1F2F"/>'
    corps = '<circle cx="0" cy="0" r="94" fill="#D6394F" stroke="#8E1F2F" stroke-width="6"/><circle cx="0" cy="0" r="76" fill="#FFF6E3"/>'
    reperes = ''.join(f'<rect x="-3" y="-72" width="6" height="13" rx="3" fill="#8E1F2F" transform="rotate({a})"/>' for a in range(0, 360, 30))
    # le visage fourni est centré sur (100, 95) : on le recentre et on l'agrandit. Garde cette ligne.
    return pieds + cloches + corps + reperes + f'<g transform="translate(-105 -100) scale(1.05)">{visage}</g>'
