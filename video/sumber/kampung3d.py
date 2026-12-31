"""Latar 3D Kampung Ilmu. Guna: python kampung3d.py <babak,...> <folder> [uji]"""
import sys, os, math, random, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../watak/sumber/3d'))
import numpy as np, bpy, enjin
from enjin import srgb, jaring, lampu, ss, mix
from mathutils import Matrix, Vector, Euler
rnd = random.Random(5); MAT = {}
def mat(c, r=.8, kind=None):
    k = (c, r, kind)
    if k in MAT: return MAT[k]
    m = bpy.data.materials.new(c); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = r; col = (*[float(x) for x in srgb(c)], 1); b.inputs['Base Color'].default_value = col
    if kind == 'papan':
        t = nt.nodes.new('ShaderNodeTexCoord'); w = nt.nodes.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = 1.6; w.inputs['Distortion'].default_value = .15; w.wave_profile = 'SAW'; w.bands_direction = 'Z'; nt.links.new(t.outputs['Object'], w.inputs['Vector'])
        rp = nt.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].color = (*[x * .55 for x in col[:3]], 1); rp.color_ramp.elements[0].position = .0; rp.color_ramp.elements[1].position = .12; rp.color_ramp.elements[1].color = col; nt.links.new(w.outputs['Fac'], rp.inputs[0]); nt.links.new(rp.outputs[0], b.inputs['Base Color'])
    if kind == 'cahaya': b.inputs['Emission Color'].default_value = col; b.inputs['Emission Strength'].default_value = .45
    MAT[k] = m; return m
CUBE = {}
def kotak(M, p, s, c, r=.8, rot=(0, 0, 0), kind=None, bev=.04):
    """kotak: pusat p, saiz penuh s"""
    k = tuple(round(x, 3) for x in s) + (c, r, kind, bev)
    if k not in CUBE:
        import bmesh
        me = bpy.data.meshes.new('k'); b = bmesh.new(); bmesh.ops.create_cube(b, size=1); bmesh.ops.scale(b, vec=s, verts=b.verts); bv = min(bev, min(s) * .3); bmesh.ops.bevel(b, geom=b.edges[:], offset=bv, segments=2, affect='EDGES'); b.to_mesh(me); b.free(); me.materials.append(mat(c, r, kind)); CUBE[k] = me
    o = bpy.data.objects.new('k', CUBE[k]); bpy.context.collection.objects.link(o); o.matrix_world = M @ Matrix.Translation(p) @ Euler(rot).to_matrix().to_4x4(); return o
def silinder(M, a, b, r1, r2, c, r=.8, n=16):
    import bmesh
    a, b = Vector(a), Vector(b); d = b - a; me = bpy.data.meshes.new('s'); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r1, radius2=r2, depth=d.length); bm.to_mesh(me); bm.free(); me.shade_smooth(); me.materials.append(mat(c, r)); o = bpy.data.objects.new('s', me); bpy.context.collection.objects.link(o); o.matrix_world = M @ Matrix.Translation((a + b) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); return o
BOL = {}
def bola(M, p, s, c, r=.9, lasak=0):
    import bmesh
    k = (c, r, lasak, rnd.randrange(3) if lasak else 0)
    if k not in BOL:
        me = bpy.data.meshes.new('b'); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1)
        if lasak:
            for v in bm.verts: q = v.co * 4.2 + Vector((k[3] * 3,) * 3); v.co *= 1 + lasak * (math.sin(q.x * 1.7) * math.sin(q.y * 1.9 + 1) + math.sin(q.z * 2.3 + q.x) * .6)
        bm.to_mesh(me); bm.free(); me.shade_smooth(); me.materials.append(mat(c, r)); BOL[k] = me
    o = bpy.data.objects.new('b', BOL[k]); bpy.context.collection.objects.link(o); o.matrix_world = M @ Matrix.Translation(p) @ Matrix.Diagonal((*s, 1)); return o
def poli(M, v, f, c, r=.8, tebal=0, kind=None):
    me = bpy.data.meshes.new('p'); me.from_pydata(v, [], f); me.materials.append(mat(c, r, kind)); o = bpy.data.objects.new('p', me); bpy.context.collection.objects.link(o); o.matrix_world = M
    if tebal: m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = tebal
    return o
I = Matrix.Identity(4); at = lambda x, y, z=0, rz=0, k=1: Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Scale(k, 4)
jalan = lambda x: .55 * np.sin(x * .22)            # garis tengah jalan (y) ikut x
def tinggi(x, y): return .10 * np.sin(x * .35 + 1) * np.cos(y * .3) * ss(3, 7, np.abs(y - jalan(x))) + ss(26, 70, y) * (7 + 3.2 * np.sin(x * .07 + 1) + 1.8 * np.sin(x * .16)) + ss(24, 60, np.abs(x)) * 4
def tanah():
    xs = np.linspace(-75, 75, 620); ys = np.concatenate([np.linspace(-26, 24, 420), np.linspace(24.2, 85, 130)]); X, Y = np.meshgrid(xs, ys, indexing='ij'); d = np.minimum(np.abs(Y - jalan(X)) - 2.3, np.where((Y > 0) & (Y < 40), np.abs(X - .6 * np.sin(Y * .3)) - 1.25, 9)); d = d + .16 * np.sin(X * 3.1 + Y) * np.sin(Y * 2.3)
    Z = tinggi(X, Y) - .07 * (1 - ss(-.1, .35, d)); v = np.stack([X, Y, Z], -1).reshape(-1, 3).astype(np.float32); n, m = X.shape; i = (np.arange(n - 1)[:, None] * m + np.arange(m - 1)).ravel(); t = np.r_[np.c_[i, i + m, i + m + 1], np.c_[i, i + m + 1, i + 1]]
    x, y = v[:, 0], v[:, 1]; g = mix(np.tile(srgb('#7cbb4a'), (len(v), 1)), srgb('#5fa53f'), .5 + .5 * np.sin(x * .5 + 2 * np.sin(y * .33))); g = mix(g, srgb('#4c9a58'), ss(26, 60, y)); D = d.ravel(); c = mix(np.tile(srgb('#e3b87a'), (len(v), 1)), srgb('#d3a262'), .5 + .5 * np.sin(x * 1.3) * np.sin(y * 2.1)); jaring(v, t, mix(c, g, ss(-.05, .22, D)), 'kain')
    # rumput
    R = np.random.RandomState(2); import bmesh; me = bpy.data.meshes.new('r'); vs, fs = [], []
    for k in range(7): a = k * .9; b = Vector((math.cos(a) * .07, math.sin(a) * .07, 0)); q = Vector((-math.sin(a), math.cos(a), 0)) * .022; tp = b * 3.0 + Vector((0, 0, .20 + .05 * (k % 3))); n0 = len(vs); vs += [b - q, b + q, tp]; fs.append((n0, n0 + 1, n0 + 2))
    me.from_pydata(vs, [], fs); me.materials.append(mat('#8fcb52'))
    for x, y in R.uniform((-26, -14), (26, 24), (9000, 2)):
        dd = min(abs(y - float(jalan(x))) - 2.3, abs(x - .6 * math.sin(y * .3)) - 1.25 if y > 0 else 9)
        if dd > .2 + .25 * R.rand(): o = bpy.data.objects.new('r', me); bpy.context.collection.objects.link(o); o.matrix_world = at(x, y, float(tinggi(np.float32(x), np.float32(y))) - .02, R.rand() * 360, .7 + R.rand() * .7)
def bumbung(M, W, D, z0, h, c, o=.75):
    """bumbung panjang: tebar layar di kiri kanan (paksi x), genting bertingkat"""
    n = 11
    for s in (-1, 1):
        L = D / 2 + o; sl = math.hypot(L, h); an = math.atan2(h, L)
        for i in range(n):
            t = (i + .5) / n; kotak(M, (0, s * L * (1 - t), z0 + h * t + .03), (W + 2 * o, sl / n * 1.28, .13), c if i % 2 else kelam(c, .9), .75, (-s * an + s * .07 if s > 0 else an - .07, 0, 0))
    kotak(M, (0, 0, z0 + h + .08), (W + 2 * o + .2, .34, .2), kelam(c, .7))
    for s in (-1, 1):
        x = s * (W / 2); poli(M, [(x, -D / 2, z0 + .1), (x, D / 2, z0 + .1), (x, 0, z0 + h * D / (D + 2 * o) + .1)], [(0, 1, 2)], '#f2dfb8', tebal=.1)
        for q in (-1, 1): L = D / 2 + o; kotak(M, (s * (W / 2 + o), q * L / 2, z0 + h / 2), (.12, math.hypot(L, h) + .7, .34), '#fff3d8', rot=((-1 if q > 0 else 1) * math.atan2(h, L), 0, 0))
def kelam(c, k): return '#' + ''.join('%02x' % int(min(255, int(c[i:i + 2], 16) * k)) for i in (1, 3, 5))
def tingkap(M, x, y, z, c, rz=0, w=1.05, h=1.25):
    Q = M @ at(x, y, z, rz); kotak(Q, (0, 0, 0), (w + .24, .16, h + .24), '#fff6e2'); kotak(Q, (0, -.05, 0), (w, .12, h), '#3b4a66', .15)
    for s in (-1, 1):
        S_ = Q @ Matrix.Translation((s * (w / 2 + .05), -.10, 0)) @ Matrix.Rotation(s * math.radians(-28), 4, 'Z'); kotak(S_, (s * w / 4 + s * .03, 0, 0), (w / 2, .07, h), c)
        for k in range(6): kotak(S_, (s * w / 4 + s * .03, -.05, -h / 2 + .16 + k * (h - .3) / 5), (w / 2 - .14, .05, .07), kelam(c, .8), bev=.01)
    for k in (-1, 0, 1): kotak(Q, (k * .3, -.13, -.25), (.05, .05, .6), '#fff6e2', bev=.01)
    kotak(Q, (0, -.13, .06), (w, .07, .07), '#fff6e2', bev=.01)
def bunga(M, c, n=5):
    for i in range(n):
        x, y, z = rnd.uniform(-.28, .28), rnd.uniform(-.28, .28), rnd.uniform(.35, .62); silinder(M, (x * .3, y * .3, 0), (x, y, z), .015, .015, '#3f8f3a')
        for a in range(5): bola(M, (x + .055 * math.cos(a * 1.257), y - .02, z + .055 * math.sin(a * 1.257)), (.045, .03, .045), c)
        bola(M, (x, y - .05, z), (.032, .02, .032), '#ffd34a')
def pasu(M, c='#c8643c', b='#ff6f86'): silinder(M, (0, 0, 0), (0, 0, .42), .2, .3, c); silinder(M, (0, 0, .40), (0, 0, .5), .34, .34, kelam(c, .85)); bola(M, (0, 0, .62), (.36, .36, .28), '#4f9f44', lasak=.12); bunga(M @ Matrix.Translation((0, -.08, .35)), b, 6)
def rumah(M, dd, bb, pp, W=6.4, D=4.6, k=1.5, tangga=0, beranda=True):
    """rumah kampung bertiang. dd dinding, bb bumbung, pp pintu/tingkap"""
    for x in np.linspace(-W / 2 + .3, W / 2 - .3, 4):
        for y in (-D / 2 + .3, 0, D / 2 - .3): silinder(M, (x, y, -.5), (x, y, k), .15, .15, '#7a4d2c'); kotak(M, (x, y, .1), (.5, .5, .28), '#b9b1a4')
    kotak(M, (0, 0, k), (W + .3, D + .3, .24), '#8a5732'); H = 2.7; kotak(M, (0, 0, k + H / 2 + .1), (W, D, H), dd, kind='papan'); kotak(M, (0, -D / 2 - .02, k + .35), (W + .06, .1, .16), '#fff6e2')
    for sx in (-1, 1):
        for sy in (-1, 1): kotak(M, (sx * W / 2, sy * D / 2, k + H / 2 + .1), (.2, .2, H), '#fff6e2')
    bumbung(M, W, D, k + H, 2.5, bb); tx = tangga
    for q in ((-1, 0) if beranda else ()): pass
    yb = -D / 2 - 1.7 if beranda else -D / 2
    if beranda:
        bw = 3.4; kotak(M, (tx, -D / 2 - .85, k), (bw, 1.7, .22), '#a26a3e')
        for s in (-1, 1): silinder(M, (tx + s * (bw / 2 - .12), yb + .12, -.5), (tx + s * (bw / 2 - .12), yb + .12, k + 2.35), .1, .1, '#fff6e2')
        for s in (-1, 1):
            for z in (.45, .9): kotak(M, (tx + s * (bw / 2 - .12), -D / 2 - .85, k + z), (.08, 1.6, .08), '#fff6e2')
            for i in range(6): kotak(M, (tx + s * (bw / 2 - .12), yb + .3 + i * .26, k + .5), (.06, .06, .8), '#fff6e2', bev=.01)
            kotak(M, (tx + s * 1.18, yb + .12, k + .9), (.8, .08, .08), '#fff6e2'); [kotak(M, (tx + s * (.85 + i * .22), yb + .12, k + .5), (.06, .06, .8), '#fff6e2', bev=.01) for i in range(4)]
        for i in range(6): t = i / 5; kotak(M, (tx, yb - .25 + 1.35 * t + .3, k + 2.42 + .62 * t), (bw + .7, .34, .1), bb if i % 2 else kelam(bb, .9), rot=(.43, 0, 0))
    n = 6
    for i in range(n): z = k * (1 - (i + .5) / n); kotak(M, (tx, yb - .22 - i * .30, z), (1.5, .36, .10), '#b77a48')
    for s in (-1, 1): L = math.hypot(n * .3, k); kotak(M, (tx + s * .78, yb - n * .15 - .05, k / 2), (.1, L + .2, .24), '#8a5732', rot=(math.atan2(k, n * .3), 0, 0))
    kotak(M, (tx, -D / 2 - .03, k + 1.18), (1.25, .14, 2.2), '#fff6e2'); kotak(M, (tx, -D / 2 - .08, k + 1.14), (1.0, .12, 2.0), pp); [kotak(M, (tx + s * .24, -D / 2 - .15, k + z), (.34, .05, .7), kelam(pp, .82)) for s in (-1, 1) for z in (.72, 1.6)]; bola(M, (tx + .4, -D / 2 - .18, k + 1.1), (.05, .05, .05), '#f2c14a', .3)
    for x in (-W / 2 + 1.0, W / 2 - 1.0):
        if abs(x - tx) > 1.3: tingkap(M, x, -D / 2 - .05, k + 1.45, pp)
    for y in (-.9, .9): tingkap(M, W / 2 + .05, y, k + 1.45, pp, 90, .9); tingkap(M, -W / 2 - .05, y, k + 1.45, pp, -90, .9)
    pasu(M @ at(tx - 1.3, yb - .5, 0, 0, .95), b='#ff6f86'); pasu(M @ at(tx + 1.3, yb - .45, 0, 0, .85), '#3f7fb0', '#ffb23a')
def kelapa(x, y, h=7, cond=1.2, rz=0):
    M = at(x, y, float(tinggi(np.float32(x), np.float32(y))) - .1, rz); N = 9; P = [Vector((cond * (i / N) ** 1.8, 0, h * i / N)) for i in range(N + 1)]
    for i in range(N): silinder(M, P[i], P[i + 1] + (P[i + 1] - P[i]) * .06, .24 - .012 * i, .20 - .012 * i, '#a67c52' if i % 2 else '#96693f')
    t = P[-1]
    for a in range(5): bola(M, t + Vector((.24 * math.cos(a * 1.25), .24 * math.sin(a * 1.25), -.18)), (.17, .17, .2), '#7a9a38')
    for j in range(13):
        a = j * 2 * math.pi / 13 + .2; L = 2.9 + .3 * math.sin(j * 2.3); up = .9 if j % 2 else .35; vs, fs = [], []; d = Vector((math.cos(a), math.sin(a), 0)); n = Vector((-math.sin(a), math.cos(a), 0)); K = 15
        pt = lambda u: t + d * L * u + Vector((0, 0, up * u * 1.7 - 2.3 * u * u))
        for i in range(K):
            u = i / K; q = pt(u); q2 = pt(u + .055); w = .62 * math.sin(math.pi * min(1, u * .9 + .12)) + .05
            for s in (-1, 1): n0 = len(vs); vs += [q, q2, q2 + n * s * w + d * .22 + Vector((0, 0, -.26 * w / .6))]; fs.append((n0, n0 + 1, n0 + 2))
        poli(M, [tuple(v) for v in vs], fs, '#58a83e' if j % 2 else '#469436', tebal=.02)
def pokok(x, y, k=1, c='#4f9f3f'):
    M = at(x, y, float(tinggi(np.float32(x), np.float32(y))), rnd.random() * 360, k); silinder(M, (0, 0, -.2), (0, 0, 2.4), .28, .18, '#875a35')
    for p, s in (((0, 0, 3.4), 1.5), ((1.0, .1, 2.9), 1.0), ((-1.0, .2, 3.0), 1.05), ((.2, -.7, 2.9), 1.0), ((.1, .2, 4.3), 1.0)): bola(M, p, (s, s, s * .85), c, lasak=.09)
def semak(x, y, k=1, c='#5aa845', b=None):
    M = at(x, y, float(tinggi(np.float32(x), np.float32(y))), rnd.random() * 90, k)
    for p, s in (((0, 0, .35), .6), ((.55, .1, .28), .45), ((-.55, .0, .28), .48)): bola(M, p, (s, s, s * .85), c, lasak=.10)
    if b:
        for i in range(14): a = rnd.random() * 6.28; r = rnd.uniform(.2, .8); bola(M, (r * math.cos(a), r * math.sin(a) - .1, .45 + .4 * (1 - r)), (.07, .07, .07), b)
def pagar(x0, x1, y, c='#fff6e2'):
    for i, x in enumerate(np.arange(x0, x1, .42)):
        z = float(tinggi(np.float32(x), np.float32(y))); kotak(I, (x, y, z + .42), (.2, .07, .95), c, bev=.02); poli(at(x, y, z + .89), [(-.1, -.035, 0), (.1, -.035, 0), (0, -.035, .13), (-.1, .035, 0), (.1, .035, 0), (0, .035, .13)], [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2)], c)
    for z in (.3, .68): kotak(I, ((x0 + x1) / 2 - .2, y + .06, z), (x1 - x0 - .1, .06, .1), c, bev=.02)
def tulis(M, t, s, c, e=.03):
    f = bpy.data.curves.new('t', 'FONT'); f.body = t; f.size = s; f.extrude = e; f.align_x = 'CENTER'; f.align_y = 'CENTER'; f.offset = .012; f.materials.append(mat(c, .5)); o = bpy.data.objects.new('t', f); bpy.context.collection.objects.link(o); o.matrix_world = M @ Matrix.Rotation(math.pi / 2, 4, 'X')
def gerbang(x, y):
    M = at(x, y)
    for s in (-1, 1): silinder(M, (s * 2.7, 0, -.3), (s * 2.7, 0, 3.7), .17, .15, '#8a5732'); kotak(M, (s * 2.7, 0, .15), (.7, .7, .5), '#b9b1a4'); pasu(M @ at(s * 3.4, -.3, 0, 0, 1), b='#ff6f86' if s < 0 else '#ffb23a')
    kotak(M, (0, 0, 3.35), (6.0, .22, 1.05), '#9a6236'); kotak(M, (0, -.06, 3.35), (5.7, .22, .82), '#fff1d0'); tulis(M @ Matrix.Translation((0, -.20, 3.33)), 'KAMPUNG ILMU', .66, '#8c2f26')
    for s in (-1, 1): kotak(M, (s * 1.62, 0, 4.18), (3.5, .75, .13), '#b8452f', rot=(0, s * .16, 0))
def kampung():
    tanah()
    rumah(at(-9.2, 9.5, 0, 14), '#f0b35a', '#a8432f', '#2f7f7a', tangga=.6)
    rumah(at(9.4, 9.8, 0, -13), '#7fc4c9', '#8a4a35', '#c9543c', tangga=-.6)
    rumah(at(-15.5, 21, 0, 10), '#e98f8a', '#5a6a8c', '#f2e2b8', tangga=0); rumah(at(14.5, 22, 0, -12), '#f3dd8c', '#4f7f58', '#8c4a2f', tangga=.5); rumah(at(-3.6, 29, .6, 5), '#b9d48a', '#a8432f', '#5a3f7a'); rumah(at(-26, 12, 0, 30), '#cfe0f0', '#8a4a35', '#2f5f9a'); rumah(at(26, 13, 0, -30), '#e9b9d0', '#5a6a8c', '#2f7f7a')
    for a in ((-4.4, 15, 7.5, 1.3, 20), (4.7, 16.5, 8.2, -1.2, 0), (-15.2, 11, 7.8, 1.0, 180), (15.7, 11.5, 7.2, 1.2, 10), (6.5, 27, 8, 1, 0), (-9.5, 26, 8.4, 1.2, 160), (-21, 19, 8, 1, 60), (21, 20, 8.5, 1.3, 120)): kelapa(*a)
    for a in ((-19, 27, 1.3), (20, 29, 1.4, '#5db04a'), (2.5, 36, 1.5, '#3f9048'), (-11, 36, 1.6), (11, 37, 1.5), (-30, 24, 1.7, '#3f9048'), (31, 26, 1.7), (-24, 36, 1.8), (26, 40, 2)): pokok(*a)
    for i in range(26): pokok(-60 + i * 4.8 + rnd.uniform(-1, 1), 47 + rnd.uniform(-4, 9), rnd.uniform(1.4, 2.2), rnd.choice(('#3f8f4a', '#4a9c4a', '#58a650')))
    pagar(-15.2, -2.6, 4.1); pagar(2.7, 15.2, 4.1)
    for x, y, k, c, b in ((-13, 4.9, 1, '#5aa845', '#ff7f9a'), (-6, 4.8, .8, '#4f9f3f', '#ffd34a'), (5.3, 4.9, .95, '#5aa845', '#ff9a4a'), (12.8, 4.8, 1, '#4f9f3f', '#c98af0'), (-2.6, 6.3, .8, '#5aa845', None), (2.8, 7, .9, '#5aa845', '#ff7f9a'), (-17, 6, 1.2, '#4f9f3f', None), (17, 6.4, 1.2, '#4f9f3f', None)): semak(x, y, k, c, b)
    for i in range(46):
        x, y = rnd.uniform(-16, 16), rnd.choice((rnd.uniform(-7, -3), rnd.uniform(2.9, 3.8), rnd.uniform(4.6, 6)))
        if abs(x) > 2: bunga(at(x, y, 0, 0, .8), rnd.choice(('#ffffff', '#ff8fb0', '#ffd34a', '#c98af0')), 2)
def matahari():
    s = bpy.data.lights.new('m', 'SUN'); s.energy = 3.6; s.angle = .05; s.color = (1, .93, .80); o = bpy.data.objects.new('m', s); bpy.context.collection.objects.link(o); o.rotation_euler = (math.radians(50), math.radians(-8), math.radians(-38))
def perpustakaan():
    kotak(I, (0, 0, -.1), (14, 10, .2), '#b9794a')
    for i in range(20): kotak(I, (-6.65 + i * .7, 0, .01), (.66, 10, .05), ('#c98a56', '#c0804c', '#d09360')[i % 3], .45, bev=.015)
    kotak(I, (0, 0, 6.05), (14, 10, .1), '#fbe9c6'); [kotak(I, (x, 0, 5.85), (.28, 10, .3), '#94603a') for x in (-4.6, 0, 4.6)]
    kotak(I, (0, 4.1, 3), (14, .2, 6), '#f3d9a4'); [kotak(I, (s * 7, 0, 3), (.2, 10, 6), '#eccb90') for s in (-1, 1)]; kotak(I, (0, 3.96, .25), (14, .12, .5), '#8a5732')
    W = ('#c9423a', '#2f6fae', '#e8a92e', '#3f8f5a', '#7a4a9a', '#e0713a', '#2f8f96', '#f0e2c0', '#b8446a')
    for cx in (-4.7, 4.7):
        kotak(I, (cx, 3.75, 2.55), (3.9, .1, 5.1), '#7a4a2a'); [kotak(I, (cx + s * 1.95, 3.4, 2.55), (.16, .85, 5.1), '#94603a') for s in (-1, 1)]
        for r in range(6):
            z = .1 + r * .98; kotak(I, (cx, 3.4, z), (3.9, .85, .13), '#94603a'); x = cx - 1.82
            while r < 5 and x < cx + 1.68:
                w = rnd.uniform(.11, .22); h = rnd.uniform(.58, .8); c = rnd.choice(W); t = rnd.choice((0, 0, 0, 0, .12)); kotak(I, (x + w / 2, 3.3, z + .07 + h / 2), (w, .56, h), c, .5, (0, t, 0), bev=.02); kotak(I, (x + w / 2, 3.01, z + .07 + h * .72), (w * .92, .02, .06), '#f6d98a', .4, (0, t, 0), bev=.004); x += w + .015 + t * .8
    kotak(I, (0, 4.0, 3.0), (3.7, .14, 3.1), '#fff6e2'); kotak(I, (0, 3.95, 3.0), (3.3, .14, 2.7), '#bfe6fb', .3, kind='cahaya'); [kotak(I, (x, 3.85, 3), (.1, .1, 2.7), '#fff6e2') for x in (-.55, .55)]; kotak(I, (0, 3.85, 3.3), (3.3, .1, .1), '#fff6e2'); kotak(I, (0, 3.7, 1.42), (4, .5, .14), '#fff6e2'); pasu(at(-1.1, 3.62, 1.48, 0, .9)); pasu(at(1.2, 3.62, 1.48, 0, .8), '#3f7fb0', '#ffd34a')
    for s in (-1, 1): [bola(I, (s * (2.1 + .16 * i), 3.65 + .05 * (i % 2), 3.15), (.12, .1, 1.75), '#d9584a' if i % 2 else '#c94a3e') for i in range(4)]
    kotak(I, (0, 3.62, 4.95), (5.4, .1, .1), '#7a4a2a')
    for r, c, z in ((3.3, '#a8432f', .05), (3.0, '#f3d9a4', .065), (2.75, '#2f7f7a', .08), (1.5, '#f0b35a', .095)): o = silinder(I, (0, -.6, z), (0, -.6, z + .015), r, r, c, .95, 72); o.scale.y = .62
    for s, n in ((-1, 6), (1, 4)):
        z = .1
        for i in range(n): kotak(at(s * 3.35, 1.4, z + .13, rnd.uniform(-14, 14)), (0, 0, 0), (1.15, .85, .24), W[(i * 2 + (s > 0)) % 9], .5); kotak(at(s * 3.35, 1.4, z + .13, 0), (0, -.02, 0), (1.05, .80, .17), '#f6ead0'); z += .25
    silinder(I, (6.0, 1.9, 0), (6.0, 1.9, 3), .05, .05, '#5a3a22'); silinder(I, (6.0, 1.9, 2.8), (6.0, 1.9, 3.6), .62, .36, '#ffe0a0'); silinder(I, (6.0, 1.9, .02), (6.0, 1.9, .1), .4, .4, '#5a3a22'); pasu(at(-6.0, 1.7, .05, 0, 1.7), '#3f7fb0', '#ff9a4a')
    l = bpy.data.lights.new('b', 'POINT'); l.energy = 160; l.color = (1, .72, .4); l.shadow_soft_size = .4; q = bpy.data.objects.new('b', l); bpy.context.collection.objects.link(q); q.location = (5.8, 1.2, 3.1)
    lampu((-3, -5.5, 5.4), (0, 1, 1.5), 4, 620, (1, .92, .8)); lampu((5, -7, 4), (0, 1, 2), 6, 260, (.85, .9, 1)); lampu((0, 2.8, 4.2), (0, -1, .5), 2.6, 160, (.8, .92, 1))
KAM = {'biru': ((-18.6, -.6, 2.6), (-24.5, 12, 3.1), 40), 'ungu': ((18.6, -.2, 2.6), (24.5, 13, 3.1), 40), 'kuning': ((20.0, 9.6, 2.7), (14.9, 22, 3.2), 40), 'gerbang': ((0, -12.5, 2.6), (0, 8, 3.6), 36), 'jalan': ((-7.6, -9.5, 2.5), (-6.9, 6, 2.75), 40), 'rumah': ((8.2, -9.0, 2.4), (8.7, 6, 2.95), 40), 'padang': ((0, -13.0, 2.9), (0, 8, 3.5), 34), 'pustaka': ((0, -8.6, 2.5), (0, 2, 2.35), 42)}
if __name__ == '__main__':
    uji = len(sys.argv) > 3; out = sys.argv[2]; os.makedirs(out, exist_ok=True); L = sys.argv[1].split(','); enjin.kosong()
    if L[0] == 'awan':
        for i, (x, k) in enumerate(((-9, 1), (0, .8), (8.5, 1.15))):
            for p, s in (((0, 0, 0), 1.5), ((1.5, .1, -.25), 1.15), ((-1.6, 0, -.3), 1.1), ((.7, .2, .6), 1.1), ((-.8, .1, .5), 1.0), ((2.5, 0, -.5), .7), ((-2.6, 0, -.55), .7)): bola(at(x, 0, i % 2 * 1.2, 0, k), p, (s * 1.1, s, s * .8), '#ffffff')
        matahari(); enjin.render(f'{out}/awan.png', 1500, 500, (0, -40, 0), (0, 0, .6), 36 * 40 / 9.5, 16, dunia=(.62, .78, 1), kuat=1); sys.exit()
    if L[0] == 'pustaka': perpustakaan()
    else:
        kampung(); matahari(); L = [x for x in L]
    for n in L:
        t = time.time()
        if n == 'padang' : [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.get('g')]
        a, b, f = KAM[n]
        if n == 'gerbang' and not globals().get('_g'): s0 = set(bpy.data.objects); gerbang(0, 5.2); [o.__setitem__('g', 1) for o in set(bpy.data.objects) - s0]
        w, h = (640, 360) if uji else (2304, 1296); enjin.render(f'{out}/{n}.png', w, h, a, b, f, 12 if uji else 28, dunia=(.55, .74, 1) if n != 'pustaka' else (1, .9, .75), kuat=.75 if n != 'pustaka' else .35); print('SIAP', n, round(time.time() - t, 1), flush=True)
