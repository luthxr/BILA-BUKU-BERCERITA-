"""Muzik + bunyi kesan + suara -> wav. Semua muzik disintesis di sini. Guna: python bunyi.py <keluar.wav>"""
import sys, os, numpy as np, soundfile as sf
from scipy.signal import resample_poly, butter, sosfilt, fftconvolve
SR = 48000; D = float(os.environ.get('SAAT', 60)); N = int(SR * D); R = np.random.RandomState(4); H = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../aset/suara'); mz = np.zeros((N + SR * 4, 2)); fx = np.zeros_like(mz); vo = np.zeros_like(mz)
hz = lambda m: 440 * 2 ** ((m - 69) / 12); lp = lambda x, f: sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x); hp = lambda x, f: sosfilt(butter(2, f, 'high', fs=SR, output='sos'), x)
def letak(B, x, t, v=1, pan=0): i = int(t * SR); n = min(len(x), len(B) - i); B[i:i + n, 0] += x[:n] * v * np.cos((pan + 1) * np.pi / 4) * 1.41; B[i:i + n, 1] += x[:n] * v * np.sin((pan + 1) * np.pi / 4) * 1.41
def marimba(m, d=.9): t = np.arange(int(d * SR)) / SR; f = hz(m); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 5) + .35 * np.sin(2 * np.pi * 3.93 * f * t) * np.exp(-t * 16) + .08 * np.sin(2 * np.pi * 9.2 * f * t) * np.exp(-t * 40)) * np.minimum(1, t / .002)
def gitar(m, d=1.6):
    p = int(SR / hz(m)); b = lp(R.uniform(-1, 1, p), 4200); y = np.zeros(int(d * SR)); y[:p] = b
    for i in range(p, len(y), p): k = min(p, len(y) - i); s = y[i - p:i]; y[i:i + k] = (.996 * .5 * (s + np.roll(s, 1)))[:k]
    return y * np.exp(-np.arange(len(y)) / SR * 1.2) * 1.6
def lembut(m, d): t = np.arange(int(d * SR)) / SR; f = hz(m); e = np.minimum(1, t / .25) * np.minimum(1, (d - t) / .35); return sum(np.sin(2 * np.pi * f * k * (1 + dt) * t) / k ** 1.8 for k in (1, 2, 3) for dt in (-.0015, .0015)) * e * .5
def bass(m, d=.5): t = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * hz(m) * t + .4 * np.sin(2 * np.pi * hz(m) * t)) * np.exp(-t * 4) * np.minimum(1, t / .005)
def kompang(k=1): t = np.arange(int(.3 * SR)) / SR; return np.sin(2 * np.pi * (150 * k * t - 30 * np.exp(-t * 30) / 30)) * np.exp(-t * 17) + .22 * hp(R.randn(len(t)), 1500) * np.exp(-t * 60)
def maraca(): t = np.arange(int(.09 * SR)) / SR; return hp(R.randn(len(t)), 5500) * np.exp(-t * 55)
C, F_, G_, Am, Dm, E_ = (48, 52, 55), (53, 57, 60), (55, 59, 62), (57, 60, 64), (50, 53, 57), (52, 56, 59)
def lagu(t0, t1, bpm, kod, mel, gaya, v=1):
    b = 60 / bpm; t = t0; i = 0
    while t < t1 - .05:
        ch = kod[(i // 4) % len(kod)]; q = i % 4
        if q == 0:
            for n in ch: letak(mz, lembut(n + 12, min(b * 4.1, t1 - t + .4)), t, .045 * v)
        if gaya != 'sedih' and q in (0, 2): letak(mz, bass(ch[0] - 12 + (7 if q == 2 else 0)), t, .22 * v)
        for h in (0, .5):
            if t + h * b < t1: letak(mz, gitar(ch[int(i * 2 + h * 2) % 3] + (12 if gaya != 'licik' else 0)), t + h * b, (.10 if gaya != 'sedih' else .08) * v, .35)
        if gaya in ('riang', 'ramai'): letak(mz, kompang(1 if q in (0, 2) else 1.5), t, (.16 if gaya == 'ramai' else .09) * v, -.2); letak(mz, maraca(), t + b / 2, .05 * v, .4); (gaya == 'ramai') and letak(mz, kompang(1.5), t + b * .75, .09, .2)
        if gaya == 'licik': letak(mz, marimba(ch[0] - 0 + (0, 3, 2, 1)[q]), t, .16 * v)
        t += b; i += 1
    t = t0
    for m, l in mel * 8:
        if t >= t1 - .1: break
        if m: letak(mz, marimba(m + 12, 1.0), t, (.17 if gaya != 'sedih' else .12) * v, -.3); (gaya == 'ramai') and letak(mz, marimba(m + 24, .7), t, .06, .3)
        t += l * b
A = [(64, .5), (67, .5), (72, 1), (71, .5), (69, .5), (67, 1), (69, .5), (67, .5), (64, 1), (62, .5), (64, .5), (60, 1), (0, 0)]
A2 = [(67, .5), (69, .5), (67, .5), (64, .5), (65, 1), (69, 1), (67, .5), (65, .5), (62, .5), (64, .5), (60, 2)]
# bunyi kesan
def sapu(d=.55): n = int(d * SR); t = np.arange(n) / n; x = R.randn(n); return (lp(x, 1200) * (1 - t) + hp(lp(x, 5000), 1500) * t) * np.sin(np.pi * t) ** 2
def plop(f=500, u=2.2): t = np.arange(int(.14 * SR)) / SR; return np.sin(2 * np.pi * f * (t + (u - 1) * t * t * 4)) * np.exp(-t * 24)
def denting(t0, v=.09, base=84):
    for i, n in enumerate((0, 4, 7, 12, 16)): letak(fx, marimba(base + n, .8), t0 + i * .07, v, (-1) ** i * .5)
def ambil(k, H=H): a, sr = sf.read(f'{H}/{k}.wav'); a = resample_poly(a, SR, sr) if sr != SR else a; a = hp(a, 90 if k not in ('04', '13', '06', '07', '08', '09') else 150); return a / np.sqrt((a[np.abs(a) > .02] ** 2).mean()) * .12
def adun(keluar):
    ir = R.randn(int(1.1 * SR), 2) * np.exp(-np.arange(int(1.1 * SR)) / SR * 5.5)[:, None]; ir /= np.sqrt((ir ** 2).sum(0)); rv = lambda x, w: x + w * np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1)
    e = np.abs(vo).max(1); e = sosfilt(butter(1, 5, 'low', fs=SR, output='sos'), e); dk = 1 - .62 * np.clip(e / .05, 0, 1)
    m = rv(mz, .25) * dk[:, None] * .72 + rv(fx, .15) * .9 + rv(vo, .06) * 1.15; m = m[:N]; m[-int(.5 * SR):] *= np.linspace(1, 0, int(.5 * SR))[:, None]; m = np.tanh(m / np.abs(m).max() * 1.5) / np.tanh(1.5) * .9; sf.write(keluar, m, SR); print('OK', np.sqrt((m ** 2).mean()))
if __name__ == '__main__':
    import subprocess, json
    lagu(0, 3.05, 118, (C, G_), [(60, .5), (64, .5), (67, .5), (72, 1), (71, .5), (72, .5), (76, 1.5)], 'ramai', 1.15)
    lagu(3.05, 10.75, 96, (C, Am, F_, G_), A2, 'tenang', .8); lagu(10.75, 18.9, 112, (C, F_, G_, C), A + A2, 'riang', .9)
    lagu(18.9, 24.2, 90, (Am, E_), [(0, 4)], 'licik', .9); lagu(24.2, 32.8, 104, (F_, G_, C, Am), A2, 'riang', .8); lagu(32.8, 40.6, 72, (Am, Dm), [(69, 1), (67, .5), (64, 1.5), (65, 1), (64, .5), (62, 1.5), (0, 2)], 'sedih', 1.1)
    lagu(40.6, 47.7, 100, (F_, G_, C, C), A2, 'riang', .85); lagu(47.7, 53.6, 126, (C, F_, G_, C), A, 'ramai', 1.1); lagu(53.6, 58.6, 96, (F_, G_, C, G_), A2, 'tenang', .8)
    for n, d in ((60, 0), (64, .12), (67, .24), (72, .36), (76, .48)): letak(mz, marimba(n + 12, 1.6), 58.65 + d, .2); letak(mz, gitar(n, 2), 58.65 + d, .12, .3)
    for t in (3.05, 10.75, 32.8, 53.6): letak(fx, sapu(), t - .3, .30)
    for t in (.4, 1.0, 8.4, 54.75): letak(fx, plop(), t, .28)
    for i in range(11): letak(fx, lp(R.randn(1800), 900) * np.exp(-np.arange(1800) / 350), 10.95 + i * np.pi / 10, .35, -.5 + i * .05)
    for t0, t1, st in ((23.65, 24.5, .16), (38.05, 39.2, .17)):
        for t in np.arange(t0, t1, st): letak(fx, lp(R.randn(1500), 1100) * np.exp(-np.arange(1500) / 260), t, .30)
    letak(fx, plop(320, 3), 14.45, .3); denting(15.2); denting(28.65, .07); denting(42.2, .10); denting(47.0, .06); letak(fx, plop(240, .6), 41.8, .2)
    t = np.arange(int(.9 * SR)) / SR; letak(fx, np.sin(2 * np.pi * (170 * t - 45 * t * t)) * np.exp(-t * 3) * .5 + marimba(45, .9) * .5, 18.75, .22)
    # suara
    B = json.loads(subprocess.check_output(['node', '-e', "const b=require('./babak');console.log(JSON.stringify(b.DIALOG.map(d=>[d[0],d[2]])))"], cwd=os.path.dirname(os.path.abspath(__file__)))); PAN = {'03': .25, '12': .3, '04': -.25, '06': .1, '08': .15, '13': .05}
    for k, t in B: letak(vo, ambil(k), t, 1, PAN.get(k, 0))
    # sorakan ramai: salinan "Hore! Syabas" dengan nada berlainan
    h = ambil('13')
    for i in range(9): p = R.uniform(.72, 1.12); x = np.interp(np.arange(0, len(h) - 1, p), np.arange(len(h)), h); letak(vo, lp(x, 5000), 50.84 + R.uniform(0, .16), .20, R.uniform(-.9, .9))
    tp = np.zeros(int(2.9 * SR))
    for i in range(330): j = R.randint(0, len(tp) - 900); tp[j:j + 700] += hp(lp(R.randn(700), 3800), 700) * np.exp(-np.arange(700) / 90) * R.uniform(.3, 1)
    letak(fx, tp * np.interp(np.arange(len(tp)), [0, 9000, len(tp) - 30000, len(tp)], [0, 1, 1, 0]), 50.95, .11)
    adun(sys.argv[1])
