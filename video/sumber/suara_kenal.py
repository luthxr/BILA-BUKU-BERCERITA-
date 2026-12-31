"""Suara perkenalan 24 watak. Setiap calon ditapis: dikesan Bahasa Melayu (bukan Indonesia), sebutan tepat, nada ikut umur, tak serupa watak lain.
Guna: python suara_kenal.py <VoxCPM2> <faster-whisper-small> <folder keluar> [no,...]"""
import sys, os, re, json, time, difflib, numpy as np, torch, soundfile as sf
from scipy.signal import resample_poly
MY = 'Malaysian Malay speaker from Kuala Lumpur. '; A = '../aset/suara/'
W = {
 1: ('ref:01', 90, 150, 'Assalamualaikum! Saya Pak Hikayat, pencerita Kampung Ilmu. Jom, kita berkenalan dengan orang kampung saya!'),
 2: ('A gentle eighty year old grandfather, slow, slightly hoarse soft voice', 85, 175, 'Saya Tok Wan. Umur dah tua, tapi hati masih muda. Ini keluarga saya.'),
 4: ('A sweet eighty year old grandmother, soft thin trembling loving voice, slow', 160, 270, 'Saya Nek Som, isteri Tok Wan. Kalau datang rumah nenek, mesti makan dulu, ya!'),
 16: ('A patient female school teacher, thirty years old, calm gentle clear voice', 175, 260, 'Saya Cikgu Nur, anak Tok Wan. Kalau awak tak faham, jangan malu nak tanya.'),
 11: ('A relaxed nineteen year old young man, male baritone voice, friendly, calm', 110, 210, 'Hai, saya Hud, adik Cikgu Nur. Petang nanti, jom main bola.'),
 5: ('A lively seventy year old woman, husky warm low elderly female voice, humorous', 140, 250, 'Saya Nek Yah. Masakan saya paling sedap dalam kampung ni, tau!'),
 15: ('A calm religious teacher, forty year old man, deep resonant soothing voice, slow', 85, 150, 'Assalamualaikum. Saya Ustaz Musa, anak Nek Yah. Jom kita mengaji sama-sama.'),
 10: ('A quiet shy sixteen year old teenage boy, soft low young male voice', 105, 220, 'Saya Harun, adik Ustaz Musa. Saya suka baca buku. Awak pun suka, kan?'),
 3: ('ref:09', 100, 190, 'Saya Tok Mat, ketua kampung. Kalau ada masalah, cari saja saya!'),
 14: ('A confident cheerful female teacher, thirty-five, crisp bright voice', 185, 280, 'Hello semua! Saya Teacher Ros, anak Tok Mat. Dah siap kerja sekolah?'),
 19: ('A strong confident father, thirty-eight year old man, deep firm friendly voice', 85, 155, 'Saya Abang Amir, abi Amar dan Amira. Bagi saya, keluarga nombor satu.'),
 20: ('A cheerful warm mother, thirty-five year old woman, smiling rich voice', 180, 270, 'Saya Akak Aminah, umi Amar dan Amira. Nak rasa kuih akak tak?'),
 6: ('A cheerful eight year old boy, high-pitched childish voice, energetic', 230, 400, 'Hai kawan-kawan! Saya Amar. Saya nak jadi anak yang jujur!'),
 8: ('A sweet seven year old girl, high-pitched bright childish voice', 240, 430, 'Saya Amira. Saya suka dengar cerita. Awak nak dengar tak?'),
 21: ('A cool relaxed young father, thirty year old man, casual laid-back mid voice', 95, 185, 'Yo, apa khabar? Saya Bro Hafiz, abi Nuh dan Nuha. Relaks saja, bro!'),
 22: ('A soft-spoken airy young woman, thirty years old, tender breathy light voice', 185, 290, 'Hai, saya Sis Diana, umi Nuh dan Nuha. Saya suka tanam pokok bunga.'),
 7: ('A curious six year old boy, squeaky high-pitched playful voice, excited', 240, 430, 'Hai! Nama saya Nuh. Saya nak jadi penyiasat. Siapa ambil biskut saya?'),
 9: ('A tiny five year old girl, very high-pitched shy cute voice, slow', 260, 470, 'Nama saya Nuha. Saya suka bunga. Cantik, kan?'),
 23: ('A mellow fifty-five year old man, slightly nasal relaxed voice, dry humour', 90, 175, 'Saya Pakcik Syah, ayah si kembar. Setiap pagi, saya baca surat khabar.'),
 24: ('A loud chatty fifty year old auntie, lively talkative high energetic voice', 190, 330, 'Saya Makcik Mariam, mak si kembar! Awak dah makan ke belum?'),
 12: ('A calm thoughtful seventeen year old girl, soft gentle young female voice', 190, 290, 'Saya Laili. Saya suka melukis. Nanti saya lukis gambar awak.'),
 13: ('A cheerful friendly young woman, clear articulate smiling voice, medium pitch, steady pace', 200, 350, 'Hai, nama saya Laila, kembar Laili. Jom ambil gambar. Satu, dua, tiga!'),
 17: ('ref:03', 90, 190, 'Saya Abu Durja. Saya ni orang baik. Betul, percayalah.'),
 18: ('A sly forty year old woman, low smooth sarcastic voice, slow and mysterious', 130, 240, 'Saya Ummu Sirna. Rahsia awak selamat dengan saya. Mungkin.'),
 99: ('ref:01', 90, 150, 'Itulah kami, keluarga Kampung Ilmu. Jumpa lagi dalam cerita akan datang!')}
if __name__ == '__main__':
    vox, wh, out = sys.argv[1:4]; ids = [int(x) for x in sys.argv[4].split(',')] if len(sys.argv) > 4 else list(W); os.makedirs(out + '/calon', exist_ok=True); torch.set_num_threads(4)
    from suara import VoxCPM
    from faster_whisper import WhisperModel
    from resemblyzer import VoiceEncoder
    m = VoxCPM.from_pretrained(vox, load_denoiser=False, optimize=False); w = WhisperModel(wh, device='cpu', compute_type='int8', cpu_threads=4); tl = torch.load; torch.load = lambda *a, **k: tl(*a, **{**k, 'weights_only': False}); ve = VoiceEncoder('cpu', verbose=False); torch.load = tl; sr = m.tts_model.sample_rate; J = out + '/pilihan.json'; P = json.load(open(J)) if os.path.exists(J) else {}
    nm = lambda s: re.sub(r'[^a-z ]', '', s.lower().replace('-', ' ').replace('1', 'satu').replace('2', 'dua').replace('3', 'tiga'))
    def nilai(a, tx, lo, hi, i):
        b = resample_poly(a, 1, sr // 16000).astype(np.float32); _, q = w.transcribe(b); L = dict(q.all_language_probs); s, _ = w.transcribe(b, language='ms'); t = ''.join(x.text for x in s); sm = difflib.SequenceMatcher(None, nm(tx).replace(' ', ''), nm(t).replace(' ', '')).ratio(); F = []
        for k in range(0, len(b) - 1024, 512):
            x = b[k:k + 1024]
            if np.sqrt((x ** 2).mean()) > .03: x = x - x.mean(); c = np.correlate(x, x, 'full')[1023:]; j = np.argmax(c[32:230]) + 32; (c[j] > .5 * c[0]) and F.append(16000 / j)
        f = float(np.median(F)) if F else 0; e = ve.embed_utterance(b); r = max([float(np.dot(e, v['e'])) for k, v in P.items() if k != str(i) and not (i == 99 and k == '1')] or [0]); ms, d = L.get('ms', 0), L.get('id', 0)
        sk = ms - 1.2 * d + 2.2 * sm - 1.2 * max(0, r - .80) * 5 - (0 if lo <= f <= hi else .8) ; return dict(ms=round(ms, 2), id=round(d, 2), tepat=round(sm, 2), nada=round(f), serupa=round(r, 2), skor=round(sk, 2), teks=t, e=[float(x) for x in e])
    for i in ids:
        ds, lo, hi, tx = W[i]; best = None
        for n in range(int(os.environ.get('CUBA', 5))):
            torch.manual_seed(100 * n + i + int(os.environ.get('BENIH', 0))); rf = A + ds[4:] + '.wav' if ds.startswith('ref:') else None; a = m.generate(text=('' if rf else f'({MY}{ds})') + tx, reference_wav_path=rf, cfg_value=2.0, inference_timesteps=10); v = nilai(a, tx, lo, hi, i); sf.write(f'{out}/calon/{i:02d}-{n}.wav', a, sr)
            if best is None or v['skor'] > best['skor']: best = v; sf.write(f'{out}/{i:02d}.wav', a, sr)
            if v['ms'] > .75 and v['tepat'] > .93 and v['serupa'] < .84 and lo <= v['nada'] <= hi: break
        P[str(i)] = best; json.dump(P, open(J, 'w')); print('SIAP', i, n + 1, {k: x for k, x in best.items() if k != 'e'}, flush=True)
