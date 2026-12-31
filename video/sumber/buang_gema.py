"""Buang gema (tolak ekor lewat dalam spektrum) dan potong senyap. Guna: python buang_gema.py <masuk.wav> <keluar.wav> [nada, cth 0.86] [tanpa]"""
import sys, numpy as np, soundfile as sf
from scipy.signal import stft, istft, resample_poly
def kering(a, sr, T60=.45, d=.045, kuat=1.5, lantai=.06):
    n = int(.032 * sr); h = n // 4; _, _, X = stft(a, sr, nperseg=n, noverlap=n - h); P = np.abs(X) ** 2; S = np.zeros_like(P); s = P[:, 0]
    for i in range(P.shape[1]): s = .6 * s + .4 * P[:, i]; S[:, i] = s
    k = max(1, round(d * sr / h)); L = np.zeros_like(S); L[:, k:] = np.exp(-2 * 6.908 / T60 * d) * S[:, :-k]
    # ekor berterusan: maksimum susutan daripada beberapa bingkai lepas
    for j in range(2, 5): L[:, k * j:] = np.maximum(L[:, k * j:], np.exp(-2 * 6.908 / T60 * d * j) * S[:, :-k * j])
    G = np.maximum(1 - kuat * np.sqrt(L / (S + 1e-12)), lantai); G[:, 1:-1] = (G[:, :-2] + 2 * G[:, 1:-1] + G[:, 2:]) / 4
    y = istft(X * G, sr, nperseg=n, noverlap=n - h)[1][:len(a)]; return y * np.abs(a).max() / np.abs(y).max()
if __name__ == '__main__':
    a, sr = sf.read(sys.argv[1]); p = float(sys.argv[3]) if len(sys.argv) > 3 else 1
    if p != 1: a = resample_poly(a, 100, round(100 * p))
    if 'tanpa' not in sys.argv: a = kering(a, sr)
    i = np.where(np.abs(a) > .02)[0]; a = a[max(0, i[0] - int(.04 * sr)):i[-1] + int(.12 * sr)]; m = int(.08 * sr); a[-m:] *= np.linspace(1, 0, m); sf.write(sys.argv[2], a, sr, subtype='PCM_16')
