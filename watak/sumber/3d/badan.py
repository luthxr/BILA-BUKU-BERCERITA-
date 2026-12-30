"""Badan, pakaian, kaki. Unit dunia: lantai z=0"""
from enjin import *

def lengan(sh, up, fo, L1, L2): sh = A(*sh); u = A(*up); u = u / np.linalg.norm(u); v = A(*fo); v = v / np.linalg.norm(v); e = sh + u * L1; return sh, e, e + v * L2, v

def pakaian(prof, arms, r, warna, bukaan_leher=.4, folds=(.02, 7, .5), step=.0155, M=I4, ubah=None, mat='kain', pw=2.2, cuffk=.0):
    """prof atas+bawah satu kain; arms: [(bahu, siku, tangan, arah)], r: jejari lengan (bahu, siku, hujung)"""
    zt = prof[-1][0]
    def f(p):
        d = lathe(p, prof, folds, pw)
        for sh, e, w, v in arms:
            s = smin(cap(p, sh, e, r[0], r[1]), cap(p, e, w, r[1], r[2]), .1)
            t = (p - e) @ v; u = np.linalg.norm(np.cross(p - e, v), axis=1)
            s = s + .016 * np.sin(np.linalg.norm(p - e, axis=1) * 15) * np.exp(-(np.linalg.norm(p - e, axis=1) / .6) ** 2)
            s = smax(s, (p - w) @ v + .02, .04); s = smax(s, -np.maximum(u - r[2] * .82, (np.linalg.norm(w - e) - .16) - t), .03); d = smin(d, s, .22)
        if ubah: d = ubah(p, d)
        return d
    P = np.array([a for q in arms for a in q[:3]] + [(-max(x[1] for x in prof) * 1.1, -max(x[2] for x in prof) * 1.1, prof[0][0]), (max(x[1] for x in prof) * 1.1, max(x[2] for x in prof) * 1.1, zt)])
    bina(f, P.min(0) - .45, P.max(0) + .45, step, warna, mat, M)

def kaki(p1, warna, kasut, r=(.42, .36, .33), M=I4, saiz=1, step=.026, lipat=None, tapak='#f3efe6'):
    """p1: [(pinggul, lutut, buku lali, sudut kasut yaw, pitch)]"""
    C = srgb(warna)
    def f(p):
        d = None
        for h, k, a, *_ in p1:
            s = smin(cap(p, h, k, r[0], r[1]), cap(p, k, a, r[1], r[2]), .12); v = A(*a) - A(*k); v /= np.linalg.norm(v); s = s + .014 * np.sin(((p - A(*a)) @ v) * 16) * np.exp(-(((p - A(*a)) @ v) / .4) ** 2); s = smax(s, (p - A(*a)) @ v - .06, .04); d = s if d is None else smin(d, s, .06)
        return d
    P = np.array([x for q in p1 for x in q[:3]]); 
    def col(p):
        c = np.tile(C, (len(p), 1))
        if lipat:
            for h, k, a, *_ in p1: v = A(*a) - A(*k); v /= np.linalg.norm(v); t = (p - A(*a)) @ v; c = mix(c, srgb(lipat), ((t > -.16) & (np.linalg.norm(p - A(*a), axis=1) < .6)).astype(float))
        return c
    if warna: bina(f, P.min(0) - .6, P.max(0) + .6, step, col, 'kain', M)
    for h, k, a, yaw, pit in p1: sepatu(a, yaw, pit, kasut, M, saiz, tapak)
def sepatu(a, yaw, pit, c, M=I4, saiz=1, tapak='#f3efe6'):
    C, B = srgb(c), srgb(tapak)
    def f(p):
        d = smin(ell(p, (0, -.36, -.17), (.27, .42, .19)), ell(p, (0, .06, -.12), (.235, .28, .28)), .15); return smax(d, -.30 - p[:, 2], .03)
    def col(p): return mix(np.tile(C, (len(p), 1)), B, 1 - ss(-.235, -.225, p[:, 2]))
    bina(f, (-.4, -.9, -.4), (.4, .45, .3), .019, col, 'kilat', M @ T(*a) @ R(2, yaw) @ R(0, pit) @ Sk(saiz))

def buku(M, w=.9, h=1.2, t=.2, c='#3e66a8', emas=True):
    C = srgb(c); G = srgb('#e2b040')
    def col(p):
        q = np.tile(C, (len(p), 1)); x, z = np.abs(p[:, 0]) - w / 2, np.abs(p[:, 2]) - h / 2; e = np.maximum(x, z); q = mix(q, G, ((e < -.08) & (e > -.12) & (np.abs(p[:, 1]) > t / 2 - .015)).astype(float))
        r = np.abs(p[:, 0]) ** .55 + np.abs(p[:, 2]) ** .55; return mix(q, G, ((r < .62) & (np.abs(p[:, 1]) > t / 2 - .015)).astype(float)) if emas else q
    def kulit(p): d = box(p, (0, 0, 0), (w / 2, t / 2, h / 2), .025); return np.maximum(d, -box(p, (.06, 0, 0), (w / 2 + .02, t / 2 - .04, h / 2 + .1), .01))
    bina(kulit, (-w / 2 - .06, -t, -h / 2 - .06), (w / 2 + .06, t, h / 2 + .06), .013, col, 'kilat', M)
    bina(lambda p: box(p, (.0, 0, 0), (w / 2 - .03, t / 2 - .03, h / 2 - .035), .01) + .004 * np.sin(p[:, 1] * 190), (-w / 2, -t, -h / 2), (w / 2, t, h / 2), .013, '#f6ead0', 'kain', M)
def buku_buka(M, k=1, c='#8e2f26'):
    q = lambda x: .20 * np.abs(x) ** .5 * np.exp(-np.abs(x) * .5) 
    def pg(p): x = np.abs(p[:, 0]); s = q(x); return np.maximum(np.maximum(np.maximum(np.abs(p[:, 2] - s) - .055, x - .82), np.abs(p[:, 1]) - .56) * .8, -99)
    def cg(p):
        c = np.tile(srgb('#fff3d4'), (len(p), 1)); x = np.abs(p[:, 0]); ln = (np.sin(p[:, 1] * 38) > .72) & (x > .14) & (x < .70) & (np.abs(p[:, 1]) < .44) & (p[:, 2] > q(x)); return mix(c, srgb('#8d6b4a'), ln * .75)
    bina(pg, (-.95, -.7, -.12), (.95, .7, .4), .0135, cg, 'kain', M @ Sk(k)); bina(lambda p: np.maximum(np.maximum(np.abs(p[:, 2] - q(np.abs(p[:, 0])) + .085) - .032, np.abs(p[:, 0]) - .88), np.abs(p[:, 1]) - .62) * .8, (-1, -.75, -.2), (1, .75, .35), .015, c, 'kilat', M @ Sk(k))
def bintang(M, k=.2, c='#ffd45e'):
    def f(p): r = (np.abs(p[:, 0]) ** .6 + np.abs(p[:, 2]) ** .6) ** (1 / .6); return np.maximum(r - .5, np.abs(p[:, 1]) - .06) * .4
    bina(f, (-.55, -.12, -.55), (.55, .12, .55), .022, c, 'cahaya', M @ Sk(k))
