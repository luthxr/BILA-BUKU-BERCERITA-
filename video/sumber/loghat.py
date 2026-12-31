"""Ukur loghat Melayu (hujung -a jadi 'ə') dan kekeringan rakaman (tiada gema)."""
import re, numpy as np
from scipy.signal import resample_poly, lfilter
def formant(x):
    x = resample_poly(x, 5, 8); sr = 10000; x = lfilter([1, -.97], 1, x) * np.hamming(len(x)); r = np.correlate(x, x, 'full')[len(x) - 1:][:13]
    try: a = np.linalg.solve(np.array([[r[abs(i - j)] for j in range(12)] for i in range(12)]) + 1e-6 * r[0] * np.eye(12), r[1:])
    except Exception: return None
    z = np.roots(np.r_[1, -a]); z = z[z.imag > 0]; f = np.angle(z) * sr / 2 / np.pi; b = -np.log(np.abs(z)) * sr / np.pi; q = sorted(f[(f > 250) & (b < 400)]); return q[0] if q else None
def hujung_a(b, kata):
    """b: 16 kHz; kata: [(teks, mula, tamat)]. Nisbah F1 hujung -a terbuka kepada F1 /a/ di tengah kata: rendah = lebih Melayu Malaysia."""
    A, D = [], []
    for w, t0, t1 in kata:
        w = re.sub(r'[^a-z]', '', w.lower()); s = b[int(t0 * 16000):int(t1 * 16000)]
        if len(w) < 3 or len(s) < 2400: continue
        def F(x): return [v for v in (formant(x[j:j + 400]) for j in range(0, max(1, len(x) - 400), 160) if np.sqrt((x[j:j + 400] ** 2).mean()) > .015) if v]
        if w[-1] in 'ae' and w not in ('dua', 'ke', 'bola'): A += F(s[-int(.11 * 16000):])
        elif re.search(r'a[^aeiou]+$', w): D += F(s[int(len(s) * .45):int(len(s) * .8)])
    return (float(np.median(A)) if A else 0, float(np.median(D)) if D else 0)
def kering(a, sr):
    h = int(.01 * sr); e = 20 * np.log10(np.array([np.sqrt((a[i:i + h] ** 2).mean()) for i in range(0, len(a) - h, h)]) + 1e-6); p = np.percentile(e, 95); d = []
    for i in range(5, len(e) - 20):
        if e[i] > p - 12 and (np.diff(e[i:i + 12]) < 1.5).all() and e[i + 12] < e[i] - 10: d.append((e[i] - e[i + 12]) / .12)
    return (float(np.median(d)) if d else 0), float(np.percentile(e, 8) - p)
