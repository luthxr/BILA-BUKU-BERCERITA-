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
    K = kepala(dict(skin=sk, mouth='gigi', eye=1.18 if W else 1.0, brow='#2a1914', nose=1.1, bw=1.15), o.H); misai(K, o.H, '#3a231b', w=.34, tebal=1.05, janggut=.12)
    def sb(p):
        x, y, z = p.T; d = ell(p, (0, .10, .70), (1.03, 1.04, .74)); q = z + .42 * np.abs(x) * np.sign(.15 - y) - .1 * x; d = d - .05 * np.abs(np.sin(q * 8.5)); return smax(d, (.36 + .10 * ss(0, 1, y) * -1 - z + .06 * np.abs(x)), .09)
    mesh(o, sb, (-1.2, -1.2, .1), (1.2, 1.25, 1.6), .018, '#f8efd9', 'kain', True)
    mesh(o, lambda p: ell(p, (0, -.93, .78), (.13, .08, .16)), (-.25, -1.2, .5), (.25, -.7, 1.05), .013, '#1fa98a', 'kilat', True); mesh(o, lambda p: ell(p, (0, -.905, .78), (.18, .07, .21)), (-.25, -1.2, .5), (.25, -.7, 1.05), .013, G, 'logam', True)
    ek = [(.62, .62, .5), (.92, .45, -.1), (.98, .2, -.8), (.92, -.02, -1.35)]
    def etail(p): q = p * A(1, 1, 1); d = tube(q, ek, [.12, .15, .17, .19], .1); return d + .02 * np.sin(p[:, 1] * 30)
    mesh(o, etail, (.3, -.4, -1.7), (1.3, .95, .8), .02, lambda p: cat(warna(p, '#f8efd9'), (p[:, 2] < -1.33) & (p[:, 2] > -1.43), G), 'kain', True)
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
    def kp(p):
        x, y, z = p.T; z = z + .12 * y; d = np.maximum(np.hypot(x / 1.0, (y - .10) / 1.02) - .93 + .05 * (z - .5), 0) ; q = np.stack([np.hypot(x, y - .1) - .90 + .06 * (z - .5), np.abs(z - .82) - .36], 1); return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - .06
    def kc(p): z = p[:, 2] + .12 * p[:, 1]; u = np.arctan2(p[:, 0], -p[:, 1]) * 11 / math.pi; tri = np.abs((u % 1) - .5) * .3; c = warna(p, '#fbf9f2'); c = cat(c, (np.abs(z - .56) < .018) | (np.abs(z - .63) < .012), '#b99a4b'); return cat(c, (np.abs(z - .80 - tri) < .02) & (np.hypot(p[:, 0], p[:, 1] - .1) > .8), '#b99a4b')
    mesh(o, kp, (-1.15, -1.1, .2), (1.15, 1.25, 1.5), .018, kc, 'kain', True)
    w = o.arms[0][2] + o.arms[0][3] * .38; top = w[2] + .08; tp = [(w[0], w[1], .05), (w[0], w[1], top - .1), (w[0], w[1] + .05, top + .16), (w[0], w[1] + .28, top + .22), (w[0], w[1] + .5, top + .08)]
    if W: tp = [(w[0] + .15, w[1] - .1, .05), (w[0], w[1], top), (w[0] - .02, w[1] + .05, top + .30), (w[0] - .2, w[1] + .1, top + .42), (w[0] - .42, w[1] + .12, top + .28)]
    mesh(o, lambda p: tube(p, tp, [.065, .075, .085, .085, .08], .05), np.min(tp, 0) - .2, np.max(tp, 0) + .2, .02, '#7a4726', 'kilat')
    o.tapak(0, 'genggam', sk, (0, .0, 1) if not W else (.9, 0, .3)); o.tapak(1, 'santai', sk, (-.4, -1, .3) if W else (-1, .1, 0)); return o

def kurung(o, b, hem, r, cl, lebar=1.06, folds=(.03, 7, .3)): pakaian(o.baju(hem, lebar, .88, .80), o.arms, r, cl, folds=folds, M=o.M)
def w3(g):
    W = g == 'W'; sk = '#c08a63'; o = Orang(g, 3.7 if W else 4.8, 1.2 if W else 1, 1.0, (4, 0, -8) if W else (3, 0, 0), (0, 7, 5) if W else (4, -5, -5))
    if W: o.tgn((.55, -.3, -.9), (-.05, -1, -.12), 1); o.tgn((-.85, -.35, -.1), (-.15, -.35, 1), -1)
    else: o.tgn((.55, -.3, -1), (-.62, -1, -.28), 1); o.tgn((-.55, -.3, -1), (.62, -1, -.28), -1)
    def cl(p): c = warna(p, '#c4657c'); a, m = bunga(p, .46, .145, 1.05, o.lengan_m(p)); return cat(cat(c, a, '#fadfd6'), m, '#e6a93c')
    def sk_(p): c = warna(p, '#523262'); a, m = bunga(p, .36, .14, .9); return cat(cat(c, a, '#e59a45'), m, '#fbe6b4')
    pakaian([(.28, .95, .74), (o.Sz * .3, .92, .70), (o.Sz * .5, .85, .62)], [], None, sk_, folds=(.03, 6, 2), M=o.M); kurung(o, 0, o.Sz * .33, (.35, .36, .40), cl); kasut_dua(o, '#7a4a3a', .36)
    K = kepala(dict(skin=sk, mouth='gigi' if W else 'senyum', old=True, mood='pejam', brow='#b5aaa0', bw=.8, ears=False, cheek=1.15, nose=1.1, exs=.95), o.H); cermin_mata(K, o.H, '#9a6240', .235, .04, .31); kerudung(o, '#efdcc0', corak='#c4657c')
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
    W = g == 'W'; sk = '#cf9870'; b = '#4fa898'; o = Orang(g, 2.65 if W else 3.2, 1.18 if W else 1.0, .70, (6, 6, -10) if W else (0, 0, 0), (-6, -7, 6) if W else (0, -6, -5), .35 if W else 0)
    if W: o.tgn((.7, -.45, -.5), (-.55, -1, .15), 1); o.tgn((-.85, -.2, .35), (-.4, -.2, 1), -1)
    else: o.tgn((.6, -.5, -.95), (-.85, -.75, .22), 1); o.tgn((-.6, -.5, -1), (.85, -.75, .02), -1)
    def cl(p):
        u = np.arctan2(p[:, 0], -p[:, 1]) * .8; row = np.floor(p[:, 2] / .27); d = np.hypot((((u + (row % 2) * .135) / .27) % 1 - .5) * .27, ((p[:, 2] / .27) % 1 - .5) * .27); h = o.Sz * .33; return cat(cat(warna(p, b), 1 - ss(.038, .056, d), '#fff5d6'), o.hujung(p, .07) | ((p[:, 2] < h + .16) & (p[:, 2] > h + .08)), '#fff5d6')
    pakaian([(.24, .78, .64), (o.Sz * .3, .68, .54), (o.Sz * .5, .60, .46)], [], None, lambda p: cat(warna(p, '#e2795a'), (p[:, 2] < .46) & (p[:, 2] > .37), '#fbe3b8'), folds=(.05, 7, 2), M=o.M); kurung(o, 0, o.Sz * .33, (.27, .27, .30), cl, 1.12, (.045, 7, .3)); kasut_dua(o, '#a2364e', .27, .82)
    K = kepala(dict(skin=sk, mouth='gigi', eye=1.3 if W else 1.16, brow='#33201a', bw=.75, nose=.78, cheek=1.2, ears=False, lash=True, exs=.96, lip='#cf6a62'), o.H); kerudung(o, '#f3a3b4', labuh=.42 if W else .5, bahu=1.0 if W else 1.05, corak='#ffffff')
    if W: w = o.arms[0][2]; buku(o.M @ T(w[0] - .38, w[1] - .30, w[2] + .12) @ R(1, -10), .85, 1.1, .2, '#2f5aa6'); o.tapak(0, 'santai', sk, (.3, -1, 0), (-1, -.15, .1)); o.tapak(1, 'buka', sk, (-.1, 1, -.1))
    else: y = min(o.arms[0][2][1], o.arms[1][2][1]) - .02; buku(o.M @ T(0, y - .05, o.Sz * .60) @ R(1, -7) @ R(0, -6), .95, 1.22, .2, '#2f5aa6'); o.tapak(0, 'santai', sk, (.1, -1, .1), (-1, -.42, .1)); o.tapak(1, 'santai', sk, (-.1, -1, .1), (1, -.42, .05))
    return o

def w6(g):
    W = g == 'W'; sk = '#b3774c'; b = '#2f7a55'; o = Orang(g, 4.3 if W else 5.6, 1.15 if W else .98, .92, (6, 5, -12) if W else (0, 0, 0), (-4, -5, 8) if W else (2, -5, 5), .1 if W else 0)
    if W: o.tgn((.75, -.6, -.1), (.35, -1, .45), 1); o.tgn((-.9, .4, -.55), (-.2, -.75, .45), -1)
    else: o.tgn((.5, -.05, -1), (-.55, -.62, -.42), 1); o.tgn((-.42, .02, -1), (-.03, -.35, -1), -1)
    h = o.Sz * .50; pr = o.baju(h, .92, .92, .86)
    def cl(p): z = p[:, 2]; c = warna(p, b); c = cat(c, (z < h + .20) | o.hujung(p, .18), '#215c40'); return c
    def ub(p, d):
        x, z = np.abs(p[:, 0]), p[:, 2] - h - .52; m = np.maximum(np.maximum(np.abs(z) - .30, x - .62 + .22 * ss(0, .3, z)), 0) ; rib = .012 * np.sin(np.arctan2(p[:, 0], p[:, 1]) * 60) * (p[:, 2] < h + .2); return d - .05 * (1 - ss(0, .03, m)) * (p[:, 1] < 0) * (~o.lengan_m(p)) + rib
    pakaian(pr, o.arms, (.33, .30, .30), cl, folds=(.02, 5, .1), M=o.M, ubah=ub)
    Z = o.Sz
    mesh(o, lambda p: smin(tube(p, [(.0, -.52, Z - .22), (.40, -.30, Z + .02), (.50, .15, Z + .14), (.0, .52, Z + .16), (-.50, .15, Z + .14), (-.40, -.30, Z + .02), (.0, -.52, Z - .22)], [.11, .17, .20, .26, .20, .17, .11], .1), ell(p, (0, .62, Z - .12), (.55, .24, .42)), .15), (-.85, -.85, Z - .7), (.85, 1.05, Z + .6), .024, '#28694a', 'kain')
    for s in (-1, 1): mesh(o, lambda p: tube(p, [(s * .16, -.62, Z - .24), (s * .19, -.72, Z - .55), (s * .17, -.74, Z - .95)], [.028] * 3), (s * .17 - .15, -.95, Z - 1.1), (s * .17 + .15, -.45, Z - .1), .014, '#f3ecdc', 'kain')
    fk = [(.52, -.34, Z + .12), (.60, .10, Z + .24), (.42, .55, Z + .30), (0, .74, Z + .32), (-.42, .55, Z + .30), (-.60, .10, Z + .24), (-.52, -.34, Z + .12)]
    mesh(o, lambda p: tube(p, fk, [.05] * 7), (-.8, -.6, Z - .2), (.8, 1, Z + .6), .02, '#22283c', 'kilat')
    for s in (-1, 1): mesh(o, lambda p: np.minimum(ell(p, (s * .50, -.50, Z + .02), (.22, .13, .26)), ell(p, (s * .50, -.58, Z + .01), (.15, .10, .18))), (s * .5 - .35, -.8, Z - .4), (s * .5 + .35, -.2, Z + .4), .017, lambda p: cat(warna(p, '#eeb02e'), p[:, 1] < -.645, '#22283c'), 'kilat')
    hz = h + .05; legs = [((.36, 0, hz), (.62, -.85, hz - .55), (.62, -.60, .42), 6, -14), ((-.36, 0, hz), (-.48, .20, 1.1), (-.60, 1.0, .55), -6, 48)] if W else [((.36, 0, hz), (.44, -.05, 1.55), (.46, 0, .32), 16, 0), ((-.36, 0, hz), (-.44, -.05, 1.55), (-.46, 0, .32), -16, 0)]
    kaki(legs, '#26375e', '#d1452f', (.40, .33, .29), o.M, 1.0)
    K = kepala(dict(skin=sk, mouth='gigi' if W else 'senyum', eye=1.15 if W else 1.0, brow='#1c1110', bw=1.15, jaw=.95, cheek=.92), o.H); rambut(o.H, '#1f1416', 'remaja')
    if W: o.tapak(0, 'buka', sk, (.3, .5, 1)); w = o.arms[1][2] + o.arms[1][3] * .4
    else: w = o.arms[1][2] + o.arms[1][3] * .4
    if not W: o.tapak(0, 'santai', sk, (.3, -1, .2))
    o.tapak(1, 'genggam', sk, (-1, .1, .1)); buku(o.M @ T(w[0] + .02, w[1] - .05, w[2] - (.42 if not W else .1)) @ R(2, 70) @ R(0, 8), .8, 1.1, .2, '#b5452f'); return o

def w7(g):
    W = g == 'W'; sk = '#cb966d'; o = Orang(g, 4.1 if W else 5.3, 1.15 if W else .98, .88, (0, 4, -8) if W else (0, 0, 0), (0, -7, 6) if W else (2, 5, 5))
    if W: o.tgn((.75, -.4, -.2), (.1, -.45, 1), 1); o.tgn((-.6, -.45, -.8), (.55, -1, .25), -1)
    else: o.tgn((.42, .0, -1), (.02, -.4, -1), 1); o.tgn((-.55, -.3, -1), (.55, -1, .25), -1)
    pr = o.baju(.26, 1.18, .90, .82); c1 = '#5068b4'
    def bg(p): return (p[:, 0] * .74 + (p[:, 2] - o.Sz * .72) * .67)
    def cl(p):
        x, z = np.abs(p[:, 0]), p[:, 2]; ln = o.lengan_m(p); fr = (p[:, 1] < 0) & ~ln; v = .26 + .20 * ss(o.Sz, 0, z); c = warna(p, c1); c = cat(c, (~ln & (z < 1.0)) | (fr & (x < v)), '#f1e4cc'); c = cat(c, fr & (x >= v) & (x < v + .08) & (z > 1.0), '#93a5de'); return c
    def ub(p, d): x, z = np.abs(p[:, 0]), p[:, 2]; v = .26 + .20 * ss(o.Sz, 0, z); return d - .05 * np.maximum(ss(v, v + .04, x) * (p[:, 1] < 0), (p[:, 1] >= 0)) * ss(.98, 1.02, z)
    pakaian(pr, o.arms, (.32, .32, .34), cl, folds=(.045, 7, .9), M=o.M, ubah=ub)
    zz = np.linspace(0, 1, 9); st = []
    for t in zz: x = -.62 + 1.42 * t; z = o.Sz - .35 - (o.Sz * .44) * t; st.append((x, titik(o, min(x, .7), z, pr) - .10 if x < .75 else -.25, z))
    mesh(o, lambda p: tube(p, st, [.05] * 9), np.min(st, 0) - .15, np.max(st, 0) + .15, .02, '#8a4f2a', 'kilat')
    bx = A(1.08, -.35, o.Sz * .42)
    mesh(o, lambda p: np.minimum(box(p, bx, (.46, .18, .38), .09), np.maximum(box(p, bx + A(0, -.05, .12), (.48, .19, .28), .09), (bx[2] - .02 - .12 * np.sqrt(np.maximum(0, 1 - ((p[:, 0] - bx[0]) / .5) ** 2))) - p[:, 2])), bx - A(.7, .5, .6), bx + A(.7, .5, .6), .018, lambda p: cat(warna(p, '#a8632f'), np.hypot(p[:, 0] - bx[0], p[:, 2] - bx[2] + .06) < .06, '#f0c860'), 'kilat')
    kasut_dua(o, '#f3eee2', .34, 1, '#c9b79a')
    K = kepala(dict(skin=sk, mouth='gigi' if W else 'senyum', eye=1.18 if W else 1.02, brow='#33201a', bw=.75, nose=.85, ears=False, lash=True, exs=.95, lip='#c8565a', jaw=.95), o.H); kerudung(o, '#8670c4', labuh=.40 if W else .6, bahu=1.05 if W else 1.12)
    w = o.arms[1][2]; m = o.M @ T(w[0] + .30, w[1] - .30, w[2] + .28) @ R(1, 8) @ R(0, -14)
    def sk2(p):
        x, z = p[:, 0], p[:, 2]; c = warna(p, '#fffaf0'); f = p[:, 1] < -.05; c = cat(c, z > .46, '#dd5f58'); r = np.hypot(x, z + .05); star = np.abs(r - .22 * (1 + .25 * np.cos(5 * np.arctan2(z + .05, x)))) < .022; return cat(c, f & (star | ((np.abs(z + .42) < .02) & (np.abs(x) < .28))), '#4d4470')
    bina(lambda p: box(p, (0, 0, 0), (.46, .06, .62), .02), (-.55, -.12, -.7), (.55, .12, .7), .0145, sk2, 'kain', m); o.tapak(1, 'santai', sk, (-.2, -1, -.2), (.85, -.4, .3))
    if W: q = o.arms[0][2] + o.arms[0][3] * .42; o.tapak(0, 'genggam', sk, (.2, 1, 0)); mesh(o, lambda p: np.minimum(cap(p, q + A(-.35, -.15, -.35), q + A(.42, -.18, .55), .05), cap(p, q + A(.42, -.18, .55), q + A(.52, -.18, .68), .05, .005)), q - .9, q + .95, .016, lambda p: cat(warna(p, '#f0b020'), p[:, 2] > q[2] + .55, '#3a2a26'), 'kilat')
    else: o.tapak(0, 'santai', sk, (1, .1, 0))
    return o

def w8(g):
    W = g == 'W'; sk = '#a97a5a'; k = '#262238'; m = '#8c1c30'; G = '#d3a23c'; gl = '#15121c'; o = Orang(g, 5.0 if W else 6.3, 1.1 if W else .95, 1.02, (-3, 0, -8) if W else (0, 0, 0), (6, -5, 6) if W else (5, 4, -5))
    if W: o.tgn((.85, -.45, -.1), (.35, -.8, .75), 1); o.tgn((-.75, -.3, -.7), (.35, -1, .05), -1)
    else: o.tgn((.5, -.2, -1), (.10, -1, -.15), 1); o.tgn((-.6, -.25, -1), (.72, -1, .15), -1)
    Z = o.Sz; h = Z * .20; pr = o.baju(h, 1.12, .76, .88)
    def cl(p):
        x, z = np.abs(p[:, 0]), p[:, 2]; ln = o.lengan_m(p); fr = (p[:, 1] < 0) & ~ln; c = warna(p, k); v = .36 * ss(Z - 1.35, Z, z); c = cat(c, fr & (x < v + .22 * (z > Z - 1.35)) & (z > Z - 1.45), '#443d5c'); c = cat(c, fr & (x < v) & (z > Z - 1.35), '#ece4d6'); c = cat(c, fr & (x < .09 + .05 * ss(Z - .3, Z - 1, z)) & (z > Z - 1.25), m); c = cat(c, ~ln & (np.abs(z - Z * .56) < .11), '#0d0b12'); return cat(c, o.hujung(p, .2), m)
    def ub(p, d): return smax(d, -np.maximum(np.maximum(np.abs(p[:, 0]) - .30 * ss(Z * .5, 0, p[:, 2]), p[:, 1]), p[:, 2] - Z * .48), .03)
    pakaian(pr, o.arms, (.36, .33, .36), cl, folds=(.05, 6, .5), M=o.M, ubah=ub); o.butang([(.0, Z * .67), (0, Z * .62)], prof=pr)
    y = titik(o, 0, Z * .56, pr); mesh(o, lambda p: np.maximum(box(p, (0, y - .03, Z * .56), (.21, .06, .17), .03), -box(p, (0, y - .1, Z * .56), (.13, .1, .09), .01)), (-.3, y - .2, Z * .56 - .25), (.3, y + .15, Z * .56 + .25), .013, G, 'logam')
    kaki([((s * .32, 0, Z * .48), (s * .38, 0, Z * .25), (s * .42, 0, .32), s * 16, 0) for s in (-1, 1)], '#33303e', '#15111b', (.36, .33, .30), o.M, 1.05, tapak='#4a2a30')
    cp = [(.12, 1.95, 1.35), (Z * .5, 1.35, .98), (Z - .5, 1.10, .78), (Z + .02, .62, .56)]
    def cape(p): x, y, z = p.T; d = np.abs(lathe(p, cp, (.085, 9, .4))) - .035; op = np.arctan2(np.abs(x), -y); d = np.maximum(d, (1.15 + .15 * ss(Z, 0, z) - op) * .8); return np.maximum(np.maximum(d, z - Z + .05), .15 + .14 * np.abs(np.sin(np.arctan2(x, y) * 7)) - z)
    mesh(o, cape, (-2.4, -1.4, 0), (2.4, 1.75, Z + .2), .03, lambda p: mix(warna(p, m), srgb('#4d0d1c'), ss(Z * .5, 0, p[:, 2]) * .6), 'kain')
    def kol(p): x, y, z = p.T; t = z - Z + .15; r = np.hypot(x, y - .05); a = np.arctan2(np.abs(x), -(y - .05)); d = np.abs(r - .50 - .42 * np.clip(t, 0, 2)) * .85 - .03; top = .62 + .95 * np.exp(-((a - 1.35) / .55) ** 2); return np.maximum(np.maximum(d, (.72 - a) * .5), np.maximum(t - top, -t) * .8)
    mesh(o, kol, (-1.5, -1.3, Z - .4), (1.5, 1.5, Z + 1.6), .023, m, 'kain')
    K = kepala(dict(skin=sk, mouth='sinis', mood='jahat', chin=.14, brow='#15101a', bw=1.3, nose=1.25, iris='#b0561a', eye=1.15 if W else 1.05, jaw=.88), o.H); misai(K, o.H, '#17111b', w=.42, tebal=1.0, melentik=1, runcing=True)
    def rm(p): x, y, z = p.T; th = np.arctan2(x, -y); d = K['dasar'](p, False) - .07 + .012 * np.sin(th * 22); d = smax(d, -(np.maximum(-y - .02 - .15 * (z < .1), -9)) * 1.0 if False else (-y - .20 + .0), .06); return smax(smax(d, z - .5, .05), -.50 - z, .08)
    mesh(o, rm, (-1.1, -.5, -.8), (1.1, 1.2, .7), .02, '#17111b', 'rambut', True)
    HT = o.H @ T(0, .06, .50) @ R(0, -4) @ R(1, 5)
    def tp(p): x, y, z = p.T; r = np.hypot(x, y); br = np.maximum(r - 1.42, np.abs(z - .14 * ss(.9, 1.4, r) * (x / np.maximum(r, .01)) ** 2 * 1.6) - .035) * .7; cr = cyl(p * A(1, 1, 1), (0, 0, .75), .90, .78, .07) ; cr = np.maximum(r - .88 - .07 * (z / 1.4) ** 2, np.abs(z - .74) - .74) - .03; return smin(br, cr, .06)
    bina(tp, (-1.6, -1.6, -.3), (1.6, 1.6, 1.7), .021, lambda p: cat(warna(p, '#1d1a2a'), (p[:, 2] > .09) & (p[:, 2] < .40) & (np.hypot(p[:, 0], p[:, 1]) < 1.0), m), 'kain', HT)
    i = 0; w = o.arms[0][2] + o.arms[0][3] * .38
    if W: a, b_ = w + A(-.25, .05, -1.5), w + A(.22, -.10, 1.25)
    else: a, b_ = A(w[0] + .02, w[1], .05), A(w[0], w[1], w[2] + .16)
    mesh(o, lambda p: cap(p, a, b_, .05, .06), np.minimum(a, b_) - .2, np.maximum(a, b_) + .2, .02, '#1a1524', 'kilat'); mesh(o, lambda p: ell(p, b_, (.17, .17, .17)), b_ - .25, b_ + .25, .016, G, 'logam')
    o.tapak(0, 'genggam', gl, (.9, .1, .3) if W else (0, .1, 1)); w = o.arms[1][2]; M2 = o.M @ T(w[0] + .32, w[1] - .30, w[2] + .22) @ R(1, 12) @ R(0, -10); buku(M2, 1.0, 1.32, .26, '#4b3563', False)
    def kn(p): d = box(p, (0, -.17, -.05), (.17, .05, .15), .03); return np.minimum(d, np.maximum(torus(p, (0, -.17, .11), .10, .028), .08 - p[:, 2]))
    bina(kn, (-.3, -.3, -.3), (.3, 0, .35), .012, G, 'logam', M2); o.tapak(1, 'santai', gl, (-.3, -1, -.3), (.85, -.45, .15)); return o

def w9(g):
    W = g == 'W'; sk = '#c99a7e'; b = '#4a1e5c'; G = '#d0a53c'; H = '#128a68'; o = Orang(g, 4.7 if W else 6.0, 1.1 if W else .95, .90, (0, 5, 8) if W else (0, 0, 0), (4, 6, -6) if W else (4, -5, 5))
    if W: o.tgn((.7, -.45, -.5), (.05, -.6, 1), 1); o.tgn((-.95, -.3, .1), (-.35, -.7, .75), -1)
    else: o.tgn((.65, -.3, -.75), (.25, -.75, .85), 1); o.tgn((-.8, .1, -.75), (.65, -.55, -.45), -1)
    Z = o.Sz; b_ = o.b; pr = [(.10, 1.75, 1.30), (Z * .28, 1.10, .84), (Z * .57, .60, .47), (Z - .6, .74, .52), (Z - .16, .56, .42), (Z + .1, .32, .32)]
    def cl(p): z = p[:, 2]; ln = o.lengan_m(p); c = warna(p, b); c = cat(c, (z < .40) & (z > .24), G); c = cat(c, (z < .52) & (z > .48), G); c = cat(c, ~ln & (np.abs(z - Z * .57) < .09), G); return cat(c, o.hujung(p, .12), G)
    pakaian(pr, o.arms, (.29, .30, .44), cl, folds=(.09, 9, .7), M=o.M); y = titik(o, 0, Z * .57, pr); mesh(o, lambda p: ell(p, (0, y - .03, Z * .57), (.16, .08, .16)), (-.25, y - .2, Z * .57 - .25), (.25, y + .15, Z * .57 + .25), .014, H, 'kilat')
    def kol(p): x, y, z = p.T; t = z - Z + .25; r = np.hypot(x, y - .05); a = np.arctan2(np.abs(x), -(y - .05)); d = np.abs(r - .42 - .50 * np.clip(t, 0, 3) + .02 * np.cos(a * 14)) * .8 - .03; top = 1.15 + 1.05 * np.exp(-((a - 1.75) / .45) ** 2) + .25 * ss(2.2, 3.1, a); return np.maximum(np.maximum(d, (1.25 - a) * .6), np.maximum(t - top, -t) * .8)
    def kc(p): x, y, z = p.T; t = z - Z + .25; a = np.arctan2(np.abs(x), -(y - .05)); top = 1.15 + 1.05 * np.exp(-((a - 1.75) / .45) ** 2) + .25 * ss(2.2, 3.1, a); return cat(warna(p, '#6a2f84'), (t > top - .13) | (a < 1.33), G)
    mesh(o, kol, (-2, -1.2, Z - .5), (2, 2, Z + 2.2), .025, kc, 'kain'); kasut_dua(o, '#1c1024', .32)
    K = kepala(dict(skin=sk, mouth='sinis', mood='jahat', chin=.10, brow='#21101a', bw=.85, nose=.85, iris='#1f9a5a', ears=False, lash=True, lip='#8f1238', eye=1.2 if W else 1.08, jaw=.82, exs=.92, cheek=.9), o.H); kerudung(o, '#2a1438', labuh=.25 if W else .32, bahu=.95 if W else 1.0, inner='#6a2f84', dalam=.72)
    def mk(p): x, y, z = p.T; q = p - A(0, .10, .24); k = np.linalg.norm(q / A(1.0, 1.02, 1.0), axis=1) - 1; band = np.abs(z - .62 + .30 * np.abs(x) - .22 * np.exp(-(x / .16) ** 2)) - .05 - .04 * np.exp(-(x / .2) ** 2); return np.maximum(np.maximum(np.abs(k) - .045, band * .8), y - .3)
    mesh(o, mk, (-1.15, -1.1, .1), (1.15, .4, 1.1), .015, G, 'logam', True); mesh(o, lambda p: (np.abs(p[:, 0]) / .13 + np.abs(p[:, 1] + .81) / .12 + np.abs(p[:, 2] - .80) / .2 - 1) * .07, (-.2, -1.1, .5), (.2, -.6, 1.1), .012, H, 'kilat', True)
    w = o.arms[0][2] + o.arms[0][3] * .4 + A(0, -.25, .30); B = o.M @ T(*w)
    bt = lambda p, e=0: smax(smin(ell(p, (0, 0, .05), (.40 - e, .40 - e, .40 - e)), cap(p, (0, 0, .3), (0, 0, .72), .13 - e * .7), .12), p[:, 2] - .70, .02)
    bina(lambda p: np.maximum(bt(p), -bt(p, .035)), (-.5, -.5, -.5), (.5, .5, .85), .016, '#cfeee6', 'kaca', B); bina(lambda p: np.maximum(bt(p, .05), p[:, 2] - .12 - .03 * np.sin(p[:, 0] * 9)), (-.5, -.5, -.5), (.5, .5, .4), .017, '#120818', 'kilat', B); bina(lambda p: torus(p, (0, 0, .70), .13, .045, 2), (-.3, -.3, .6), (.3, .3, .8), .013, G, 'logam', B)
    n = 26; sm = [(.26 * math.sin(t * 1.0) * (.3 + t / 7), .1 * math.cos(t * 1.3), .72 + t * .26) for t in np.linspace(0, 6.6, n)]
    bina(lambda p: tube(p, sm, .13 * np.sin(np.linspace(.35, math.pi - .04, n)) + .015, .12), np.min(sm, 0) - .25, np.max(sm, 0) + .25, .022, '#2a1240', 'kilat', B)
    for x, z in ((-.45, 1.3), (.5, 1.7), (.42, .95)): bintang(B @ T(x, -.1, z), .15)
    o.tapak(0, 'genggam', sk, (.2, 1, 0)); o.tapak(1, 'buka' if W else 'santai', sk, (-.2, 1, .1) if W else (-.4, -1, .3)); return o

def w10(g):
    W = g == 'W'; sk = '#ba8058'; b = '#dd5f45'; o = Orang(g, 4.2 if W else 5.4, 1.17 if W else 1, .94, (0, -4, 8) if W else (0, 0, 0), (2, 7, -6) if W else (3, 5, 4))
    if W: o.tgn((.6, -.35, -.8), (-.5, -1, .1), 1); o.tgn((-.85, -.3, .2), (-.2, -.35, 1), -1)
    else: o.tgn((.6, -.3, -1), (-.55, -1, .08), 1); o.tgn((-.6, -.3, -1), (.55, -1, .08), -1)
    h = o.Sz * .30
    def cl(p): c = warna(p, b); a, m = bunga(p, .38, .145, 1.05, o.lengan_m(p)); z = p[:, 2]; low = z < h + 1.05; c = cat(cat(c, a * low, '#fbdcae'), m * low, '#ffffff'); return cat(c, (z < h + .12) & (z > h + .05) | o.hujung(p, .08), '#efc366')
    pakaian([(.26, 1.0, .78), (o.Sz * .3, .92, .70), (o.Sz * .5, .82, .60)], [], None, '#8f352e', folds=(.05, 7, 2), M=o.M); kurung(o, 0, h, (.33, .34, .38), cl); kasut_dua(o, '#5c2f3a', .34)
    K = kepala(dict(skin=sk, mouth='gigi', eye=1.12 if W else .98, brow='#2a1814', bw=.8, ears=False, lash=True, lip='#b23c44', nose=.92, exs=.96), o.H); cermin_mata(K, o.H, '#2c1a24', .25, .06, .312); kerudung(o, '#1f7a82', labuh=.42 if W else .62)
    if W: w = o.arms[0][2]; c0 = A(w[0] - .52, w[1] - .30, w[2] + .10)
    else: w = o.arms[0][2]; c0 = A(0, w[1] - .30, w[2] + .10)
    for i, (c, ww, dx, a) in enumerate((('#2f5fa0', 1.45, 0, 0), ('#e3a92e', 1.28, .05, 5), ('#4f8f4c', 1.36, -.04, -4), ('#7c3a74', 1.12, .03, 7))): buku(o.M @ T(*(c0 + A(dx, 0, .24 * i))) @ R(2, a) @ R(0, 90) @ R(2, 0), ww, .95, .23, c, False)
    if W: o.tapak(0, 'santai', sk, (.1, -.2, -1), (-.8, -.6, .1)); o.tapak(1, 'buka', sk, (-.1, 1, -.1))
    else: [o.tapak(i, 'santai', sk, (s * .2, -.25, -1), (-s * .75, -.65, .1)) for i, s in ((0, 1), (1, -1))]
    return o

SEMUA = [w1, w2, w3, w4, w5, w6, w7, w8, w9, w10]
NAMA = ['01-pencerita', '02-orang-tua-lelaki', '03-orang-tua-perempuan', '04-budak-lelaki', '05-budak-perempuan', '06-remaja-lelaki', '07-remaja-perempuan', '08-orang-jahat-lelaki', '09-orang-jahat-perempuan', '10-cikgu-pustakawan']
if __name__ == '__main__':
    g, ids, out = sys.argv[1:4]; uji = len(sys.argv) > 4; enjin.KASAR = 1.7 if uji else 1; os.makedirs(out, exist_ok=True)
    for i in map(int, ids.split(',')):
        t = time.time(); kosong(); o = SEMUA[i - 1](g); H = o.tinggi + {8: 1.1, 9: 1.3 if g == 'W' else .7}.get(i, .1); Hf = H + 1.0; c = Hf / 2 - .45
        lampu((-5, -9, H + 4), (0, 0, H * .6), 4.5, 1500, (1, .94, .86)); lampu((8, -7, H * .6), (0, 0, H * .5), 7, 480 if g == 'K' else 420, (.86, .9, 1) if g == 'K' else (.65, .8, 1))
        lampu((4, 7, H + 2), (0, 0, H * .7), 4, 900 if g == 'K' else 1500, (1, .96, .9) if g == 'K' else (.6, .82, 1)); lampu((-6, 5, H * .6), (0, 0, H * .6), 3, 350 if g == 'K' else 700, (1, .9, .8) if g == 'K' else (.6, .82, 1))
        w, h = (300, 400) if uji else (960, 1280); D = 30 if g == 'K' else 20; lens = 36 * D / Hf
        render(f'{out}/{NAMA[i-1]}.png', w, h, (0, -D, c + (1.2 if g == 'K' else .3)), (0, 0, c), lens, 24 if uji else 36, kuat=.45)
        print('SIAP', g, i, round(time.time() - t, 1), flush=True)
