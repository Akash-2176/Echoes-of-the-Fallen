"""Extra helpers for the buildings group (on top of art/common.py). Not a model."""

import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import common
from common import *
from mathutils import noise
import random

_lights = []
_pose = []
_r0 = common.render


def _render(name, objs, views, look, dist, shots):
    """Standard views first; then the optional pose (doors open) and preview lights for the extra shots."""
    keep = set(bpy.data.objects)
    _r0(name, objs, views, look, dist, ())
    for o in list(bpy.data.objects):
        if o not in keep:
            bpy.data.objects.remove(o, do_unlink=True)
    for f in _pose:
        f()
    for at, e, c in _lights:
        l = bpy.data.lights.new("pv", "POINT")
        l.energy = e
        l.color = c
        l.shadow_soft_size = 0.08
        o = link(bpy.data.objects.new("pv", l))
        o.location = at
    if shots:
        _r0(name, objs, (), look, dist, shots)


common.render = _render


def preview_light(at, energy=60, color=(1, 0.62, 0.32)):
    _lights.append((at, energy, color))


def preview_pose(f):
    _pose.append(f)


def start(ao_dist=1.6, seed=7):
    """reset + a shorter ambient-occlusion reach so rooms are not uniformly black."""
    reset()
    random.seed(seed)
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.light_settings.distance = ao_dist


def nz(x, y=0.0, z=0.0, s=1.0):
    return noise.noise(Vector((x * s + 3.1, y * s + 7.7, z * s + 1.3)))


class G:
    """Collects raw geometry per (material, smooth) and turns it into one object."""

    def __init__(s):
        s.d = {}

    def add(s, vs, fs, m, smooth=False):
        V, F = s.d.setdefault((m, smooth), ([], []))
        n = len(V)
        V += [tuple(v) for v in vs]
        F += [tuple(i + n for i in f) for f in fs]

    def quad(s, a, b, c, d, m):
        s.add([a, b, c, d], [(0, 1, 2, 3)], m)

    def pipe(s, pts, r, m="steel", n=6, cap=True, closed=False, r2=None, smooth=True):
        P = [Vector(p) for p in pts]
        k = len(P)
        V = []
        F = []
        up = None
        for i, p in enumerate(P):
            a = P[i - 1] if (i or closed) else None
            b = P[(i + 1) % k] if (i < k - 1 or closed) else None
            t1 = (p - a).normalized() if a is not None else None
            t2 = (b - p).normalized() if b is not None else None
            t = ((t1 or t2) + (t2 or t1)).normalized()
            if up is None:
                h = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((0, 1, 0))
                u = t.cross(h).normalized()
            else:
                u = (up - t * up.dot(t)).normalized()
            up = u
            w = t.cross(u)
            q = 1 / max(0.35, t.dot(t2 or t1))
            rr = r if r2 is None else r + (r2 - r) * i / max(1, k - 1)
            # mitre: stretch across the bend
            side = None
            if t1 and t2 and (t2 - t1).length > 1e-4:
                side = (t2 - t1).normalized()
            for j in range(n):
                A = 2 * math.pi * (j + 0.5) / n
                o = (u * math.cos(A) + w * math.sin(A)) * rr
                if side is not None:
                    o += side * o.dot(side) * (q - 1)
                V.append(p + o)
        for i in range(k if closed else k - 1):
            for j in range(n):
                a = i * n + j
                b = i * n + (j + 1) % n
                c = ((i + 1) % k) * n
                F.append((a, b, c + (j + 1) % n, c + j))
        if cap and not closed:
            F.append(tuple(range(n))[::-1])
            F.append(tuple((k - 1) * n + j for j in range(n)))
        s.add(V, F, m, smooth)

    def wire(s, a, b, r=0.004, m="steel"):
        s.pipe([a, b], r, m, 3, cap=False, smooth=False)

    def strip(s, rows, m, smooth=False, close=False):
        """rows: list of equally long point rows -> skin."""
        n = len(rows[0])
        V = [p for r in rows for p in r]
        F = []
        for i in range(len(rows) - 1):
            for j in range(n if close else n - 1):
                k = (j + 1) % n
                F.append((i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j))
        s.add(V, F, m, smooth)

    def lathe(s, prof, at=(0, 0, 0), m="steel", n=12, axis="Z", cap=(False, False), smooth=True, wave=None):
        """prof: [(r,h),...] turned round an axis through `at`."""
        rows = []
        for k, (r, h) in enumerate(prof):
            row = []
            for j in range(n):
                A = 2 * math.pi * j / n
                dz = wave(j, k) if wave else 0
                x, y, z = r * math.cos(A), r * math.sin(A), h + dz
                if axis == "X":
                    x, y, z = z, x, y
                if axis == "Y":
                    x, y, z = y, z, x
                row.append((at[0] + x, at[1] + y, at[2] + z))
            rows.append(row)
        s.strip(rows, m, smooth, True)
        if cap[0]:
            s.add(rows[0], [tuple(range(n))[::-1]], m)
        if cap[1]:
            s.add(rows[-1], [tuple(range(n))], m)

    def box(s, size, at=(0, 0, 0), m="wood", rot=(0, 0, 0), b=0, cut=0, skip=""):
        """Box; b = chamfer, cut = max edge length, skip = faces to leave out, from '-x+x-y+y-z+z'."""
        R = Euler(rot).to_matrix()
        at = Vector(at)
        H = [max(x / 2, 1e-4) for x in size]

        def lines(k):
            h = H[k]
            e = min(b, h * 0.49)
            a = [-h, h] if not e else [-h + e, h - e]
            if cut and a[1] - a[0] > cut * 1.2:
                n = math.ceil((a[1] - a[0]) / cut)
                a = [a[0] + (a[1] - a[0]) * i / n for i in range(n + 1)]
            return ([-h] if e else []) + a + ([h] if e else [])

        L = [lines(k) for k in range(3)]
        V = []
        ix = {}
        F = []

        def vid(p):
            q = list(p)
            if b:  # pull chamfer: a vertex may touch the outside on one axis only
                out = [k for k in range(3) if abs(abs(p[k]) - H[k]) < 1e-7]
                if len(out) > 1:
                    raise ValueError
            key = tuple(round(c, 6) for c in q)
            if key not in ix:
                ix[key] = len(V)
                V.append(at + R @ Vector(q))
            return ix[key]

        for k in range(3):
            u, v = (k + 1) % 3, (k + 2) % 3
            lu = L[u][1:-1] if b else L[u]
            lv = L[v][1:-1] if b else L[v]
            for sg in (-1, 1):
                if "-+"[sg > 0] + "xyz"[k] in skip:
                    continue
                for i in range(len(lu) - 1):
                    for j in range(len(lv) - 1):
                        c = []
                        for a, bb in ((lu[i], lv[j]), (lu[i + 1], lv[j]), (lu[i + 1], lv[j + 1]), (lu[i], lv[j + 1])):
                            p = [0, 0, 0]
                            p[k] = sg * H[k]
                            p[u] = a
                            p[v] = bb
                            c.append(vid(p))
                        F.append(tuple(c if sg > 0 else c[::-1]))
        if b:
            I = [l[1:-1] for l in L]
            for k in range(3):  # 12 edges, along axis k
                u, v = (k + 1) % 3, (k + 2) % 3
                for su in (-1, 1):
                    for sv in (-1, 1):
                        if "-+"[su > 0] + "xyz"[u] in skip or "-+"[sv > 0] + "xyz"[v] in skip:
                            continue
                        iu = I[u][-1 if su > 0 else 0]
                        iv = I[v][-1 if sv > 0 else 0]
                        for i in range(len(I[k]) - 1):

                            def P(t, ou):
                                p = [0, 0, 0]
                                p[k] = t
                                p[u] = su * H[u] if ou else iu
                                p[v] = iv if ou else sv * H[v]
                                return vid(p)

                            f = (P(I[k][i], 1), P(I[k][i + 1], 1), P(I[k][i + 1], 0), P(I[k][i], 0))
                            F.append(f if su * sv < 0 else f[::-1])
            for sx in (-1, 1):
                for sy in (-1, 1):
                    for sz in (-1, 1):
                        if any("-+"[q > 0] + a in skip for q, a in zip((sx, sy, sz), "xyz")):
                            continue
                        i = [I[k][-1 if q > 0 else 0] for k, q in enumerate((sx, sy, sz))]
                        f = (vid((sx * H[0], i[1], i[2])), vid((i[0], sy * H[1], i[2])), vid((i[0], i[1], sz * H[2])))
                        F.append(f if sx * sy * sz > 0 else f[::-1])
        s.add(V, F, m)

    def plate(s, us, vs, solid, place, t, mf, mb, me):
        """Wall with holes. us/vs breakpoints, solid(uc,vc)->bool, place(u,v,w)->xyz, w runs 0 (front) .. t (back).
        mf/mb material or function(uc,vc)."""
        nu, nv = len(us) - 1, len(vs) - 1
        S = [[solid((us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2) for j in range(nv)] for i in range(nu)]
        g = lambda m, i, j: m((us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2) if callable(m) else m
        acc = {}

        def put(m, ps):
            V, F, ix = acc.setdefault(m, ([], [], {}))
            f = []
            for p in ps:
                k = tuple(round(c, 5) for c in p)
                if k not in ix:
                    ix[k] = len(V)
                    V.append(place(*p))
                f.append(ix[k])
            F.append(tuple(f))

        for i in range(nu):
            for j in range(nv):
                if not S[i][j]:
                    continue
                a, b, c, d = us[i], us[i + 1], vs[j], vs[j + 1]
                if mf:
                    put(g(mf, i, j), [(a, c, 0), (b, c, 0), (b, d, 0), (a, d, 0)])
                if mb:
                    put(g(mb, i, j), [(b, c, t), (a, c, t), (a, d, t), (b, d, t)])
                if me:
                    if i == 0 or not S[i - 1][j]:
                        put(me, [(a, c, t), (a, c, 0), (a, d, 0), (a, d, t)])
                    if i == nu - 1 or not S[i + 1][j]:
                        put(me, [(b, c, 0), (b, c, t), (b, d, t), (b, d, 0)])
                    if j == 0 or not S[i][j - 1]:
                        put(me, [(a, c, t), (b, c, t), (b, c, 0), (a, c, 0)])
                    if j == nv - 1 or not S[i][j + 1]:
                        put(me, [(a, d, 0), (b, d, 0), (b, d, t), (a, d, t)])
        for m, (V, F, _) in acc.items():
            s.add(V, F, m)

    def snow(s, sx, sy, t, at, rot=(0, 0, 0), over=0.04, step=0.6, amp=0.12, sd=0.0, low=False, m="snow", drop=0.03):
        """Soft snow slab on a rectangle sx x sy, resting on `at` (centre of the surface)."""
        R = Euler(rot).to_matrix()
        at = Vector(at)
        e = min(t, sx * 0.45, sy * 0.45)
        prof = (
            [(-over * 0.4, -drop / t), (-over, 0.4), (e * 0.35, 1.0)]
            if low
            else [(-over * 0.4, -drop / t), (-over * 1.1, 0.3), (-over * 0.3, 0.72), (e * 0.55, 0.97)]
        )

        def ax(L):
            n = max(1, round((L - 2 * prof[-1][0]) / step))
            a = -L / 2 + prof[-1][0]
            b = -a
            mid = [(a + (b - a) * i / n, 1.03) for i in range(1, n)]
            return [(-L / 2 + d, l) for d, l in prof] + mid + [(L / 2 - d, l) for d, l in prof[::-1]]

        X, Y = ax(sx), ax(sy)
        r = min(e * 1.1, 0.3 * min(sx, sy))
        V = []
        for x, lx in X:
            for y, ly in Y:
                l = min(lx, ly)
                cx, cy = sx / 2 - r, sy / 2 - r
                a, b = abs(x) - cx, abs(y) - cy
                px, py = x, y
                if a > 0 and b > 0:
                    k = max(a, b) / math.hypot(a, b)
                    k = 1 - (1 - k) * 0.8
                    px = math.copysign(cx + a * k, x)
                    py = math.copysign(cy + b * k, y)
                z = l * t
                if l > 0.3:
                    z += t * amp * 2 * nz(px * 1.3 + sd, py * 1.3 - sd) * (1 if l > 0.9 else 0.5)
                if l < 0.5:
                    px += over * 0.5 * nz(py * 2 + sd, 9)
                    py += over * 0.5 * nz(px * 2 - sd, 4)
                V.append(at + R @ Vector((px, py, z)))
        n = len(Y)
        F = [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(len(X) - 1) for j in range(n - 1)]
        # n-gon underneath
        k = len(X)
        F.append(
            tuple(
                [j for j in range(n)]
                + [i * n + n - 1 for i in range(1, k)]
                + [(k - 1) * n + j for j in range(n - 2, -1, -1)]
                + [i * n for i in range(k - 2, 0, -1)]
            )
        )
        s.add(V, F, m, True)

    def ridge(s, a, b, w, h, n=6, sd=0.0, m="snow", ends=True, amp=0.3, arc=5, sink=0.01):
        """Snow lying along a rail from a to b."""
        a, b = Vector(a), Vector(b)
        d = b - a
        u = d.normalized()
        sd_ = Vector((0, 0, 1)).cross(u).normalized()
        rows = []
        for i in range(n + 1):
            f = i / n
            k = 1 + amp * 2 * nz(f * d.length * 2 + sd, sd)
            if ends and i in (0, n):
                k *= 0.35
            row = []
            for j in range(arc):
                A = math.pi * j / (arc - 1)
                row.append(
                    a
                    + d * f
                    + sd_ * math.cos(A) * w / 2 * (1.12 if 0 < j < arc - 1 else 1) * (0.6 + 0.4 * min(1, k))
                    + Vector((0, 0, math.sin(A) ** 0.8 * h * k - sink))
                )
            rows.append(row)
        s.strip(rows, m, True)
        for r, f in ((rows[0], 1), (rows[-1], 0)):
            s.add(r, [tuple(range(arc))[:: (-1 if f else 1)]], m, True)

    def drift(s, a, b, w, h, n=8, sd=0.0, m="snow", amp=0.22, taper=True, arc=5, side=0):
        """Low mound of snow on the ground from a to b. side=1/-1: one-sided, leaning on a wall."""
        a, b = Vector(a), Vector(b)
        d = b - a
        u = d.normalized()
        q = Vector((0, 0, 1)).cross(u)
        rows = []
        for i in range(n + 1):
            f = i / n
            k = 1 + amp * 2 * nz(f * d.length * 0.9 + sd, sd * 1.7)
            if taper:
                k *= 0.06 + 0.94 * math.sin(math.pi * f) ** 0.6
            row = []
            for j in range(arc):
                t = j / (arc - 1)
                if side:
                    x = t
                    z = 1 - 3 * t * t + 2 * t**3
                    row.append(a + d * f + q * side * (x * w * k) + Vector((0, 0, h * k * z - 0.01)))
                else:
                    x = 2 * t - 1
                    row.append(
                        a
                        + d * f
                        + q * (x * w / 2 * (0.7 + 0.3 * k))
                        + Vector((0, 0, h * k * (math.cos(x * math.pi) * 0.5 + 0.5) - 0.01))
                    )
            rows.append(row if side < 0 else row[::-1])
        s.strip(rows, m, True)

    def text(
        s,
        body,
        size,
        at,
        m="paint_cream",
        rot=(math.pi / 2, 0, 0),
        depth=0.008,
        bold=0.0,
        spacing=1.0,
        res=1,
        align="CENTER",
        back=False,
    ):
        cu = bpy.data.curves.new("t", "FONT")
        cu.body = body
        cu.size = size
        cu.extrude = depth
        cu.align_x = align
        cu.align_y = "CENTER"
        cu.resolution_u = res
        cu.offset = bold * size
        cu.space_character = spacing
        cu.fill_mode = "BOTH" if back else "FRONT"
        o = link(bpy.data.objects.new("t", cu))
        cu.materials.append(mat(m))
        o.location = at
        o.rotation_euler = rot
        o = to_mesh(o)
        me = o.data
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bm.to_mesh(me)
        bm.free()
        s.add([o.matrix_world @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons], m)
        w = o.dimensions.x
        bpy.data.objects.remove(o, do_unlink=True)
        return w

    def obj(s, name, origin=None):
        os_ = []
        for i, ((m, sm), (V, F)) in enumerate(s.d.items()):
            o = mesh(f"{name}__{i}", V, F, m, sm)
            if sm:
                o.data.set_sharp_from_angle(angle=math.radians(40))
            os_.append(o)
        return join(os_, name, origin)

    def tris(s):
        return sum(len(f) - 2 for V, F in s.d.values() for f in F)

    def count(s):
        for (m, sm), (V, F) in s.d.items():
            print("   ", m, sm, sum(len(f) - 2 for f in F))


def spans(a, b, cut, *extra):
    """Breakpoints a..b including `extra`, no gap wider than cut."""
    p = sorted({round(x, 5) for x in (a, b, *extra) if a - 1e-6 <= x <= b + 1e-6})
    r = [p[0]]
    for x in p[1:]:
        n = max(1, math.ceil((x - r[-1]) / cut - 1e-6))
        s0 = r[-1]
        r += [s0 + (x - s0) * i / n for i in range(1, n + 1)]
    return r


def chainlink(g, x0, x1, z0, z1, y=0.0, sp=0.15, r=0.0045, m="steel"):
    """Diamond mesh as thin three-sided wires; periodic in x with period sp."""
    H = z1 - z0
    for d in (1, -1):
        k0 = math.floor((x0 - H) / sp) - 1
        k1 = math.ceil((x1 + H) / sp) + 1
        for k in range(k0, k1 + 1):
            c = k * sp  # x at z0
            pts = []  # clip x=c+d*t, z=z0+t to the rectangle
            lo, hi = 0, H
            a, b = (x0 - c) * d, (x1 - c) * d
            lo = max(lo, min(a, b))
            hi = min(hi, max(a, b))
            if hi - lo > 0.02:
                g.wire((c + d * lo, y + d * r * 0.7, z0 + lo), (c + d * hi, y + d * r * 0.7, z0 + hi), r, m)


def barbed(g, a, b, sp=0.15, r=0.0035, m="steel", off=0.0):
    """Barbed strand from a to b."""
    a, b = Vector(a), Vector(b)
    g.wire(a, b, r, m)
    L = (b - a).length
    n = int(round(L / sp))
    u = (b - a) / L
    for i in range(n):
        p = a + u * ((i + 0.5) * L / n)
        for s in (1, -1):
            v = Vector((0, 0.55 * s, 0.8)).normalized() * 0.032
            w = u * 0.006
            g.add([p - v - w * 0 + u * 0.012 * s, p - w, p + v - u * 0.012 * s, p + w], [(0, 1, 2, 3)], m)


# ---- block capitals built from strokes (clean geometry, few triangles) ----
def _band(pts, t, closed=False):
    P = [Vector((*p, 0)) for p in pts]
    k = len(P)
    A = []
    B = []
    for i, p in enumerate(P):
        a = (p - P[i - 1]).normalized() if (i or closed) else None
        b = (P[(i + 1) % k] - p).normalized() if (i < k - 1 or closed) else None
        d = ((a or b) + (b or a)).normalized()
        n = Vector((-d.y, d.x, 0))
        q = 1 / max(0.3, d.dot(b or a))
        A.append(p + n * t / 2 * q)
        B.append(p - n * t / 2 * q)
    return [[tuple(v)[:2] for v in (B[i], B[(i + 1) % k], A[(i + 1) % k], A[i])] for i in range(k if closed else k - 1)]


def _r(a, b, c, d):
    return [(a, b), (c, b), (c, d), (a, d)]


_mx = lambda ps, w: [[(w - x, y) for x, y in p][::-1] for p in ps]
_AL = [[(0, 0), (0.21, 0), (0.43, 0.74), (0.43, 1), (0.31, 1)]]
_ML = [_r(0, 0, 0.2, 1), [(0.2, 0.62), (0.5, 0.14), (0.5, 0.50), (0.2, 1)]]
GLYPH = {
    "A": (0.86, _AL + _mx(_AL, 0.86) + [[(0.27, 0.2), (0.59, 0.2), (0.545, 0.36), (0.315, 0.36)]]),
    "S": (
        0.78,
        _band(
            [
                (0.68, 0.70),
                (0.68, 0.79),
                (0.57, 0.90),
                (0.21, 0.90),
                (0.10, 0.79),
                (0.10, 0.61),
                (0.21, 0.50),
                (0.57, 0.50),
                (0.68, 0.39),
                (0.68, 0.21),
                (0.57, 0.10),
                (0.21, 0.10),
                (0.10, 0.21),
                (0.10, 0.30),
            ],
            0.2,
        ),
    ),
    "H": (0.82, [_r(0, 0, 0.2, 1), _r(0.62, 0, 0.82, 1), _r(0.2, 0.41, 0.62, 0.59)]),
    "M": (1.0, _ML + _mx(_ML, 1.0)),
    "O": (
        0.88,
        _band(
            [(0.10, 0.28), (0.28, 0.10), (0.60, 0.10), (0.78, 0.28), (0.78, 0.72), (0.60, 0.90), (0.28, 0.90), (0.10, 0.72)],
            0.2,
            True,
        ),
    ),
    "R": (
        0.82,
        [_r(0, 0, 0.2, 1)]
        + _band([(0.2, 0.90), (0.58, 0.90), (0.70, 0.79), (0.70, 0.59), (0.58, 0.48), (0.2, 0.48)], 0.2)
        + [[(0.58, 0), (0.82, 0), (0.62, 0.40), (0.38, 0.38)]],
    ),
    "G": (
        0.84,
        _band(
            [
                (0.72, 0.70),
                (0.72, 0.78),
                (0.60, 0.90),
                (0.28, 0.90),
                (0.10, 0.72),
                (0.10, 0.28),
                (0.28, 0.10),
                (0.74, 0.10),
                (0.74, 0.46),
                (0.46, 0.46),
            ],
            0.2,
        ),
    ),
    "U": (0.82, _band([(0.10, 1), (0.10, 0.26), (0.26, 0.10), (0.56, 0.10), (0.72, 0.26), (0.72, 1)], 0.2)),
    "D": (0.84, _band([(0.10, 0.10), (0.56, 0.10), (0.74, 0.28), (0.74, 0.72), (0.56, 0.90), (0.10, 0.90)], 0.2, True)),
    " ": (0.35, []),
    "I": (0.2, [_r(0, 0, 0.2, 1)]),
    "L": (0.62, [_r(0, 0, 0.2, 1), _r(0.2, 0, 0.62, 0.2)]),
    "F": (0.64, [_r(0, 0, 0.2, 1), _r(0.2, 0.8, 0.64, 1), _r(0.2, 0.42, 0.56, 0.6)]),
    "T": (0.76, [_r(0, 0.8, 0.76, 1), _r(0.28, 0, 0.48, 0.8)]),
}


def block_text(g, word, h, at, m="paint_cream", depth=0.0, gap=0.2, rotz=0.0):
    """Capitals facing -Y, centred on `at` (x, front y, bottom z)."""
    if rotz:
        t = G()
        W = block_text(t, word, h, (0, 0, 0), m, depth, gap)
        M = Matrix.Translation(at) @ Matrix.Rotation(rotz, 4, "Z")
        for (mm, sm), (V, F) in t.d.items():
            g.add([M @ Vector(v) for v in V], F, mm, sm)
        return W
    W = sum(GLYPH[c][0] for c in word) * h + gap * h * (len(word) - 1)
    x = at[0] - W / 2
    for c in word:
        w, ps = GLYPH[c]
        for p in ps:
            n = len(p)
            f = [(x + a * h, at[1], at[2] + b * h) for a, b in p]
            if depth:
                g.add(
                    f + [(a, b + depth, z) for a, b, z in f],
                    [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
                    + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)],
                    m,
                )
            else:
                g.add(f, [tuple(range(n))], m)
        x += (w + gap) * h
    return W
