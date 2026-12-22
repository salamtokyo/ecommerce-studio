"""Articulated versions of Yusuf & Amira (same look as chars.py) with arm/head/torso groups the page can pose."""

def _faces_y(p, hair, lip):
    def f(name, eyes, brows, mouth):
        return f'<g id="{p}F-{name}" opacity="0">{eyes}{brows}{mouth}</g>'
    E = f'<circle cx="85" cy="92" r="4.5" fill="{hair}"/><circle cx="115" cy="92" r="4.5" fill="{hair}"/>'
    br = lambda a, b, c, d: (f'<path d="M77 {a} Q85 {b} 93 {a}" stroke="{hair}" stroke-width="4" stroke-linecap="round" fill="none"/>'
                             f'<path d="M107 {c} Q115 {d} 123 {c}" stroke="{hair}" stroke-width="4" stroke-linecap="round" fill="none"/>')
    return "".join([
        f("happy", E, br(80, 76, 80, 76), f'<path d="M89 108 Q100 118 111 108" stroke="{lip}" stroke-width="3.5" stroke-linecap="round" fill="none"/>'),
        f("confused", f'<circle cx="85" cy="92" r="5" fill="{hair}"/><circle cx="115" cy="93" r="4" fill="{hair}"/>',
          f'<path d="M77 75 Q85 68 93 75" stroke="{hair}" stroke-width="4" stroke-linecap="round" fill="none"/><path d="M107 83 Q115 81 123 79" stroke="{hair}" stroke-width="4" stroke-linecap="round" fill="none"/>',
          f'<ellipse cx="100" cy="112" rx="5" ry="6.5" fill="{lip}"/>'),
        f("worried", E,
          f'<path d="M77 80 Q85 76 93 72" stroke="{hair}" stroke-width="4" stroke-linecap="round" fill="none"/><path d="M107 72 Q115 76 123 80" stroke="{hair}" stroke-width="4" stroke-linecap="round" fill="none"/>',
          f'<path d="M90 114 Q95 108 100 112 Q105 108 110 114" stroke="{lip}" stroke-width="3.5" stroke-linecap="round" fill="none"/>'),
        f("shock", f'<circle cx="85" cy="91" r="7" fill="#fff" stroke="{hair}" stroke-width="2"/><circle cx="85" cy="91" r="2.6" fill="{hair}"/>'
                   f'<circle cx="115" cy="91" r="7" fill="#fff" stroke="{hair}" stroke-width="2"/><circle cx="115" cy="91" r="2.6" fill="{hair}"/>',
          br(72, 64, 72, 64), f'<ellipse cx="100" cy="113" rx="8" ry="10" fill="{lip}"/><ellipse cx="100" cy="118" rx="5" ry="3" fill="#E07A7A"/>'),
    ])


def yusuf_rig(p="y", top="#3E7D5E", pants="#2B2F3A", bag="#E8A0B4", shoe="#F4F1EA", tee="#FFFFFF"):
    skin, hair, lip = "#B07A55", "#1E1A17", "#6B3A28"
    def arm(side, sx):
        return (f'<g id="{p}Arm{side}"><rect x="{sx-11}" y="146" width="22" height="58" rx="11" fill="{top}"/>'
                f'<g id="{p}Fore{side}"><rect x="{sx-11}" y="192" width="22" height="54" rx="11" fill="{top}"/>'
                f'<rect x="{sx-11}" y="234" width="22" height="10" rx="5" fill="#000" fill-opacity="0.15"/>'
                + (f'<g id="{p}Item">'
                   f'<g id="{p}Chips"><g transform="translate(124 222) rotate(-12)"><rect x="0" y="0" width="54" height="70" rx="8" fill="#F2C14E"/>'
                   '<rect x="0" y="0" width="54" height="12" rx="6" fill="#D9932B"/><circle cx="27" cy="40" r="17" fill="#FFFFFF"/>'
                   '<text x="27" y="48" text-anchor="middle" font-size="22" font-weight="700" fill="#C8372D" font-family="sans-serif">豚</text></g></g>'
                   f'<g id="{p}Oni" opacity="0"><g transform="translate(128 212)"><path d="M24 0 Q32 0 46 30 Q52 44 40 46 L8 46 Q-4 44 2 30 Q16 0 24 0Z" fill="#FFFFFF" stroke="#E6DCCD" stroke-width="2"/>'
                   '<rect x="10" y="26" width="28" height="20" rx="3" fill="#24342B"/></g></g></g>' if side == "R" else "")
                + f'<circle cx="{sx}" cy="252" r="11" fill="{skin}"/></g></g>')
    return (
        f'<ellipse cx="100" cy="388" rx="62" ry="8" fill="#000" fill-opacity="0.12"/>'
        f'<rect x="69" y="252" width="30" height="116" rx="8" fill="{pants}"/><rect x="101" y="252" width="30" height="116" rx="8" fill="{pants}"/>'
        f'<rect x="58" y="360" width="44" height="20" rx="10" fill="{shoe}"/><rect x="98" y="360" width="44" height="20" rx="10" fill="{shoe}"/>'
        '<rect x="58" y="375" width="44" height="6" rx="3" fill="#000" fill-opacity="0.18"/><rect x="98" y="375" width="44" height="6" rx="3" fill="#000" fill-opacity="0.18"/>'
        f'<g id="{p}Up">'
        f'<rect x="62" y="136" width="76" height="126" rx="26" fill="{tee}"/>'
        f'<path d="M58 160 Q58 136 84 136 L94 136 L92 270 L64 270 Q58 270 58 262 Z" fill="{top}"/>'
        f'<path d="M142 160 Q142 136 116 136 L106 136 L108 270 L136 270 Q142 270 142 262 Z" fill="{top}"/>'
        '<path d="M84 136 L94 136 L88 160 Z" fill="#000" fill-opacity="0.15"/><path d="M116 136 L106 136 L112 160 Z" fill="#000" fill-opacity="0.15"/>'
        f'<line x1="72" y1="140" x2="128" y2="214" stroke="{bag}" stroke-width="7" stroke-linecap="round"/>'
        f'<rect x="108" y="200" width="42" height="28" rx="11" fill="{bag}"/><rect x="116" y="208" width="26" height="4" rx="2" fill="#000" fill-opacity="0.2"/>'
        + arm("L", 51) + arm("R", 149) +
        f'<g id="{p}Head"><rect x="88" y="116" width="24" height="26" rx="8" fill="{skin}"/>'
        f'<circle cx="60" cy="94" r="8" fill="{skin}"/><circle cx="140" cy="94" r="8" fill="{skin}"/><circle cx="100" cy="92" r="40" fill="{skin}"/>'
        f'<path d="M60 86 C56 48 82 34 106 36 C130 38 148 54 140 86 C136 72 128 66 116 64 C110 54 96 52 86 58 C74 62 64 72 60 86 Z" fill="{hair}"/>'
        f'<path d="M84 46 C92 30 116 30 124 42 C114 38 100 40 92 50 Z" fill="{hair}"/>'
        '<circle cx="74" cy="104" r="6" fill="#E07A5F" fill-opacity="0.35"/><circle cx="126" cy="104" r="6" fill="#E07A5F" fill-opacity="0.35"/>'
        + _faces_y(p, hair, lip) + '</g></g>'
    )


def amira_rig(p="a", hijab="#E8A0B4", coat="#F4E3D7", pants="#3A3A48", tote="#2F6B4F", shoe="#F4F1EA", inner="#FFFFFF"):
    skin, dark, lip = "#D9A27E", "#3A2A22", "#7A3B2E"
    def arm(side, sx):
        return (f'<g id="{p}Arm{side}"><rect x="{sx-10}" y="156" width="20" height="62" rx="10" fill="{coat}"/>'
                f'<g id="{p}Fore{side}"><rect x="{sx-10}" y="204" width="20" height="56" rx="10" fill="{coat}"/>'
                + (f'<g id="{p}Item"><g transform="translate(30 206) rotate(-8)"><rect x="0" y="0" width="30" height="52" rx="6" fill="#1E1A17"/>'
                   '<rect x="3" y="5" width="24" height="40" rx="3" fill="#BFE7FF"/><text x="15" y="31" text-anchor="middle" font-size="14" font-weight="700" fill="#C8372D" font-family="sans-serif">豚</text></g></g>'
                   if side == "L" else "")
                + f'<circle cx="{sx}" cy="266" r="10" fill="{skin}"/></g></g>')
    br = lambda a, b, c, d, e, f: (f'<path d="M82 {a} Q89 {b} 96 {c}" stroke="{dark}" stroke-width="3" stroke-linecap="round" fill="none"/>'
                                   f'<path d="M104 {d} Q111 {e} 118 {f}" stroke="{dark}" stroke-width="3" stroke-linecap="round" fill="none"/>')
    E = f'<circle cx="89" cy="97" r="4.3" fill="{dark}"/><circle cx="111" cy="97" r="4.3" fill="{dark}"/>'
    def f(name, brows, mouth, eyes=E):
        return f'<g id="{p}F-{name}" opacity="0">{eyes}{brows}{mouth}</g>'
    faces = "".join([
        f("happy", br(85, 82, 85, 85, 82, 85), f'<path d="M92 111 Q100 118 108 111" stroke="{lip}" stroke-width="3" stroke-linecap="round" fill="none"/>'),
        f("stern", br(80, 82, 86, 86, 82, 80), f'<path d="M93 114 L107 114" stroke="{lip}" stroke-width="3" stroke-linecap="round" fill="none"/>'),
        f("aha", br(82, 78, 82, 82, 78, 82), f'<path d="M91 110 Q100 123 109 110 Z" fill="{lip}"/>'),
        f("smug", br(85, 83, 85, 80, 75, 80), f'<path d="M93 112 Q103 117 110 108" stroke="{lip}" stroke-width="3" stroke-linecap="round" fill="none"/>',
          f'<path d="M85 98 Q89 95 93 98" stroke="{dark}" stroke-width="3" stroke-linecap="round" fill="none"/><circle cx="111" cy="97" r="4.3" fill="{dark}"/>'),
    ])
    return (
        '<ellipse cx="100" cy="388" rx="58" ry="8" fill="#000" fill-opacity="0.12"/>'
        f'<path d="M72 250 L99 250 L99 368 L66 368 Z" fill="{pants}"/><path d="M101 250 L128 250 L134 368 L101 368 Z" fill="{pants}"/>'
        f'<rect x="60" y="360" width="42" height="20" rx="10" fill="{shoe}"/><rect x="98" y="360" width="42" height="20" rx="10" fill="{shoe}"/>'
        '<rect x="60" y="375" width="42" height="6" rx="3" fill="#000" fill-opacity="0.18"/><rect x="98" y="375" width="42" height="6" rx="3" fill="#000" fill-opacity="0.18"/>'
        f'<g id="{p}Up">'
        f'<rect x="70" y="148" width="60" height="130" rx="14" fill="{inner}"/>'
        f'<path d="M58 156 Q60 140 90 140 L94 140 L92 300 L52 296 Z" fill="{coat}"/><path d="M142 156 Q140 140 110 140 L106 140 L108 300 L148 296 Z" fill="{coat}"/>'
        '<path d="M90 140 L94 140 L84 186 L80 176 Z" fill="#000" fill-opacity="0.14"/><path d="M110 140 L106 140 L116 186 L120 176 Z" fill="#000" fill-opacity="0.14"/>'
        f'<line x1="128" y1="160" x2="84" y2="236" stroke="{tote}" stroke-width="5" stroke-linecap="round"/><rect x="64" y="228" width="34" height="26" rx="9" fill="{tote}"/>'
        + arm("L", 52) + arm("R", 148) +
        f'<g id="{p}Head"><path d="M56 98 C50 38 150 38 144 98 L150 166 Q100 184 50 166 Z" fill="{hijab}"/>'
        f'<ellipse cx="100" cy="98" rx="31" ry="36" fill="{skin}"/><ellipse cx="100" cy="98" rx="32" ry="37" fill="none" stroke="#000" stroke-opacity="0.10" stroke-width="4"/>'
        '<circle cx="80" cy="107" r="5.5" fill="#E07A5F" fill-opacity="0.35"/><circle cx="120" cy="107" r="5.5" fill="#E07A5F" fill-opacity="0.35"/>'
        + faces + '</g></g>'
    )
