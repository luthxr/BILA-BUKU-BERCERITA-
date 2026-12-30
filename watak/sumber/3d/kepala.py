"""Kepala, mata, mulut, tudung, rambut, janggut. Unit tempatan: dagu z=-1, ubun-ubun z=+1.04"""
from enjin import *

def kepala(o, M):
    """o: skin, eye(saiz), nose, jaw, mouth('gigi','senyum','sinis'), mood, brow, iris, old, lip, ears, st"""
    sk = srgb(o['skin']); g = o.get; es = g('eye', 1); ns = g('nose', 1); jw = g('jaw', 1); mouth = g('mouth', 'senyum'); evil = g('mood') == 'jahat'; closed = g('mood') == 'pejam'
    ex, ez = .325 * g('exs', 1), .08; er = A(.205 * es, .22, .225 * es * (.8 if evil else 1)); ec = [A(s * ex, -.545 + .02 * es, ez) for s in (-1, 1)]
    chinz = g('chin', 0); ears = g('ears', True)
    def dasar(p, leher=True):
        d = ell(p, (0, .08, .28), (.82, .86, .76)); d = smin(d, ell(p, (0, -.14, -.42 - chinz * .5), (.665 * jw, .62, .56 + chinz * .5)), .38)
        q = p.copy(); q[:, 0] = np.abs(q[:, 0]); ck = g('cheek', 1)
        d = smin(d, ell(q, (.36, -.50, -.30), (.25 * ck, .24 * ck, .23 * ck)), .22)
        if evil: d = smin(d, ell(q, (.44, -.50, -.16), (.17, .16, .09)), .16)
        d = smin(d, ell(p, (0, -.72, -.80 - chinz), (.17, .13, .12)), .2)
        n = ell(p, (0, -.83, -.15), (.125 * ns, .15 * ns, .105 * ns)); n = smin(n, ell(q, (.10 * ns, -.76, -.17), (.08 * ns, .10, .075 * ns)), .05)
        n = smin(n, cap(p, (0, -.70, .12), (0, -.82, -.10), .05, .075), .08); d = smin(d, n, .09)
        if leher: d = smin(d, cap(p, (0, .14, -.7), (0, .20, -1.28), .31, .31), .2)
        if ears and leher:
            e = ell(q, (.86, .05, -.02), (.10, .19, .25)); e = smax(e, -ell(q, (.96, -.02, .0), (.07, .11, .16)), .05); d = smin(d, e, .06)
        if g('old'):
            d = d + .012 * np.exp(-((q[:, 0] - (.30 + (-.22 - p[:, 2]) * .35)) / .03) ** 2) * (p[:, 2] < -.2) * (p[:, 2] > -.62) * (p[:, 1] < 0)
            d = d + .009 * np.clip(np.sin(p[:, 2] * 46 + np.cos(p[:, 0] * 4)), 0, 1) * ss(.42, .5, p[:, 2]) * (1 - ss(.75, .85, p[:, 2])) * (p[:, 1] < -.3)
        return d
    def muka_y(x, z, off=0):
        y = np.linspace(-1.25, .3, 900); P = np.stack([np.full(900, x), y, np.full(900, z)], 1).astype(np.float32); d = dasar(P); i = int(np.argmax(d < 0)); return y[i] - off
    mz = -.50 - chinz * .4; mw = .27 * g('mws', 1); mh = .23 * g('mhs', 1); cv = .55
    xs = np.linspace(-.5, .5, 21); ysrf = np.array([muka_y(x, mz - .02) for x in xs])
    my = lambda x: np.interp(x, xs, ysrf)
    def moon(p, ex=0): x = p[:, 0]; up = p[:, 2] - (mz + cv * x * x); lo = mz + (cv + mh / mw ** 2) * x * x - mh - p[:, 2]; return np.maximum(np.maximum(up, lo * .55), (np.abs(x) - mw) * .7) - ex
    if mouth == 'sinis': lp = [(x, mz + .03 * math.sin(x * 9) + .22 * x) for x in np.linspace(-.2, .26, 9)] if not g('licik') else [(x, mz - .07 + 1.15 * x * x + .15 * x) for x in np.linspace(-.2, .29, 11)]
    else: lp = [(x, mz - .06 + 1.0 * x * x) for x in np.linspace(-.24, .24, 11)]
    lpts = [(x, muka_y(x, z), z) for x, z in lp]; lrad = [.012] + [.022] * (len(lp) - 2) + [.012]
    def garis(p): return tube(p, lpts, lrad)
    # kelopak
    licik = g('licik')
    def ketinggian(p, s): return ez + er[2] * (.62 if not evil else .16 if licik else .30) - (0 if not evil else .12 if licik else .55) * (ex + .02 - np.abs(p[:, 0]))
    def head(p):
        d = dasar(p)
        for s, c in zip((-1, 1), ec):
            if closed: d = smin(d, ell(p, c + A(0, .02, 0), er * A(1.05, 1.0, .9)), .08); continue
            e = ell(p, c, er); d = smax(d, -(e - .018), .05)
            lid = np.maximum(e - .05, (ketinggian(p, s) - p[:, 2]) * .9 + np.maximum(0, 0)); lid = np.maximum(lid, -(e - .004)); d = smin(d, lid, .035)
            if evil or g('old'): l2 = np.maximum(np.maximum(e - .04, p[:, 2] - (ez - er[2] * .55)), -(e - .004)); d = smin(d, l2, .035)
        if mouth == 'gigi': d = smax(d, -np.maximum(moon(p), p[:, 1] - (my(p[:, 0]) + .26)), .035)
        else: d = smax(d, -garis(p), .025)
        return d
    red = srgb('#d9503f'); lipc = srgb(g('lip') or '#b8604f'); dk = srgb('#4a1016')
    def col(p):
        c = np.tile(sk, (len(p), 1)); fr = p[:, 1] < 0; q = np.abs(p[:, 0])
        bl = np.exp(-(((q - .44) / .17) ** 2 + ((p[:, 2] + .27) / .13) ** 2)) * fr; c = mix(c, red, bl * (.30 if not evil else .1))
        c = mix(c, red, np.exp(-((p[:, 0] / .16) ** 2 + ((p[:, 2] + .15) / .1) ** 2)) * fr * .16); c = mix(c, red, ss(.82, .95, q) * .22)
        if mouth == 'gigi':
            m = moon(p); c = mix(c, lipc, np.exp(-(np.maximum(m, 0) / .035) ** 2) * fr * (.85 if g('lip') else .35)); c = mix(c, dk, ((m < .008) & (p[:, 1] > my(p[:, 0]) + .025) & fr).astype(float))
        else:
            m = garis(p); up = p[:, 2] > mz - .06 + p[:, 0] ** 2 if mouth != 'sinis' or licik else p[:, 2] > mz + .22 * p[:, 0]
            c = mix(c, lipc, (1 - ss(.02, np.where(up, .05, .075), np.maximum(m, 0))) * (.9 if g('lip') else .3) * fr); c = mix(c, dk, (m < .004) * .75)
        return c
    bina(head, (-1.05, -1.12, -1.5 - chinz), (1.05, 1.02, 1.12), .0165, col, 'kulit', M)
    # mata
    ir = srgb(g('iris', '#5a3218')); gz = g('gaze', (0, 0))
    for s, c in zip((-1, 1), ec):
        def lengkung(pad, up=1, a0=-.98, a1=.98, n=11):  # garis tepi kelopak pada bola mata
            P = []
            for t in np.linspace(a0, a1, n):
                x = c[0] + er[0] * t; z = float(ketinggian(np.array([[x, 0, 0]]), s)[0]) if up else c[2] - er[2] * .55
                z = c[2] + min(z - c[2], er[2] * math.sqrt(max(0, 1 - t * t)) * 1.02) if up else z
                k = 1 - t * t - ((z - c[2]) / er[2]) ** 2; P.append((x, c[1] - er[1] * math.sqrt(max(k, .02)) - pad, z))
            return P
        if closed:
            P = [(c[0] + er[0] * t * 1.0, 0, c[2] - .10 + .13 * (1 - t * t)) for t in np.linspace(-1, 1, 11)]; P = [(x, c[1] + .02 - er[1] * math.sqrt(max(.1, 1 - ((x - c[0]) / er[0] / 1.05) ** 2 - ((z - c[2]) / er[2] / .9) ** 2)) - .004, z) for x, _, z in P]
            tb = lambda p: tube(p, P, [.012] + [.024] * 9 + [.012]); lo = np.min(P, 0) - .08; bina(tb, lo, np.max(P, 0) + .08, .011, '#2a1712', 'rambut', M); continue
        def ec_(p, c=c, s=s):
            x = p[:, 0] - c[0] - gz[0] + s * .012; z = p[:, 2] - c[2] - gz[1]; r = np.hypot(x, z * .96); R0 = .135 * es * (.8 if evil else 1) * g('irs', 1)
            w = np.tile(srgb('#f7f4ee'), (len(p), 1)); q = mix(np.tile(ir * .45, (len(p), 1)), ir * 1.5, ss(.1, -.12, z)); w = mix(w, q, 1 - ss(R0 - .008, R0 + .008, r)); w = mix(w, ir * .15, (1 - ss(0, .022, np.abs(r - R0 + .01))) * .8)
            return mix(w, A(.004, .003, .004), 1 - ss(R0 * .55 - .008, R0 * .55 + .008, r))
        bina(lambda p: ell(p, c, er), c - er - .05, c + er + .05, .009, ec_, 'mata', M)
        hx, hz = gz[0] - .045 * es, gz[1] + .055 * es; hy = c[1] - er[1] * math.sqrt(1 - (hx / er[0]) ** 2 - (hz / er[2]) ** 2)
        if not evil: bina(lambda p: ell(p, (c[0] + hx, hy, c[2] + hz), (.034 * es, .008, .038 * es)), (c[0] + hx - .08, hy - .04, c[2] + hz - .08), (c[0] + hx + .08, hy + .04, c[2] + hz + .08), .006, '#ffffff', 'cahaya', M)
        P = lengkung(.042); lw = .021 * (1.5 if g('lash') else 1); rd = np.interp(np.linspace(-1, 1, 11) * s, [-1, 0, 1], [lw * .5, lw, lw * 1.25])
        def lash(p):
            d = tube(p, P, rd)
            if g('lash'):
                e = np.array(P[-1 if s > 0 else 0]); d = np.minimum(d, cap(p, e, e + A(s * .085, -.0, .05), .024, .007)); e2 = np.array(P[-2 if s > 0 else 1]); d = np.minimum(d, cap(p, e2, e2 + A(s * .06, -.03, .075), .02, .006))
            return d
        bina(lash, np.min(P, 0) - .14, np.max(P, 0) + .14, .011, '#1c100d', 'rambut', M)
    # kening
    bw = g('bw', 1)
    for s in (-1, 1):
        zb = ez + .225 * es + (.115 if not evil else .05); P = []
        for t in np.linspace(-1, 1, 9):
            x = ex + .21 * t; z = zb + (.055 * (1 - t * t) - .03 * t if not evil else (.05 * (1 - t * t) + (.07 * t if s < 0 else .10 + .05 * t)) if licik else .15 * t + .03 * (1 - t * t)); P.append((s * x, muka_y(s * x, z, .012), z))
        rd = np.array([.028, .04, .046, .047, .046, .042, .036, .027, .014]) * bw
        bina(lambda p: tube(p, P, rd, .02), np.min(P, 0) - .1, np.max(P, 0) + .1, .012, g('brow', '#1d1110'), 'rambut', M)
    if mouth == 'gigi':
        def gigi(p): x = p[:, 0]; y = my(x) + .05; return np.maximum(np.maximum(np.maximum(moon(p, .012), (mz + cv * x * x - .085) - p[:, 2]), y - p[:, 1]), p[:, 1] - y - .09)
        bina(gigi, (-.4, -1, mz - .3), (.4, -.3, mz + .2), .011, '#fbf8f0', 'kilat', M)
        bina(lambda p: np.maximum(ell(p, (0, my(0) + .19, mz - mh * .95), (.15, .15, .085)), moon(p, .015)), (-.3, -1, mz - .4), (.3, -.2, mz), .012, '#d9605c', 'kilat', M)
    return dict(y=muka_y, mz=mz, dasar=dasar, chin=chinz, moon=moon, my=my)

def cermin_mata(K, M, col='#3a2a22', r=.265, z=.06, ex=.325):
    y = min(K['y'](.33, .1), K['y'](.33, -.12)) - .10
    def f(p):
        q = p.copy(); q[:, 0] = np.abs(q[:, 0]); d = torus(q, (ex, y, z), r, .024); d = np.minimum(d, tube(p, [(-.075, y, z + .05), (0, y - .02, z + .075), (.075, y, z + .05)], [.022] * 3))
        return np.minimum(d, cap(q, (ex + r, y, z + .04), (.90, .0, .10), .022))
    bina(f, (-1, y - .1, z - .4), (1, .1, z + .4), .0125, col, 'kilat', M)

def misai(K, M, col, w=.36, tebal=1, melentik=0, janggut=None, runcing=False, sejemput=False):
    z = K['mz'] + .135; P = []
    for t in np.linspace(0, 1, 8): x = .03 + w * t; zz = z - .085 * t ** 1.5 + melentik * max(0, t - .5) ** 1.3 * .75 + .02 * math.sin(t * 3); P.append((x, K['y'](min(x, .5), min(zz, z + .03), .03) - .02, zz))
    rd = np.array([.052, .068, .07, .064, .053, .042, .03, .012]) * tebal
    def f(p): q = p.copy(); q[:, 0] = np.abs(q[:, 0]); return tube(q, P, rd, .04) + .003 * np.sin(q[:, 0] * 25 + q[:, 2] * 70)
    bina(f, (-.75, -1.25, z - .35), (.75, -.4, z + .45), .0135, col, 'rambut', M)
    if runcing:
        c = -.86 - K['chin']; y = K['y'](0, c + .05)
        bina(lambda p: tube(p, [(0, y, c + .10), (0, y - .03, c - .08), (0, y - .05, c - .34)], [.07, .085, .008], .05), (-.2, y - .3, c - .45), (.2, y + .2, c + .3), .012, col, 'rambut', M)
    if janggut:
        pj = janggut
        def f(p):
            x = np.abs(p[:, 0]); th = np.arctan2(p[:, 0], -p[:, 1]); d = K['dasar'](p, False) - .06 - .05 * ss(-.3, -.9, p[:, 2]); d = smin(d, ell(p, (0, -.40, -.88 - pj * .4), (.44, .36, .3 + pj * .5)), .2)
            d = d + .013 * np.sin(th * 26 + p[:, 2] * 5)
            top = -.40 + .50 * ss(.30, .78, x) if not sejemput else -.70 - .25 * x * x; d = smax(d, (p[:, 2] - top) * .8, .06); d = smax(d, x - .33 - .10 * (p[:, 2] + 1), .12) if sejemput else d; d = smax(d, p[:, 1] - .06 + .15 * ss(-.5, 0, p[:, 2]), .06)
            m = K["moon"](p, .03); return smax(d, -np.maximum(m, p[:, 1] + .2), .04)
        bina(f, (-1, -1.1, -1.7 - pj), (1, .35, .3), .0175, col, 'rambut', M)

def tudung(M, c, o={}):
    """tudung labuh: kepala + lilitan leher + litup bahu"""
    W, H = o.get('bukaan', (.665, .84)); lb = o.get('labuh', 1.0); shw = o.get('bahu', 1.3); dep = o.get('dalam', .85); C = srgb(c); D = srgb(o['corak']) if o.get('corak') else None; IN = srgb(o.get('inner', c)) * (.55 if not o.get('inner') else 1)
    zb = -1.25 - .85 * lb
    def buka(p):
        z = p[:, 2] - .0; w = W * np.where(z < 0, 1 - .16 * z * z, 1); return (np.sqrt((p[:, 0] / w) ** 2 + (z / H) ** 2) - 1) * .6
    def f(p):
        x, y, z = p.T; d = ell(p, (0, .10, .22), (.965, .985, .97)); d = smin(d, ell(p, (0, .02, -.55), (.86, .88, .75)), .3)
        th = np.arctan2(x, -y); dr = lathe(p, [(zb, shw, dep), (zb + .35 * lb, shw * .98, dep * .97), (-1.30, shw * .78, dep * .86), (-.95, .72, .72), (-.6, .7, .7)], (.018, 6, 1)); d = smin(d, dr, .35)
        sw = z + .24 * np.sin(th * 1.0 + .4) + .10 * np.cos(th * 2); a = ss(-.62, -.95, z) * (1 - ss(-1.5, -2.3, z) * .5)
        d = d + a * .034 * np.sin(sw * 17) + .010 * np.sin(x * 9 + z * 4) * ss(-.7, .4, y)
        d = smin(d, tube(p, [(.62, -.55, -.42), (.36, -.83, -.82), (-.05, -.93, -.97), (-.42, -.80, -.85), (-.68, -.52, -.40)], [.10, .15, .16, .15, .10], .12), .12)
        op = np.maximum(buka(p), y - .15); d = smax(d, -op, .07); return smax(d, zb + .32 * lb * np.abs(np.sin(th * .5)) ** 2 * 1.0 - z, .05)
    def col(p):
        q = np.tile(C, (len(p), 1)); b = buka(p); q = mix(q, IN, ((b < -.0) & (p[:, 1] < 0) & (p[:, 2] > -.75)).astype(float))
        if D is not None:
            e = p[:, 2] - (zb + .32 * lb * np.sin(np.arctan2(p[:, 0], -p[:, 1]) * .5) ** 2); q = mix(q, D, (ss(.06, .08, e) - ss(.14, .16, e)))
        return q
    bina(f, (-shw - .15, -1.25, zb - .1), (shw + .15, 1.25, 1.3), .0205, col, 'kain', M)
    # anak tudung
    bina(lambda p: np.maximum(np.maximum(ell(p, (0, .08, .22), (.865, .90, .88)), -(buka(p) + .075)), p[:, 1] - .0), (-1, -1, -.9), (1, .1, 1.2), .017, lambda p: np.tile(IN, (len(p), 1)), 'kain', M)

def rambut(M, c, gaya):
    ikal = gaya == 'ikal'
    def f(p):
        x, y, z = p.T; th = np.arctan2(x, -y); d = ell(p, (0, .12, .32), (.92, .95, .86)); d = smin(d, ell(p, (0, .35, -.1), (.80, .68, .7)), .2)
        d = d + (.007 if gaya == 'budak' else .013) * np.sin(th * 15 + x * 7 + z * 5)
        if gaya == 'budak':
            line = .56 - .10 * np.abs(np.sin(x * 8.0 + .8)) - .10 * ss(.45, .7, np.abs(x)); d = smax(d, -np.maximum((z - line) * .8, y + .12), .05)
            for a, m, b, r in (((.15, -.35, 1.02), (-.45, -.86, .92), (-.72, -.80, .50), .17), ((.2, -.4, 1.02), (.0, -.96, .88), (-.22, -.95, .50), .17), ((.3, -.35, 1.02), (.45, -.88, .88), (.30, -.92, .50), .16), ((.35, -.3, 1.0), (.78, -.66, .82), (.74, -.70, .44), .16), ((.05, .2, 1.05), (.12, .25, 1.30), (.34, .22, 1.40), .13), ((-.12, .3, 1.05), (-.2, .35, 1.24), (-.38, .3, 1.32), .11)):
                d = smin(d, tube(p, [a, m, b], [r, r * .95, .025], .12), .09)
        elif gaya == 'comel':
            line = .60 - .09 * np.abs(np.sin(x * 5.2 + .6)) - .20 * ss(.55, .85, np.abs(x)); d = smax(d - .05 * ss(.3, .8, z), -np.maximum((z - line) * .8, y + .10), .05)
            for a, m, b, r in (((-.1, .1, 1.12), (.0, .1, 1.34), (.20, .0, 1.42), .11), ((.08, .2, 1.12), (.02, .25, 1.28), (-.16, .25, 1.36), .10)): d = smin(d, tube(p, [a, m, b], [r, r * .8, .02], .12), .09)
        elif gaya == 'jambul':
            line = .74 - .34 * ss(.45, .80, np.abs(x)); d = smax(d, -np.maximum((z - line) * .8, y + .10), .05)
            for i in range(6): u = -.50 + i * .20; d = smin(d, tube(p, [(u, -.70 + .25 * u * u, .84), (u + .05, -.74 + .3 * u * u, 1.10 - .55 * u * u), (u + .12, -.20, 1.24 - .6 * u * u), (u * .8, .35, 1.05)], [.13, .15, .15, .05], .12), .07)
        elif gaya == 'pendek':
            line = .70 - .34 * ss(.45, .80, np.abs(x)) + .05 * np.cos(x * 5); d = smax(d - .045 * ss(.3, .8, z) + .007 * np.sin(x * 34 + 5 * y), -np.maximum((z - line) * .8, y + .10), .05)
        elif gaya == 'kemas':
            line = .60 - .14 * ss(.35, .75, np.abs(x)); d = smax(d, -np.maximum((z - line) * .8, y + .10), .05)
            for a, m, b, r in (((-.42, -.34, .94), (.22, -.88, .96), (.78, -.58, .56), .15), ((-.38, -.1, 1.00), (.38, -.42, 1.12), (.88, -.24, .68), .15), ((-.45, -.36, .92), (-.72, -.64, .84), (-.80, -.50, .50), .12), ((-.3, .2, 1.00), (.3, .1, 1.12), (.82, .15, .78), .15)):
                d = smin(d, tube(p, [a, m, b], [r, r, .04], .14), .10)
        elif ikal:
            d = smax(d, -np.maximum((z - .58 + .10 * np.abs(x)) * .8, y + .12), .05); d = d - .055 * np.sin(x * 10 + 1) * np.sin(y * 10) * np.sin(z * 10 + .5) * ss(.3, .55, z)
            for i in range(9):
                a = -1.1 + i * .275; d = smin(d, ell(p, (.80 * math.sin(a), -.80 * math.cos(a) + .06, .74 + .07 * (i % 2)), (.19, .17, .19)), .06)
            for i in range(7): a = -1.2 + i * .4; d = smin(d, ell(p, (.55 * math.sin(a), -.42 * math.cos(a) + .1, 1.08 + .05 * (i % 2)), (.22, .22, .2)), .08)
        else:
            line = .50 + .20 * ss(.1, .5, x) - .12 * ss(-.1, -.6, x); d = smax(d, -np.maximum((z - line) * .8, y + .10), .05)
            for i, (a, b, m, r) in enumerate([((.30, -.35, 1.05), (-.75, -.80, .42), (-.25, -.86, .98), .17), ((.35, -.3, 1.08), (-.42, -.95, .42), (.0, -.92, 1.0), .16), ((.38, -.3, 1.08), (.80, -.70, .45), (.66, -.72, .92), .17), ((.1, -.1, 1.15), (.45, .1, 1.42), (.2, .0, 1.32), .16), ((-.1, .1, 1.12), (.15, .3, 1.40), (-.02, .22, 1.3), .16)]):
                d = smin(d, tube(p, [a, m, b], [r, r * .95, .02], .12), .10)
        side = np.maximum(np.maximum(np.abs(np.abs(x) - .85) - .2, np.abs(y - .0) - .12), z - .1); d = smax(d, -np.maximum(np.maximum(z - .12, np.abs(y - .05) - .24), .7 - np.abs(x)), .05)
        return smax(d, -.62 - z, .1)
    bina(f, (-1.15, -1.25, -.8), (1.15, 1.2, 1.6), .018, c, 'rambut', M)
