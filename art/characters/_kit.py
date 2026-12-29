"""Sculpting (signed distance fields -> mesh) and rigging helpers for art/characters/*.py.
Shapes are small distance functions, blended into one skin on a voxel grid, meshed with OpenVDB,
decimated, then given bone weights and per-face colours looked up from the dense mesh."""

import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from common import *
import numpy as np, openvdb
from mathutils import Quaternion
from mathutils.kdtree import KDTree

V = Vector
F = np.float32


# ---------- shapes: (function(x,y,z)->distance, bbox lo, bbox hi) ----------
def _bb(pts, r):
    p = np.array(pts, float)
    return p.min(0) - r, p.max(0) + r


def cone(a, b, ra, rb=None):
    """Round cone between two points (linear radius)."""
    rb = ra if rb is None else rb
    a = np.array(a, float)
    b = np.array(b, float)
    d = b - a
    L = float(d @ d) or 1e-9

    def f(x, y, z):
        px, py, pz = x - a[0], y - a[1], z - a[2]
        t = np.clip((px * d[0] + py * d[1] + pz * d[2]) / L, 0, 1)
        return np.sqrt((px - t * d[0]) ** 2 + (py - t * d[1]) ** 2 + (pz - t * d[2]) ** 2) - (ra + (rb - ra) * t)

    return f, *_bb([a, b], max(ra, rb))


def _R(rot):
    if rot is None:
        return np.eye(3)
    if isinstance(rot, (Matrix, np.ndarray)):
        return np.array(rot)[:3, :3]
    return np.array(Euler([math.radians(v) for v in rot]).to_matrix())


def ell(c, r, rot=None):
    """Ellipsoid, rot in degrees (euler xyz) or matrix."""
    R = _R(rot)
    c = np.array(c, float)
    r = np.array(r, float)
    ext = np.sqrt(((R * r) ** 2).sum(1))

    def f(x, y, z):
        p = (x - c[0], y - c[1], z - c[2])
        q = [p[0] * R[0, i] + p[1] * R[1, i] + p[2] * R[2, i] for i in range(3)]
        k0 = np.sqrt(sum((q[i] / r[i]) ** 2 for i in range(3)))
        k1 = np.sqrt(sum((q[i] / r[i] ** 2) ** 2 for i in range(3))) + 1e-9
        return k0 * (k0 - 1) / k1

    return f, c - ext, c + ext


def rbox(c, half, rad=0.005, rot=None):
    R = _R(rot)
    c = np.array(c, float)
    h = np.array(half, float) - rad
    ext = (np.abs(R) * np.array(half)).sum(1)

    def f(x, y, z):
        p = (x - c[0], y - c[1], z - c[2])
        q = [np.abs(p[0] * R[0, i] + p[1] * R[1, i] + p[2] * R[2, i]) - h[i] for i in range(3)]
        o = np.sqrt(sum(np.maximum(v, 0) ** 2 for v in q))
        return o + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - rad

    return f, c - ext, c + ext


def ring(c, R0, r, rot=None, sx=1.0, sy=1.0):
    """Torus around local Z, optionally stretched."""
    R = _R(rot)
    c = np.array(c, float)
    e = np.sqrt(((R * np.array([R0 * sx + r, R0 * sy + r, r])) ** 2).sum(1)) * 1.05

    def f(x, y, z):
        p = (x - c[0], y - c[1], z - c[2])
        q = [p[0] * R[0, i] + p[1] * R[1, i] + p[2] * R[2, i] for i in range(3)]
        a = np.sqrt((q[0] / sx) ** 2 + (q[1] / sy) ** 2) + 1e-9
        s = np.sqrt(q[0] ** 2 + q[1] ** 2) / a
        return np.sqrt(((a - R0) * s) ** 2 + q[2] ** 2) - r

    return f, c - e, c + e


def spline(pts, n=6):
    """Catmull-Rom through points of any dimension, n samples per span."""
    P = np.array(pts, float)
    P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    o = []
    for i in range(1, len(P) - 2):
        for t in np.linspace(0, 1, n, endpoint=False):
            a, b, c, d = P[i - 1 : i + 3]
            o.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))
    o.append(P[-2])
    return np.array(o)


def limb(pts, side=(1, 0, 0), n=5):
    """Smooth limb. pts: (x,y,z,r) or (x,y,z,r_side,r_front). Elliptic sections, `side` = direction of r_side."""
    pts = [tuple(p) if len(p) == 5 else (*p, p[3]) for p in pts]
    S = spline(pts, n)
    s = np.array(side, float)

    def f(x, y, z):
        best = None
        for A, B in zip(S[:-1], S[1:]):
            a, b = A[:3], B[:3]
            d = b - a
            L = float(d @ d) or 1e-9
            u = d / math.sqrt(L)
            sx = s - u * (s @ u)
            sx /= np.linalg.norm(sx)
            fx = np.cross(u, sx)
            px, py, pz = x - a[0], y - a[1], z - a[2]
            t = np.clip((px * d[0] + py * d[1] + pz * d[2]) / L, 0, 1)
            qx, qy, qz = px - t * d[0], py - t * d[1], pz - t * d[2]
            ra = A[3] + (B[3] - A[3]) * t
            rb = A[4] + (B[4] - A[4]) * t
            m = qx * sx[0] + qy * sx[1] + qz * sx[2]
            q = qx * fx[0] + qy * fx[1] + qz * fx[2]
            w = np.sqrt(np.maximum(qx * qx + qy * qy + qz * qz - m * m - q * q, 0))
            rr = np.minimum(ra, rb)
            k0 = np.sqrt((m / ra) ** 2 + (q / rb) ** 2 + (w / rr) ** 2)
            k1 = np.sqrt((m / ra**2) ** 2 + (q / rb**2) ** 2 + (w / rr**2) ** 2) + 1e-6
            dd = np.where(k0 < 0.05, -rr, k0 * (k0 - 1) / k1)
            best = dd if best is None else np.minimum(best, dd)
        return best

    r = S[:, 3:].max()
    return f, S[:, :3].min(0) - r, S[:, :3].max(0) + r


def mir(sh):
    f, lo, hi = sh
    return (lambda x, y, z: f(-x, y, z)), np.array([-hi[0], lo[1], lo[2]]), np.array([-lo[0], hi[1], hi[2]])


def fuse(shs, k):
    fs = [s[0] for s in shs]

    def f(x, y, z):
        d = fs[0](x, y, z)
        for g in fs[1:]:
            d = smin(d, g(x, y, z), k)
        return d

    return f, np.min([s[1] for s in shs], 0), np.max([s[2] for s in shs], 0)


def smin(a, b, k):
    if k <= 0:
        return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * 0.25


def smax(a, b, k):
    return -smin(-a, -b, k)


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class Field:
    def __init__(s, lo, hi, vox):
        s.v = vox
        s.lo = np.array(lo, float)
        n = np.ceil((np.array(hi) - s.lo) / vox).astype(int) + 1
        s.n = n
        s.ax = [(s.lo[i] + np.arange(n[i]) * vox).astype(F) for i in range(3)]
        s.D = np.full(n, 0.5, F)

    def copy(s):
        q = object.__new__(Field)
        q.__dict__ = dict(s.__dict__)
        q.D = s.D.copy()
        return q

    def _sub(s, lo, hi, m):
        i0 = np.clip(np.floor((lo - m - s.lo) / s.v).astype(int), 0, s.n)
        i1 = np.clip(np.ceil((hi + m - s.lo) / s.v).astype(int) + 1, 0, s.n)
        sl = tuple(slice(a, b) for a, b in zip(i0, i1))
        x, y, z = [s.ax[i][sl[i]] for i in range(3)]
        return sl, (x[:, None, None], y[None, :, None], z[None, None, :])

    def add(s, sh, k=0.0, both=False):
        if isinstance(sh, list):
            for q in sh:
                s.add(q, k, both)
            return s
        sl, X = s._sub(sh[1], sh[2], k + 3 * s.v)
        if s.D[sl].size:
            s.D[sl] = smin(s.D[sl], np.broadcast_to(sh[0](*X), s.D[sl].shape).astype(F), k)
        if both:
            s.add(mir(sh), k)
        return s

    def cut(s, sh, k=0.0, both=False):
        sl, X = s._sub(sh[1], sh[2], k + 3 * s.v)
        if s.D[sl].size:
            s.D[sl] = smax(s.D[sl], -np.broadcast_to(sh[0](*X), s.D[sl].shape).astype(F), k)
        if both:
            s.cut(mir(sh), k)
        return s

    def keep(s, sh, k=0.0):
        s.D = smax(s.D, np.broadcast_to(sh[0](*s.grid()), s.D.shape).astype(F), k)
        return s

    def grid(s):
        x, y, z = s.ax
        return x[:, None, None], y[None, :, None], z[None, None, :]

    def disp(s, fn, lo=None, hi=None):
        """D += fn(x,y,z) in a region (positive carves in)."""
        lo = s.lo if lo is None else np.array(lo, float)
        hi = s.lo + s.n * s.v if hi is None else np.array(hi, float)
        sl, X = s._sub(lo, hi, 0)
        s.D[sl] += np.broadcast_to(fn(*X), s.D[sl].shape).astype(F)
        return s

    def inflate(s, t):
        s.D -= t
        return s

    def shell(s, t):
        s.D = np.maximum(s.D, -(s.D + t))
        return s

    def minus(s, o, k=0.0, off=0.0):
        s.D = smax(s.D, -(o.D - off), k)
        return s

    def mirror(s):
        """Field was built for x >= 0 with lo.x == 0: reflect it."""
        s.D = np.concatenate([s.D[:0:-1], s.D], 0)
        s.n = np.array(s.D.shape)
        s.lo = s.lo.copy()
        s.lo[0] = -(s.n[0] // 2) * s.v
        s.ax = [(s.lo[i] + np.arange(s.n[i]) * s.v).astype(F) for i in range(3)]
        return s

    def sample(s, src):
        """Fill this (finer) field from a coarser one, trilinear; outside it the value stays."""
        ix = []
        for i in range(3):
            q = (s.ax[i] - src.lo[i]) / src.v
            j = np.clip(np.floor(q).astype(int), 0, src.n[i] - 2)
            ix.append((j, np.clip(q - j, 0, 1).astype(F), (q >= 0) & (q <= src.n[i] - 1)))
        (a, u, ma), (b, v, mb), (c, w, mc) = ix
        E = src.D[a] * (1 - u)[:, None, None] + src.D[a + 1] * u[:, None, None]
        E = E[:, b] * (1 - v)[None, :, None] + E[:, b + 1] * v[None, :, None]
        E = E[:, :, c] * (1 - w) + E[:, :, c + 1] * w
        m = ma[:, None, None] & mb[None, :, None] & mc[None, None, :]
        s.D = np.where(m, E, s.D).astype(F)
        return s

    def mesh(s, name, tris_, m="walker", keep=1, trim=None):
        """trim(P) -> True for the points to cut away before the mesh is reduced (leaves an open edge)."""
        g = openvdb.FloatGrid(background=0.5)
        a = np.ascontiguousarray(s.D)
        a = a.copy()
        a[0] = a[-1] = 0.5
        a[:, 0] = a[:, -1] = 0.5
        a[:, :, 0] = a[:, :, -1] = 0.5
        g.copyFromArray(a)
        P, T, Q = g.convertToPolygons(isovalue=0.0, adaptivity=0.0)
        P = P * s.v + s.lo
        Q = Q[:, ::-1]
        me = bpy.data.meshes.new(name)
        me.vertices.add(len(P))
        me.vertices.foreach_set("co", P.astype(F).ravel())
        me.loops.add(4 * len(Q))
        me.loops.foreach_set("vertex_index", Q.astype(np.int32).ravel())
        me.polygons.add(len(Q))
        me.polygons.foreach_set("loop_start", np.arange(0, 4 * len(Q), 4, dtype=np.int32))
        me.update(calc_edges=True)
        me.validate()
        o = link(bpy.data.objects.new(name, me))
        me.materials.append(mat(m))
        if keep:
            _drop_islands(o, keep)
        # make sure faces point outwards
        bm = bmesh.new()
        bm.from_mesh(me)
        if bm.calc_volume(signed=True) < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
        for _ in range(2):
            bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=0.4, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        if trim:
            q = np.array([v.co[:] for v in bm.verts])
            k = trim(q)
            vs_ = list(bm.verts)
            bmesh.ops.delete(bm, geom=[vs_[i] for i in np.nonzero(k)[0]], context="VERTS")
        bm.to_mesh(me)
        bm.free()
        me.update()
        return Skin(o, tris_)


def _drop_islands(o, keep):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    seen = set()
    isl = []
    for v in bm.verts:
        if v in seen:
            continue
        st = [v]
        seen.add(v)
        c = []
        while st:
            q = st.pop()
            c.append(q)
            for e in q.link_edges:
                w = e.other_vert(q)
                if w not in seen:
                    seen.add(w)
                    st.append(w)
        isl.append(c)
    big = max(len(c) for c in isl)
    kill = [v for c in isl if len(c) < max(40, big * 0.004) for v in c]
    if kill:
        bmesh.ops.delete(bm, geom=kill, context="VERTS")
        bm.to_mesh(o.data)
    bm.free()


def _dec(o, ratio, group=None):
    if ratio >= 1:
        return
    d = o.modifiers.new("d", "DECIMATE")
    d.ratio = ratio
    d.use_collapse_triangulate = True
    if group:
        d.vertex_group = group
    apply(o)


def _regions(o, spec):
    """Decimate each region to its own triangle count; everything outside it is locked meanwhile."""
    for r, (fn, target) in enumerate(spec):

        def masks():
            me = o.data
            P = np.empty(3 * len(me.vertices), F)
            me.vertices.foreach_get("co", P)
            P = P.reshape(-1, 3)
            done = np.zeros(len(P), bool)
            out = []
            for g, _ in spec:
                m = (np.ones(len(P), bool) if g is None else g(P)) & ~done
                done |= m
                out.append(m)
            return out[r]

        o.vertex_groups.clear()
        m = masks()
        g = o.vertex_groups.new(name="dec")
        g.add([int(i) for i in np.nonzero(m)[0]], 1.0, "REPLACE")
        for _ in range(3):
            cur = sum(len(p.vertices) - 2 for p in o.data.polygons if m[p.vertices[0]])
            tot = tris(o)
            if cur <= target * 1.03:
                break
            _dec(o, (tot - (cur - target)) / tot, "dec")
            m = masks()
            o.vertex_groups.clear()
            g = o.vertex_groups.new(name="dec")
            g.add([int(i) for i in np.nonzero(m)[0]], 1.0, "REPLACE")
        print(f"  region {r}: {cur} -> about {target}")
    o.vertex_groups.clear()


class Skin:
    """Dense mesh + decimated mesh. weights() and paint() work on the dense mesh and are looked up."""

    def __init__(s, o, n):
        me = o.data
        s.name = o.name
        N = len(me.vertices)
        s.P = np.empty(3 * N, F)
        me.vertices.foreach_get("co", s.P)
        s.P = s.P.reshape(-1, 3)
        s.N = np.empty(3 * N, F)
        me.vertices.foreach_get("normal", s.N)
        s.N = s.N.reshape(-1, 3)
        E = np.empty(2 * len(me.edges), np.int32)
        me.edges.foreach_get("vertices", E)
        s.E = E.reshape(-1, 2)
        s.kd = KDTree(N)
        for i, p in enumerate(s.P):
            s.kd.insert(p, i)
        s.kd.balance()
        t = tris(o)
        if isinstance(n, list):
            _regions(o, n)  # [(mask(P) or None for the rest, triangles), ...]
        else:
            _dec(o, n / t)
        s.o = o
        o.data.shade_smooth()
        print(f"SKIN {s.name}: {t} -> {tris(o)}")
        s.W = None
        L = o.data.vertices
        s.idx = []
        for v in L:
            c = s.kd.find_n(v.co, 5)
            n0 = v.normal
            best = max(c, key=lambda q: n0.dot(V(s.N[q[1]])) - q[2] * 20)
            s.idx.append(best[1])

    def shift(s, v):
        s.P = s.P + np.array(v, F)
        s.o.data.transform(Matrix.Translation(V(v)))
        return s

    def smooth(s, A, it):
        """Laplacian diffusion of per-vertex values along the surface."""
        a, b = s.E[:, 0], s.E[:, 1]
        n = len(s.P)
        deg = np.bincount(a, minlength=n) + np.bincount(b, minlength=n)
        deg = np.maximum(deg, 1)
        for _ in range(it):
            B = np.empty_like(A)
            for j in range(A.shape[1]):
                B[:, j] = np.bincount(a, A[b, j], n) + np.bincount(b, A[a, j], n)
            A = 0.5 * A + 0.5 * B / deg[:, None]
        return A

    def bind(s, rig, bones=None, it=40, rad=None, fn=None, wide=None, post=None):
        """Nearest bone per dense vertex, diffused along the skin, top 4 kept."""
        names = bones or [b for b in rig.order if rig.deform[b]]
        rad = rad or {}
        D = np.stack([seg_dist(s.P, rig.head[b], rig.tail[b]) - rad.get(b, 0) for b in names], 1)
        if fn:
            D = fn(D, s.P, names)
        A = np.zeros_like(D)
        A[np.arange(len(A)), D.argmin(1)] = 1
        A = s.smooth(A.astype(np.float64), it)
        if wide:
            n2, mask = wide
            t = np.clip(mask(s.P), 0, 1)[:, None]
            c = np.nonzero((A * t).sum(0) > 1e-6)[0]
            B = A.copy()
            B[:, c] = s.smooth(A[:, c], n2 - it)
            A = A * (1 - t) + B * t  # softer bends where mask is 1
        if post:
            names, A = post(list(names), A, s.P)
        s.set_w(names, A)
        return s

    def set_w(s, names, A):
        o = s.o
        for b in names:
            if b not in o.vertex_groups:
                o.vertex_groups.new(name=b)
        for vi, i in enumerate(s.idx):
            w = A[i]
            top = np.argsort(-w)[:4]
            w4 = w[top]
            w4 = np.where(w4 < 0.02, 0, w4)
            w4 = w4 / w4.sum()
            for b, q in zip(top, w4):
                if q > 0:
                    o.vertex_groups[names[b]].add([vi], float(q), "REPLACE")

    def rigid(s, bone):
        g = s.o.vertex_groups.new(name=bone)
        g.add(list(range(len(s.o.data.vertices))), 1.0, "REPLACE")
        return s

    def paint(s, ramp, fn):
        """ramp: list of material names; fn(P,N)->index array (float ok) evaluated on face centres."""
        me = s.o.data
        me.materials.clear()
        for r in ramp:
            me.materials.append(mat(r))
        n = len(me.polygons)
        C = np.empty(3 * n, F)
        me.polygons.foreach_get("center", C)
        N = np.empty(3 * n, F)
        me.polygons.foreach_get("normal", N)
        i = np.clip(np.rint(fn(C.reshape(-1, 3), N.reshape(-1, 3))), 0, len(ramp) - 1).astype(np.int32)
        me.polygons.foreach_set("material_index", i)
        me.update()
        return s

    def normals(s):
        """Smooth shading taken from the dense sculpt."""
        s.o.data.normals_split_custom_set_from_vertices([tuple(s.N[i]) for i in s.idx])
        return s

    def tint(s, fn, kind="matte"):
        """Smooth colour per vertex: fn(P,N)->(n,3) linear rgb, on the dense mesh. Multiplied with the baked shading in _paint below."""
        C = np.clip(fn(s.P, s.N), 0, 1)[s.idx]
        set_tint(s.o, C, kind)
        return s


def set_tint(o, C, kind="matte", plain=False):
    """plain: no photo texture on it (eyes, teeth); 'glass' in the name says so to common.surface()."""
    me = o.data
    me.materials.clear()
    me.materials.append(mat(("tint_glass_" if plain else "tint_base_") + kind, "FFFFFF", kind))
    a = me.color_attributes.new("tint", "FLOAT_COLOR", "POINT")
    a.data.foreach_set("color", np.concatenate([C, np.ones((len(C), 1))], 1).astype(F).ravel())


def lin(h):
    return np.array(common._lin(h))


def blend(c0, c1, t):
    t = np.clip(t, 0, 1)[:, None]
    return c0 * (1 - t) + c1 * t


import common

_paint0 = common._paint


def _paint1(objs, ao, samples, ground):
    keep = {}
    for o in objs:
        a = o.data.color_attributes.get("tint")
        if a:
            v = np.empty(4 * len(a.data), F)
            a.data.foreach_get("color", v)
            keep[o.name] = v.reshape(-1, 4)
            o.data.color_attributes.remove(a)
    white = {
        o.name: np.array(
            [
                1 if (o.data.materials[p.material_index].name if o.data.materials else "").startswith("tint_") else 0
                for p in o.data.polygons
                for _ in p.vertices
            ]
        )
        for o in objs
        if o.name in keep
    }
    _paint0(objs, ao, samples, ground)
    for o in objs:
        if o.name in keep:
            me = o.data
            c = me.color_attributes["Color"]
            v = np.empty(4 * len(c.data), F)
            c.data.foreach_get("color", v)
            v = v.reshape(-1, 4)
            vi = np.empty(len(me.loops), np.int32)
            me.loops.foreach_get("vertex_index", vi)
            w = white[o.name][:, None]
            v[:, :3] *= np.where(w > 0, keep[o.name][vi][:, :3], 1)
            c.data.foreach_set("color", v.ravel())


common._paint = _paint1
for _k, _v in (("cloth", (0.92, 0)), ("knit", (0.95, 0)), ("skin", (0.55, 0)), ("wetskin", (0.38, 0)), ("leather", (0.5, 0))):
    common.KIND.setdefault(_k, _v)  # preview only


def seg_dist(P, a, b):
    a = np.array(a)
    d = np.array(b) - a
    t = np.clip(((P - a) @ d) / (d @ d), 0, 1)
    return np.linalg.norm(P - a - t[:, None] * d, axis=1)


def ramp(name, h0, h1, n, kind="matte"):
    """n materials blending two hex colours; returns their names."""
    a = [int(h0[i : i + 2], 16) for i in (0, 2, 4)]
    b = [int(h1[i : i + 2], 16) for i in (0, 2, 4)]
    o = []
    for i in range(n):
        t = i / max(1, n - 1)
        m = f"{name}_{i}"
        mat(m, "".join("%02X" % round(p + (q - p) * t) for p, q in zip(a, b)), kind)
        o.append(m)
    return o


# ---------- hands ----------
FING = ("index", "middle", "ring", "pinky")


def hand(
    wrist,
    d,
    w,
    L=0.18,
    palm=None,
    width=None,
    flen=(0.40, 0.44, 0.41, 0.32),
    r=0.0085,
    bony=0.0,
    curl=8,
    splay=(5, 0, -5, -11),
    thumb=None,
    thick=1.0,
    tipr=0.80,
):
    """Hand skeleton + shapes. d: direction wrist->fingers, w: direction towards the thumb side; palm normal n = side the fingers curl to.
    L: hand length wrist->middle tip. Returns shapes, joints {finger: [p0..p3]}, frame (d,w,n). Pass w so that n = d x w (left hand) is the palm side; for the other hand mirror the result.
    """
    W = V(wrist)
    d = V(d).normalized()
    w = V(w)
    w = (w - d * w.dot(d)).normalized()
    n = d.cross(w)
    palm = palm or L * 0.55
    width = width or L * 0.42
    P = lambda a, b, c: tuple(W + d * a + w * b + n * c)
    J = {}
    sh = []
    off = [0.36, 0.12, -0.12, -0.34]
    back = [0.97, 1.0, 0.965, 0.90]
    for i, f in enumerate(FING):
        b = W + d * palm * back[i] + w * width * off[i] + n * (-0.004 if i in (1, 2) else -0.001) * L / 0.18
        dr = d
        q = [b]
        sp = Matrix.Rotation(math.radians(-splay[i]), 3, n)
        dr = sp @ dr
        ax = -(sp @ w)
        fl = L * flen[i]
        for k, frac in enumerate((0.46, 0.30, 0.24)):
            dr = (
                Matrix.Rotation(math.radians(curl * (1, 1.3, 1)[k]), 3, -ax) @ dr
                if False
                else (dr * math.cos(math.radians(curl)) + n * math.sin(math.radians(curl)) * 1.0).normalized()
            )
            q.append(q[-1] + dr * fl * frac)
        J[f] = q
        rr = r * (1.0, 1.05, 1.0, 0.86)[i]
        pts = []
        for k in range(3):
            a, c = q[k], q[k + 1]
            r0 = rr * (1.12, 1.0, 0.92)[k]
            r1 = rr * (1.0, 0.92, tipr)[k]
            pts += [
                (*a, r0 * (1 + 0.22 * bony)),
                (*(a.lerp(c, 0.3)), r0 * (1 - 0.10 * bony)),
                (*(a.lerp(c, 0.7)), r1 * (1 - 0.10 * bony)),
            ]
        pts.append((*(q[3] - (q[3] - q[2]).normalized() * rr * tipr), rr * tipr))
        sh.append(limb(pts, side=w, n=2))
        sh.append(
            limb(
                [
                    (*(W + d * palm * 0.18 + w * width * off[i] * 0.55), rr * 1.1 * thick),
                    (*(W.lerp(b, 0.62)), rr * 1.12 * thick),
                    (*b, rr * 1.2),
                ],
                side=w,
                n=2,
            )
        )
    # palm body, thenar and hypothenar pads
    t = width * 0.23 * thick
    sh.append(
        limb(
            [
                (*P(palm * 0.06, 0, 0), width * 0.33, t * 0.95),
                (*P(palm * 0.45, 0.0, t * 0.10), width * 0.43, t * 1.0),
                (*P(palm * 0.82, 0, 0), width * 0.45, t * 0.85),
            ],
            side=w,
            n=3,
        )
    )
    th = thumb or (0.62, 0.30, 0.26, 0.24)
    b0 = W + d * palm * 0.16 + w * width * 0.28 + n * t * 0.45
    dt = (d * 0.62 + w * 0.66 + n * 0.38).normalized()
    q = [b0, b0 + dt * L * 0.24]
    dt2 = (d * 0.80 + w * 0.50 + n * 0.30).normalized()
    q.append(q[-1] + dt2 * L * 0.185 * (th[0] / 0.62))
    dt3 = (d * 0.88 + w * 0.36 + n * 0.30).normalized()
    q.append(q[-1] + dt3 * L * 0.155 * (th[0] / 0.62))
    J["thumb"] = q
    R = r * 1.22
    sh.append(
        limb(
            [
                (*q[0], R * 1.55 * thick, R * 1.3 * thick),
                (*q[0].lerp(q[1], 0.6), R * 1.45 * thick, R * 1.2 * thick),
                (*q[1], R * (1.15 + 0.15 * bony)),
                (*q[1].lerp(q[2], 0.5), R * (1 - 0.08 * bony)),
                (*q[2], R * (1.05 + 0.12 * bony)),
                (*(q[3] - (q[3] - q[2]).normalized() * R * 0.85), R * 0.85),
            ],
            side=n,
            n=3,
        )
    )
    sh.append(
        limb(
            [(*P(palm * 0.18, -width * 0.30, t * 0.35), t * 0.85), (*P(palm * 0.6, -width * 0.33, t * 0.25), t * 0.8)],
            side=w,
            n=2,
        )
    )
    return sh, J, (d, w, n)


def hand_bones(rig, J, wrist, frame_, suffix, parent, mirror=False, names="finger"):
    """hand_<s> plus three bones per finger."""
    m = (lambda p: V((-p[0], p[1], p[2]))) if mirror else V
    d, w, n = frame_
    nn = m(n) if mirror else n
    rig.bone("hand_" + suffix, parent, m(wrist), m((J["middle"][0] + J["ring"][0]) / 2), up=nn)
    for f, q in J.items():
        p = "hand_" + suffix
        for k in range(3):
            nm = f"{f}{k+1}_{suffix}"
            rig.bone(nm, p, m(q[k]), m(q[k + 1]), up=nn)
            p = nm


# ---------- rig ----------
class Rig:
    def __init__(s, name="rig"):
        s.name = name
        s.order = []
        s.parent = {}
        s.head = {}
        s.tail = {}
        s.deform = {}
        s.up = {}

    def bone(s, n, parent, head, tail, deform=True, up=None):
        s.order.append(n)
        s.parent[n] = parent
        s.head[n] = V(head)
        s.tail[n] = V(tail)
        s.deform[n] = deform
        s.up[n] = up
        return s

    def build(s):
        a = bpy.data.armatures.new(s.name)
        s.o = o = link(bpy.data.objects.new(s.name, a))
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.mode_set(mode="EDIT")
        for n in s.order:
            b = a.edit_bones.new(n)
            b.head = s.head[n]
            b.tail = s.tail[n]
            b.use_deform = s.deform[n]
            if s.up[n]:
                b.align_roll(V(s.up[n]))
            if s.parent[n]:
                b.parent = a.edit_bones[s.parent[n]]
        bpy.ops.object.mode_set(mode="OBJECT")
        s.R = {n: a.bones[n].matrix_local.copy() for n in s.order}
        for n in s.order:
            o.pose.bones[n].rotation_mode = "QUATERNION"
        return s

    def attach(s, mesh_obj):
        mesh_obj.parent = s.o
        m = mesh_obj.modifiers.new("Armature", "ARMATURE")
        m.object = s.o

    def action(s, name, poses):
        """poses: list of Pose, one per frame (30 fps, frame 0..n-1)."""
        o = s.o
        o.animation_data_create()
        act = bpy.data.actions.new(name)
        act.use_fake_user = True
        o.animation_data.action = act
        sl = act.slots.new("OBJECT", name)
        o.animation_data.action_slot = sl
        cb = act.layers.new("l").strips.new(type="KEYFRAME").channelbag(sl, ensure=True)
        nf = len(poses)
        fr = np.arange(nf, dtype=F)
        for b in s.order:
            q = []
            prev = None
            R3 = s.R[b].to_3x3()
            Ri = R3.inverted()
            for p in poses:
                k = (Ri @ p.Q.get(b, Matrix.Identity(3)) @ R3).to_quaternion()
                if prev and prev.dot(k) < 0:
                    k.negate()
                prev = k
                q.append(k[:])
            A = np.array(q)
            ch = [(f'pose.bones["{b}"].rotation_quaternion', i, A[:, i]) for i in range(4)]
            if any(b in p.T for p in poses):
                L = np.array([(Ri @ V(p.T.get(b, (0, 0, 0))))[:] for p in poses])
                ch += [(f'pose.bones["{b}"].location', i, L[:, i]) for i in range(3)]
            if any(b in p.S for p in poses):
                L = np.array([p.S.get(b, (1, 1, 1)) for p in poses], float)
                ch += [(f'pose.bones["{b}"].scale', i, L[:, i]) for i in range(3)]
            for path, i, val in ch:
                fc = cb.fcurves.new(path, index=i)
                fc.keyframe_points.add(nf)
                fc.keyframe_points.foreach_set("co", np.stack([fr, val.astype(F)], 1).ravel())
                fc.keyframe_points.foreach_set("interpolation", [1] * nf)
                fc.update()
        act.use_frame_range = True
        act.frame_start = 0
        act.frame_end = nf - 1
        print(f"CLIP {name}: {nf-1} frames {(nf-1)/30:.2f}s")
        return act

    def rest(s):
        if s.o.animation_data:
            s.o.animation_data.action = None
        for b in s.o.pose.bones:
            b.matrix_basis = Matrix.Identity(4)
        bpy.context.view_layer.update()


def rot(axis, deg):
    return Matrix.Rotation(math.radians(deg), 3, V(axis))


def eul(x=0, y=0, z=0):
    """Rotation about armature axes, degrees, x then y then z."""
    return rot((0, 0, 1), z) @ rot((0, 1, 0), y) @ rot((1, 0, 0), x)


def frame(d, h):
    """Orthonormal 3x3: first column d, second the part of h perpendicular to d."""
    d = V(d).normalized()
    h = V(h)
    h = (h - d * h.dot(d)).normalized()
    c = d.cross(h)
    return Matrix((d, h, c)).transposed()


class Pose:
    """Q[b]: rotation of bone b in rest-armature axes, relative to its parent. T: translation (root)."""

    def __init__(s, rig, src=None):
        s.rig = rig
        s.Q = dict(src.Q) if src else {}
        s.T = dict(src.T) if src else {}
        s.S = dict(src.S) if src else {}

    def r(s, b, x=0, y=0, z=0):
        s.Q[b] = eul(x, y, z) @ s.Q.get(b, Matrix.Identity(3))
        return s

    def q(s, b, m):
        s.Q[b] = m
        return s

    def move(s, b, x=0, y=0, z=0):
        s.T[b] = V((x, y, z))
        return s

    def swell(s, b, x, y=None, z=None):
        """Scale of a bone along its own axes (y = along the bone). Only for bones that carry nothing else: X() and ik() do not know about it."""
        s.S[b] = (x, x if y is None else y, x if z is None else z)
        return s

    def X(s, b):
        """World deform (rotation, translation) of bone b: p_world = A@p_rest + t"""
        if b is None:
            return Matrix.Identity(3), V((0, 0, 0))
        A, t = s.X(s.rig.parent[b])
        h = s.rig.head[b]
        Q = s.Q.get(b, Matrix.Identity(3))
        hw = A @ (h + s.T.get(b, V((0, 0, 0)))) + t
        B = A @ Q
        return B, hw - B @ h

    def at(s, b, p):
        A, t = s.X(b)
        return A @ V(p) + t

    def world(s, b, B):
        """Set the world rotation of bone b (3x3)."""
        A, _ = s.X(s.rig.parent[b])
        s.Q[b] = A.inverted() @ B
        return s

    def ik(s, up, lo, target, pole, rest_pole, end=None):
        """Two-bone reach. pole: world direction the knee/elbow points to; rest_pole: where it points in the rest pose."""
        rg = s.rig
        A, t = s.X(rg.parent[up])
        h = A @ (rg.head[up] + s.T.get(up, V((0, 0, 0)))) + t
        T = V(target)
        e = V(end or rg.tail[lo])
        r1 = rg.head[lo] - rg.head[up]
        r2 = e - rg.head[lo]
        l1 = r1.length
        l2 = r2.length
        d = T - h
        D = min(max(d.length, abs(l1 - l2) + 0.001), (l1 + l2) * 0.9995)
        u = d.normalized()
        ca = max(-1, min(1, (l1 * l1 + D * D - l2 * l2) / (2 * l1 * D)))
        p = V(pole)
        p = (p - u * p.dot(u)).normalized()
        d1 = u * ca + p * math.sqrt(1 - ca * ca)
        j = h + d1 * l1
        d2 = (h + u * D - j).normalized()
        n = u.cross(p)
        hinge = (r1 + r2).cross(V(rest_pole))
        s.world(up, frame(d1, n) @ frame(r1, hinge).inverted())
        s.world(lo, frame(d2, n) @ frame(r2, hinge).inverted())
        return s

    def hand_to(s, sd, target, pole, d, palm, tw=0.55):
        """Arm reach: wrist to target, elbow towards pole, hand pointing along d with the palm facing `palm`.
        A share tw of the wrist twist goes into the forearm. Needs rig.HF (left hand frame) and rig.elbow (rest elbow direction, left).
        """
        rg = s.rig
        m = 1 if sd == "l" else -1
        mm = lambda v: V((v[0] * m, v[1], v[2]))
        U, L, H = "upperarm_" + sd, "forearm_" + sd, "hand_" + sd
        s.ik(U, L, target, pole, mm(rg.elbow), end=rg.head[H])
        s.world(H, frame(d, palm) @ frame(mm(rg.HF[0]), mm(rg.HF[2])).inverted())
        if tw:
            ax = (rg.head[H] - rg.head[L]).normalized()
            q = s.Q[H].to_quaternion()
            a = 2 * math.atan2(V((q.x, q.y, q.z)).dot(ax), q.w)
            a = (a + math.pi) % (2 * math.pi) - math.pi
            T = Matrix.Rotation(a * tw, 3, ax)
            s.Q[L] = s.Q[L] @ T
            s.Q[H] = T.inverted() @ s.Q[H]
        return s

    def mix(s, o, t):
        """Blend towards pose o."""
        q = Pose(s.rig)
        I = Matrix.Identity(3)
        for b in set(s.Q) | set(o.Q):
            q.Q[b] = s.Q.get(b, I).to_quaternion().slerp(o.Q.get(b, I).to_quaternion(), t).to_matrix()
        for b in set(s.T) | set(o.T):
            q.T[b] = s.T.get(b, V((0, 0, 0))).lerp(o.T.get(b, V((0, 0, 0))), t)
        for b in set(s.S) | set(o.S):
            q.S[b] = tuple(i + (j - i) * t for i, j in zip(s.S.get(b, (1, 1, 1)), o.S.get(b, (1, 1, 1))))
        return q


def carve(names, A, new, m, take=None):
    """Give the share m (0..1 per vertex) of the weights to bone `new`; take = only from these bones."""
    m = np.clip(m, 0, 1)
    B = A.copy()
    if take is None:
        got = m * A.sum(1)
        B *= (1 - m)[:, None]
    else:
        i = [names.index(b) for b in take]
        got = m * A[:, i].sum(1)
        B[:, i] *= (1 - m)[:, None]
    if new in names:
        B[:, names.index(new)] += got
        return names, B
    return names + [new], np.concatenate([B, got[:, None]], 1)


_finish0 = common.finish


def finish(name, **k):
    """common.finish, then the file is made smaller."""
    _finish0(name, **k)
    from _slim import slim

    slim(f"{ROOT}/public/models/{name}.glb")


def ease(t):
    t = max(0, min(1, t))
    return t * t * (3 - 2 * t)


def keys(table, t):
    """Smooth (monotone-ish) interpolation of [(t,value),...]; values may be tuples."""
    for (a, x), (b, y) in zip(table[:-1], table[1:]):
        if t <= b:
            k = ease((t - a) / (b - a)) if b > a else 1
            return tuple(p + (q - p) * k for p, q in zip(x, y)) if isinstance(x, tuple) else x + (y - x) * k
    return table[-1][1]


def loop_spline(table, t, period=1.0):
    """Periodic Catmull-Rom through [(t,value)...] (t in 0..period, not repeating the first)."""
    n = len(table)
    t %= period
    T = [a for a, _ in table]
    Y = [np.atleast_1d(np.array(b, float)) for _, b in table]
    for i in range(n):
        a = T[i]
        b = T[(i + 1) % n] + (period if i == n - 1 else 0)
        tt = t if t >= T[0] else t + period
        if a <= tt <= b:
            tm = T[i - 1] - (period if i == 0 else 0)
            tp = T[(i + 2) % n] + (period if i + 2 >= n else 0)
            m0 = (Y[(i + 1) % n] - Y[i - 1]) / (b - tm) * (b - a)
            m1 = (Y[(i + 2) % n] - Y[i]) / (tp - a) * (b - a)
            u = (tt - a) / (b - a)
            r = (
                (2 * u**3 - 3 * u * u + 1) * Y[i]
                + (u**3 - 2 * u * u + u) * m0
                + (-2 * u**3 + 3 * u * u) * Y[(i + 1) % n]
                + (u**3 - u * u) * m1
            )
            return float(r[0]) if len(r) == 1 else tuple(r)


# ---------- feet ----------
def plant(p, s, x=0, y=0, z=0, pitch=0, toe=None, yaw=0, knee=(0, -1, 0), roll=0):
    """Put foot s ('l'/'r') on a point: (x,y,z) moves the flat rest foot; pitch>0 lifts the toes about the heel, pitch<0 lifts the heel about the ball."""
    rg = p.rig
    A = rg.tail["shin_" + s]
    B = rg.head["toe_" + s]
    m = 1 if s == "l" else -1
    piv = V((A.x, A.y + rg.heel, 0)) if pitch > 0 else V((B.x, B.y, 0))
    W = rot((0, 0, 1), yaw) @ rot((0, 1, 0), roll) @ rot((1, 0, 0), -pitch)
    Y = rot((0, 0, 1), yaw)
    c = V((A.x, A.y, 0))
    tgt = c + Y @ (piv - c) + V((x, y, z)) + W @ (A - piv)
    p.ik("thigh_" + s, "shin_" + s, tgt, Y @ V(knee), (0, -1, 0), end=A)
    p.world("foot_" + s, W)
    p.world("toe_" + s, Y @ rot((0, 1, 0), roll) @ rot((1, 0, 0), -(min(pitch, 0) * 0 + max(pitch, 0) if toe is None else toe)))
    return p


def stride(ph, L, stance, lift, strike=16, off=48, kick=0.0, fwd=0.0):
    """Foot path for one phase 0..1 of an in-place cycle: returns y, z, pitch, toe. The ground moves +Y; L = distance covered while standing."""
    ph %= 1
    if ph < stance:
        u = ph / stance
        y = -L * 0.5 + L * u + fwd
        pitch = strike * (1 - ease(u / 0.16)) if u < 0.16 else (0 if u < 0.55 else -off * ((u - 0.55) / 0.45) ** 1.7)
        return y, 0.0, pitch, None if pitch > 0 else 0.0
    u = (ph - stance) / (1 - stance)
    e = u * u * (3 - 2 * u) * 0.6 + u * 0.4
    y = L * 0.5 + fwd - L * e
    z = lift * math.sin(math.pi * u**0.75) ** 1.0 + kick * math.sin(math.pi * min(1, u * 1.6)) ** 2
    if u < 0.45:
        pitch = -off * (1 - ease(u / 0.45) * 0.75)
    else:
        pitch = -off * 0.25 + (off * 0.25 + strike) * ease((u - 0.45) / 0.45)
    return y, z, pitch, (pitch - 0) * (1 - ease(1 - u) if u < 0 else ease(u * 4)) if pitch < 0 else pitch


# ---------- fingers: generic control for every hand built with hand() ----------
def hrot(p, s, bone, curl=0, side=0, roll=0):
    """Rotate a finger bone: curl = towards the palm, side = towards the thumb side, roll = about the hand direction."""
    m = 1 if s == "l" else -1
    d, w, n = p.rig.HF
    ax = d.cross(n)
    M = (
        Matrix.Rotation(math.radians(side), 3, n)
        @ Matrix.Rotation(math.radians(roll), 3, d)
        @ Matrix.Rotation(math.radians(curl), 3, ax)
    )
    if m < 0:
        F_ = Matrix(((-1, 0, 0), (0, 1, 0), (0, 0, 1)))
        M = F_ @ M @ F_
    p.Q[bone + "_" + s] = M
    return p


def pose_hand(p, s, tab):
    """tab: {bone: (curl, side, roll)}"""
    for b, v in tab.items():
        hrot(p, s, b, *v)
    return p


def grasp(p, s, sdf, r=0.0095, fingers=FING, lim=(88, 100, 72), side=None, step=3, tab=None):
    """Close each finger joint by joint until it touches the solid sdf(world point). Returns the finger table."""
    tab = {} if tab is None else tab
    for i, f in enumerate(fingers):
        sd = (side or {}).get(f, 0)
        for k in (1, 2, 3):
            tab[f"{f}{k}"] = (0, sd if k == 1 else 0, 0)
        pose_hand(p, s, tab)
        for k in (1, 2, 3):
            a = 0
            bn = f"{f}{k}_{s}"
            h, t = p.rig.head[bn], p.rig.tail[bn]
            while a < lim[k - 1]:
                tab[f"{f}{k}"] = (a + step, sd if k == 1 else 0, 0)
                hrot(p, s, f"{f}{k}", *tab[f"{f}{k}"])
                if min(sdf(p.at(bn, h.lerp(t, q))) - r for q in (0.35, 0.7, 1.0)) < 0:
                    break
                a += step
            tab[f"{f}{k}"] = (a, sd if k == 1 else 0, 0)
            hrot(p, s, f"{f}{k}", *tab[f"{f}{k}"])
    return tab


def touch(p, s, f, target, tab, bounds, start=None, reg=2e-6, iters=60, sdf=None, r=0.009):
    """Bring the tip of finger f to a world point by coordinate search. bounds: {bone:((lo,hi) curl,(lo,hi) side,(lo,hi) roll)}"""
    keys_ = [(b, j) for b in bounds for j in range(3) if bounds[b][j][0] < bounds[b][j][1]]
    x = {k: (start or {}).get(k[0], (0, 0, 0))[k[1]] for k in keys_}
    tip = f"{f}3_{s}"
    T = V(target)

    def put():
        for b in bounds:
            tab[b] = tuple(x.get((b, j), 0) for j in range(3))
            hrot(p, s, b, *tab[b])

    def cost():
        put()
        c = (p.at(tip, p.rig.tail[tip]) - T).length_squared + reg * sum((v / 40) ** 2 for v in x.values())
        if sdf:
            for b in bounds:
                bn = f"{b}_{s}"
                for q in (0.3, 0.65, 1.0):
                    e = sdf(p.at(bn, p.rig.head[bn].lerp(p.rig.tail[bn], q))) - r
                    c += min(e, 0) ** 2 * 3
        return c

    best = cost()
    st = 20.0
    for _ in range(iters):
        ok = False
        for k in keys_:
            for sg in (1, -1):
                o = x[k]
                lo, hi = bounds[k[0]][k[1]]
                x[k] = max(lo, min(hi, o + sg * st))
                c = cost()
                if c < best - 1e-12:
                    best = c
                    ok = True
                    break
                x[k] = o
        if not ok:
            st *= 0.5
        if st < 0.2:
            break
    put()
    print(f"  touch {f}_{s}: off by {(p.at(tip, p.rig.tail[tip])-T).length*1000:.1f} mm")
    return tab


def mixtab(a, b, t):
    return {k: tuple(x + (y - x) * t for x, y in zip(a.get(k, (0, 0, 0)), b.get(k, (0, 0, 0)))) for k in set(a) | set(b)}


def cull(o, fn):
    """Delete faces whose centre satisfies fn(Vector) (hidden parts)."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if fn(f.calc_center_median())], context="FACES")
    bm.to_mesh(o.data)
    bm.free()


def mirrored(o, name):
    """Copy a left-hand mesh to the right: x -> -x, vertex groups _l -> _r."""
    q = link(o.copy())
    q.data = o.data.copy()
    q.name = name
    me = q.data
    n = len(me.vertices)
    c = np.empty(3 * n, F)
    me.vertices.foreach_get("co", c)
    c = c.reshape(-1, 3)
    c[:, 0] *= -1
    me.vertices.foreach_set("co", c.ravel())
    me.flip_normals()
    for g in q.vertex_groups:
        if g.name.endswith("_l"):
            g.name = g.name[:-2] + "_r"
    me.update()
    return q
