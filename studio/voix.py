"""Voix gratuites, sans clé : Qwen3-TTS (Apache 2.0) sur le processeur de GitHub, à partir de 5 voix inventées (voix_ref/).
Usage : python voix.py episodes/x.json work/x bipee|propre"""
import sys, os, json, re, time, numpy as np, soundfile as sf
ICI = os.path.dirname(os.path.abspath(__file__)); SR = 24000
VITESSE = {'kenzo': 1.04, 'plug': 1.06, 'raplapla': 1.1, 'policier': 1.1, 'nuqea': 1.0}
MODELE = os.environ.get('TTS_MODELE', 'Qwen/Qwen3-TTS-12Hz-1.7B-Base')
def modele():
    if os.path.isdir(MODELE): return MODELE
    import time; from huggingface_hub import snapshot_download
    for k in range(7):       # Hugging Face limite parfois les téléchargements : on patiente
        try: return snapshot_download(MODELE, local_files_only=(k == 0))
        except Exception as e: print('modèle de voix : nouvel essai', type(e).__name__, flush=True); time.sleep(0 if k == 0 else 45 * k)
    raise SystemExit('Impossible de télécharger le modèle de voix. Relance le bouton 2 dans une heure.')
def texte(r, version): return (r.get('propre') or r['texte'].replace('[BIP]', '')) if version == 'propre' else r['texte']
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
        if q not in P: P[q] = m.create_voice_clone_prompt(ref_audio=f'{ICI}/voix_ref/{q}.wav', ref_text=refs[q])
        nb = len(re.findall(r'\w+', parle)); best = None
        for essai in range(4):   # une prise ratée (trop longue, trop courte) est refaite
            torch.manual_seed(11 + i * 7 + essai); w, sr = m.generate_voice_clone(text=parle, language='French', voice_clone_prompt=P[q], max_new_tokens=int(12.5 * (2.5 + nb * .75)))
            y = nettoie(np.asarray(w[0], float)); dur = len(y) / sr; att = .35 + nb * .33; note = abs(np.log(dur / att))
            if best is None or note < best[0]: best = (note, y)
            if note < .55: break
        y = accelere(best[1], VITESSE[q]); y = y / (np.sqrt(np.mean(y ** 2)) + 1e-9) * .1; y = np.tanh(y * 1.1) / 1.1
        sf.write(f'{d}/voix/{i}.wav', y, SR); print(f'{q:9} {len(y)/SR:4.1f}s  {t}   ({time.time()-t0:.0f} s)', flush=True)
if __name__ == '__main__':
    if sys.argv[1] == 'telecharger': print(modele())
    else: main(*sys.argv[1:4])
