"""Sculpting, rigging and posing kit for Maren's first-person hands and the two things she holds.
The shape tools at the top come from _kit.py (own copy, so that both can change freely)."""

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

    def mesh(s, name, tris_, m="walker", keep=1):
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

    def bind(s, rig, bones=None, it=40, rad=None, fn=None, wide=None):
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


def set_tint(o, C, kind="matte"):
    me = o.data
    me.materials.clear()
    me.materials.append(mat("tint_base_" + kind, "FFFFFF", kind))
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
                1 if (o.data.materials[p.material_index].name if o.data.materials else "").startswith("tint_base") else 0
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


def ease(t):
    t = max(0, min(1, t))
    return t * t * (3 - 2 * t)


# ================================================================== turned and flat parts (camera, flashlight)
def lathe(name, prof, n, m, at=(0, 0, 0), rot_=(0, 0, 0), teeth=None, a=35, arc=None):
    """Turned part around local Z. prof: (radius, height). teeth=(i0,i1,depth): grip flutes between two profile points."""
    vs = []
    fs = []
    k = len(prof)
    for j in range(n):
        an = 2 * math.pi * j / n
        for i, (q, h) in enumerate(prof):
            if teeth and teeth[0] <= i <= teeth[1] and j % 2:
                q -= teeth[2]
            vs.append((q * math.cos(an), q * math.sin(an), h))
    for j in range(n):
        for i in range(k - 1):
            fs.append((j * k + i, (j + 1) % n * k + i, (j + 1) % n * k + i + 1, j * k + i + 1))
    if prof[0][0] > 1e-6:
        fs.append(tuple(j * k for j in reversed(range(n))))
    if prof[-1][0] > 1e-6:
        fs.append(tuple(j * k + k - 1 for j in range(n)))
    o = mesh(name, vs, fs, m, True)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bm.to_mesh(o.data)
    bm.free()
    o.location = at
    o.rotation_euler = rot_
    o["autosmooth"] = a
    return o


def slab(name, outline, z0, z1, m, bevel=0.0015, seg=2):
    n = len(outline)
    v = [(x, y, z0) for x, y in outline] + [(x, y, z1) for x, y in outline]
    o = mesh(
        name,
        v,
        [tuple(reversed(range(n))), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)],
        m,
    )
    if bevel:
        b = o.modifiers.new("b", "BEVEL")
        b.width = bevel
        b.segments = seg
        b.limit_method = "ANGLE"
        b.angle_limit = math.radians(50)
    o.data.shade_smooth()
    o["autosmooth"] = 40
    return o


def ribbon(name, pts, nrm, w, t, m, wfn=None):
    """Flat band (strap) through points; nrm = direction its face looks to, per point or one for all."""
    P = [V(p) for p in pts]
    n = len(P)
    N = nrm if isinstance(nrm, list) else [nrm] * n
    vs = []
    fs = []
    for i in range(n):
        tg = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized()
        nn = V(N[i])
        nn = (nn - tg * nn.dot(tg)).normalized()
        b = tg.cross(nn)
        ww = w * (wfn(i / (n - 1)) if wfn else 1) / 2
        vs += [
            P[i] - b * ww - nn * t / 2,
            P[i] - b * ww * 0.86 + nn * t / 2,
            P[i] + b * ww * 0.86 + nn * t / 2,
            P[i] + b * ww - nn * t / 2,
        ]
    for i in range(n - 1):
        for k in range(4):
            a, b = i * 4 + k, i * 4 + (k + 1) % 4
            fs.append((a, a + 4, b + 4, b))
    fs += [(0, 1, 2, 3), tuple((n - 1) * 4 + k for k in (3, 2, 1, 0))]
    o = mesh(name, vs, fs, m, True)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    o["autosmooth"] = 50
    return o


# ================================================================== the hand: measured skeleton
# Own space of a hand, metres: origin at the wrist crease, x to the fingers, y to the thumb side, z out of the palm (right-handed for a LEFT hand).
# Right arms are worked out as left arms in a mirrored world and mirrored at the very end.
FING = ("index", "middle", "ring", "pinky")
MCP = {
    "index": (0.0865, 0.0235, 0.0005),
    "middle": (0.0885, 0.0040, -0.0020),
    "ring": (0.0830, -0.0145, -0.0005),
    "pinky": (0.0745, -0.0305, 0.0040),
}
SEG = {
    "index": (0.0375, 0.0211, 0.0185),
    "middle": (0.0420, 0.0248, 0.0200),
    "ring": (0.0390, 0.0241, 0.0200),
    "pinky": (0.0308, 0.0175, 0.0185),
    "thumb": (0.0435, 0.0297, 0.0257),
}
FAN = {"index": 3, "middle": 0, "ring": -4, "pinky": -9}
CUP = {"index": 4, "middle": 0, "ring": -5, "pinky": -11}
RAD = {
    "index": (0.0098, 0.0092, 0.0083, 0.0070),
    "middle": (0.0100, 0.0094, 0.0085, 0.0072),
    "ring": (0.0095, 0.0088, 0.0080, 0.0068),
    "pinky": (0.0086, 0.0079, 0.0071, 0.0060),
    "thumb": (0.0135, 0.0098, 0.0097, 0.0079),
}
CMC = np.array((0.018, 0.021, 0.010))
A3 = lambda *v: np.array(v, float)


def unit(v):
    v = np.array(v, float)
    return v / np.linalg.norm(v)


def Rx(d):
    a = math.radians(d)
    c, s = math.cos(a), math.sin(a)
    return A3((1, 0, 0), (0, c, -s), (0, s, c))


def Ry(d):
    a = math.radians(d)
    c, s = math.cos(a), math.sin(a)
    return A3((c, 0, s), (0, 1, 0), (-s, 0, c))


def Rz(d):
    a = math.radians(d)
    c, s = math.cos(a), math.sin(a)
    return A3((c, -s, 0), (s, c, 0), (0, 0, 1))


def axes(a, p):
    """3x3 with columns along, side, palmar."""
    a = unit(a)
    p = np.array(p, float)
    p = unit(p - a * (p @ a))
    return np.stack([a, np.cross(p, a), p], 1)


TH0 = axes((0.68, 0.56, 0.47), (-0.10, -0.78, 0.62))


def fk(ang):
    """ang[finger] = (abduction, flex1, flex2, flex3); ang['thumb'] = (out, down, roll, flex2, flex3). Returns finger -> [(origin, axes) x3], tip."""
    o = {}
    for f in FING:
        ab, f1, f2, f3 = ang[f]
        R = Rz(FAN[f] + ab) @ Rx(CUP[f]) @ Ry(-f1)
        p = A3(*MCP[f])
        L = SEG[f]
        q = []
        for k in range(3):
            if k:
                R = R @ Ry(-(f2, f3)[k - 1])
            q.append((p, R))
            p = p + R[:, 0] * L[k]
        o[f] = (q, p)
    a, b, r, f2, f3 = ang["thumb"]
    R = Rz(a) @ Ry(-b) @ TH0 @ Rx(r)
    p = CMC
    q = []
    for k in range(3):
        if k:
            R = R @ Ry(-(f2, f3)[k - 1])
        q.append((p, R))
        p = p + R[:, 0] * SEG["thumb"][k]
    o["thumb"] = (q, p)
    return o


OPEN = {
    "index": (0, 12, 14, 8),
    "middle": (0, 14, 16, 9),
    "ring": (0, 17, 18, 10),
    "pinky": (0, 20, 20, 10),
    "thumb": (0, 0, 0, 12, 10),
}


def mix(a, b, t):
    if t <= 0:
        return a
    return {f: tuple(x + (y - x) * t for x, y in zip(a[f], b[f])) for f in a}


def place(d, n, at, c):
    """4x4 hand->target space: fingers along d, palm facing n, hand point c lying on target point at."""
    R = axes(d, n)
    M = np.eye(4)
    M[:3, :3] = R
    M[:3, 3] = np.array(at, float) - R @ np.array(c, float)
    return M


def into(M, sdf):
    """Solid given in target space, asked from hand space."""
    return lambda P: sdf(P @ M[:3, :3].T + M[:3, 3])


def _samples(f, ang):
    q, tip = fk(ang)[f]
    r = RAD[f]
    P = []
    Rr = []
    for k in range(3):
        a = q[k][0]
        b = q[k + 1][0] if k < 2 else tip - q[2][1][:, 0] * r[3] * 0.9
        for t in (0.35, 0.7) if k == 0 else (0.25, 0.6, 1.0) if k == 1 else (0.35, 0.7, 1.0):
            P.append(a + (b - a) * t)
            Rr.append((r[k] + (r[k + 1] - r[k]) * t) * 0.95)
    return np.array(P), np.array(Rr)


def settle(ang, f, sdf, lo, hi, target=None, start=None, reach=0.6, natural=2e-7, tipw=1.0):
    """Close finger f on a solid: touch it all along, never sink in; optionally bring the tip pad to a point."""
    lo = np.array(lo, float)
    hi = np.array(hi, float)

    def cost(x):
        an = dict(ang)
        an[f] = tuple(x)
        P, r = _samples(f, an)
        e = sdf(P) - r
        c = 25 * np.sum(np.minimum(e, 0) ** 2)
        if target is None:
            c += np.sum(np.minimum(np.maximum(e, 0), 0.03)[2:] ** 2) * reach
        else:
            q, tip = fk(an)[f]
            R = q[2][1]
            c += tipw * np.sum((tip - R[:, 0] * 0.007 + R[:, 2] * RAD[f][3] * 0.9 - target) ** 2)
        if f != "thumb":
            c += natural * ((x[3] - 0.6 * x[2]) / 10) ** 2 + natural * 0.5 * (x[0] / 6) ** 2
        else:
            c += natural * 0.4 * (((x - start0) / 20) ** 2).sum()
        return c

    best = None
    start0 = np.array(start if start is not None else ang[f], float)
    for s in [start0] if start is not None else [start0, lo + (hi - lo) * 0.3, lo + (hi - lo) * 0.55, lo + (hi - lo) * 0.8]:
        x = np.clip(s, lo, hi)
        c = cost(x)
        st = 16.0
        while st > 0.15:
            ok = False
            for i in range(len(x)):
                if hi[i] <= lo[i]:
                    continue
                for sg in (1, -1):
                    y = x.copy()
                    y[i] = np.clip(y[i] + sg * st, lo[i], hi[i])
                    q = cost(y)
                    if q < c - 1e-14:
                        x, c, ok = y, q, True
                        break
            if not ok:
                st *= 0.5
        if best is None or c < best[0]:
            best = (c, x)
    out = dict(ang)
    out[f] = tuple(best[1])
    P, r = _samples(f, out)
    e = (sdf(P) - r) * 1000
    print(f"  {f:6s} {np.round(best[1]).astype(int)}  gaps mm {np.round(e, 1)}")
    return out


# ------------------------------------------------------------------ sculpting the glove in one given grip
def _px(p, q, R, k, r, last, fat=1.0):
    """One finger part as a limb: a little waisted, flatter from back to palm."""
    a, b = p, q
    L = np.linalg.norm(b - a)
    u = (b - a) / L
    r0, r1 = r[k] * fat, r[k + 1] * fat
    if last:
        pts = [
            (*a, r0, r0 * 0.95),
            (*(a + u * L * 0.45), (r0 * 0.55 + r1 * 0.45) * 1.03, (r0 * 0.55 + r1 * 0.45) * 0.98),
            (*(b - u * r1 * 1.55), r1 * 1.13, r1 * 1.05),
            (*(b - u * r1 * 0.95), r1 * 0.95, r1 * 0.86),
        ]
    else:
        pts = [(*a, r0, r0 * 0.97), (*(a + u * L * 0.5), (r0 + r1) * 0.480, (r0 + r1) * 0.470), (*b, r1, r1 * 0.97)]
    return limb(pts, side=R[:, 1], n=3)


def sculpt(ang, back, solid, vox=0.0008, gap=0.0011):
    """Glove as a distance field in hand space. back = unit vector wrist->elbow; solid = held thing (pads get pressed flat on it)."""
    J = fk(ang)
    pts = np.array([p for f in J for (p, _) in J[f][0]] + [J[f][1] for f in J] + [np.array(back) * 0.05, A3(0, 0, 0)])
    lo = pts.min(0) - 0.026
    hi = pts.max(0) + 0.026
    P = Field(lo, hi, vox)
    X, Y, Z = P.grid()
    back = unit(back)
    for i, f in enumerate(FING):  # metacarpals under the back of the hand
        m = A3(*MCP[f])
        c = A3(0.014, m[1] * 0.52, 0.0005)
        r = RAD[f][0]
        P.add(
            limb(
                [
                    (*c, 0.0125, 0.0125),
                    (*(c + (m - c) * 0.55), 0.0112, 0.0120),
                    (*(m + A3(-0.002, 0, 0.0005)), r * 1.06, r * 1.06),
                ],
                side=(0, 1, 0),
                n=3,
            ),
            0.011,
        )
    t0, t1 = J["thumb"][0][0][0], J["thumb"][0][1][0]
    Rt = J["thumb"][0][0][1]
    P.add(
        limb(
            [(*(t0 - Rt[:, 0] * 0.004), 0.0140, 0.0128), (*(t0 + (t1 - t0) * 0.45), 0.0138, 0.0130), (*t1, 0.0110, 0.0106)],
            side=Rt[:, 1],
            n=3,
        ),
        0.012,
    )
    P.add(
        limb(
            [
                (0.016, -0.020, 0.006, 0.0120, 0.0110),
                (0.045, -0.0275, 0.0055, 0.0118, 0.0112),
                (0.068, -0.0290, 0.0050, 0.0098, 0.0098),
            ],
            side=(0, 1, 0),
            n=3,
        ),
        0.010,
    )
    im = A3(*MCP["index"])
    ip = J["index"][0][0][1]
    for a, b, r in ((0.50, A3(0.060, 0.020, 0.004), 0.0085), (0.78, im + ip[:, 2] * 0.002 - ip[:, 0] * 0.004, 0.0062)):
        P.add(cone(t0 + (t1 - t0) * a, b, 0.0085, r), 0.014)  # skin between thumb and index
    P.add(
        limb(
            [
                (0.034, 0.001, 0.0005, 0.0285, 0.0140),
                (0.012, 0.001, 0.001, 0.0268, 0.0162),
                (*(back * 0.010), 0.0262, 0.0172),
                (*(back * 0.024), 0.0266, 0.0182),
                (*(back * 0.036), 0.0276, 0.0194),
            ],
            side=(0, 1, 0),
            n=4,
        ),
        0.010,
    )
    for f in FING:  # knuckle heads
        q, R = J[f][0][0]
        r = RAD[f][0]
        P.add(ell(q - (R[:, 2] + A3(0, 0, 1)) * 0.5 * r * 0.34, (r * 1.02, r * 0.92, r * 0.86), R), 0.007)
    # fingers, two parts each: base (joins the hand) and the rest
    B, T = {}, {}
    for f in J:
        q, tip = J[f]
        r = RAD[f]
        b = Field(lo, hi, vox)
        t = Field(lo, hi, vox)
        if f == "thumb":
            b.add(_px(q[1][0], q[2][0], q[1][1], 1, r, False))
            t.add(_px(q[2][0], tip, q[2][1], 2, r, True))
            t.add(ell(q[2][0] - q[2][1][:, 2] * 0.0014, (r[2] * 1.12, r[2] * 1.06, r[2] * 1.04), q[2][1]), 0.003)
        else:
            b.add(_px(q[0][0], q[1][0], q[0][1], 0, r, False))
            t.add(_px(q[1][0], q[2][0], q[1][1], 1, r, False))
            t.add(_px(q[2][0], tip, q[2][1], 2, r, True), 0.0022)
            h = q[0][1] + q[1][1]
            t.add(ell(q[1][0] - unit(h[:, 2]) * r[1] * 0.17, (r[1] * 1.02, r[1] * 1.03, r[1] * 0.95)), 0.003)  # middle knuckle
            h = q[1][1] + q[2][1]
            t.add(ell(q[2][0] - unit(h[:, 2]) * r[2] * 0.12, (r[2] * 0.98, r[2] * 1.02, r[2] * 0.95)), 0.002)
        B[f], T[f] = b.D, t.D
    full = {f: np.minimum(B[f], T[f]) for f in J}
    D = P.D
    far = np.full_like(D, 0.5)
    for f in J:
        oth = far
        for g in J:
            if g != f:
                oth = np.minimum(oth, full[g])
        q, R = J[f][0][1 if f == "thumb" else 0]
        L = SEG[f][1 if f == "thumb" else 0]
        web = -0.2 if f == "thumb" else 0.36
        s = ((X - q[0]) * R[0, 0] + (Y - q[1]) * R[1, 0] + (Z - q[2]) * R[2, 0]) / L
        g = gap - 0.02 * (1 - sstep(web, web + 0.16, s))
        B[f] = np.maximum(B[f], (B[f] - oth + g) * 0.7)
        T[f] = np.maximum(T[f], (T[f] - oth + gap) * 0.7)
        del s, g
        T[f] = np.maximum(T[f], (T[f] - P.D + gap) * 0.7) if f != "thumb" else T[f]
    for f in J:
        D = smin(D, B[f], 0.010 if f == "thumb" else 0.0065)
    for f in J:
        D = smin(D, T[f], 0.0024)
    # loose leather: soft folds round the wrist and into the thumb, never a mirror-smooth surface
    n1 = np.sin(X * 310 + 1.7 * np.sin(Y * 120) + Z * 60) * np.exp(-(((X + 0.002) / 0.016) ** 2))
    n2 = np.sin((X * 0.62 - Y * 0.78) * 430 + 1.2 * np.sin(Z * 210)) * np.exp(
        -(((X - 0.052) / 0.020) ** 2 + ((Y - 0.026) / 0.012) ** 2 + ((Z - 0.002) / 0.016) ** 2)
    )
    n3 = np.sin(X * 170 + 1.3) * np.sin(Y * 190 + 0.6) * np.sin(Z * 160 + 2.1)
    P.D = (D + 0.0015 * n1 + 0.0015 * n2 + 0.00035 * n3).astype(F)
    if solid is not None:
        i = np.nonzero(P.D < 0.003)
        q = np.stack([P.ax[a][i[a]] for a in range(3)], 1).astype(float)
        P.D[i] = smax(P.D[i], (-solid(q) + 0.0002).astype(F), 0.0008)
    P.D = np.maximum(P.D, (X * back[0] + Y * back[1] + Z * back[2] - 0.031).astype(F))
    P.J = J
    P.B = full
    P.back = back
    return P


def sample(fld, Q):
    """Trilinear lookup of the field at points (n,3)."""
    q = np.clip((Q - fld.lo) / fld.v, 0, fld.n - 1.001)
    i = q.astype(int)
    f = q - i
    o = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                o = o + fld.D[i[:, 0] + a, i[:, 1] + b, i[:, 2] + c] * np.abs(1 - a - f[:, 0]) * np.abs(1 - b - f[:, 1]) * np.abs(
                    1 - c - f[:, 2]
                )
    return o


def surf(fld, c, d, far=0.03):
    """First exit from the glove going from c along d; returns point and outward normal."""
    d = unit(d)
    t = np.linspace(0, far, 90)
    v = sample(fld, c + t[:, None] * d)
    k = np.nonzero(v > 0)[0]
    k = k[0] if len(k) else 89
    if k:
        a, b = v[k - 1], v[k]
        h = t[k - 1] + (t[k] - t[k - 1]) * float(np.clip(-a / (b - a + 1e-12), 0, 1))
    else:
        h = 0
    p = c + d * h
    e = 0.0012
    g = np.array([sample(fld, (p + e * x)[None])[0] - sample(fld, (p - e * x)[None])[0] for x in np.eye(3)])
    return p, unit(g + 1e-9)


BONES = ["twist", "hand"] + [f"{f}{k}" for f in ("thumb",) + FING for k in (1, 2, 3)]


def weights(sk, fld):
    """Which bone moves which part of the leather: finger by finger, soft at the joints."""
    P = sk.P.astype(float)
    n = len(P)
    W = np.zeros((n, len(BONES)))
    J = fld.J
    ix = {b: i for i, b in enumerate(BONES)}
    pal = np.ones(n)
    S_ = lambda x: x * x * (3 - 2 * x)
    dist = np.stack([_lookup(fld, fld.B[f], P) for f in J], 1)
    near = dist.argmin(1)
    names = list(J)
    for j, f in enumerate(names):
        q, tip = J[f]
        own = near == j
        b1 = unit(q[0][1][:, 0] + q[1][1][:, 0])
        b2 = unit(q[1][1][:, 0] + q[2][1][:, 0])
        u2 = S_(np.clip((P - q[1][0]) @ b1 / 0.013 + 0.5, 0, 1))
        u3 = S_(np.clip((P - q[2][0]) @ b2 / 0.010 + 0.5, 0, 1))
        if f == "thumb":
            on = np.exp(-((np.maximum(seg_dist(P, q[0][0], q[1][0]) - 0.013, 0) / 0.006) ** 2)) * S_(
                np.clip(((P - q[0][0]) @ q[0][1][:, 0]) / 0.030 + 0.25, 0, 1)
            )
            g = np.where(own, np.maximum(on, S_(np.clip((P - q[1][0]) @ q[1][1][:, 0] / 0.012 + 0.8, 0, 1))), on * 0.9)
        else:
            b0 = unit(A3(1, 0, 0) + q[0][1][:, 0])
            u1 = S_(np.clip((P - q[0][0]) @ b0 / 0.018 + 0.5, 0, 1))
            g = np.where(own & (dist[:, j] < 0.0040), u1, 0)
            g = np.where(own & (S_(np.clip((P - q[1][0]) @ b1 / 0.013 + 0.5, 0, 1)) > 0.5) & (dist[:, j] < 0.0025), 1, g)
        for k, w in ((1, 1 - u2), (2, u2 * (1 - u3)), (3, u2 * u3)):
            W[:, ix[f"{f}{k}"]] = g * w * pal
    r_ = np.maximum(1 - W[:, 2:].sum(1), 0)
    t_ = sstep(0.002, 0.036, P @ fld.back) * 0.60
    W[:, 0] = r_ * t_
    W[:, 1] = r_ * (1 - t_)
    W /= W.sum(1, keepdims=True)
    W = sk.smooth(W, 26)
    return W


def _lookup(fld, D, P):
    q = object.__new__(Field)
    q.__dict__ = dict(fld.__dict__)
    q.D = D
    return sample(q, P)


# ------------------------------------------------------------------ parts laid on top: raised seams, threads
class Bag:
    """Loose triangles in hand space, weighted like the leather below them."""

    def __init__(s):
        s.v = []
        s.f = []
        s.c = []

    def strip(s, Q, N, w, h, col, sink=0.0004, n0=0, n1=None):
        Q = np.array(Q)
        N = np.array(N)
        n = len(Q)
        b0 = len(s.v)
        for i in range(n):
            t = unit(Q[min(i + 1, n - 1)] - Q[max(i - 1, 0)])
            b = unit(np.cross(t, N[i]))
            s.v += [Q[i] - b * w / 2 - N[i] * sink, Q[i] + N[i] * h, Q[i] + b * w / 2 - N[i] * sink]
            s.c += [col] * 3
        for i in range(n - 1):
            a = b0 + 3 * i
            s.f += [(a, a + 1, a + 4, a + 3), (a + 1, a + 2, a + 5, a + 4)]

    def tick(s, p, n, t, L, w, h, col):
        """One raised stitch."""
        t = unit(t)
        b = unit(np.cross(t, n))
        b0 = len(s.v)
        s.v += [
            p - t * L / 2 - n * 0.0002,
            p - b * w / 2 + n * h * 0.6,
            p + t * L / 2 - n * 0.0002,
            p + b * w / 2 + n * h * 0.6,
            p + n * h,
        ]
        s.c += [col] * 5
        s.f += [(b0 + 1, b0, b0 + 4), (b0 + 2, b0 + 1, b0 + 4), (b0 + 3, b0 + 2, b0 + 4), (b0, b0 + 3, b0 + 4)]


def walk(fld, C, D):
    r = [surf(fld, np.array(c), d) for c, d in zip(C, D)]
    return np.array([a for a, _ in r]), np.array([b for _, b in r])


def seams(fld, lea, thread, dash=True):
    """Glove seams: both edges of each finger and over its tip, thumb likewise, three darts on the back, stitched hem."""
    b = Bag()
    J = fld.J
    for f in FING + ("thumb",):
        q, tip = J[f]
        k0 = 1 if f == "thumb" else 0
        r = RAD[f]
        C = []
        D = []
        cen = []
        fr = []
        for k in range(k0, 3):
            a = q[k][0]
            e = q[k + 1][0] if k < 2 else tip - q[2][1][:, 0] * r[3] * 1.25
            for t in np.linspace(
                0.34 if k == k0 and f != "thumb" else 0.12 if k == k0 else 0.10, 0.92 if k < 2 else 1.0, 5 if k == 0 else 4
            ):
                cen.append(a + (e - a) * t)
                fr.append(q[k][1])
        lean = 38 if f != "thumb" else 20
        up = lambda R, s: -R[:, 2] * math.sin(math.radians(lean)) + s * R[:, 1] * math.cos(math.radians(lean))
        for s in (1, -1):
            C += [(c, up(R, s)) for c, R in (zip(cen, fr) if s > 0 else reversed(list(zip(cen, fr))))]
            C += [
                (cen[-1], unit(fr[-1][:, 0] * 1.0 - fr[-1][:, 2] * 0.35 + fr[-1][:, 1] * z))
                for z in ((0.9, 0, -0.9) if s > 0 else ())
            ]
        Q, N = walk(fld, [c for c, _ in C], [d for _, d in C])
        b.strip(Q, N, 0.0028, 0.0010, lea)
        if dash:
            L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
            for s in np.arange(0.003, L[-1] - 0.002, 0.0050):
                p = np.array([np.interp(s, L, Q[:, a]) for a in range(3)])
                p2 = np.array([np.interp(s + 0.001, L, Q[:, a]) for a in range(3)])
                n = unit([np.interp(s, L, N[:, a]) for a in range(3)])
                b.tick(p + n * 0.0008, n, p2 - p, 0.0027, 0.0009, 0.0005, thread * 0.72)
    for xa, ya, xb, yb in (
        (0.027, 0.0055, 0.077, 0.0150),
        (0.024, -0.0055, 0.079, -0.0050),
        (0.027, -0.0155, 0.072, -0.0235),
    ):  # darts between the knuckles
        t = np.linspace(0, 1, 9)
        C = np.stack([xa + (xb - xa) * t, ya + (yb - ya) * t, 0 * t], 1)
        Q, N = walk(fld, C, [A3(0, 0, -1)] * 9)
        b.strip(Q, N, 0.0036, 0.0014, lea)
        for i, u in enumerate(np.linspace(0.03, 0.97, 15)):
            p = np.array([np.interp(u, t, Q[:, a]) for a in range(3)])
            n = unit([np.interp(u, t, N[:, a]) for a in range(3)])
            d = unit(Q[-1] - Q[0])
            x = np.cross(n, d)
            b.tick(p + n * 0.0008, n, d * 0.75 + x * (0.66 if i % 2 else -0.66), 0.0048, 0.0011, 0.0007, thread * 0.9)
    # the seam that sets the thumb into the palm, and the one down the outer edge of the hand
    (t0, R), (t1, _), _ = J["thumb"][0]
    c = t0 + (t1 - t0) * 0.62
    Q, N = walk(
        fld, [c] * 13, [-R[:, 2] * math.cos(a) + R[:, 1] * math.sin(a) - R[:, 0] * 0.25 for a in np.linspace(-1.9, 1.5, 13)]
    )
    ok = np.linalg.norm(Q - c, axis=1) < 0.021
    Q, N = Q[ok], N[ok]
    if len(Q) > 3:
        b.strip(Q, N, 0.0028, 0.0010, lea)
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
        for s in np.arange(0.003, L[-1] - 0.002, 0.0055):
            p, p2, n = [np.array([np.interp(x, L, A[:, a]) for a in range(3)]) for x, A in ((s, Q), (s + 0.001, Q), (s, N))]
            b.tick(p + unit(n) * 0.0008, unit(n), p2 - p, 0.0034, 0.0012, 0.0006, thread)
    q, tip = J["thumb"]
    T = q[2][1]  # leather folds over the thumb's joint
    for dx, w in ((-0.0052, 50), (0, 62), (0.0050, 46)):
        a = np.radians(np.linspace(-w, w, 5))
        Q, N = walk(fld, [q[2][0] + T[:, 0] * dx] * 5, [-T[:, 2] * math.cos(x) + T[:, 1] * math.sin(x) for x in a])
        b.strip(Q, N, 0.0015, 0.0003, lea * 1.1)
    t = np.linspace(0, 1, 9)
    C = np.stack([0.004 + 0.066 * t, -0.012 - 0.016 * t, 0.004 + 0 * t], 1)
    Q, N = walk(fld, C, [A3(0, -1, 0.1)] * 9)
    b.strip(Q, N, 0.0028, 0.0010, lea)
    return b


# ================================================================== arm: shoulder, elbow, forearm
SHO = A3(0.168, 0.085, -0.250)
UP, FORE = 0.275, 0.240


def arm(H, pole, sho=SHO):
    """Two-bone arm to the wrist frame H (4x4, left-handed world). Returns bone frames {name: 4x4}, wrist bend in degrees."""
    W = H[:3, 3]
    S0 = np.array(sho, float)
    d = W - S0
    D = np.linalg.norm(d)
    far = (UP + FORE) * 0.985
    if D > far:
        S0 = S0 + d / D * (D - far)
        d = W - S0
        D = far  # the shoulder comes along
    D = max(D, 0.15)
    u = unit(d)
    ca = (UP * UP + D * D - FORE * FORE) / (2 * UP * D)
    ca = min(1, max(-1, ca))
    p = np.array(pole, float)
    p = unit(p - u * (p @ u))
    E_ = S0 + u * ca * UP + p * math.sqrt(1 - ca * ca) * UP
    a, b = unit(E_ - S0), unit(W - E_)
    h = unit(np.cross(b, a) + 1e-9 * p)
    o = {}

    def T(x, z, at):
        M = np.eye(4)
        M[:3, :3] = axes(x, z)
        M[:3, 3] = at
        return M

    o["upper"] = T(a, np.cross(a, h), S0)
    o["fore"] = T(b, np.cross(b, h), E_)
    z = o["fore"][:3, 2]
    y = np.cross(z, b)
    q = H[:3, 2]
    tw = math.atan2(q @ y, q @ z)
    half = tw / 2  # a loose sleeve follows only half of the forearm's roll
    o["twist"] = T(b, z * math.cos(half) + y * math.sin(half), E_ + b * FORE * 0.42)
    o["hand"] = H
    o["roll"] = math.degrees(tw)
    return o, math.degrees(math.acos(max(-1, min(1, b @ H[:3, 0]))))


def easy_pole(H, sho=SHO, base=(0.55, 0.2, -1)):
    """Elbow direction that bends the wrist least while the elbow stays low."""
    d = unit(H[:3, 3] - sho)
    u = np.array(base, float)
    u = unit(u - d * (u @ d))
    v = np.cross(d, u)
    best = None
    for a in np.linspace(-math.pi, math.pi, 73):
        p = u * math.cos(a) + v * math.sin(a)
        f, w = arm(H, p, sho)
        e = f["fore"][:3, 3]
        c = w + 400 * max(0, e[2] - sho[2] + 0.06) + 300 * max(0, sho[0] - 0.05 - e[0])
        if best is None or c < best[0]:
            best = (c, p, w)
    return best[1]


def hand_frames(H, ang):
    o = {}
    for f, (q, _) in fk(ang).items():
        for k, (p, R) in enumerate(q):
            M = np.eye(4)
            M[:3, :3] = R
            M[:3, 3] = p
            o[f"{f}{k+1}"] = H @ M
    return o


MIR = np.diag([-1.0, 1, 1, 1])


def bone_m(M, mirror):
    """Frame (along, side, palmar) -> Blender bone matrix (Y along)."""
    a, p, t = M[:3, 0].copy(), M[:3, 2].copy(), M[:3, 3].copy()
    if mirror:
        a[0] *= -1
        p[0] *= -1
        t[0] *= -1
    B = np.eye(4)
    B[:3, 0] = np.cross(a, p)
    B[:3, 1] = a
    B[:3, 2] = p
    B[:3, 3] = t
    return Matrix(B.tolist())


TREE = {
    "upper": "arm",
    "fore": "upper",
    "twist": "fore",
    "hand": "twist",
    **{f"{f}{k}": "hand" if k == 1 else f"{f}{k-1}" for f in ("thumb",) + FING for k in (1, 2, 3)},
}
BLEN = {
    "upper": UP,
    "fore": FORE * 0.42,
    "twist": FORE * 0.58,
    "hand": 0.085,
    **{f"{f}{k+1}": SEG[f][k] for f in SEG for k in range(3)},
}


class Arms:
    """One armature with both arms. bind[s] = bone frames the meshes were made in."""

    def __init__(s, bind):
        a = bpy.data.armatures.new("hands_rig")
        s.o = o = link(bpy.data.objects.new("hands_rig", a))
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.mode_set(mode="EDIT")
        s.bind = bind
        UPM = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))

        def eb(n, M, L, par, deform=True):
            b = a.edit_bones.new(n)
            b.head = (0, 0, 0)
            b.tail = (0, L, 0)
            b.matrix = M
            b.use_deform = deform
            if par:
                b.parent = a.edit_bones[par]

        eb("root", UPM, 0.1, None, False)
        for sd in "lr":
            eb("arm_" + sd, UPM, 0.1, "root", False)  # the game moves this one; no clip does
            for n, p in TREE.items():
                eb(f"{n}_{sd}", bone_m(bind[sd][n], sd == "r"), BLEN[n], f"{p}_{sd}")
        bpy.ops.object.mode_set(mode="OBJECT")
        s.rest = {b.name: b.matrix_local.copy() for b in a.bones}
        for b in o.pose.bones:
            b.rotation_mode = "QUATERNION"

    def attach(s, m):
        m.parent = s.o
        k = m.modifiers.new("Armature", "ARMATURE")
        k.object = s.o

    def clip(s, name, poses):
        """poses: per frame (30 a second) {'l': bone frames, 'r': bone frames}, frames given in each arm's left-handed world."""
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
        for sd in "lr":
            for n, p in TREE.items():
                b, pb = f"{n}_{sd}", f"{p}_{sd}"
                Li = (s.rest[pb].inverted() @ s.rest[b]).inverted()
                q = []
                loc = []
                prev = None
                for ps in poses:
                    M = bone_m(ps[sd][n], sd == "r")
                    Pm = s.rest[pb] if p == "arm" else bone_m(ps[sd][p], sd == "r")
                    t, k, _ = (Li @ (Pm.inverted() @ M)).decompose()
                    if prev and prev.dot(k) < 0:
                        k.negate()
                    prev = k
                    q.append(k[:])
                    loc.append(t[:])
                q = np.array(q)
                loc = np.array(loc)
                ch = [("rotation_quaternion", i, q[:, i]) for i in range(4)]
                if np.abs(loc).max() > 2e-5:
                    ch += [("location", i, loc[:, i]) for i in range(3)]
                for path, i, val in ch:
                    fc = cb.fcurves.new(f'pose.bones["{b}"].{path}', index=i)
                    fc.keyframe_points.add(nf)
                    fc.keyframe_points.foreach_set("co", np.stack([fr, val.astype(F)], 1).ravel())
                    fc.keyframe_points.foreach_set("interpolation", [1] * nf)
                    fc.update()
        act.use_frame_range = True
        act.frame_start = 0
        act.frame_end = nf - 1
        print(f"CLIP {name}: {(nf-1)/30:.3f} s")
        return act

    def set(s, name=None, frame=0):
        if name is None:
            if s.o.animation_data:
                s.o.animation_data.action = None
            for b in s.o.pose.bones:
                b.matrix_basis = Matrix.Identity(4)
        else:
            act = bpy.data.actions[name]
            s.o.animation_data.action = act
            s.o.animation_data.action_slot = act.slots[0]
            bpy.context.scene.frame_set(frame)
        bpy.context.view_layer.update()


# ================================================================== turning parts into skinned meshes
def put(o, M, mirror, N=None):
    """Moves a mesh made in hand space (or world, M=None) to its place; mirrors it for the right arm. N = vertex normals to keep."""
    me = o.data
    n = len(me.vertices)
    c = np.empty(3 * n, F)
    me.vertices.foreach_get("co", c)
    c = c.reshape(-1, 3).astype(float)
    M = np.eye(4) if M is None else M
    c = c @ M[:3, :3].T + M[:3, 3]
    if mirror:
        c[:, 0] *= -1
    me.vertices.foreach_set("co", c.astype(F).ravel())
    if mirror:
        me.flip_normals()
    me.update()
    if N is not None:
        q = N @ M[:3, :3].T
        if mirror:
            q = q * A3(-1, 1, 1)
        me.normals_split_custom_set_from_vertices([tuple(v) for v in q])
    return o


def groups(o, names, W, sd):
    for j, b in enumerate(names):
        g = None
        for i in np.nonzero(W[:, j] > 0.015)[0]:
            if g is None:
                g = o.vertex_groups.new(name=f"{b}_{sd}")
            g.add([int(i)], float(W[i, j]), "REPLACE")


def top4(W):
    k = np.argsort(-W, 1)[:, 4:]
    W = W.copy()
    np.put_along_axis(W, k, 0, 1)
    W[W < 0.02] = 0
    return W / W.sum(1, keepdims=True)


def raw(name, v, f, C, kind, smooth=True):
    o = mesh(name, v, f, "steel", smooth)
    set_tint(o, np.array(C), kind)
    return o


def outward(o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    return o


# ------------------------------------------------------------------ knitted cuff and parka sleeve, made around the arm in its bind pose
class Path:
    """Centre line of the arm from the wrist (s=0) to the shoulder, elbow rounded; frames follow the hand near the wrist."""

    def __init__(s, B):
        W, E_, S0 = B["hand"][:3, 3], B["fore"][:3, 3], B["upper"][:3, 3]
        b, a = unit(E_ - W), unit(S0 - E_)
        r = 0.055
        pts = []
        s.tw = B["twist"][:3, :3]
        s.fo = B["fore"][:3, :3]
        s.E = FORE
        for t in np.linspace(0, FORE - r, 30):
            pts.append(W + b * t)
        A, Z_ = pts[-1], E_ + a * r
        for t in np.linspace(0, 1, 14)[1:]:
            pts.append(A * (1 - t) ** 2 + E_ * 2 * t * (1 - t) + Z_ * t * t)
        for t in np.linspace(0, UP - r, 20)[1:]:
            pts.append(Z_ + a * t)
        s.P = np.array(pts)
        s.L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(s.P, axis=0), axis=1))])
        s.hinge = B["fore"][:3, 1]
        d = np.gradient(s.P, axis=0)
        d /= np.linalg.norm(d, axis=1)[:, None]
        s.D = d
        q = B["twist"][:3, 2]
        fr = []
        for i in range(len(d)):
            q = unit(q - d[i] * (q @ d[i]))
            fr.append(q)
        s.Q = np.array(fr)

    def at(s, x):
        i = lambda A: np.array([np.interp(x, s.L, A[:, k]) for k in range(3)])
        d = unit(i(s.D))
        p = i(s.Q)
        p = unit(p - d * (p @ d))
        return i(s.P), d, np.cross(d, p) * -1, p  # centre, towards shoulder, thumb side, palm side

    def w(s, x):
        """bone weights along the arm: hand, twist, fore, upper"""
        e = float(sstep(s.E - 0.045, s.E + 0.035, x))
        t = float(sstep(s.E * 0.95, s.E * 0.20, x))
        return A3(0, t * (1 - e), (1 - t) * (1 - e), e)


ABN = ["hand", "twist", "fore", "upper"]


def cuff(P, H, c1, c2, s0=0.022, s1=0.082, ribs=25):
    """Ribbed wool: every rib is a rounded cord with a deep valley between."""
    prof = [(s0, 0.96), (s0 + 0.007, 0.99), (s0 + 0.016, 1.03), (s0 + 0.026, 1.09), (s0 + 0.036, 1.17), (s1, 1.27)]
    n = ribs * 4
    v = []
    f = []
    C = []
    W = []
    for j, (x, k) in enumerate(prof):
        c, d, y, p = P.at(x)
        for i in range(n):
            a = 2 * math.pi * i / n
            h = (0, 0.72, 1, 0.72)[i % 4]
            wob = 0.0010 * math.sin(2 * a + j * 1.4) + 0.0007 * math.sin(3 * a - j * 2.2)
            rr = 0.0016 * h - 0.0009
            v.append(c + y * math.cos(a) * (0.0268 * k + wob + rr) + p * math.sin(a) * (0.0186 * k + wob + rr))
            C.append(c1 * (1 - h) * 0.55 + c2 * (h + 0.25 * (1 - h)))
            t = 1 - 0.60 * float(sstep(0.002, 0.036, x))
            t *= float(sstep(0.070, 0.030, x))
            W.append((t, 1 - t, 0, 0))
    for j in range(len(prof) - 1):
        for i in range(n):
            a, b = j * n + i, j * n + (i + 1) % n
            f.append((a, a + n, b + n, b))
    o = raw("cuff", v, f, C, "knit")
    return outward(o), np.array(W)


def sleeve(P, seed, cols, s0=0.063, n=40):
    """Parka sleeve: stitched hem, folds that crowd together near the wrist and in the crook of the elbow."""
    base, dark, worn = cols
    rg = np.random.RandomState(seed)
    Lm = P.L[-1]
    E_ = P.E
    xs = np.concatenate(
        [
            [
                s0 + 0.030,
                s0 + 0.012,
                s0 + 0.002,
                s0,
                s0 + 0.0015,
                s0 + 0.007,
                s0 + 0.0130,
                s0 + 0.0146,
                s0 + 0.0162,
                s0 + 0.022,
                s0 + 0.0275,
            ],
            np.arange(s0 + 0.032, E_ - 0.03, 0.0062),
            np.arange(E_ - 0.03, E_ + 0.06, 0.0085),
            np.linspace(E_ + 0.065, Lm - 0.004, 11),
        ]
    )
    io = 3
    folds = []
    x = s0 + 0.034
    while x < Lm - 0.03:
        near = math.exp(-(x - s0 - 0.03) / 0.05)
        el = math.exp(-(((x - E_) / 0.045) ** 2))
        step = 0.0165 + 0.014 * (1 - near) * (1 - el)
        a0 = rg.uniform(0, 2 * math.pi)
        for a_ in (a0, a0 + math.pi + rg.uniform(-0.7, 0.7)):
            folds.append(
                (
                    x + rg.uniform(-0.004, 0.004),
                    a_,
                    rg.uniform(0.9, 1.9),
                    rg.uniform(0.0030, 0.0062) * (1 + 0.35 * near + 0.3 * el),
                    step * rg.uniform(0.50, 0.75),
                    rg.uniform(-0.012, 0.012),
                )
            )
        x += step
    v = []
    f = []
    C = []
    W = []
    ht = []
    for j, x in enumerate(xs):
        c, d, y, p = P.at(x)
        q = np.clip((x - s0) / 0.17, 0, 1)
        ry = 0.0435 + 0.0115 * q**0.8 + 0.007 * float(sstep(E_ - 0.05, E_ + 0.05, x))
        rp = 0.0360 + 0.0135 * q**0.8 + 0.007 * float(sstep(E_ - 0.05, E_ + 0.05, x))
        hem = j <= 8
        for i in range(n):
            a = 2 * math.pi * i / n
            h = 0
            for fx, fa, sp, am, wd, ti in folds:
                da = (a - fa + math.pi) % (2 * math.pi) - math.pi
                if abs(da) < sp:
                    u = (x - fx - ti * math.sin(da * 1.2) - 0.006 * (1 - math.cos(da))) / wd
                    if abs(u) < 1:
                        h = max(h, am * (1 - abs(u) ** 1.7) ** 1.0 * math.cos(da / sp * math.pi / 2) ** 0.8)
            wav = 0.0011 * math.sin(2 * a + 1.1 + seed) + 0.0009 * math.sin(3 * a + x * 70)
            if j < io:
                r = -0.0042 + 0.0006 * j
            elif j == io:
                r = -0.0022
            else:
                r = 0
            if x < s0 + 0.020 and not j < io:
                h *= 0.0
            g = -0.0011 if j == 7 else 0
            v.append(c + y * math.cos(a) * (ry + r + h + wav + g) + p * math.sin(a) * (rp + r + h + wav + g))
            ht.append(h)
            col = (
                base * (1 - 0.30 * float(sstep(0.0022, 0, h)) * (0 if hem else 1))
                + (worn - base) * float(sstep(0.0032, 0.0070, h)) * 0.55
            )
            if j == 7:
                col = dark
            if j in (3, 4):
                col = base * 0.45 + worn * 0.55
            if j < io:
                col = dark * 0.55
            C.append(col)
            W.append(P.w(max(x, 0.02)))
    for j in range(len(xs) - 1):
        for i in range(n):
            a, b = j * n + i, j * n + (i + 1) % n
            f.append((a, a + n, b + n, b))
    o = raw("sleeve", v, f, C, "cloth")
    return outward(o), np.array(W), (np.array(v).reshape(len(xs), n, 3), xs)


def strap(P, grid, base, worn, dark, a0=-2.05, a1=0.25, x0=0.0205, wide=0.024, th=0.0026):
    """Cuff strap: a tab laid round the back of the wrist end with a pointed end and a press stud. Angles: 0 = thumb side, -90 deg = back of the hand."""
    G, xs = grid
    n = G.shape[1]
    m = 15
    v = []
    f = []
    C = []
    W = []
    s0 = xs[3]

    def on(a, x, lift):
        i = a / (2 * math.pi) * n % n
        i0 = int(i)
        t = i - i0
        j = int(np.searchsorted(xs[3:], x)) - 1 + 3
        j = min(max(j, 3), len(xs) - 2)
        u = (x - xs[j]) / (xs[j + 1] - xs[j])
        q = lambda jj: G[jj, i0 % n] * (1 - t) + G[jj, (i0 + 1) % n] * t
        p = q(j) * (1 - u) + q(j + 1) * u
        c, d, _, _ = P.at(x)
        o = p - c
        return p + unit(o - d * (o @ d)) * lift

    for i in range(m + 1):
        t = i / m
        a = a0 + (a1 - a0) * t
        nar = 1 if t < 0.88 else max(0.45, 1 - ((t - 0.88) / 0.12) ** 1.6 * 0.55)
        mid = s0 + x0 + wide / 2 - 0.006
        for o_, l in ((-1, 0.0002), (-0.98, th * 0.9), (-0.72, th * 1.05), (0.72, th * 1.05), (0.98, th * 0.9), (1, 0.0002)):
            v.append(on(a, mid + o_ * wide / 2 * nar, l + (0.0012 if 0.1 < t < 0.9 else 0) * abs(math.sin(t * 3.1))))
            C.append(worn * 0.4 + base * 0.6 if abs(o_) > 0.9 else base * 1.04 if abs(o_) > 0.71 else base)
            W.append(P.w(mid))
    for i in range(m):
        for k in range(5):
            a = i * 6 + k
            f.append((a, a + 1, a + 7, a + 6))
    f += [tuple(range(6)), tuple(m * 6 + k for k in reversed(range(6)))]
    o = outward(raw("strap", v, f, C, "cloth"))
    a = a0 + (a1 - a0) * 0.86
    mid = s0 + x0 + wide / 2 - 0.006
    p = on(a, mid, th)
    c, d, _, _ = P.at(mid)
    nn = unit(p - c - d * ((p - c) @ d))
    return o, np.array(W), (p, nn, P.w(mid))


def stud(p, n):
    z = V(n)
    q = z.to_track_quat("Z", "Y")
    o = lathe(
        "stud", [(0.0060, 0), (0.0060, 0.0008), (0.0046, 0.0016), (0.0040, 0.0013), (0, 0.0015)], 14, "steel", tuple(p), (0, 0, 0)
    )
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = q
    return join([o], "stud")


def glove_hem(fld, back, col, thread):
    """Rolled leather edge round the wrist opening."""
    b = Bag()
    c0 = np.array(back) * 0.0290
    e1 = unit(np.cross(back, A3(0, 0, 1)))
    e2 = np.cross(back, e1)
    n = 30
    Q = []
    N = []
    for i in range(n + 1):
        a = 2 * math.pi * i / n
        d = e1 * math.cos(a) + e2 * math.sin(a)
        p, _ = surf(fld, c0, d, 0.045)
        Q.append(p)
        N.append(d)
    b.strip(Q, N, 0.0042, 0.0013, col, 0.0010)
    c0 = np.array(back) * 0.0225
    Q2 = []
    for i in range(0, 45):
        a = 2 * math.pi * i / 45
        d = e1 * math.cos(a) + e2 * math.sin(a)
        p, nn = surf(fld, c0, d, 0.045)
        b.tick(p, nn, np.cross(back, d), 0.0036, 0.0010, 0.0005, thread)
    return b


# ================================================================== pictures: seen exactly as the game's eye sees it
def stage(light="night"):
    sc = bpy.context.scene
    w = sc.world or bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.16, 0.24, 0.38, 1)
    bg.inputs[1].default_value = 0.55

    def sun(e, col, rot):
        l = bpy.data.lights.new("s", "SUN")
        l.energy = e
        l.color = col
        l.angle = 0.08
        o = link(bpy.data.objects.new("s", l))
        o.rotation_euler = [math.radians(v) for v in rot]

    sun(2.6, (0.80, 0.88, 1), (42, 0, -150))
    sun(0.8, (1, 0.80, 0.62), (62, 0, 60))
    cam = bpy.data.cameras.new("c")
    co = link(bpy.data.objects.new("c", cam))
    sc.camera = co
    cam.clip_end = 3000
    cam.clip_start = 0.02
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.eevee.taa_render_samples = 12
    sc.view_settings.view_transform = "AgX"
    return cam, co


def snap(cam, co, path, pos, tgt, vfov=None, lens=50, size=(960, 540), pitch=None):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = size
    if vfov:
        cam.sensor_fit = "VERTICAL"
        cam.lens = cam.sensor_height / 2 / math.tan(math.radians(vfov / 2))
    else:
        cam.sensor_fit = "AUTO"
        cam.lens = lens
    co.location = pos
    co.rotation_euler = (V(tgt) - V(pos)).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
