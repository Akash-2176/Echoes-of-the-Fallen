"""Helpers for the monsters of Areas 3 to 5, on top of art/characters/_kit.py (that file is shared and stays as it is)."""

import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "characters"))
from _kit import *
from mathutils.bvhtree import BVHTree

S1 = lambda t, k=1, ph=0: math.sin(2 * math.pi * (k * t + ph))
C1 = lambda t, k=1, ph=0: math.cos(2 * math.pi * (k * t + ph))


def start():
    reset()
    bpy.context.scene.render.fps = 30
    bpy.context.scene.render.fps_base = 1


def lean(v):
    """Rotation that lets something hanging down swing towards the flat direction v; |v| = degrees."""
    v = V((v[0], v[1], 0))
    a = v.length
    return Matrix.Rotation(math.radians(a), 3, V((v.y, -v.x, 0)) / a) if a > 1e-6 else Matrix.Identity(3)


def outward(o, centre=None):
    """Faces look away from the middle."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    c = V(centre) if centre is not None else sum((v.co for v in bm.verts), V((0, 0, 0))) / len(bm.verts)
    if sum((f.calc_center_median() - c).dot(f.normal) * f.calc_area() for f in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    return o


def points(o):
    P = np.empty(3 * len(o.data.vertices), F)
    o.data.vertices.foreach_get("co", P)
    return P.reshape(-1, 3).astype(float)


def normals_of(o):
    P = np.empty(3 * len(o.data.vertices), F)
    o.data.vertices.foreach_get("normal", P)
    return P.reshape(-1, 3).astype(float)


def tree(o):
    return BVHTree.FromPolygons([tuple(v.co) for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])


def groups(o, W, top=4):
    """W: {bone: weight per vertex}; at most four are kept, they sum to 1."""
    names = list(W)
    A = np.stack([np.clip(np.broadcast_to(W[b], (len(o.data.vertices),)), 0, None) for b in names], 1).astype(float)
    k = min(top, len(names))
    ix = np.argsort(-A, 1)[:, :k]
    B = np.zeros_like(A)
    np.put_along_axis(B, ix, np.take_along_axis(A, ix, 1), 1)
    B[B < 0.015] = 0
    B /= np.maximum(B.sum(1, keepdims=True), 1e-9)
    for j, b in enumerate(names):
        i = np.nonzero(B[:, j])[0]
        if len(i):
            g = o.vertex_groups.get(b) or o.vertex_groups.new(name=b)
            [g.add([int(q)], float(B[q, j]), "REPLACE") for q in i]


def chain(z, joints):
    """Shares of a hanging chain at height z. joints: heights from the top; returns one array per bone (len(joints)-1), soft over the joints."""
    out = []
    n = len(joints) - 1
    mid = [(joints[i] + joints[i + 1]) / 2 for i in range(n)]
    for i in range(n):
        out.append(np.interp(-z, [-m for m in mid], [1.0 if j == i else 0.0 for j in range(n)]))
    return out


class Strands:
    """Hair, threads, strips: tapered flat tubes. t = 0..1 along each, id = which."""

    def __init__(s):
        s.v = []
        s.f = []
        s.t = []
        s.id = []
        s.n = 0

    def add(s, path, w, flat=0.35, sides=4, tip=0.05, root=1.0, side=None, belly=0):
        P = [V(p) for p in path]
        q0 = len(s.v)
        K_ = len(P)
        for j, c in enumerate(P):
            d = (P[min(j + 1, K_ - 1)] - P[max(j - 1, 0)]).normalized()
            a = V(side) if side is not None else d.orthogonal()
            a = a - d * a.dot(d)
            a = a.normalized() if a.length > 1e-5 else d.orthogonal().normalized()
            b = d.cross(a)
            t = j / (K_ - 1)
            r = w * ((root + (1 - root) * min(1, t * 4)) * (1 - t**2.2) + tip * t**2.2 + belly * math.sin(math.pi * t))
            for i in range(sides):
                g = 2 * math.pi * i / sides
                s.v.append(tuple(c + a * r * math.cos(g) + b * r * flat * math.sin(g)))
                s.t.append(t)
                s.id.append(s.n)
        n = sides
        s.f += [
            (q0 + j * n + i, q0 + j * n + (i + 1) % n, q0 + (j + 1) * n + (i + 1) % n, q0 + (j + 1) * n + i)
            for j in range(K_ - 1)
            for i in range(n)
        ] + [tuple(range(q0, q0 + n))[::-1], tuple(range(q0 + (K_ - 1) * n, q0 + K_ * n))]
        s.n += 1
        return s.n - 1

    def mesh(s, name):
        o = mesh(name, s.v, s.f, "walker", True)
        s.t = np.array(s.t)
        s.id = np.array(s.id)
        return o


def fingers(p, s, c=14, sp=0, th=None, c2=1.3, c3=0.8, wave=None):
    """Curl of all fingers of one hand; wave(i) adds to single fingers."""
    for i, x in enumerate(FING):
        q = c + (wave(i) if wave else 0)
        hrot(p, s, x + "1", q, sp * (1.5 - i))
        hrot(p, s, x + "2", q * c2)
        hrot(p, s, x + "3", q * c3)
    q = c * 0.5 if th is None else th
    hrot(p, s, "thumb1", q * 0.5, sp)
    hrot(p, s, "thumb2", q)
    hrot(p, s, "thumb3", q)


def tintx(o, C, tex="concrete", kind="cloth"):
    """Colour per vertex on a chosen photo texture (a word that common.surface() knows: concrete, paper, paint, rust ...)."""
    if isinstance(o, Skin):
        C = np.clip(C(o.P, o.N) if callable(C) else C, 0, 1)[o.idx] if callable(C) else C
        o = o.o
    elif callable(C):
        C = C(points(o), normals_of(o))
    a = o.data.color_attributes.get("tint")
    if a:
        o.data.color_attributes.remove(a)
    me = o.data
    me.materials.clear()
    me.materials.append(mat(f"tint_{tex}_{kind}", "FFFFFF", kind))
    a = me.color_attributes.new("tint", "FLOAT_COLOR", "POINT")
    a.data.foreach_set("color", np.concatenate([np.clip(C, 0, 1), np.ones((len(C), 1))], 1).astype(F).ravel())
    return o


def rough(x, y, z, s=1.0, seed=0.0):
    """Clumpy noise, about -1..1, lumps of about 4 cm / s."""
    a = np.sin((x * 1.0 + 0.37 * z) * 61 * s + seed) + np.sin((y + 0.41 * x) * 67 * s + 1.7 * seed + 2 * np.sin(z * 23 * s))
    b = np.sin((z * 1.0 - 0.33 * y) * 59 * s + 2.1 * seed + 1.6 * np.sin(x * 31 * s))
    c = np.sin((x - y + 0.5 * z) * 131 * s + seed) * np.sin((z + x) * 117 * s - y * 90 * s)
    return (a * b * 0.5 + 0.6 * c) * 0.75


def bone_weights(o):
    n = [g.name for g in o.vertex_groups]
    return [{n[g.group]: g.weight for g in v.groups} for v in o.data.vertices]


class Cracks:
    """Black cracks: thin ribbons laid on finished meshes, bound like the skin under them."""

    def __init__(s, objs, seed=1):
        s.t = [(o, tree(o), bone_weights(o), points(o)) for o in objs]
        s.v, s.f, s.w = [], [], []
        s.r = np.random.RandomState(seed)
        s.n = 0

    def near(s, p):
        b = None
        for o, T, W, P in s.t:
            l, n, i, d = T.find_nearest(V(p))
            if l is not None and (b is None or d < b[3]):
                b = (l, n, (o, W, P, i), d)
        return b

    def add(s, p, d, L, w=0.0016, step=0.011, wild=0.55, fork=0.25, off=0.0011, keep=None):
        """From p along d over a length L; keep(q) False ends it."""
        q = V(p)
        d = V(d)
        k = max(3, int(L / step))
        pts = []
        for i in range(k + 1):
            l, n, ref, dd = s.near(q)
            if dd > 0.03 or (keep and not keep(l)) or (pts and ref[0] is not pts[0][2][0]):
                break
            pts.append((l + n * off, n.copy(), ref))
            d = d - n * d.dot(n)
            d = d.normalized() if d.length > 1e-5 else n.orthogonal()
            d = Matrix.Rotation(s.r.normal(0, wild), 3, n) @ d
            q = l + d * step * s.r.uniform(0.7, 1.3)
            if i > 2 and s.r.rand() < fork * step / 0.03 and L > 0.05:
                s.add(
                    l,
                    Matrix.Rotation(s.r.choice((-1, 1)) * s.r.uniform(0.6, 1.1), 3, n) @ d,
                    (L - i * step) * 0.55,
                    w * 0.7,
                    step,
                    wild,
                    0,
                    off,
                    keep,
                )
        if len(pts) < 3:
            return s
        s.n += 1
        q0 = len(s.v)
        m = len(pts)
        for i, (c, n, ref) in enumerate(pts):
            t = (pts[min(i + 1, m - 1)][0] - pts[max(i - 1, 0)][0]).normalized()
            a = n.cross(t)
            u = i / (m - 1)
            h = w * (1 - u**1.5) * (min(1, 0.25 + u * 5)) * s.r.uniform(0.6, 1.3) + 0.00015
            o, W, P, pi = ref
            vi = o.data.polygons[pi].vertices
            dist = [1 / ((np.linalg.norm(P[j] - np.array(c)) + 1e-4)) for j in vi]
            ww = {}
            for j, e in zip(vi, dist):
                for b, x in W[j].items():
                    ww[b] = ww.get(b, 0) + x * e / sum(dist)
            for g in (-1, 1):
                s.v.append(tuple(c + a * h * g))
                s.w.append(ww)
        s.f += [(q0 + 2 * i, q0 + 2 * i + 2, q0 + 2 * i + 3, q0 + 2 * i + 1) for i in range(m - 1)]
        return s

    def scatter(s, k, L=(0.06, 0.22), w=(0.0010, 0.0024), ok=None, along=None, **kw):
        for _ in range(k):
            for _ in range(40):
                o, T, W, P = s.t[s.r.randint(len(s.t))] if len(s.t) < 3 else s.t[0]
                p = P[s.r.randint(len(P))]
                if ok is None or ok(p):
                    break
            s.add(p, s.r.normal(0, 1, 3) if along is None else along(p), s.r.uniform(*L), s.r.uniform(*w), **kw)
        return s

    def mesh(s, name, colour="17140F"):
        o = mesh(name, s.v, s.f, "walker", False)
        for i, p in enumerate(o.data.polygons):
            l, n, _, _ = s.near(p.center)
            if p.normal.dot(n) < 0:
                p.flip()
        o.data.update()
        W = {}
        for i, w in enumerate(s.w):
            for b, x in w.items():
                W.setdefault(b, np.zeros(len(s.v)))[i] = x
        groups(o, W)
        tintx(o, np.repeat(lin(colour)[None], len(s.v), 0), "glass", "matte")
        print(f"CRACKS {name}: {s.n}, {tris(o)} triangles")
        return o


def shards(o, cell, names, thick=0.006, dark="14110E", gap=0.0):
    """Breaks a mesh into plates. cell(centres) -> index into names per face; every plate gets a thickness and one bone. Returns the objects."""
    if "custom_normal" in o.data.attributes:
        o.data.attributes.remove(o.data.attributes["custom_normal"])
    C = np.empty(3 * len(o.data.polygons), F)
    o.data.polygons.foreach_get("center", C)
    I = np.asarray(cell(C.reshape(-1, 3)))
    out = []
    for k, b in enumerate(names):
        if not (I == k).any():
            continue
        q = link(o.copy())
        q.data = o.data.copy()
        q.name = "plate_" + b
        q.vertex_groups.clear()
        bm = bmesh.new()
        bm.from_mesh(q.data)
        bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if I[f.index] != k], context="FACES")
        bm.to_mesh(q.data)
        bm.free()
        n0 = len(q.data.vertices)
        t_ = thick.get(b, thick[""]) if isinstance(thick, dict) else thick
        if t_:
            m = q.modifiers.new("s", "SOLIDIFY")
            m.thickness = t_
            m.offset = -1
            m.use_quality_normals = True
            apply(q)
        a = q.data.color_attributes.get("tint")
        if a:
            for i in range(n0, len(q.data.vertices)):
                a.data[i].color = (*lin(dark), 1)
        g = q.vertex_groups.new(name=b)
        g.add(list(range(len(q.data.vertices))), 1.0, "REPLACE")
        out.append(q)
    bpy.data.objects.remove(o, do_unlink=True)
    return out


def single(r, name):
    """All meshes on the skeleton become one, so that the game draws one piece per material instead of thirty."""
    L = [o for o in bpy.data.objects if o.type == "MESH" and o.parent == r.o]
    bpy.ops.object.select_all(action="DESELECT")
    for o in L:
        o.select_set(True)
    bpy.context.view_layer.objects.active = L[0]
    n = sum(tris(o) for o in L)
    bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = name + "_mesh"
    print("SINGLE", len(L), "meshes,", n, "->", tris(o))
    return o
