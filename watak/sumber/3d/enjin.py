"""Enjin 3D: bentuk dibina sebagai medan jarak (SDF), ditukar jadi mesh, dirender dengan Blender Cycles.
Paksi: x kanan, y belakang (muka menghadap -y), z atas."""
import numpy as np, math
from skimage.measure import marching_cubes
import bpy

KASAR = 1.0  # >1 = ujian pantas
A = lambda *v: np.array(v, dtype=np.float32)
def srgb(h):
    c = np.array([int(h[i:i+2], 16) / 255 for i in (1, 3, 5)], dtype=np.float32)
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def mix(a, b, t): return a + (b - a) * np.clip(t, 0, 1)[..., None]
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

# ---- bentuk asas
def ell(p, c, r):
    q = p - A(*c); r = A(*r); k0 = np.linalg.norm(q / r, axis=1); k1 = np.linalg.norm(q / (r * r), axis=1)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-6)
def cap(p, a, b, ra, rb=None):
    rb = ra if rb is None else rb; a = A(*a); b = A(*b); ab = b - a
    t = np.clip((p - a) @ ab / max(ab @ ab, 1e-9), 0, 1)
    return np.linalg.norm(p - a - t[:, None] * ab, axis=1) - (ra + (rb - ra) * t)
def box(p, c, h, r=.03):
    q = np.abs(p - A(*c)) - (A(*h) - r)
    return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - r
def cyl(p, c, r, h, rd=.03):
    q = p - A(*c); d = np.stack([np.hypot(q[:, 0], q[:, 1]) - r + rd, np.abs(q[:, 2]) - h + rd], 1)
    return np.linalg.norm(np.maximum(d, 0), axis=1) + np.minimum(d.max(1), 0) - rd
def torus(p, c, R, r, ax=1):
    q = p - A(*c); o = [i for i in range(3) if i != ax]
    return np.hypot(np.hypot(q[:, o[0]], q[:, o[1]]) - R, q[:, ax]) - r
def smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
def smax(a, b, k): return -smin(-a, -b, k)
def tube(p, pts, rad, k=.0):
    d = None
    for i in range(len(pts) - 1):
        e = cap(p, pts[i], pts[i+1], rad[i], rad[i+1]); d = e if d is None else (smin(d, e, k) if k else np.minimum(d, e))
    return d
def lathe(p, prof, folds=(0, 7, 0), pw=2.0):
    """prof: [(z, rx, ry)] menaik; folds: (amplitud di bawah, bilangan, fasa)"""
    z = p[:, 2]; P = np.array(prof, dtype=np.float32); zs = P[:, 0]
    rx = np.interp(z, zs, P[:, 1]); ry = np.interp(z, zs, P[:, 2])
    th = np.arctan2(p[:, 1], p[:, 0]); t = 1 - (z - zs[0]) / (zs[-1] - zs[0])
    f = 1 + folds[0] * np.clip(t, 0, 1) ** 1.3 * (np.cos(folds[1] * th + folds[2]) + .45 * np.cos((folds[1] * 2 - 3) * th + 1.3 + folds[2]))
    d = (((np.abs(p[:, 0] / rx) ** pw + np.abs(p[:, 1] / ry) ** pw) ** (1 / pw)) / f - 1) * np.minimum(rx, ry) * .85
    return smax(smax(d, zs[0] - z, .06), z - zs[-1], .12)

# ---- bahan
_mat = {}
def bahan(kind):
    if kind in _mat: return _mat[kind]
    m = bpy.data.materials.new(kind); m.use_nodes = True; nt = m.node_tree; b = nt.nodes.get('Principled BSDF')
    v = nt.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'Col'; nt.links.new(v.outputs[0], b.inputs['Base Color'])
    I = b.inputs
    if kind == 'kulit': I['Roughness'].default_value = .48; I['Subsurface Weight'].default_value = .22; I['Subsurface Radius'].default_value = (.5, .2, .1); I['Subsurface Scale'].default_value = .18; I['Specular IOR Level'].default_value = .35
    if kind == 'kain':
        I['Roughness'].default_value = .85; I['Sheen Weight'].default_value = .18; I['Specular IOR Level'].default_value = .2
        t = nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 38; bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .1; bp.inputs['Distance'].default_value = .02
        co = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(co.outputs['Object'], t.inputs['Vector']); nt.links.new(t.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], I['Normal'])
    if kind == 'kilat': I['Roughness'].default_value = .22; I['Coat Weight'].default_value = .5
    if kind == 'mata': I['Roughness'].default_value = .06; I['Coat Weight'].default_value = 1
    if kind == 'rambut': I['Roughness'].default_value = .42
    if kind == 'logam': I['Metallic'].default_value = 1; I['Roughness'].default_value = .25
    if kind == 'cahaya': nt.links.new(v.outputs[0], I['Emission Color']); I['Emission Strength'].default_value = 5
    if kind == 'kaca': I['Transmission Weight'].default_value = 1; I['Roughness'].default_value = .03; I['IOR'].default_value = 1.2
    _mat[kind] = m; return m

I4 = np.eye(4)
def T(x, y, z): m = np.eye(4); m[:3, 3] = x, y, z; return m
def R(ax, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a); m = np.eye(4); i, j = [(1, 2), (2, 0), (0, 1)][ax]
    m[i, i] = m[j, j] = c; m[i, j] = -s; m[j, i] = s; return m
def Sk(k): m = np.eye(4) * k; m[3, 3] = 1; return m

def bina(f, lo, hi, step, col, mat, M=I4):
    """SDF -> mesh Blender. col: hex, atau fungsi(titik)->rgb linear"""
    step *= KASAR; lo = np.array(lo, float); hi = np.array(hi, float); n = np.maximum(np.ceil((hi - lo) / step).astype(int) + 1, 4)
    ax = [lo[i] + np.arange(n[i]) * step for i in range(3)]
    # saringan kasar dulu supaya hanya kawasan permukaan dikira halus
    c = 6; cn = [np.arange(0, n[i] + c, c) for i in range(3)]; g = np.stack(np.meshgrid(*[lo[i] + cn[i] * step for i in range(3)], indexing='ij'), -1).astype(np.float32)
    dc = f(g.reshape(-1, 3)).reshape(g.shape[:3]); near = np.abs(dc) < c * step * 1.35
    idx = [np.clip(np.round(np.arange(n[i]) / c).astype(int), 0, dc.shape[i] - 1) for i in range(3)]
    mk = near[np.ix_(*idx)]; vol = dc[np.ix_(*idx)].astype(np.float32); w = np.argwhere(mk)
    if not len(w): print('KOSONG', lo, hi); return None
    for s in range(0, len(w), 1500000):
        q = w[s:s+1500000]; vol[q[:, 0], q[:, 1], q[:, 2]] = f((lo + q * step).astype(np.float32))
    if vol.min() > 0 or vol.max() < 0: print('TIADA PERMUKAAN'); return None
    v, t, _, _ = marching_cubes(vol, 0); v = (lo + v * step).astype(np.float32)
    return jaring(v, t[:, ::-1], col(v) if callable(col) else np.tile(srgb(col), (len(v), 1)), mat, M)
def jaring(v, t, c, mat, M=I4):
    w = v @ M[:3, :3].T + M[:3, 3]
    me = bpy.data.meshes.new('m'); me.vertices.add(len(w)); me.vertices.foreach_set('co', w.astype(np.float32).ravel())
    me.loops.add(len(t) * 3); me.loops.foreach_set('vertex_index', t.astype(np.int32).ravel())
    me.polygons.add(len(t)); me.polygons.foreach_set('loop_start', np.arange(0, len(t) * 3, 3, dtype=np.int32))
    me.update(calc_edges=True); me.shade_smooth()
    a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[np.clip(c, 0, 1), np.ones(len(v))].astype(np.float32).ravel())
    me.materials.append(bahan(mat)); o = bpy.data.objects.new('o', me); bpy.context.collection.objects.link(o); return o

def tangan(kind, skin, M, s=1, step=.022):
    """pergelangan di asal, jari ke +z, tapak menghadap -y, ibu jari ke arah +x*s"""
    X = [-.17, -.06, .055, .165]; Ln = [.24, .30, .32, .28]
    def f(p):
        p = p * A(s, 1, 1); d = ell(p, (0, 0, .26), (.25, .125, .29)); d = smin(d, cap(p, (0, 0, -.12), (0, 0, .1), .15, .16), .1)
        for x, l in zip(X, Ln):
            b = (x, 0, .42)
            if kind == 'buka': m = (x * 1.45, -.01, .42 + l * .6); e = (x * 1.95, -.05, .42 + l * 1.15)
            elif kind == 'genggam': m = (x, -.12, .56); e = (x * .95, -.27, .40)
            else: m = (x * 1.02, -.05, .42 + l * .5); e = (x * .95, -.17, .42 + l * .88)
            fr = .072
            q = smin(cap(p, b, m, fr, fr * .96), cap(p, m, e, fr * .96, fr * .82), .03); d = smin(d, q, .045)
        a = (.17, -.03, .16)
        if kind == 'buka': m, e = (.34, -.05, .31), (.46, -.08, .45)
        elif kind == 'genggam': m, e = (.27, -.17, .28), (.10, -.30, .36)
        else: m, e = (.28, -.09, .30), (.28, -.16, .45)
        return smin(d, smin(cap(p, a, m, .095, .08), cap(p, m, e, .08, .066), .03), .06)
    bina(f, (-.62, -.45, -.3), (.62, .22, .95), step, skin, 'kulit', M)

def arah(pos, z, y, k=1):
    """matriks: paksi z ikut arah jari, y ikut belakang tangan"""
    z = np.array(z, float); z /= np.linalg.norm(z); y = np.array(y, float); y -= z * (y @ z); y /= np.linalg.norm(y); x = np.cross(y, z)
    m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = x * k, y * k, z * k, pos; return m

def kosong():
    bpy.ops.wm.read_factory_settings(use_empty=True); _mat.clear()
def lampu(loc, target, size, power, col=(1, 1, 1)):
    from mathutils import Vector
    l = bpy.data.lights.new('l', 'AREA'); l.size = size; l.energy = power; l.color = col; o = bpy.data.objects.new('l', l); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
def render(path, w, h, cam, target, lens, samples, dunia=(.5, .5, .55), kuat=.6):
    from mathutils import Vector
    sc = bpy.context.scene; c = bpy.data.cameras.new('c'); c.lens = lens; c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; o = bpy.data.objects.new('c', c); bpy.context.collection.objects.link(o); sc.camera = o
    o.location = cam; o.rotation_euler = (Vector(target) - Vector(cam)).to_track_quat('-Z', 'Y').to_euler()
    W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; bg = W.node_tree.nodes.get('Background') or W.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value = (*dunia, 1); bg.inputs[1].default_value = kuat
    sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.samples = samples; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03; cy.use_denoising = True; cy.max_bounces = 6
    sc.render.film_transparent = True; sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    sc.view_settings.view_transform = 'Standard'; sc.render.filepath = path; bpy.ops.render.render(write_still=True)
