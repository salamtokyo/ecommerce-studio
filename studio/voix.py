"""Voix gratuites, sans clé : Qwen3-TTS (Apache 2.0) sur le processeur de GitHub, à partir de 5 voix inventées (voix_ref/).
Usage : python voix.py episodes/x.json work/x bipee|propre"""
import sys, os, json, re, time, numpy as np, soundfile as sf
ICI = os.path.dirname(os.path.abspath(__file__)); SR = 24000
from casting import CASTING
VITESSE = {'kenzo': 1.12, 'plug': 1.14, 'raplapla': 1.14, 'policier': 1.14, 'nuqea': 1.05}
MODELE = os.environ.get('TTS_MODELE', 'Qwen/Qwen3-TTS-12Hz-1.7B-Base')
def modele():
    if os.path.isdir(MODELE): return MODELE
    import time; from huggingface_hub import snapshot_download
    for k in range(7):       # Hugging Face limite parfois les téléchargements : on patiente
        try: return snapshot_download(MODELE, local_files_only=(k == 0))
        except Exception as e: print('modèle de voix : nouvel essai', type(e).__name__, flush=True); time.sleep(0 if k == 0 else 45 * k)
    raise SystemExit('Impossible de télécharger le modèle de voix. Relance le bouton 2 dans une heure.')
def texte(r, version): return (r.get('propre') or r['texte'].replace('[BIP]', '')) if version == 'propre' else r['texte']
CRIE = ('colere', 'choque')      # ces humeurs utilisent la voix qui explose (voix_ref/<perso>_crie.wav)
def voix_de(r): q = getattr(CASTING.get(r['qui']), 'VOIX', r['qui']); return q + '_crie' if r.get('jeu') in CRIE and os.path.exists(f'{ICI}/voix_ref/{q}_crie.wav') else q
def relief(y):
    """Mesure le jeu : variations de hauteur (demi-tons) + variations de volume. Plus c'est haut, moins c'est plat."""
    h = []; v = []
    for a in range(0, len(y) - 1200, 600):
        s = y[a:a + 1200]; e = np.sqrt(np.mean(s ** 2))
        if e < .012: continue
        v.append(20 * np.log10(e)); c = np.correlate(s, s, 'full')[1199:]; k = 50 + np.argmax(c[50:380])
        if c[k] > .45 * c[0]: h.append(12 * np.log2(SR / k))
    return (np.std(h) if len(h) > 3 else 0) + .35 * (np.std(v) if len(v) > 3 else 0)
_W = None
def compris(y, attendu):
    """Réécoute la prise : part du texte réellement compris (0 à 1)."""
    global _W
    import difflib; from scipy.signal import resample_poly
    if _W is None:
        from faster_whisper import WhisperModel
        try: _W = WhisperModel('small', device='cpu', compute_type='int8')
        except Exception as e: print('réécoute indisponible', type(e).__name__); _W = False
    if _W is False: return 1.
    n = lambda t: re.sub(r'\W+', '', t.lower()); s = _W.transcribe(np.concatenate([np.zeros(4000), resample_poly(y, 2, 3), np.zeros(4000)]).astype('float32'), language='fr', condition_on_previous_text=False)[0]
    return difflib.SequenceMatcher(None, n(' '.join(x.text for x in s)), n(attendu)).ratio()
def fluide(t):
    """Texte envoyé à la voix : on retire les virgules qui isolent un petit groupe (« Bon, tu me le montres, ton truc, »), elles faisaient des pauses."""
    def ph(p):
        g = p.split(','); o = g[0]
        for a, b in zip(g, g[1:]): o += ('' if min(len(re.findall(r'\w+', a)), len(re.findall(r'\w+', b))) < 4 else ',') + b
        return o
    return re.sub(r'\s+', ' ', ''.join(ph(p) for p in re.split(r'(?<=[.!?…])', t.replace('...', '…')))).strip()
def pauses(y, seuil=.05):
    """Plages silencieuses à l'intérieur de la réplique (début, fin en échantillons)."""
    e = np.convolve(np.abs(y), np.ones(360) / 360, 'same'); bas = e < e.max() * seuil; r = []; d = None
    for i in range(0, len(y), 60):
        if bas[i] and d is None: d = i
        if not bas[i] and d is not None:
            if d > 0: r.append((d, i))
            d = None
    return [(a, b) for a, b in r if b - a > .1 * SR]
def resserre(y):
    """Coupe les silences : 60 ms en milieu de phrase, 150 ms entre deux phrases."""
    o = []; p = 0; f = 240
    for a, b in pauses(y):
        garde = int((.15 if b - a > .3 * SR else .06) * SR); m = garde // 2
        x = y[p:a + m].copy(); x[-f:] *= np.linspace(1, 0, f)
        if o: x[:f] *= np.linspace(0, 1, f)
        o.append(x); p = b - (garde - m)
    x = y[p:].copy()
    if o: x[:f] *= np.linspace(0, 1, f)
    return np.concatenate(o + [x])
def nettoie(y):
    a = np.abs(y); k = 480; e = np.convolve(a, np.ones(k) / k, 'same'); v = np.where(e > e.max() * .035)[0]
    return y if not len(v) else y[max(0, v[0] - 700):v[-1] + 1600]
def accelere(y, f):
    import subprocess, tempfile
    a, b = tempfile.mktemp('.wav'), tempfile.mktemp('.wav'); sf.write(a, y, SR); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', a, '-af', f'atempo={f}', b], check=True); z, _ = sf.read(b); os.remove(a); os.remove(b); return z
def main(epf, d, version):
    import torch; from qwen_tts import Qwen3TTSModel
    torch.set_num_threads(os.cpu_count()); ep = json.load(open(epf)); os.makedirs(d + '/voix', exist_ok=True); refs = json.load(open(ICI + '/voix_ref/textes.json'))
    rapide = any(x in open('/proc/cpuinfo').read() for x in ('amx_bf16', 'avx512_bf16')) if os.path.exists('/proc/cpuinfo') else False
    t0 = time.time(); m = Qwen3TTSModel.from_pretrained(modele(), device_map='cpu', dtype=torch.bfloat16 if rapide else torch.float32); P = {}; print(f'modèle prêt en {time.time()-t0:.0f} s (bf16={rapide})', flush=True)
    for i, r in enumerate(ep['repliques']):
        t = texte(r, version).strip(); q = r['qui']
        parle = re.sub(r'\s*\[BIP\]\s*([!?.…]*)', r'\1', t).strip()
        if not re.search(r'\w', parle): sf.write(f'{d}/voix/{i}.wav', np.zeros(int(.05 * SR)), SR); continue
        z = voix_de(r)
        if z not in P: P[z] = m.create_voice_clone_prompt(ref_audio=f'{ICI}/voix_ref/{z}.wav', ref_text=refs[z])
        nb = len(re.findall(r'\w+', parle)); best = None; bonnes = 0
        for essai in range(5):   # on garde la plus jouée de 2 prises correctes
            torch.manual_seed(11 + i * 7 + essai); w, sr = m.generate_voice_clone(text=fluide(parle), language='French', voice_clone_prompt=P[z], temperature=.85, max_new_tokens=int(12.5 * (2.5 + nb * .75)))
            y = nettoie(np.asarray(w[0], float)); dur = len(y) / sr; att = .35 + nb * .33; ecart = abs(np.log(dur / att)); c = compris(y, parle) if ecart < .55 else 0; ok = c > .82; bonnes += ok; trous = sum(b - a for a, b in pauses(y)) / len(y); note = -.6 * relief(y) - 10 * c + 25 * trous if ok else 100 + ecart - 20 * c
            if best is None or note < best[0]: best = (note, y)
            if bonnes >= 2: break
        y = accelere(resserre(best[1]), VITESSE.get(q, 1.12)); y = y / (np.sqrt(np.mean(y ** 2)) + 1e-9) * (.135 if z.endswith('_crie') else .1); y = np.tanh(y * 1.1) / 1.1
        sf.write(f'{d}/voix/{i}.wav', y, SR); print(f'{q:9} {len(y)/SR:4.1f}s  {t}   ({time.time()-t0:.0f} s)', flush=True)
if __name__ == '__main__':
    if sys.argv[1] == 'telecharger': print(modele()); compris(np.zeros(24000), 'a')
    else: main(*sys.argv[1:4])
