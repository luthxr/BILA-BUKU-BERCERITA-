"""Rakam semula suara dengan rujukan loghat Melayu Malaysia (FLEURS ms_my, CC-BY 4.0). Rujukan diubah nada & bentuknya dahulu supaya jadi suara watak, bukan salinan penutur.
Guna: python suara_tukar.py <VoxCPM2> <whisper> <folder keluar> <folder FLEURS> <pilihan.json> <no,...>"""
import sys, os, json, re, difflib, numpy as np, torch, soundfile as sf
from scipy.signal import resample_poly
import loghat
R0 = ['11042090566052877323.wav', '11280951977754092890.wav', '3976469395838451608.wav']; R2 = ['6635421845046221878.wav', '14229036625534463311.wav']
# no: rujukan, peratus nada, gaya, julat nada, teks
T = {4: (R0, 84, 'very old gentle grandmother, slow, slightly shaky, loving, dry close microphone', 150, 235, 'Saya Nek Som, isteri Tok Wan. Kalau datang rumah nenek, mesti makan dulu, ya!'),
 5: (R2, 76, 'cheeky elderly woman, husky, lively, dry close microphone', 135, 215, 'Saya Nek Yah. Masakan saya paling sedap dalam kampung ni, tau!'),
 22: (R2, 97, 'soft-spoken gentle young woman, tender, dry close microphone', 185, 270, 'Hai, saya Sis Diana, umi Nuh dan Nuha. Saya suka tanam pokok bunga.'),
 24: (R0, 95, 'friendly chatty middle-aged auntie, cheerful, dry close microphone', 185, 275, 'Saya Makcik Mariam, mak si kembar. Awak dah makan ke belum?')}
if __name__ == '__main__':
    vox, wh, out, fl, pj, ids = sys.argv[1:7]; os.makedirs(out, exist_ok=True); from suara import VoxCPM; from faster_whisper import WhisperModel; tl = torch.load; torch.load = lambda *a, **k: tl(*a, **{**k, 'weights_only': False}); from resemblyzer import VoiceEncoder; ve = VoiceEncoder('cpu', verbose=False); torch.load = tl
    m = VoxCPM.from_pretrained(vox, load_denoiser=False, optimize=False); w = WhisperModel(wh, device='cpu', compute_type='int8', cpu_threads=4); sr = m.tts_model.sample_rate; P = json.load(open(pj)); nm = lambda s: re.sub(r'[^a-z]', '', s.lower())
    for i in map(int, ids.split(',')):
        rs, pc, gaya, lo, hi, tx = T[i]; best = None
        for n in range(int(os.environ.get('CUBA', 5))):
            a, r = sf.read(f'{fl}/{rs[n % len(rs)]}'); a = resample_poly(a, 100, pc); a = a[:r * 9] / np.abs(a).max() * .7; rf = f'{out}/ruj{i:02d}-{n}.wav'; sf.write(rf, a, r)
            torch.manual_seed(300 + 10 * n + i); x = m.generate(text=f'({gaya})' + tx, reference_wav_path=rf, cfg_value=2.0, inference_timesteps=10); sf.write(f'{out}/{i:02d}-{n}.wav', x, sr); b = resample_poly(x, 1, sr // 16000).astype(np.float32); _, q = w.transcribe(b); L = dict(q.all_language_probs); s, _ = w.transcribe(b, language='ms', word_timestamps=True); s = list(s); t = ''.join(y.text for y in s); K = [(y.word, y.start, y.end) for z in s for y in z.words]
            tp = difflib.SequenceMatcher(None, nm(tx), nm(t)).ratio(); A, D = loghat.hujung_a(b, K); d, l = loghat.kering(x, sr); F = []
            for k in range(0, len(b) - 1024, 512):
                y = b[k:k + 1024]
                if np.sqrt((y ** 2).mean()) > .03: y = y - y.mean(); c = np.correlate(y, y, 'full')[1023:]; j = np.argmax(c[32:230]) + 32; (c[j] > .5 * c[0]) and F.append(16000 / j)
            f0 = float(np.median(F)) if F else 0; e = ve.embed_utterance(b); sm = max(float(np.dot(e, v['e'])) for k, v in P.items() if k != str(i)); v = dict(ms=round(L['ms'], 2), id=round(L['id'], 2), tepat=round(tp, 2), nada=round(f0), susut=round(d), lantai=round(l), a=round(A), t=round(D), serupa=round(sm, 2), teks=t)
            sk = L['ms'] - L['id'] + 3 * tp + min(d, 220) / 200 - max(l, -45) / 30 - (0 if lo <= f0 <= hi else .8) - max(0, sm - .8) * 6; print(i, n, round(sk, 2), v, flush=True)
            if best is None or sk > best[0]: best = (sk, n, e); sf.write(f'{out}/{i:02d}.wav', x, sr)
        P[str(i)]['e'] = [float(z) for z in best[2]]; print('PILIH', i, best[1], round(best[0], 2), flush=True)
    json.dump(P, open(out + '/pilihan.json', 'w'))
