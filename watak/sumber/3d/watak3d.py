"""10 watak x 2 gaya 3D.  Guna: python watak3d.py <W|K> <nombor,...> <folder> [uji]
W = Wira (kepala besar, pose lincah)   K = Kampung (perkadaran lembut)"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import enjin; from enjin import *; from kepala import *; from badan import *

class Orang:
    def __init__(s, gaya, Sz, hs, b=1, condong=(0, 0, 0), leher=(0, 0, 0), naik=0):
        hs *= 1.13 if gaya == 'K' else 1.06; s.g, s.Sz, s.hs, s.b = gaya, Sz, hs, b
        s.M = T(0, 0, naik) @ T(0, 0, Sz * .5) @ R(2, condong[2]) @ R(1, condong[1]) @ R(0, condong[0]) @ T(0, 0, -Sz * .5)
        s.H = s.M @ T(0, -.06, Sz + (.02 if gaya == 'W' else .10) + .98 * hs) @ T(0, 0, -.7 * hs) @ R(2, leher[2]) @ R(1, leher[1]) @ R(0, leher[0]) @ T(0, 0, .7 * hs) @ Sk(hs)
        s.tinggi = Sz + 2.1 * hs + naik; s.arms = []
    def tgn(s, up, fo, sisi, L=(.27, .24)):
        q = lengan((sisi * .74 * s.b, .02, s.Sz - .36 * s.b), up, fo, L[0] * s.Sz + .12 * s.b, L[1] * s.Sz + .1 * s.b); s.arms.append(q); return q
    def tapak(s, i, kind, skin, belakang, jari=None, k=None):
        sh, e, w, v = s.arms[i]; z = np.array(jari if jari is not None else v, float); k = k or .92 * s.b * (1.12 if s.g == 'W' else 1)
        p = w + v * .06; sisi = np.sign(sh[0]); m = arah(p, z, belakang, k); 
        tangan(kind, skin, s.M @ m, s=s.ibu[i] if hasattr(s, 'ibu') else -sisi); return m
    def hujung(s, p, w=.13):
        m = np.zeros(len(p), bool)
        for sh, e, wr, v in s.arms: t = (p - wr) @ v; m |= (t > -w) & (np.linalg.norm(p - wr, axis=1) < .75 * s.b)
        return m
    def lengan_m(s, p):  # topeng: titik pada lengan, bukan badan
        d = np.full(len(p), 9.)
        for sh, e, wr, v in s.arms: d = np.minimum(d, np.minimum(cap(p, sh + (e - sh) * .35, e, .42 * s.b), cap(p, e, wr, .46 * s.b)))
        return d < 0
    def baju(s, hem, lebar, pinggang=.80, dada=.80, dalam=.56, leher=.36):
        b, Z = s.b, s.Sz; return [(hem, lebar * b, lebar * b * .74), (hem + (Z - hem) * .5, pinggang * b, pinggang * b * .72), (Z - .55 * b, dada * b, dalam * b), (Z - .16 * b, .64 * b, .46 * b), (Z + .10 * b, leher * b, leher * b)]
    def butang(s, xs, c='#e6b445', r=.055, prof=None):
        for x, z in xs:
            P = np.array(prof); rx, ry = np.interp(z, P[:, 0], P[:, 1]), np.interp(z, P[:, 0], P[:, 2]); y = -ry * math.sqrt(max(0, 1 - (x / rx) ** 2)) - .02
            bina(lambda p: ell(p, (x, y, z), (r, r * .7, r)), (x - .1, y - .1, z - .1), (x + .1, y + .1, z + .1), .012, c, 'logam', s.M)

def warna(p, c): return np.tile(srgb(c), (len(p), 1))
def cat(c, topeng, h): return mix(c, srgb(h), np.asarray(topeng, dtype=np.float32))
def bunga(p, sel=.42, r=.13, R=1.0, ln=None):
    u = np.arctan2(p[:, 0], -p[:, 1]) * R; u = u if ln is None else np.where(ln, p[:, 0], u); v = p[:, 2]; row = np.floor(v / sel); u = u + (row % 2) * sel * .5; x = (u / sel) % 1 - .5; y = (v / sel) % 1 - .5; x, y = x * sel, y * sel
    a = np.arctan2(y, x); d = np.hypot(x, y); return 1 - ss(-.012, .012, d - r * (.76 + .24 * np.cos(5 * a))), 1 - ss(-.01, .01, d - r * .32)
def corak3(p, jenis, ln, R=1.05):
    """satu corak kain untuk setiap watak: pulang (topeng utama, topeng kedua)"""
    u = np.where(ln, p[:, 0], np.arctan2(p[:, 0], -p[:, 1]) * R); v = p[:, 2]; g = lambda d, e=.012: 1 - ss(-e, e, d); pet = lambda k, sel: ((k / sel) % 1 - .5) * sel; tri = lambda k, sel: np.abs((k / sel) % 1 - .5) * sel
    if jenis == 'daun':
        sel = .46; row = np.floor(v / sel); x = pet(u + (row % 2) * sel * .5, sel); y = pet(v, sel); t = np.where(row % 2 == 0, .7, -.7); a = x * np.cos(t) + y * np.sin(t); b = -x * np.sin(t) + y * np.cos(t); w = .075 * (1 - np.clip(np.abs(a) / .17, 0, 1) ** 2)
        return g(np.abs(b) - w) * (np.abs(a) < .17), g(np.abs(b) - .010, .006) * (np.abs(a) < .19)
    if jenis == 'kotak': q = .34; A_ = ((u / q) % 1 < .5); B_ = ((v / q) % 1 < .5); return (A_ ^ B_) * .55 + (A_ & B_) * 1., np.zeros(len(p))
    if jenis == 'cevron': k = v + tri(u, .44) * 1.0; return g(np.abs(pet(k, .46)) - .075), g(np.abs(pet(k + .23, .46)) - .018)
    if jenis == 'wajik': sel = .40; d = np.abs(pet(u, sel)) + np.abs(pet(v, sel)); return g(np.abs(d - .145) - .022), g(d - .055)
    if jenis == 'argail': d = np.abs(pet(u, .62)) / .31 + np.abs(pet(v, .80)) / .40; e = np.minimum(np.abs(tri(u + .155, .31) / .155 - tri(v, .40) / .20), 9); return g(d - .98, .03), g(np.abs(np.abs(pet(u + .31, .62)) / .31 + np.abs(pet(v, .80)) / .40 - .98) - .03, .015) * 0 + g(np.abs(np.abs(pet(u, .62)) / .31 - np.abs(pet(v + .40, .80)) / .40) - .035, .02)
    if jenis == 'ombak': k = v + .06 * np.sin(u * 11); return g(np.abs(pet(k, .44)) - .065), g(np.abs(pet(k + .20, .44)) - .016)
    if jenis == 'parang': k = (u + v) * .707; m = (u - v) * .707; return g(np.abs(pet(k + .035 * np.sin(m * 15), .48)) - .085), g(np.hypot(pet(k + .24, .48), pet(m, .26)) - .045)
def kerudung(o, c, **k): tudung(o.H, c, dict(labuh=k.pop('labuh', .75 if o.g == 'K' else .45), bahu=k.pop('bahu', 1.22 if o.g == 'K' else 1.08), **k))
def mesh(o, f, lo, hi, step, c, mat, head=False): return bina(f, lo, hi, step, c, mat, o.H if head else o.M)
def kasut_dua(o, c, x=.36, k=1, tapak='#4a3226'):
    for s in (-1, 1): sepatu((s * x, -.18, .30 * k), s * 14, 0, c, o.M, k, tapak)
def titik(o, x, z, prof):
    P = np.array(prof); rx, ry = np.interp(z, P[:, 0], P[:, 1]), np.interp(z, P[:, 0], P[:, 2]); return -ry * math.sqrt(max(0, 1 - (x / rx) ** 2))

def w1(g):
    W = g == 'W'; sk = '#b97a50'; j = '#0f6470'; G = '#e0a838'; o = Orang(g, 4.5 if W else 5.9, 1.22 if W else 1, 1.05, (0, -3, 6) if W else (0, 0, 0), (4, 5, -4) if W else (6, 4, -5))
    if W: o.tgn((.75, -.45, -.25), (.35, -.25, .95), 1); o.tgn((-.45, -.35, -1), (.25, -1, .1), -1)
    else: o.tgn((.5, -.15, -1), (-.42, -1, .22), 1); o.tgn((-.5, -.15, -1), (.42, -1, .22), -1)
    pr = o.baju(.22, 1.22, .92, .86); pw = .30
    def ub(p, d): return d - .045 * ss(pw, pw + .05, np.abs(p[:, 0])) * (p[:, 1] < 0)
    def cl(p):
        c = warna(p, j); ln = o.lengan_m(p); fr = (p[:, 1] < 0) & ~ln; x = np.abs(p[:, 0]); c = cat(c, p[:, 2] < .50, G); c = cat(c, (p[:, 2] < .60) & (p[:, 2] > .56), G); c = cat(c, fr & (x < pw), '#fbf1da'); c = cat(c, fr & (x >= pw) & (x < pw + .11), G); return cat(c, o.hujung(p, .15), G)
    pakaian(pr, o.arms, (.36, .40, .54), cl, folds=(.045, 7, .5), M=o.M, ubah=ub)
    o.butang([(0, o.Sz * q) for q in (.90, .83, .76, .69)], prof=pr); kasut_dua(o, '#6b3f26')
    K = kepala(dict(skin=sk, mouth='gigi', eye=1.2 if W else 1.04, brow='#2a1914', nose=1.05, bw=1.1, cheek=1.05), o.H); misai(K, o.H, '#33201a', w=.25, tebal=.62)
    rambut_tepi(o, K, '#241613'); topi(o, 'tarbus')
    if W:
        o.tapak(0, 'buka', sk, (.15, 1, -.1)); wr = o.arms[1][2]; m = T(wr[0] + .45, wr[1] - .42, wr[2] + .52) @ R(2, 10) @ R(0, 48); buku_buka(o.M @ m, .85); o.tapak(1, 'santai', sk, (-.1, -.25, -1), (.65, -.7, .25))
        for x, y, z, k in [(-.9, -2, 3.75, .32), (.1, -2.2, 3.65, .2), (-1.6, -1.8, 3.1, .2), (1.75, -1.4, 5.0, .3), (2.25, -1.4, 4.3, .17)]: bintang(T(x, y, z), k)
    else:
        w = o.arms[0][2]; m = T(0, w[1] - .25, w[2] + .20) @ R(0, 46); buku_buka(o.M @ m, 1.0)
        for i, s in ((0, 1), (1, -1)): o.tapak(i, 'santai', sk, (s * .55, -.45, -.8), (-s * .45, -.75, .45))
        for x, y, z, k in [(-.75, -1.9, 4.75, .24), (.55, -1.9, 4.95, .34), (0, -2, 4.55, .16), (1.15, -1.8, 4.5, .17), (-1.25, -1.8, 4.35, .15)]: bintang(T(x, y, z), k)
    w = o.arms[1 if W else 0][2]; l = bpy.data.lights.new('b', 'POINT'); l.energy = 55; l.color = (1, .72, .3); l.shadow_soft_size = .5; q = bpy.data.objects.new('b', l); bpy.context.collection.objects.link(q); q.location = (-.4 if W else 0, w[1] - .8, w[2] + .9)
    return o

def w2(g):
    W = g == 'W'; sk = '#b07850'; b = '#6d9468'; o = Orang(g, 3.9 if W else 5.1, 1.2 if W else 1, .98, (5, 0, 8) if W else (4, 0, 0), (-2, -6, -6) if W else (-2, 5, 6))
    if W: o.tgn((.55, -.35, -.8), (.2, -1, .05), 1); o.tgn((-1, .1, -.62), (.72, -.62, -.38), -1)
    else: o.tgn((.5, -.25, -1), (.12, -1, -.05), 1); o.tgn((-.4, .0, -1), (-.02, -.35, -1), -1)
    pr = o.baju(o.Sz * .42, .98, .90, .82)
    def cl(p): c = warna(p, b); fr = (p[:, 1] < 0) & ~o.lengan_m(p); return cat(c, fr & (np.abs(p[:, 0]) < .018) & (p[:, 2] > o.Sz * .72), '#3f5a3c')
    def ub(p, d): x, z = np.abs(p[:, 0]) - .48, p[:, 2] - o.Sz * .54; return d - .03 * ((np.abs(x) < .24) & (np.abs(z) < .22) & (p[:, 1] < 0))
    pakaian(pr, o.arms, (.34, .32, .33), cl, folds=(.03, 6, .2), M=o.M, ubah=ub); o.butang([(0, o.Sz * q) for q in (.93, .86, .79)], prof=pr)
    mesh(o, lambda p: np.maximum(np.abs(np.hypot(p[:, 0], p[:, 1] * 1.05) - .42) - .05, np.abs(p[:, 2] - o.Sz - .05) - .13), (-.6, -.6, o.Sz - .2), (.6, .6, o.Sz + .3), .02, '#83aa7d', 'kain')
    def pl(p):
        u = np.arctan2(p[:, 0], -p[:, 1]) * .9; v = p[:, 2]; c = warna(p, '#8e2f3e')
        for w, h, k in ((.36, '#35234a', .22), ):
            c = np.where((((u / w) % 1) < .30)[:, None], c * .45 + srgb(h) * .5, c); c = np.where((((v / w) % 1) < .30)[:, None], c * .45 + srgb(h) * .5, c)
        ln = (np.abs((u / .36) % 1 - .62) < .045) | (np.abs((v / .36) % 1 - .62) < .045); return cat(c, ln, '#e8cf98')
    pakaian([(.30, .84, .66), (o.Sz * .3, .84, .64), (o.Sz * .5, .80, .60)], [], None, pl, folds=(.03, 5, 1), M=o.M); kasut_dua(o, '#5a3a28', .34)
    K = kepala(dict(skin=sk, mouth='senyum', old=True, eye=1.0 if W else .84, brow='#efeae2', nose=1.3, bw=1.35, cheek=1.05), o.H); misai(K, o.H, '#f1ede6', w=.36, tebal=1.15, janggut=.10); cermin_mata(K, o.H, '#4a3524')
    topi(o, 'kopiah')
    w = o.arms[0][2] + o.arms[0][3] * .38; top = w[2] + .08; tp = [(w[0], w[1], .05), (w[0], w[1], top - .1), (w[0], w[1] + .05, top + .16), (w[0], w[1] + .28, top + .22), (w[0], w[1] + .5, top + .08)]
    if W: tp = [(w[0] + .15, w[1] - .1, .05), (w[0], w[1], top), (w[0] - .02, w[1] + .05, top + .30), (w[0] - .2, w[1] + .1, top + .42), (w[0] - .42, w[1] + .12, top + .28)]
    mesh(o, lambda p: tube(p, tp, [.065, .075, .085, .085, .08], .05), np.min(tp, 0) - .2, np.max(tp, 0) + .2, .02, '#7a4726', 'kilat')
    o.tapak(0, 'genggam', sk, (0, .0, 1) if not W else (.9, 0, .3)); o.tapak(1, 'santai', sk, (-.4, -1, .3) if W else (-1, .1, 0)); return o

def kurung(o, b, hem, r, cl, lebar=1.06, folds=(.03, 7, .3)): pakaian(o.baju(hem, lebar, .88, .80), o.arms, r, cl, folds=folds, M=o.M)
def w3(g):
    W = g == 'W'; sk = '#c08a63'; o = Orang(g, 3.7 if W else 4.8, 1.2 if W else 1, 1.0, (4, 0, -8) if W else (3, 0, 0), (0, 7, 5) if W else (4, -5, -5))
    if W: o.tgn((.55, -.3, -.9), (-.05, -1, -.12), 1); o.tgn((-.85, -.35, -.1), (-.15, -.35, 1), -1)
    else: o.tgn((.55, -.3, -1), (-.62, -1, -.28), 1); o.tgn((-.55, -.3, -1), (.62, -1, -.28), -1)
    def cl(p): c = warna(p, '#cf7f95'); a, m = corak3(p, 'daun', o.lengan_m(p)); return cat(cat(c, a, '#fbe6dc'), m, '#8f3f58')
    def sk_(p): c = warna(p, '#523262'); return cat(cat(c, (p[:, 2] / .30) % 1 < .16, '#e0b45a'), ((p[:, 2] + .10) / .30) % 1 < .06, '#c9a0d8')
    pakaian([(.28, .95, .74), (o.Sz * .3, .92, .70), (o.Sz * .5, .85, .62)], [], None, sk_, folds=(.03, 6, 2), M=o.M); kurung(o, 0, o.Sz * .33, (.35, .36, .40), cl); kasut_dua(o, '#7a4a3a', .36)
    K = kepala(dict(skin=sk, mouth='gigi' if W else 'senyum', old=True, mood='pejam', brow='#b5aaa0', bw=.8, ears=False, cheek=1.15, nose=1.1, exs=.95), o.H); cermin_mata(K, o.H, '#9a6240', .235, .04, .31); kerudung(o, '#efdcc0', corak='#cf7f95')
    if W: w = o.arms[0][2] + o.arms[0][3] * .4; o.tapak(0, 'genggam', sk, (0, .1, 1)); o.tapak(1, 'buka', sk, (-.1, 1, 0))
    else: w = (o.arms[0][2] + o.arms[1][2]) / 2 + A(0, -.40, -.10); [o.tapak(i, 'genggam', sk, (0, -.25, 1), (-s * .35, -1, -.1)) for i, s in ((0, 1), (1, -1))]
    m = T(w[0], w[1] - .02, w[2] - 1.12) @ Sk(.9)
    def an(p):
        x, y, z = p.T; d = lathe(p, [(-.42, .52, .42), (.18, .72, .58)], (0, 7, 0)); th = np.arctan2(y, x); d = d - .028 * np.sin(th * 13 + np.pi * np.floor(z / .10)) * np.abs(np.cos(z / .10 * np.pi)) ** .5; d = np.maximum(d, -np.maximum(lathe(p, [(-.32, .44, .34), (.3, .66, .52)]), -.1 - z)); q = np.hypot(x / .72, y / .58) - 1; d = np.minimum(d, np.hypot(q * .62, z - .17) - .055); return np.minimum(d, np.hypot(np.hypot(x / .70, np.maximum(z - .15, -.1) / 1.0) * .70 - .70, y) - .05 if False else np.maximum(np.hypot(np.sqrt((x / .70) ** 2 + ((z - .15) / 1.0) ** 2) * .8 - .8, y) - .05, .1 - z))
    bina(an, (-.95, -.8, -.55), (.95, .8, 1.35), .0165, lambda p: mix(warna(p, '#c98f4e'), srgb('#8a5a2a'), .5 + .5 * np.sin(p[:, 2] * 31)), 'kilat', o.M @ m)
    for x, y, z, c in ((-.33, -.12, .2, '#d8402f'), (.30, -.14, .2, '#7fa53c'), (0, .12, .28, '#ef9a28'), (0, -.28, .18, '#f0b030')): bina(lambda p: smax(ell(p, (x, y, z), (.24, .24, .22)), -ell(p, (x, y, z + .25), (.08, .08, .07)), .08), (x - .3, y - .3, z - .3), (x + .3, y + .3, z + .3), .018, c, 'kilat', o.M @ m)
    return o

def w4(g):
    W = g == 'W'; sk = '#c08457'; b = '#f0a92c'; o = Orang(g, 2.75 if W else 3.35, 1.2 if W else 1.02, .72, (10, -7, 14) if W else (0, 0, 0), (-10, 8, -8) if W else (0, 6, 5), .55 if W else 0)
    if W: o.tgn((.85, -.2, .35), (.35, -.2, 1), 1); o.tgn((-.9, .25, -.45), (-.35, -.8, .35), -1)
    else: o.tgn((.8, -.3, -.35), (.4, -.25, 1), 1); o.tgn((-.42, 0, -1), (-.05, -.25, -1), -1)
    h = o.Sz * .40; pr = o.baju(h, .98, .92, .86)
    def cl(p):
        z = p[:, 2]; ln = o.lengan_m(p); c = warna(p, b); c = cat(c, ~ln & (z < o.Sz * .70) & (z > o.Sz * .59), '#fff4dc'); c = cat(c, ~ln & (z < o.Sz * .57) & (z > o.Sz * .52), '#d1552f'); c = cat(c, o.hujung(p, .10), '#d1552f'); x = np.abs(p[:, 0]); return cat(c, ~ln & (x > .33) & (x < .49) & (z > h + .22) & (z < o.Sz + .1), '#bf3a30')
    def ub(p, d): x = np.abs(p[:, 0]); return d - .045 * ss(.31, .34, x) * (1 - ss(.48, .51, x)) * (p[:, 2] > h + .2) * (~o.lengan_m(p))
    pakaian(pr, o.arms, (.27, .25, .25), cl, folds=(.02, 6, .1), M=o.M, ubah=ub)
    mesh(o, lambda p: torus(p, (0, 0, o.Sz + .02), .33, .085, 2), (-.5, -.5, o.Sz - .2), (.5, .5, o.Sz + .2), .02, '#d1552f', 'kain')
    mesh(o, lambda p: smin(box(p, (0, .72, o.Sz * .66), (.62, .32, .72), .2), box(p, (0, 1.02, o.Sz * .54), (.42, .16, .34), .12), .05), (-.9, .2, h - .5), (.9, 1.4, o.Sz + .4), .026, '#bf3a30', 'kain')
    hz = h + .05
    legs = [((.27, 0, hz), (.42, -.55, hz - .42), (.50, -.55, .22), 8, -8), ((-.27, 0, hz), (-.34, .05, .62), (-.42, .72, .42), -6, 52)] if W else [((.27, 0, hz), (.31, -.03, .75), (.31, 0, .32), 14, 0), ((-.27, 0, hz), (-.31, -.03, .75), (-.31, 0, .32), -14, 0)]
    kaki(legs, '#2f66a6', '#e8e4da', (.33, .28, .27), o.M, .86, lipat='#7fa9d6', tapak='#d1552f')
    K = kepala(dict(skin=sk, mouth='gigi', eye=1.32 if W else 1.18, brow='#21120e', nose=.82, cheek=1.22, jaw=1.08, mws=1.08, mhs=1.1), o.H); rambut(o.H, '#2a1915', 'budak'); o.tapak(0, 'buka', sk, (.1, 1, -.1)); o.tapak(1, 'genggam' if W else 'santai', sk, (-1, .2, .2)); return o

def w5(g):
    W = g == 'W'; sk = '#c08457'; b = '#6dbbea'; o = Orang(g, 2.65 if W else 3.2, 1.18 if W else 1.0, .70, (6, 6, -10) if W else (0, 0, 0), (-6, -7, 6) if W else (0, -6, -5), .35 if W else 0)
    if W: o.tgn((.7, -.45, -.5), (-.55, -1, .15), 1); o.tgn((-.85, -.2, .35), (-.4, -.2, 1), -1)
    else: o.tgn((.6, -.5, -.95), (-.85, -.75, .22), 1); o.tgn((-.6, -.5, -1), (.85, -.75, .02), -1)
    def cl(p):
        u = np.arctan2(p[:, 0], -p[:, 1]) * .8; row = np.floor(p[:, 2] / .27); d = np.hypot((((u + (row % 2) * .135) / .27) % 1 - .5) * .27, ((p[:, 2] / .27) % 1 - .5) * .27); h = o.Sz * .33; return cat(cat(warna(p, b), 1 - ss(.038, .056, d), '#ffffff'), o.hujung(p, .07) | ((p[:, 2] < h + .16) & (p[:, 2] > h + .08)), '#ffffff')
    pakaian([(.24, .78, .64), (o.Sz * .3, .68, .54), (o.Sz * .5, .60, .46)], [], None, lambda p: warna(p, '#e8695a'), folds=(.05, 7, 2), M=o.M); kurung(o, 0, o.Sz * .33, (.27, .27, .30), cl, 1.12, (.045, 7, .3)); kasut_dua(o, '#ffffff', .27, .82)
    K = kepala(dict(skin=sk, mouth='gigi', eye=1.3 if W else 1.16, brow='#33201a', bw=.75, nose=.78, cheek=1.2, ears=False, lash=True, exs=.96, lip='#cf6a62'), o.H); kerudung(o, '#f3a3b4', labuh=.42 if W else .5, bahu=1.0 if W else 1.05, corak='#ffffff')
    if W: w = o.arms[0][2]; buku(o.M @ T(w[0] - .38, w[1] - .30, w[2] + .12) @ R(1, -10), .85, 1.1, .2, '#7a3f9a'); o.tapak(0, 'santai', sk, (.3, -1, 0), (-1, -.15, .1)); o.tapak(1, 'buka', sk, (-.1, 1, -.1))
    else: y = min(o.arms[0][2][1], o.arms[1][2][1]) - .02; buku(o.M @ T(0, y - .05, o.Sz * .60) @ R(1, -7) @ R(0, -6), .95, 1.22, .2, '#7a3f9a'); o.tapak(0, 'santai', sk, (.1, -1, .1), (-1, -.42, .1)); o.tapak(1, 'santai', sk, (-.1, -1, .1), (1, -.42, .05))
    return o

def w6(g):
    W = g == 'W'; sk = '#b3774c'; b = '#8791a1'; o = Orang(g, 4.3 if W else 5.6, 1.15 if W else .98, .92, (6, 5, -12) if W else (0, 0, 0), (-4, -5, 8) if W else (2, -5, 5), .1 if W else 0)
    if W: o.tgn((.75, -.6, -.1), (.35, -1, .45), 1); o.tgn((-.9, .4, -.55), (-.2, -.75, .45), -1)
    else: o.tgn((.5, -.05, -1), (-.55, -.62, -.42), 1); o.tgn((-.42, .02, -1), (-.03, -.35, -1), -1)
    h = o.Sz * .50; pr = o.baju(h, .92, .92, .86)
    def cl(p): z = p[:, 2]; c = warna(p, b); c = cat(c, (z < h + .20) | o.lengan_m(p), '#2b2d36'); return c
    def ub(p, d):
        x, z = np.abs(p[:, 0]), p[:, 2] - h - .52; m = np.maximum(np.maximum(np.abs(z) - .30, x - .62 + .22 * ss(0, .3, z)), 0) ; rib = .012 * np.sin(np.arctan2(p[:, 0], p[:, 1]) * 60) * (p[:, 2] < h + .2); return d - .05 * (1 - ss(0, .03, m)) * (p[:, 1] < 0) * (~o.lengan_m(p)) + rib
    pakaian(pr, o.arms, (.33, .30, .30), cl, folds=(.02, 5, .1), M=o.M, ubah=ub)
    Z = o.Sz
    mesh(o, lambda p: smin(tube(p, [(.0, -.52, Z - .22), (.40, -.30, Z + .02), (.50, .15, Z + .14), (.0, .52, Z + .16), (-.50, .15, Z + .14), (-.40, -.30, Z + .02), (.0, -.52, Z - .22)], [.11, .17, .20, .26, .20, .17, .11], .1), ell(p, (0, .62, Z - .12), (.55, .24, .42)), .15), (-.85, -.85, Z - .7), (.85, 1.05, Z + .6), .024, '#2b2d36', 'kain')
    hz = h + .05; legs = [((.36, 0, hz), (.62, -.85, hz - .55), (.62, -.60, .42), 6, -14), ((-.36, 0, hz), (-.48, .20, 1.1), (-.60, 1.0, .55), -6, 48)] if W else [((.36, 0, hz), (.44, -.05, 1.55), (.46, 0, .32), 16, 0), ((-.36, 0, hz), (-.44, -.05, 1.55), (-.46, 0, .32), -16, 0)]
    kaki(legs, '#26375e', '#f2f2ee', (.40, .33, .29), o.M, 1.0)
    K = kepala(dict(skin=sk, mouth='gigi' if W else 'senyum', eye=1.15 if W else 1.0, brow='#1c1110', bw=1.15, jaw=.95, cheek=.92), o.H); rambut(o.H, '#1f1416', 'remaja')
    if W: o.tapak(0, 'buka', sk, (.3, .5, 1)); w = o.arms[1][2] + o.arms[1][3] * .4
    else: w = o.arms[1][2] + o.arms[1][3] * .4
    if not W: o.tapak(0, 'santai', sk, (.3, -1, .2))
    o.tapak(1, 'genggam', sk, (-1, .1, .1)); buku(o.M @ T(w[0] + .02, w[1] - .05, w[2] - (.42 if not W else .1)) @ R(2, 70) @ R(0, 8), .8, 1.1, .2, '#d99a2b'); return o

def kamera(B):
    bina(lambda p: np.minimum(np.minimum(box(p, (0, 0, 0), (.46, .16, .28), .06), box(p, (0, 0, .30), (.17, .13, .10), .04)), cyl(p, (.31, 0, .30), .07, .05, .02)), (-.6, -.3, -.4), (.6, .3, .5), .0135, lambda p: cat(warna(p, '#24242e'), np.abs(p[:, 2] + .02) < .13, '#8a5a3a'), 'kilat', B)
    bina(lambda p: np.maximum(cyl(p[:, [0, 2, 1]], (0, 0, -.24), .22, .13, .03), -cyl(p[:, [0, 2, 1]], (0, 0, -.36), .16, .06, .02)), (-.3, -.5, -.3), (.3, 0, .3), .012, '#c9ccd4', 'logam', B); bina(lambda p: ell(p, (0, -.29, 0), (.16, .05, .16)), (-.25, -.4, -.25), (.25, -.2, .25), .011, '#1c3a6a', 'mata', B)
def w7(g, kembar=False):  # Laili & Laila: kembar, muka dan potongan baju sama
    W = g == 'W'; sk = '#cb966d'; o = Orang(g, 4.1 if W else 5.3, 1.15 if W else .98, .88, (0, 4, -8) if W else (0, 0, 0), (0, -7, 6) if W else (2, 5, 5))
    if kembar and W: o.tgn((.6, -.5, -.6), (-.25, -.8, .75), 1); o.tgn((-.9, -.2, .15), (-.3, -.3, 1), -1)
    elif kembar: o.tgn((.55, -.35, -.95), (-.62, -.9, .32), 1); o.tgn((-.55, -.35, -.95), (.62, -.9, .32), -1)
    elif W: o.tgn((.75, -.4, -.2), (.1, -.45, 1), 1); o.tgn((-.6, -.45, -.8), (.55, -1, .25), -1)
    else: o.tgn((.42, .0, -1), (.02, -.4, -1), 1); o.tgn((-.55, -.3, -1), (.55, -1, .25), -1)
    pr = o.baju(.26, 1.18, .90, .82); c1 = '#b8405c' if kembar else '#5068b4'
    def bg(p): return (p[:, 0] * .74 + (p[:, 2] - o.Sz * .72) * .67)
    def cl(p):
        x, z = np.abs(p[:, 0]), p[:, 2]; ln = o.lengan_m(p); fr = (p[:, 1] < 0) & ~ln; v = .26 + .20 * ss(o.Sz, 0, z); c = warna(p, c1); c = cat(c, (~ln & (z < 1.0)) | (fr & (x < v)), '#f1e4cc'); c = cat(c, fr & (x >= v) & (x < v + .08) & (z > 1.0), '#93a5de')
        if kembar: a, m = corak3(p, 'argail', ln); q = z > o.Sz * .36; c = cat(cat(cat(warna(p, '#c2306a'), a, '#8e1f4e'), m, '#f7c3d6'), ~ln & ~q, '#3a3157'); c = cat(c, ~ln & (np.abs(z - o.Sz * .36) < .05), '#f2d9a0')
        return c
    def ub(p, d):
        if kembar: return d - .03 * (p[:, 2] > o.Sz * .36)
        x, z = np.abs(p[:, 0]), p[:, 2]; v = .26 + .20 * ss(o.Sz, 0, z); return d - .05 * np.maximum(ss(v, v + .04, x) * (p[:, 1] < 0), (p[:, 1] >= 0)) * ss(.98, 1.02, z)
    pakaian(pr, o.arms, (.32, .32, .34), cl, folds=(.045, 7, .9), M=o.M, ubah=ub)
    zz = np.linspace(0, 1, 9); st = []
    for t in zz: x = -.62 + 1.42 * t; z = o.Sz - .35 - (o.Sz * .44) * t; st.append((x, titik(o, min(x, .7), z, pr) - .10 if x < .75 else -.25, z))
    mesh(o, lambda p: tube(p, st, [.05] * 9), np.min(st, 0) - .15, np.max(st, 0) + .15, .02, '#2f2f4a' if kembar else '#8a4f2a', 'kilat')
    bx = A(1.08, -.35, o.Sz * .42)
    mesh(o, lambda p: np.minimum(box(p, bx, (.46, .18, .38), .09), np.maximum(box(p, bx + A(0, -.05, .12), (.48, .19, .28), .09), (bx[2] - .02 - .12 * np.sqrt(np.maximum(0, 1 - ((p[:, 0] - bx[0]) / .5) ** 2))) - p[:, 2])), bx - A(.7, .5, .6), bx + A(.7, .5, .6), .018, lambda p: cat(warna(p, '#44446a' if kembar else '#a8632f'), np.hypot(p[:, 0] - bx[0], p[:, 2] - bx[2] + .06) < .06, '#f0c860'), 'kilat')
    kasut_dua(o, '#f3eee2', .34, 1, '#c9b79a')
    K = kepala(dict(skin=sk, mouth='gigi', eye=1.18 if W else 1.02, brow='#33201a', bw=.75, nose=.85, ears=False, lash=True, exs=.95, lip='#c8565a', jaw=.95), o.H); kerudung(o, '#9bdcc3' if kembar else '#8670c4', labuh=.40 if W else .6, bahu=1.05 if W else 1.12)
    if kembar:
        w = o.arms[0][2]; kamera(o.M @ T(*(A(w[0] - .30, w[1] - .42, w[2] + .30) if W else A(0, w[1] - .28, w[2] + .22))) @ R(0, 6))
        o.tapak(0, 'santai', sk, (.4, -.7, -.5), (-.8, -.6, .2)); o.tapak(1, 'buka' if W else 'santai', sk, (-.1, 1, -.1) if W else (-.4, -.7, -.5), None if W else (.8, -.6, .2)); return o
    w = o.arms[1][2]; m = o.M @ T(w[0] + .30, w[1] - .30, w[2] + .28) @ R(1, 8) @ R(0, -14)
    def sk2(p):
        x, z = p[:, 0], p[:, 2]; c = warna(p, '#fffaf0'); f = p[:, 1] < -.05; c = cat(c, z > .46, '#dd5f58'); r = np.hypot(x, z + .05); star = np.abs(r - .22 * (1 + .25 * np.cos(5 * np.arctan2(z + .05, x)))) < .022; return cat(c, f & (star | ((np.abs(z + .42) < .02) & (np.abs(x) < .28))), '#4d4470')
    bina(lambda p: box(p, (0, 0, 0), (.46, .06, .62), .02), (-.55, -.12, -.7), (.55, .12, .7), .0145, sk2, 'kain', m); o.tapak(1, 'santai', sk, (-.2, -1, -.2), (.85, -.4, .3))
    if W: q = o.arms[0][2] + o.arms[0][3] * .42; o.tapak(0, 'genggam', sk, (.2, 1, 0)); mesh(o, lambda p: np.minimum(cap(p, q + A(-.35, -.15, -.35), q + A(.42, -.18, .55), .05), cap(p, q + A(.42, -.18, .55), q + A(.52, -.18, .68), .05, .005)), q - .9, q + .95, .016, lambda p: cat(warna(p, '#f0b020'), p[:, 2] > q[2] + .55, '#3a2a26'), 'kilat')
    else: o.tapak(0, 'santai', sk, (1, .1, 0))
    return o

def w10(g):
    W = g == 'W'; sk = '#ba8058'; b = '#dd5f45'; o = Orang(g, 4.2 if W else 5.4, 1.17 if W else 1, .94, (0, -4, 8) if W else (0, 0, 0), (2, 7, -6) if W else (3, 5, 4))
    if W: o.tgn((.6, -.35, -.8), (-.5, -1, .1), 1); o.tgn((-.85, -.3, .2), (-.2, -.35, 1), -1)
    else: o.tgn((.6, -.3, -1), (-.55, -1, .08), 1); o.tgn((-.6, -.3, -1), (.55, -1, .08), -1)
    h = o.Sz * .30
    def cl(p): c = warna(p, '#4a4aa6'); a, m = corak3(p, 'cevron', o.lengan_m(p)); z = p[:, 2]; c = cat(cat(c, a, '#a9b2f0'), m, '#f3d27a'); return cat(c, (z < h + .12) & (z > h + .05) | (o.hujung(p, .08) & o.lengan_m(p)), '#f3d27a')
    pakaian([(.26, 1.0, .78), (o.Sz * .3, .92, .70), (o.Sz * .5, .82, .60)], [], None, '#25255e', folds=(.05, 7, 2), M=o.M); kurung(o, 0, h, (.33, .34, .38), cl); kasut_dua(o, '#1f1f3a', .34)
    K = kepala(dict(skin=sk, mouth='gigi', eye=1.12 if W else .98, brow='#2a1814', bw=.8, ears=False, lash=True, lip='#b23c44', nose=.92, exs=.96), o.H); cermin_mata(K, o.H, '#2c1a24', .25, .06, .312); kerudung(o, '#1f7a82', labuh=.78 if W else 1.0, bahu=1.22 if W else 1.32)
    if W: w = o.arms[0][2]; c0 = A(w[0] - .52, w[1] - .30, w[2] + .10)
    else: w = o.arms[0][2]; c0 = A(0, w[1] - .30, w[2] + .10)
    for i, (c, ww, dx, a) in enumerate((('#b8402f', 1.45, 0, 0), ('#e3a92e', 1.28, .05, 5), ('#4f8f4c', 1.36, -.04, -4), ('#7c3a74', 1.12, .03, 7))): buku(o.M @ T(*(c0 + A(dx, 0, .24 * i))) @ R(2, a) @ R(0, 90) @ R(2, 0), ww, .95, .23, c, False)
    if W: o.tapak(0, 'santai', sk, (.1, -.2, -1), (-.8, -.6, .1)); o.tapak(1, 'buka', sk, (-.1, 1, -.1))
    else: [o.tapak(i, 'santai', sk, (s * .2, -.25, -1), (-s * .75, -.65, .1)) for i, s in ((0, 1), (1, -1))]
    return o

def topi(o, jenis, c=None):
    R0, tp, zc, h, col = dict(kopiah=(.90, .06, .82, .36, '#fbf9f2'), songkok=(.91, .05, .82, .34, '#17151c'), tarbus=(.92, .24, .90, .46, '#a81f2c'), putih=(.885, .16, .70, .20, '#fbf9f2'))[jenis]; col = c or col
    def f(p):
        x, y, z = p.T; z = z + .12 * y; r = np.hypot(x, y - .1); zt = z - (.05 * np.cos(np.clip(x * 1.6, -1.5, 1.5)) if jenis == 'songkok' else 0); q = np.stack([r - R0 + tp * (z - .5), np.abs(zt - zc) - h], 1); d = np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - (.06 if jenis != 'putih' else .10)
        if jenis == 'putih': d = d + .010 * np.sin(np.arctan2(x, -y) * 30) * np.sin(z * 34) * (r > .7)
        return d
    def kc(p):
        z = p[:, 2] + .12 * p[:, 1]; u = np.arctan2(p[:, 0], -p[:, 1]) * 11 / math.pi; tri = np.abs((u % 1) - .5) * .3; c = warna(p, col)
        if jenis == 'kopiah': c = cat(c, (np.abs(z - .56) < .018) | (np.abs(z - .63) < .012), '#b99a4b'); c = cat(c, (np.abs(z - .80 - tri) < .02) & (np.hypot(p[:, 0], p[:, 1] - .1) > .8), '#b99a4b')
        if jenis == 'tarbus': c = cat(c, z < .50, '#7c1420')
        return c
    mesh(o, f, (-1.2, -1.15, .2), (1.2, 1.3, 1.65), .0175, kc, 'kain', True)
    if jenis == 'tarbus':
        tl = [(0, .05, 1.42), (.30, -.12, 1.45), (.70, -.32, 1.38), (.90, -.42, 1.12), (.95, -.44, .92)]
        mesh(o, lambda p: np.minimum(tube(p, tl, [.05, .025, .025, .025, .03], .02), cap(p, tl[-1], (.97, -.44, .58), .045, .085) + .012 * np.sin(np.arctan2(p[:, 1] + .44, p[:, 0] - .96) * 10)), (-.2, -.7, .4), (1.2, .3, 1.65), .0135, '#1d1518', 'rambut', True)
def rambut_tepi(o, K, c):
    def f(p):
        th = np.arctan2(p[:, 0], -p[:, 1]); d = K['dasar'](p, False) - .055 + .006 * np.sin(th * 24); d = smax(d, -p[:, 1] - .16 + .5 * np.clip(-.05 - p[:, 2], 0, 1), .05); return smax(smax(d, p[:, 2] - .62, .05), -.45 - p[:, 2], .08)
    mesh(o, f, (-1.05, -.4, -.7), (1.05, 1.15, .75), .0185, c, 'rambut', True)
def tasbih(o, m, c='#6b3d1e', k=1):
    N = 24
    def f(p):
        x, z = p[:, 0], p[:, 2] + .36; a = np.round(np.arctan2(z / 1.25, x) / (2 * math.pi / N)) * 2 * math.pi / N; d = np.sqrt((x - .27 * np.cos(a)) ** 2 + (z - .36 * np.sin(a)) ** 2 + p[:, 1] ** 2) - .046
        return np.minimum(d, np.minimum(cap(p, (0, 0, -.76), (0, 0, -.88), .035), cap(p, (0, 0, -.90), (0, 0, -1.08), .02, .05)))
    bina(f, (-.4, -.12, -1.2), (.4, .12, .12), .0115, lambda p: cat(warna(p, c), p[:, 2] < -.74, '#d9b04a'), 'kilat', o.M @ m @ Sk(k))
def selendang(o, c, tepi, pr, hb=.42, sebelah=(-1, 1)):
    """kain labuh di kedua-dua bahu, jatuh ke depan"""
    Z = o.Sz; b = o.b
    for s in sebelah:
        P = [(s * .10 * b, .42 * b, Z + .08), (s * .42 * b, .12 * b, Z + .12), (s * .44 * b, titik(o, .40 * b, Z - .55 * b, pr) - .06, Z - .55 * b), (s * .42 * b, titik(o, .40 * b, Z * .62, pr) - .07, Z * .62), (s * .42 * b, titik(o, .40 * b, Z * hb, pr) - .08, Z * hb)]
        def f(p):
            q = p * A(1, 1, 1); d = tube(q, P, [.2 * b] * 5, .15); y = np.interp(-p[:, 2], [-P[1][2], -P[2][2], -P[3][2], -P[4][2]], [P[1][1], P[2][1], P[3][1], P[4][1]]); fl = np.abs(p[:, 1] - y - .012 * np.sin(p[:, 0] * 28)) - .055; low = p[:, 2] < P[2][2] + .2
            d = np.where(low, np.maximum(d, fl), np.maximum(d, -(ell(p, (0, 0, Z - .35), (.60 * b, .5 * b, .42))) * .0 + d)); return smax(d, Z * hb - p[:, 2], .02)
        lo, hi = np.min(P, 0) - .3, np.max(P, 0) + .3; mesh(o, f, lo, hi, .0165, lambda p: cat(warna(p, c), ((p[:, 2] < Z * hb + .22) & (p[:, 2] > Z * hb + .12)) | (p[:, 2] < Z * hb + .06), tepi), 'kain')
def seluar(o, h, c, kasut, W, sk=.86, r=(.33, .28, .27), langkah=None):
    hz = h + .05; b = o.b; k = .32 * sk
    legs = langkah or [((s * .37 * b, 0, hz), (s * .43 * b, -.03, (hz + k) / 2 + .1), (s * .44 * b, 0, k), s * 15, 0) for s in (-1, 1)]; kaki(legs, c, kasut, r, o.M, sk)
def kolar(o, c): Z = o.Sz; b = o.b; mesh(o, lambda p: np.maximum(np.abs(np.hypot(p[:, 0], p[:, 1] * 1.05) - .42 * b) - .05, np.abs(p[:, 2] - Z - .05) - .12), (-.6, -.6, Z - .2), (.6, .6, Z + .3), .018, c, 'kain')

def w8(g):  # Abu Durja: nampak alim, tapi licik
    W = g == 'W'; sk = '#ae7c58'; G = '#caa040'; o = Orang(g, 4.6 if W else 5.8, 1.15 if W else .98, 1.02, (5, 3, -8) if W else (3, 0, 0), (7, -5, 10) if W else (7, 4, 8))
    if W: o.tgn((.6, -.45, -.9), (-.66, -.8, .42), 1); o.tgn((-.6, -.45, -.9), (.66, -.8, .30), -1)
    else: o.tgn((.5, .05, -1), (.0, -.2, -1), 1); o.tgn((-.6, -.4, -.9), (.75, -.62, .62), -1)
    pr = o.baju(.22, 1.22, .94, .86); v = .34
    def cl(p):
        ln = o.lengan_m(p); fr = (p[:, 1] < 0) & ~ln; x = np.abs(p[:, 0]); c = warna(p, '#17151b'); return cat(c, fr & (x >= v) & (x < v + .05), '#24212a')
    pakaian(pr, o.arms, (.36, .40, .52), cl, folds=(.05, 7, .5), M=o.M, ubah=lambda p, d: d - .045 * ss(v, v + .05, np.abs(p[:, 0])) * (p[:, 1] < 0)); o.butang([(0, o.Sz * q) for q in (.90, .83, .76)], prof=pr, c='#34303a'); kasut_dua(o, '#1c1518', .36)
    K = kepala(dict(skin=sk, mouth='sinis', mood='jahat', licik=True, chin=.10, brow='#1d1416', bw=1.0, nose=1.2, iris='#5a3a1c', eye=1.18 if W else 1.05, jaw=.88, gaze=(-.055, -.01), old=True), o.H); misai(K, o.H, '#231a1c', w=.30, tebal=.55, runcing=True); rambut_tepi(o, K, '#2a2022'); topi(o, 'putih')
    if W: o.tapak(0, 'santai', sk, (.35, -.9, .2), (-.9, -.25, .30)); o.tapak(1, 'santai', sk, (-.3, -.9, .1), (.9, -.45, .28))
    else: o.tapak(0, 'santai', sk, (1, .1, 0)); o.tapak(1, 'santai', sk, (-.2, -1, .1), (.95, .05, .35))
    return o

def w9(g):  # Ummu Sirna: bermuka dua, pegang topeng senyum
    W = g == 'W'; sk = '#c4946f'; G = '#d0a53c'; o = Orang(g, 4.2 if W else 5.35, 1.15 if W else .98, .92, (3, -3, 8) if W else (0, 0, 0), (5, 5, -10) if W else (5, -4, -8))
    if W: o.tgn((.55, -.55, -.75), (-.30, -.42, 1), 1); o.tgn((-1, .1, -.62), (.72, -.62, -.38), -1)
    else: o.tgn((.55, -.35, -1), (-.66, -.75, .12), 1); o.tgn((-.55, -.35, -1), (.66, -.75, .0), -1)
    pr = o.baju(.24, 1.25, .90, .80)
    def cl(p): z = p[:, 2]; ln = o.lengan_m(p); c = warna(p, '#3c2347'); c = cat(c, (z < .52) & (z > .44) | ((z < .38) & (z > .35)), G); a, m = bunga(p, .44, .13, 1.1); lw = ss(1.9, .5, z); return cat(cat(c, a * lw * (z > .56), '#8a5a9c'), o.hujung(p, .11), G)
    pakaian(pr, o.arms, (.33, .35, .44), cl, folds=(.055, 7, .4), M=o.M); kasut_dua(o, '#241428', .34)
    K = kepala(dict(skin=sk, mouth='sinis', mood='jahat', licik=True, chin=.05, brow='#2a171c', bw=.75, nose=.9, iris='#4a5a2a', ears=False, lash=True, lip='#a02444', eye=1.2 if W else 1.08, jaw=.90, exs=.94, gaze=(.055, -.01)), o.H); kerudung(o, '#5a3468', labuh=.68 if W else .9, bahu=1.18 if W else 1.26, corak=G)
    if W: o.tapak(0, 'santai', sk, (.5, -.2, .1), (-.35, -.25, 1)); o.tapak(1, 'santai', sk, (-.4, -1, .3))
    else: o.tapak(0, 'santai', sk, (.3, -1, .1), (-.95, -.25, -.05)); o.tapak(1, 'santai', sk, (-.3, -1, .1), (.95, -.42, -.10))
    return o

def w11(g):  # Tok Mat
    W = g == 'W'; sk = '#a86f48'; b = '#8c3140'; o = Orang(g, 3.7 if W else 4.8, 1.2 if W else 1, 1.12, (0, 3, -7) if W else (0, 0, 0), (0, 6, 7) if W else (2, -5, -5))
    if W: o.tgn((.9, -.15, -.3), (.3, -.3, 1), 1); o.tgn((-.5, -.3, -.9), (.25, -1, .15), -1)
    else: o.tgn((.45, 0, -1), (.0, -.35, -1), 1); o.tgn((-.5, -.3, -1), (.25, -1, .15), -1)
    pr = o.baju(o.Sz * .40, 1.0, .98, .86, .64); lx = lambda p: np.abs(p[:, 0])
    def cl(p): fr = (p[:, 1] < 0) & ~o.lengan_m(p); return cat(warna(p, b), fr & (lx(p) < .018) & (p[:, 2] > o.Sz * .70), '#4d1420')
    pakaian(pr, o.arms, (.35, .33, .34), cl, folds=(.03, 6, .2), M=o.M); o.butang([(0, o.Sz * q) for q in (.93, .86, .79)], prof=pr); kolar(o, '#a5404f')
    def sp(p): u = np.arctan2(p[:, 0], -p[:, 1]) * .95; v = p[:, 2]; c = warna(p, '#22604f'); c = cat(c, ((u / .34) % 1 < .22) * .55, '#0f3830'); c = cat(c, ((v / .34) % 1 < .22) * .55, '#0f3830'); return cat(c, (np.abs((u / .34) % 1 - .6) < .05) | (np.abs((v / .34) % 1 - .6) < .05), '#e0c870')
    pakaian([(.30, .92, .74), (o.Sz * .3, .92, .72), (o.Sz * .5, .86, .66)], [], None, sp, folds=(.03, 5, 1), M=o.M); kasut_dua(o, '#4a3024', .36)
    lx0 = .52; ly = titik(o, lx0, o.Sz * .74, pr); bina(lambda p: np.minimum(cyl(p[:, [0, 2, 1]], (0, 0, 0), .17, .035, .02), np.minimum(cap(p, (-.05, .01, -.10), (-.09, .01, -.34), .05), cap(p, (.05, .01, -.10), (.09, .01, -.34), .05))), (-.3, -.1, -.45), (.3, .1, .25), .0115, lambda p: cat(cat(warna(p, '#e6b445'), np.abs(np.hypot(p[:, 0], p[:, 2]) - .115) < .014, '#8a5a14'), p[:, 2] < -.165, '#f4efe2'), 'kilat', o.M @ T(lx0, ly - .05, o.Sz * .74) @ R(2, 24))
    K = kepala(dict(skin=sk, mouth='gigi', old=True, eye=1.05 if W else .92, brow='#d8d3cc', bw=1.2, nose=1.35, cheek=1.2, jaw=1.08), o.H); misai(K, o.H, '#dcd7d0', w=.33, tebal=1.15); rambut_tepi(o, K, '#cfcac3'); topi(o, 'songkok')
    if W: o.tapak(0, 'buka', sk, (.1, 1, 0))
    else: o.tapak(0, 'santai', sk, (1, .1, 0))
    w = o.arms[1][2] + o.arms[1][3] * .4; o.tapak(1, 'genggam', sk, (-1, -.1, .1)); B = o.M @ T(w[0] + .28, w[1] - .22, w[2] + .08)  # cawan kopi
    bina(lambda p: np.minimum(np.maximum(cyl(p, (0, 0, 0), .27, .27, .05), -cyl(p, (0, 0, .12), .22, .3, .03)), torus(p, (-.33, 0, 0), .13, .04)), (-.6, -.4, -.4), (.4, .4, .4), .0125, lambda p: cat(warna(p, '#f4efe2'), np.abs(p[:, 2]) < .05, '#2f6fa8'), 'kilat', B); bina(lambda p: cyl(p, (0, 0, .14), .225, .02, .01), (-.3, -.3, 0), (.3, .3, .25), .012, '#3a1c10', 'kilat', B); return o

def w12(g):  # Nek Yah
    W = g == 'W'; sk = '#b67f56'; o = Orang(g, 3.55 if W else 4.55, 1.2 if W else 1, 1.08, (0, -4, 8) if W else (0, 0, 0), (0, -6, -6) if W else (3, 5, 5))
    if W: o.tgn((.85, -.35, -.05), (.25, -.35, 1), 1); o.tgn((-1, .1, -.6), (.72, -.62, -.40), -1)
    else: o.tgn((.65, -.3, -.75), (.25, -.6, 1), 1); o.tgn((-1, .1, -.8), (.75, -.62, -.42), -1)
    h = o.Sz * .32
    def cl(p):
        ln = o.lengan_m(p); fr = (p[:, 1] < 0) & ~ln; z = p[:, 2]; a, m = corak3(p, 'kotak', ln); c = cat(warna(p, '#bfe6d2'), a, '#2a8a6e'); x = np.abs(p[:, 0]); ap = fr & (x < .62 + .1 * ss(o.Sz * .6, h, z)) & (z < o.Sz * .66) & (z > h + .12); c = cat(c, ap, '#fbf1dc'); c = cat(c, ap & (z < h + .24), '#e2734a'); return cat(c, (np.abs(z - o.Sz * .655) < .05) & ~ln, '#e2734a')
    pakaian([(.28, 1.02, .8), (o.Sz * .3, .96, .74), (o.Sz * .5, .85, .62)], [], None, '#1f5a48', folds=(.04, 6, 2), M=o.M); kurung(o, 0, h, (.36, .36, .38), cl, 1.12); kasut_dua(o, '#5c3a2a', .36)
    kepala(dict(skin=sk, mouth='gigi', old=True, eye=1.08 if W else .95, brow='#a59b92', bw=.85, ears=False, cheek=1.3, nose=1.2, exs=.95), o.H); kerudung(o, '#a5663a', corak='#e9c79a')
    w = o.arms[0][2] + o.arms[0][3] * .4; o.tapak(0, 'genggam', sk, (.1, 1, 0)); o.tapak(1, 'santai', sk, (-.4, -1, .3)); a, e = w + A(-.10, -.16, -.42), w + A(.12, -.18, .85)
    mesh(o, lambda p: np.minimum(cap(p, a, e, .04, .045), np.maximum(ell(p, e + A(.04, -.04, .20), (.23, .14, .27)), -ell(p, e + A(.04, -.16, .20), (.19, .12, .22)))), w - .7, w + 1.5, .014, '#a8703a', 'kilat'); return o

def w13(g):  # Nuh
    W = g == 'W'; sk = '#c0875b'; o = Orang(g, 2.55 if W else 3.1, 1.2 if W else 1.02, .72, (0, 5, -10) if W else (0, 0, 0), (-5, -7, 8) if W else (0, -6, -5))
    if W: o.tgn((.6, -.5, -.6), (.1, -.8, .8), 1); o.tgn((-.9, -.1, .1), (-.3, -.3, 1), -1)
    else: o.tgn((.55, -.35, -.9), (.05, -.8, .75), 1); o.tgn((-.42, 0, -1), (-.03, -.25, -1), -1)
    h = o.Sz * .40; pr = o.baju(h, 1.0, .94, .86); b = '#8a5cc0'
    def cl(p): fr = (p[:, 1] < 0) & ~o.lengan_m(p); return cat(warna(p, b), fr & (np.abs(p[:, 0]) < .016) & (p[:, 2] > o.Sz * .68), '#4a2a78')
    pakaian(pr, o.arms, (.27, .26, .27), cl, folds=(.03, 6, .1), M=o.M); o.butang([(0, o.Sz * q) for q in (.92, .83, .74)], prof=pr, r=.045); kolar(o, '#ffc94a')
    seluar(o, h, '#6d45a0', '#3a2a26', W)
    K = kepala(dict(skin=sk, mouth='gigi', eye=1.34 if W else 1.2, brow='#21120e', nose=.85, cheek=1.32, jaw=1.14, mhs=1.1), o.H); rambut(o.H, '#241613', 'comel')
    w = o.arms[0][2] + o.arms[0][3] * .35; o.tapak(0, 'genggam', sk, (.1, 1, .1)); c = w + A(.05, -.18, .72)
    mesh(o, lambda p: np.minimum(torus(p, c, .33, .05), cap(p, w + A(0, -.12, -.25), c - A(0, 0, .36), .055, .045)), w - .6, w + 1.3, .014, lambda p: cat(warna(p, '#d9a03a'), p[:, 2] < c[2] - .42, '#7a3b22'), 'kilat'); mesh(o, lambda p: ell(p, c, (.32, .05, .32)), c - .4, c + .4, .013, '#e6f6ff', 'kaca')
    o.tapak(1, 'buka' if W else 'santai', sk, (-.1, 1, 0) if W else (-1, .2, .2)); return o

def w14(g):  # Nuha
    W = g == 'W'; sk = '#c0875b'; o = Orang(g, 2.45 if W else 2.95, 1.18 if W else 1.0, .70, (5, -6, 10) if W else (0, 0, 0), (-5, 7, -6) if W else (0, 6, 6), .35 if W else 0)
    if W: o.tgn((.85, -.25, .3), (.35, -.2, 1), 1); o.tgn((-.85, -.1, -.2), (-.6, -.3, .75), -1)
    else: o.tgn((.6, -.4, -.8), (.0, -.7, .85), 1); o.tgn((-.45, 0, -1), (-.05, -.25, -1), -1)
    def cl(p): ln = o.lengan_m(p); z = p[:, 2]; c = cat(warna(p, '#ee5c93'), ~ln & ((z / .30) % 1 < .42) & (z < o.Sz * .80), '#ffe3ec'); return cat(c, ln, '#fff4f7')
    pakaian([(.24, .98, .80), (o.Sz * .42, .74, .58), (o.Sz * .62, .60, .46), (o.Sz - .38, .57, .42), (o.Sz - .10, .44, .34), (o.Sz + .08, .25, .25)], o.arms, (.26, .25, .27), cl, folds=(.07, 8, .4), M=o.M); kasut_dua(o, '#7a2a4a', .26, .82)
    kepala(dict(skin=sk, mouth='gigi', eye=1.34 if W else 1.2, brow='#33201a', bw=.75, nose=.74, cheek=1.35, jaw=1.08, ears=False, lash=True, exs=.96, lip='#cf6a62'), o.H); kerudung(o, '#ffc94a', labuh=.40 if W else .48, bahu=1.0 if W else 1.04, corak='#ffffff')
    w = o.arms[0][2] + o.arms[0][3] * .35; o.tapak(0, 'genggam', sk, (.1, 1, .1)); c = w + A(.02, -.20, .72)
    mesh(o, lambda p: np.minimum(tube(p, [w + A(0, -.12, -.30), w + A(.03, -.14, .2), c + A(0, .06, 0)], [.03] * 3), ell(p, w + A(.13, -.14, .28), (.13, .03, .07))), w - .6, w + 1.0, .0125, '#4c9a4a', 'kain')
    def bg(p): a = np.arctan2(p[:, 2], p[:, 0]); a = (a + math.pi / 8) % (math.pi / 4) - math.pi / 8; r = np.hypot(p[:, 0], p[:, 2]); q = np.stack([r * np.cos(a), p[:, 1], r * np.sin(a)], 1); return smin(ell(q, (.24, 0, 0), (.17, .05, .095)), ell(p, (0, -.03, 0), (.13, .08, .13)), .02)
    bina(bg, (-.5, -.2, -.5), (.5, .15, .5), .012, lambda p: cat(warna(p, '#ff8a5a'), 1 - ss(.115, .13, np.hypot(p[:, 0], p[:, 2])), '#ffc83a'), 'kain', o.M @ T(*c) @ R(0, -10)); o.tapak(1, 'buka' if W else 'santai', sk, (-.1, 1, .1) if W else (-1, .2, .2)); return o

def w15(g):  # Hud
    W = g == 'W'; sk = '#b27850'; o = Orang(g, 4.45 if W else 5.8, 1.15 if W else .98, .94, (4, -5, 12) if W else (0, 0, 0), (-3, 6, -8) if W else (2, 5, -5), .1 if W else 0)
    if W: o.tgn((.85, -.1, .25), (.3, -.35, 1), 1); o.tgn((-.7, -.35, -.75), (.1, -1, .1), -1)
    else: o.tgn((.42, 0, -1), (.0, -.35, -1), 1); o.tgn((-.55, -.2, -1), (.12, -1, -.05), -1)
    h = o.Sz * .49; pr = o.baju(h, .94, .92, .86)
    pakaian(pr, o.arms, (.33, .30, .30), lambda p: warna(p, '#ea7a28'), folds=(.03, 5, .1), M=o.M); kolar(o, '#ea7a28')
    hz = h + .05; seluar(o, h, '#4a4a52', '#f3efe6', W, 1.0, (.40, .33, .29), [((.36, 0, hz), (.50, -.10, 1.2), (.52, 0, .32), 16, 0), ((-.36, 0, hz), (-.52, -.80, 1.55), (-.56, -.35, .62), -10, 10)] if W else None)
    K = kepala(dict(skin=sk, mouth='gigi', eye=1.14 if W else 1.0, brow='#170e0e', bw=1.2, nose=1.1), o.H); rambut(o.H, '#1a1113', 'ikal'); cermin_mata(K, o.H, '#22283c', .255)
    o.tapak(0, 'buka' if W else 'santai', sk, (.1, 1, 0) if W else (1, .1, 0)); w = o.arms[1][2]; o.tapak(1, 'santai', sk, (-.1, .1, -1), (.15, -1, .1)); B = o.M @ T(w[0] + .06, w[1] - .55, w[2] + .56) @ R(2, 20) @ R(0, 15); ph = (1 + 5 ** .5) / 2
    V = np.array([(0, a, b * ph) for a in (-1, 1) for b in (-1, 1)] + [(a, b * ph, 0) for a in (-1, 1) for b in (-1, 1)] + [(b * ph, 0, a) for a in (-1, 1) for b in (-1, 1)], dtype=np.float32); V /= np.linalg.norm(V[0])
    def bc(p): n = p / np.linalg.norm(p, axis=1)[:, None]; m = (n @ V.T).max(1); return cat(warna(p, '#fbfaf5'), ss(.925, .932, m), '#1c1c24')
    bina(lambda p: np.linalg.norm(p, axis=1) - .50, (-.6,) * 3, (.6,) * 3, .013, bc, 'kilat', B); return o

def w17(g):  # Ustaz Musa
    W = g == 'W'; sk = '#bd8258'; o = Orang(g, 4.5 if W else 5.8, 1.18 if W else 1, 1.02, (0, 3, -6) if W else (0, 0, 0), (2, -5, 6) if W else (4, -4, 5))
    if W: o.tgn((.75, -.4, -.3), (.3, -.45, 1), 1); o.tgn((-.6, -.3, -.9), (.55, -1, .25), -1)
    else: o.tgn((.6, -.35, -.85), (.15, -.65, .95), 1); o.tgn((-.55, -.3, -1), (.6, -1, .15), -1)
    pr = o.baju(.22, 1.18, .92, .86)
    def cl(p): fr = (p[:, 1] < 0) & ~o.lengan_m(p); c = warna(p, '#eee6d4'); return cat(cat(c, fr & (np.abs(p[:, 0]) < .016) & (p[:, 2] > o.Sz * .62), '#a8987a'), o.hujung(p, .08), '#cdbb95')
    pakaian(pr, o.arms, (.35, .35, .38), cl, folds=(.045, 7, .5), M=o.M); o.butang([(0, o.Sz * q) for q in (.90, .83, .76, .69)], prof=pr, c='#8a7a5a'); kolar(o, '#f6f0e2'); selendang(o, '#2f7a4a', '#f0d890', pr, sebelah=(1,)); kasut_dua(o, '#5a3a28', .36)
    K = kepala(dict(skin=sk, mouth='gigi', eye=1.16 if W else 1.0, brow='#1f1413', bw=1.1, nose=1.05), o.H); misai(K, o.H, '#231715', w=.32, tebal=.85, janggut=.02, sejemput=True); rambut_tepi(o, K, '#231715'); topi(o, 'putih')
    o.tapak(0, 'buka', sk, (.1, 1, 0)); w = o.arms[1][2]; buku(o.M @ T(w[0] + .32, w[1] - .30, w[2] + .30) @ R(1, 10) @ R(0, -10), .92, 1.2, .24, '#1f5a4a'); o.tapak(1, 'santai', sk, (-.2, -1, -.2), (.85, -.4, .2)); return o

def w18(g):  # Cikgu Mariam
    W = g == 'W'; sk = '#d0a078'; o = Orang(g, 4.15 if W else 5.35, 1.17 if W else 1, .93, (0, 4, -8) if W else (0, 0, 0), (2, -6, 7) if W else (3, -5, 5))
    if W: o.tgn((.85, -.3, .15), (.35, -.25, 1), 1); o.tgn((-.6, -.4, -.85), (.55, -1, .2), -1)
    else: o.tgn((.7, -.3, -.6), (.3, -.45, 1), 1); o.tgn((-.55, -.3, -1), (.6, -1, .15), -1)
    h = o.Sz * .30
    vv = lambda z: .03 + .33 * ss(o.Sz * .52, o.Sz * .98, z)
    def cl(p):
        ln = o.lengan_m(p); z = p[:, 2]; x = np.abs(p[:, 0]); fr = (p[:, 1] < 0) & ~ln; v = vv(z); c = warna(p, '#cfa468'); c = cat(c, fr & (x < v + .17 * ss(o.Sz * .52, o.Sz * .62, z)) & (z > o.Sz * .52), '#a87c42'); c = cat(c, fr & (x < v) & (z > o.Sz * .52), '#ffffff'); c = cat(c, fr & (x < .014) & (z <= o.Sz * .52), '#7d5a2c')
        return cat(c, fr & (np.abs(x - .52) < .20) & (np.abs(z - o.Sz * .43) < .035), '#a87c42')
    pakaian([(.26, 1.0, .78), (o.Sz * .3, .92, .70), (o.Sz * .5, .82, .60)], [], None, '#33303c', folds=(.05, 7, 2), M=o.M); kurung(o, 0, h, (.33, .34, .37), cl); kasut_dua(o, '#2a2830', .34); bpr = o.baju(h, 1.06, .88, .80); o.butang([(0, o.Sz * .49), (0, o.Sz * .42)], prof=bpr, c='#5a3a1c', r=.06)
    kepala(dict(skin=sk, mouth='gigi', eye=1.14 if W else 1.0, brow='#33201a', bw=.8, ears=False, lash=True, lip='#c04a54', nose=.88, exs=.96, cheek=1.05), o.H); kerudung(o, '#2f467e', labuh=.42 if W else .6)
    w = o.arms[0][2] + o.arms[0][3] * .4; o.tapak(0, 'genggam', sk, (.1, 1, 0)); a, e = w + A(-.12, -.16, -.40), w + A(.35, -.20, 1.25); mesh(o, lambda p: cap(p, a, e, .045, .025), w - .8, w + 1.5, .0145, lambda p: cat(warna(p, '#8a5a34'), p[:, 2] > e[2] - .14, '#e0483a'), 'kilat')
    w = o.arms[1][2]; m = o.M @ T(w[0] + .32, w[1] - .30, w[2] + .30) @ R(1, 8) @ R(0, -12)
    def pc(p):
        x, z = p[:, 0], p[:, 2]; c = warna(p, '#2f6b4c'); c = cat(c, np.maximum(np.abs(x) - .44, np.abs(z) - .54) > 0, '#a8703a'); f = p[:, 1] < -.02; A1 = (np.abs(np.abs(x + .16) * 2.6 + z - .30) < .055) & (z > -.02) & (z < .32) | ((np.abs(z - .10) < .022) & (np.abs(x + .16) < .07)); b_ = (np.abs(np.hypot(x - .17, z - .08) - .085) < .024) | ((np.abs(x - .09) < .024) & (z > .0) & (z < .32)); return cat(c, f & (A1 | b_ | ((np.abs(z + .22) < .018) & (np.abs(x) < .30)) | ((np.abs(z + .36) < .018) & (np.abs(x) < .2))), '#ffffff')
    bina(lambda p: box(p, (0, 0, 0), (.52, .06, .62), .03), (-.6, -.12, -.7), (.6, .12, .7), .0115, pc, 'kain', m); o.tapak(1, 'santai', sk, (-.2, -1, -.2), (.85, -.4, .2)); return o

def w19(g):  # Abi Amar dan Amira
    W = g == 'W'; sk = '#b97d51'; o = Orang(g, 4.55 if W else 5.85, 1.16 if W else 1, 1.0, (0, 3, -6) if W else (0, 0, 0), (0, -5, 6) if W else (2, -5, -5))
    if W: o.tgn((.8, -.35, -.2), (.3, -.35, 1), 1); o.tgn((-1, .1, -.62), (.72, -.62, -.38), -1)
    else: o.tgn((.6, -.35, -.8), (.2, -.55, 1), 1); o.tgn((-.42, 0, -1), (0, -.3, -1), -1)
    h = o.Sz * .46; pr = o.baju(h, 1.0, .94, .86)
    def cl(p):
        ln = o.lengan_m(p); fr = (p[:, 1] < 0) & ~ln; a, m = corak3(p, 'parang', ln); c = cat(cat(warna(p, '#1f3a66'), a, '#d9b06a'), m, '#f3ead2'); return cat(cat(c, fr & (np.abs(p[:, 0]) < .13), '#16294a'), o.hujung(p, .09) & ln, '#16294a')
    pakaian(pr, o.arms, (.34, .32, .32), cl, folds=(.02, 6, .2), M=o.M); o.butang([(0, o.Sz * q) for q in (.90, .81, .72, .63, .54)], prof=pr, c='#fff4dc', r=.045); kolar(o, '#16294a')
    seluar(o, h, '#a3967e', '#4a3024', W, 1.02, (.42, .35, .31))
    K = kepala(dict(skin=sk, mouth='gigi', eye=1.13 if W else .98, brow='#1f1413', bw=1.15, nose=1.12, jaw=1.03), o.H); rambut(o.H, '#241816', 'kemas'); misai(K, o.H, '#2a1b18', w=.27, tebal=.70)
    o.tapak(0, 'buka', sk, (.1, 1, 0)); o.tapak(1, 'santai', sk, (-.4, -1, .3) if W else (-1, .1, 0)); return o

def ibu(o, W, sk, baju, corak, tengah, kain, tud, tepi, iris, pola='wajik'):
    h = o.Sz * .30
    def cl(p): a, m = corak3(p, pola, o.lengan_m(p)) if isinstance(pola, str) else pola(p, o); c = cat(cat(warna(p, baju), a, corak), m, tengah); return cat(c, (p[:, 2] < h + .13) & (p[:, 2] > h + .05) | (o.hujung(p, .08) & o.lengan_m(p)), corak)
    pakaian([(.26, 1.02, .79), (o.Sz * .3, .94, .71), (o.Sz * .5, .82, .60)], [], None, kain, folds=(.05, 7, 1), M=o.M); kurung(o, 0, h, (.34, .34, .37), cl, 1.08); kasut_dua(o, '#4a3040', .34)
    kepala(dict(skin=sk, mouth='gigi', eye=1.14 if W else 1.0, brow='#2c1a15', bw=.8, ears=False, lash=True, lip='#bd4850', nose=.92, exs=.96, cheek=1.1, iris=iris), o.H); kerudung(o, tud, labuh=.48 if W else .72, bahu=1.10 if W else 1.18, corak=tepi)

def w20(g):  # Umi Amar dan Amira
    W = g == 'W'; sk = '#c68c60'; o = Orang(g, 4.15 if W else 5.3, 1.17 if W else 1, .96, (0, -3, 7) if W else (0, 0, 0), (2, 6, -6) if W else (3, 5, 5))
    if W: o.tgn((.6, -.4, -.8), (-.35, -1, .15), 1); o.tgn((-.85, -.3, .05), (-.25, -.35, 1), -1)
    else: o.tgn((.6, -.3, -1), (-.5, -1, .08), 1); o.tgn((-.6, -.3, -1), (.5, -1, .08), -1)
    ibu(o, W, sk, '#b3382f', '#f0c465', '#fff0cf', '#5e1c22', '#8c9a48', '#f0c465', '#5a3218'); w = o.arms[0][2]; c = A(w[0] - .32, w[1] - .40, w[2] + .12) if W else A(0, w[1] - .32, w[2] + .12); B = o.M @ T(*c)
    bina(lambda p: np.maximum(cyl(p * A(1, 1.2, 1), (0, 0, 0), .66, .07, .05), -ell(p, (0, 0, .62), (.95, .8, .60))), (-.8, -.7, -.2), (.8, .7, .25), .0145, lambda p: cat(warna(p, '#f6f1e6'), np.hypot(p[:, 0], p[:, 1] * 1.2) > .59, '#2f66a6'), 'kilat', B)
    for x, y, z, k in ((-.30, -.08, .12, '#c98a44'), (0, -.20, .12, '#7fb04a'), (.30, -.08, .12, '#d8606a'), (-.15, .14, .12, '#d8606a'), (.16, .14, .12, '#c98a44'), (-.10, -.06, .30, '#7fb04a'), (.14, -.05, .30, '#c98a44')):
        bina(lambda p: ell(p, (0, 0, 0), (.165, .165, .12)) + .008 * np.cos(np.arctan2(p[:, 1], p[:, 0]) * 9), (-.22, -.22, -.18), (.22, .22, .18), .0125, k, 'kilat', B @ T(x, y, z))
    if W: o.tapak(0, 'santai', sk, (.1, -.2, -1), (-.75, -.65, .1)); o.tapak(1, 'buka', sk, (-.1, 1, -.1))
    else: [o.tapak(i, 'santai', sk, (s * .2, -.25, -1), (-s * .75, -.65, .1)) for i, s in ((0, 1), (1, -1))]
    return o

def w21(g):  # Abi Nuh dan Nuha
    W = g == 'W'; sk = '#b67c50'; b = '#7347a8'; o = Orang(g, 4.5 if W else 5.8, 1.17 if W else 1, 1.03, (0, -3, 7) if W else (0, 0, 0), (0, 5, -6) if W else (2, 5, 5))
    if W: o.tgn((1, .1, -.62), (-.72, -.62, -.38), 1); o.tgn((-.85, -.3, -.05), (-.3, -.35, 1), -1)
    else: o.tgn((.42, 0, -1), (0, -.3, -1), 1); o.tgn((-.6, -.4, -.9), (.75, -.62, .55), -1)
    h = o.Sz * .47; pr = o.baju(h, 1.0, .95, .86)
    def bawah(p):  # lengan bawah (kulit), lengan baju pendek
        m = np.zeros(len(p), bool)
        for sh, e, w, v in o.arms: L = np.linalg.norm(e - sh); t = (p - sh) @ (e - sh) / L ** 2; m |= (cap(p, e, w, .40, .34) < 0) & ((t > .72) | (cap(p, e, w, .1) < cap(p, sh, e, .1) - .02))
        return m & o.lengan_m(p)
    def cl(p):
        x, z = p[:, 0] / 1.35, (p[:, 2] - o.Sz * .75) / 1.35; X = np.abs(x); fr = (p[:, 1] < 0) & ~o.lengan_m(p); c = warna(p, '#22aebb'); bk = fr & (X < .36) & (X > .02) & (z < .20 - .10 * np.abs(X - .18) / .18 ) & (z > -.16 + .06 * (.36 - X)); c = cat(c, bk, '#ffffff'); c = cat(c, bk & (X > .08) & (X < .30) & ((z / .085) % 1 < .30) & (z < .10) & (z > -.08), '#22aebb'); return cat(c, bawah(p), sk)
    pakaian(pr, o.arms, (.36, .29, .19), cl, folds=(.03, 5, .1), M=o.M, ubah=lambda p, d: d - .05 * (o.lengan_m(p) & ~bawah(p))); mesh(o, lambda p: torus(p, (0, 0, o.Sz + .02), .40, .055, 2), (-.6, -.6, o.Sz - .2), (.6, .6, o.Sz + .2), .018, '#178590', 'kain')
    hz = h + .05; b = o.b; kaki([((q * .37 * b, 0, hz), (q * .43 * b, -.03, hz * .5 + .3), (q * .44 * b, 0, .33), q * 15, 0) for q in (-1, 1)], '#35588c', '#f3f1ea', (.41, .35, .32), o.M, 1.02, lipat='#8fb2e0', tapak='#e0562f')
    K = kepala(dict(skin=sk, mouth='gigi', eye=1.15 if W else 1.0, brow='#1f1413', bw=1.15, nose=1.1, jaw=1.03), o.H); misai(K, o.H, '#251816', w=.28, tebal=.72); rambut(o.H, '#251816', 'jambul'); cermin_mata(K, o.H, '#2a2a34', .25)
    o.tapak(0, 'santai', sk, (.4, -1, .3) if W else (1, .1, 0)); o.tapak(1, 'buka' if W else 'santai', sk, (-.1, 1, 0) if W else (-.2, -1, .1), None if W else (.95, .05, .35)); return o

def serong(p, o):  # panel serong satu sisi
    ln = o.lengan_m(p); k = p[:, 2] - o.Sz * .56 + p[:, 0] * 1.05; return (k < 0) & ~ln, (np.abs(k) < .06) & ~ln
def w22(g):  # Umi Nuh dan Nuha
    W = g == 'W'; sk = '#c89066'; o = Orang(g, 4.1 if W else 5.25, 1.17 if W else 1, .94, (0, 4, -7) if W else (0, 0, 0), (2, -6, 6) if W else (3, -5, -4))
    if W: o.tgn((.85, -.3, .0), (.25, -.35, 1), 1); o.tgn((-.6, -.4, -.8), (.35, -1, .15), -1)
    else: o.tgn((.55, -.3, -1), (-.62, -1, .0), 1); o.tgn((-.55, -.3, -1), (.62, -1, .0), -1)
    ibu(o, W, sk, '#17805a', '#8fd3a6', '#f6e7b8', '#efe4c8', '#f0875c', '#fbe0c8', '#5a3218', serong); w = o.arms[1][2]; c = A(w[0] + .28, w[1] - .40, w[2] + .28) if W else A(0, w[1] - .30, w[2] + .22); B = o.M @ T(*c)
    bina(lambda p: np.minimum(np.maximum(np.hypot(p[:, 0], p[:, 1]) - .27 - .16 * p[:, 2], np.abs(p[:, 2]) - .28) - .02, cyl(p, (0, 0, .27), .36, .07, .03)), (-.5, -.5, -.4), (.5, .5, .45), .0135, '#c9653a', 'kain', B)
    for i in range(9):
        a = i * 2.4; t = .25 + .07 * (i % 3); e = (t * math.cos(a) * 1.35, t * math.sin(a), .72 + .11 * (i % 4)); m = (e[0] * .4, e[1] * .4, .55)
        bina(lambda p: np.minimum(tube(p, [(0, 0, .3), m, e], [.03] * 3), ell(p, e, (.17, .15, .10))), (-.65, -.6, .2), (.65, .6, 1.25), .018, '#4f9a4a' if i % 2 else '#6bb45a', 'kain', B)
    for x, z in ((-.24, .92), (.10, 1.10), (.32, .86)): bina(lambda p: ell(p, (0, 0, 0), (.10, .08, .10)) + .018 * np.cos(np.arctan2(p[:, 2], p[:, 0]) * 5), (-.16, -.13, -.16), (.16, .13, .16), .0115, lambda p: cat(warna(p, '#ff7a8a'), np.hypot(p[:, 0], p[:, 2]) < .035, '#ffd75a'), 'kain', B @ T(x, -.30, z))
    if W: o.tapak(0, 'buka', sk, (.1, 1, 0)); o.tapak(1, 'santai', sk, (-.2, -1, -.2), (.85, -.4, .1))
    else: [o.tapak(i, 'santai', sk, (s * .3, -1, -.2), (-s * .85, -.5, .1)) for i, s in ((0, 1), (1, -1))]
    return o

def w23(g):  # Pakcik Syah, ayah kembar
    W = g == 'W'; sk = '#c08a60'; o = Orang(g, 4.5 if W else 5.75, 1.17 if W else 1, 1.10, (0, 3, -6) if W else (0, 0, 0), (0, -5, 6) if W else (2, -5, -5))
    if W: o.tgn((.6, -.45, -.8), (-.10, -.8, .75), 1); o.tgn((-.85, -.3, .0), (-.25, -.35, 1), -1)
    else: o.tgn((.6, -.4, -.9), (-.45, -.9, .35), 1); o.tgn((-.42, 0, -1), (0, -.3, -1), -1)
    h = o.Sz * .46; pr = o.baju(h, 1.02, .98, .88)
    def cl(p):
        ln = o.lengan_m(p); fr = (p[:, 1] < 0) & ~ln; c = warna(p, '#86603c'); c = cat(c, ~ln & (np.abs((p[:, 0] / .30) % 1 - .5) < .10), '#f0dcb0'); c = cat(c, fr & (np.abs(p[:, 0]) < .12), '#a27a50'); return cat(c, o.hujung(p, .09) & ln, '#f0dcb0')
    pakaian(pr, o.arms, (.35, .33, .33), cl, folds=(.02, 6, .2), M=o.M); o.butang([(0, o.Sz * q) for q in (.90, .80, .70, .60)], prof=pr, c='#fff4dc', r=.045); kolar(o, '#f0dcb0')
    seluar(o, h, '#3f5a4a', '#4a3024', W, 1.04, (.43, .36, .32))
    K = kepala(dict(skin=sk, mouth='gigi', eye=1.12 if W else .97, brow='#3a3032', bw=1.2, nose=1.16, jaw=1.06, lines=True), o.H); rambut(o.H, '#544c4e', 'pendek'); misai(K, o.H, '#544c4e', w=.34, tebal=1.0)
    w = o.arms[0][2]; B = o.M @ T(w[0] - .16, w[1] - .40, w[2] + .30) @ R(0, 12)
    bina(lambda p: box(p, (0, 0, 0), (.44, .05, .56), .025), (-.55, -.15, -.7), (.55, .15, .7), .0135, lambda p: cat(cat(cat(warna(p, '#f2efe6'), (p[:, 2] > .30) & (p[:, 2] < .44) & (np.abs(p[:, 0]) < .34), '#2b2b33'), (np.abs(p[:, 0] + .18) < .15) & (np.abs(p[:, 2] - .06) < .15), '#7f95d8'), (np.abs(p[:, 0]) < .34) & (((p[:, 0] > .03) & (p[:, 2] < .22)) | (p[:, 2] < -.16)) & (p[:, 2] > -.48) & ((p[:, 2] / .09) % 1 < .38), '#8a8a90'), 'kain', B)
    o.tapak(0, 'genggam', sk, (-.2, -.5, 1)); o.tapak(1, 'buka' if W else 'santai', sk, (-.1, 1, 0) if W else (-1, .1, 0)); return o

def w24(g):  # Makcik Mariam, ibu kembar
    W = g == 'W'; sk = '#cb966d'; o = Orang(g, 4.1 if W else 5.25, 1.17 if W else 1, 1.0, (0, -3, 7) if W else (0, 0, 0), (2, 6, -6) if W else (3, 5, 5))
    if W: o.tgn((.55, -.3, -.8), (.12, -1, .12), 1); o.tgn((-.75, -.4, -.05), (-.08, -.35, 1), -1)
    else: o.tgn((.5, -.3, -1), (-.62, -.9, -.3), 1); o.tgn((-.5, -.3, -1), (.62, -.9, -.3), -1)
    ibu(o, W, sk, '#f3b58e', '#b5405a', '#fff3e4', '#7d2340', '#a8254a', '#f3b58e', '#5a3218', 'ombak')
    w = o.arms[0][2] + o.arms[0][3] * .22; c = A(*w) if W else A(0, w[1] - .10, w[2] - .02); B = o.M @ T(c[0], c[1] - .06, c[2] - (1.16 if W else 1.22))
    def col(p): z = p[:, 2]; c = warna(p, '#f4efe2'); c = cat(c, (z > .02) & (z < .30), '#8fb4e8'); c = cat(c, z > .62, '#d9587a'); return cat(c, np.minimum.reduce([np.abs(z - k) for k in (.02, .32, .62)]) < .025, '#5068b4')
    bina(lambda p: np.minimum.reduce([cyl(p, (0, 0, k), .36, .145, .04) for k in (-.13, .17, .47)] + [cyl(p, (0, 0, .67), .33, .06, .04)]), (-.5, -.5, -.4), (.5, .5, .85), .0145, col, 'kilat', B)
    bina(lambda p: tube(p, [(-.40, 0, -.25), (-.40, 0, .80), (-.24, 0, 1.12), (.24, 0, 1.12), (.40, 0, .80), (.40, 0, -.25)], [.035] * 6, .04), (-.5, -.12, -.35), (.5, .12, 1.25), .0125, '#b9bcc4', 'kilat', B)
    if W: o.tapak(0, 'genggam', sk, (0, -.25, 1), (-.35, -1, -.1)); o.tapak(1, 'buka', sk, (-.1, 1, -.1))
    else: o.tapak(0, 'genggam', sk, (0, -1, 0)); o.tapak(1, 'genggam', sk, (0, -1, 0))
    return o

SENARAI = [('01-pak-hikayat', w1), ('02-tok-wan', w2), ('03-tok-mat', w11), ('04-nek-som', w3), ('05-nek-yah', w12), ('06-amar', w4), ('07-nuh', w13), ('08-amira', w5), ('09-nuha', w14), ('10-harun', w6), ('11-hud', w15), ('12-laili', w7), ('13-laila', lambda g: w7(g, True)), ('14-teacher-ros', w18), ('15-ustaz-musa', w17), ('16-cikgu-nur', w10), ('17-abu-durja', w8), ('18-ummu-sirna', w9), ('19-abang-amir', w19), ('20-akak-aminah', w20), ('21-bro-hafiz', w21), ('22-sis-diana', w22), ('23-pakcik-syah', w23), ('24-makcik-mariam', w24)]
NAMA, SEMUA = zip(*SENARAI)
if __name__ == '__main__':
    g, ids, out = sys.argv[1:4]; uji = len(sys.argv) > 4; enjin.KASAR = 1.7 if uji else 1; os.makedirs(out, exist_ok=True)
    for i in map(int, ids.split(',')):
        t = time.time(); kosong(); o = SEMUA[i - 1](g); H = o.tinggi + {1: .35, 18: .3, 14: 1.3 if g == 'W' else .3, 3: .7 if g == 'W' else .1}.get(i, .1); Hf = H + 1.0; c = Hf / 2 - .45
        lampu((-5, -9, H + 4), (0, 0, H * .6), 4.5, 1500, (1, .94, .86)); lampu((8, -7, H * .6), (0, 0, H * .5), 7, 480 if g == 'K' else 420, (.86, .9, 1) if g == 'K' else (.65, .8, 1))
        lampu((4, 7, H + 2), (0, 0, H * .7), 4, 900 if g == 'K' else 1500, (1, .96, .9) if g == 'K' else (.6, .82, 1)); lampu((-6, 5, H * .6), (0, 0, H * .6), 3, 350 if g == 'K' else 700, (1, .9, .8) if g == 'K' else (.6, .82, 1))
        w, h = (300, 400) if uji else (960, 1280); D = 30 if g == 'K' else 20; lens = 36 * D / Hf
        render(f'{out}/{NAMA[i-1]}.png', w, h, (0, -D, c + (1.2 if g == 'K' else .3)), (0, 0, c), lens, 24 if uji else 36, kuat=.45)
        print('SIAP', g, i, round(time.time() - t, 1), flush=True)
