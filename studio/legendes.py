import json, sys
e = json.load(open(sys.argv[1])); l, h = e.get('legende', ''), ' '.join(e.get('hashtags', []))
open(sys.argv[2], 'w').write(f"La même vidéo 9:16 va sur les quatre réseaux. Active l'étiquette « contenu IA » en publiant.\n\nTIKTOK\n{l} {h}\n\nINSTAGRAM REELS\n{l}\n\n{h}\n\nYOUTUBE SHORTS (titre)\n{(e.get('accroche', '').replace('|', ' ') + ' 💀 #shorts')[:95]}\n\nFACEBOOK\n{l}\n")
