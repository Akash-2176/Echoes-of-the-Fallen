"""Shapes for the car. Began as a copy of _kit.py; adds surfaces with exact (computed) normals,
so that body panels shade smoothly whatever the triangles are, rolled panel edges, soft boxes and lofts."""

import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import common
from common import *
import random

_apply0 = common.apply


def apply(o):
    """The slow scene update is only needed where there are modifiers."""
    if o.type != "MESH" or o.modifiers:
        return _apply0(o)
    if "autosmooth" in o and not o.get("smoothed"):
        o.data.set_sharp_from_angle(angle=math.radians(o["autosmooth"]))
        o["smoothed"] = 1
    return o


common.apply = apply
from mathutils import noise, geometry


def soft(o, a=35):
    o.data.shade_smooth()
    o["autosmooth"] = a
    return o


def grid(name, f, nu, nv, m="snow", a=35, wrap=False):
    """Surface from f(u,v), u,v in 0..1."""
    cu = nu if wrap else nu + 1
    vs = [f(i / nu, j / nv) for j in range(nv + 1) for i in range(cu)]
    fs = [
        (j * cu + i, j * cu + (i + 1) % cu, (j + 1) * cu + (i + 1) % cu, (j + 1) * cu + i) for j in range(nv) for i in range(nu)
    ]
    return soft(mesh(name, vs, fs, m), a)


def lathe(name, prof, n=16, m="steel", axis="Z", at=(0, 0, 0), a=35, arc=1.0, rot=(0, 0, 0)):
    """Revolve (r, h) profile round an axis."""
    k = n if arc >= 1 else n + 1
    vs = []
    fs = []
    for r, h in prof:
        for i in range(k):
            t = 2 * math.pi * arc * i / n
            c, s = r * math.cos(t), r * math.sin(t)
            vs.append((c, s, h) if axis == "Z" else (h, c, s) if axis == "X" else (c, h, s))
    for j in range(len(prof) - 1):
        for i in range(n):
            b = (i + 1) % k
            fs.append((j * k + i, j * k + b, (j + 1) * k + b, (j + 1) * k + i))
    o = soft(mesh(name, vs, fs, m), a)
    weld(o)
    o.location = at
    o.rotation_euler = rot
    return o


def weld(o, d=1e-4):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=d)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    return o


def beam(name, p, q, w, d, m="steel", up=(0, 0, 1), bevel=0, w2=None, d2=None):
    """Box from p to q; w across, d along `up`."""
    p, q = Vector(p), Vector(q)
    z = (q - p).normalized()
    x = Vector(up).cross(z).normalized()
    y = z.cross(x)
    w2 = w if w2 is None else w2
    d2 = d if d2 is None else d2
    vs = []
    for c, ww, dd in ((p, w, d), (q, w2, d2)):
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            vs.append(c + x * sx * ww / 2 + y * sy * dd / 2)
    o = mesh(name, vs, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m)
    if bevel:
        b = o.modifiers.new("b", "BEVEL")
        b.width = bevel
        b.segments = 1
        b.limit_method = "ANGLE"
    return o


def limb(name, pts, rad, m="bark", n=6, cap=False):
    """Tapering round limb through points, one radius per point."""
    pts = [Vector(p) for p in pts]
    vs = []
    fs = []
    ref = Vector((0.13, 0.97, 0.2))
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        r = ref if abs(d.dot(ref)) < 0.9 else Vector((1, 0, 0))
        x = r.cross(d).normalized()
        y = d.cross(x)
        ref = y
        for k in range(n):
            t = 2 * math.pi * k / n
            vs.append(p + (x * math.cos(t) + y * math.sin(t)) * rad[i])
    for i in range(len(pts) - 1):
        for k in range(n):
            fs.append((i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k))
    if cap:
        fs.append(tuple(range((len(pts) - 1) * n, len(pts) * n)))
        fs.append(tuple(reversed(range(n))))
    return soft(mesh(name, vs, fs, m), 50)


def sweep(name, path, sec, m, closed=True, a=35, caps=True):
    """Sweep a section [(out,up)] along a horizontal path [(x,y)] ; out is to the right of travel."""
    P = [Vector((*p, 0)) if len(p) == 2 else Vector(p) for p in path]
    n = len(sec)
    vs = []
    fs = []
    for i, p in enumerate(P):
        d1 = (P[i] - P[i - 1]) if i else (P[1] - P[0])
        d2 = (P[i + 1] - P[i]) if i < len(P) - 1 else d1
        n1 = Vector((d1.y, -d1.x, 0)).normalized()
        n2 = Vector((d2.y, -d2.x, 0)).normalized()
        b = (n1 + n2).normalized()
        b /= max(0.4, b.dot(n1))
        for o, u in sec:
            vs.append(p + b * o + Vector((0, 0, u)))
    r = n if closed else n - 1
    for i in range(len(P) - 1):
        for k in range(r):
            fs.append((i * n + k, (i + 1) * n + k, (i + 1) * n + (k + 1) % n, i * n + (k + 1) % n))
    if closed and caps:
        fs += [tuple(range(n)), tuple(reversed(range((len(P) - 1) * n, len(P) * n)))]
    return soft(mesh(name, vs, fs, m), a)


def panel(name, outline, holes, f, us=(), vs=(), m="car_paint", a=30, cells=True):
    """Flat polygon with holes in (u,v), cut along the given lines, then mapped by f(u,v)->xyz."""
    loops = [[Vector((*p, 0)) for p in l] for l in [outline] + list(holes)]
    pts = [p for l in loops for p in l]
    bm = bmesh.new()
    bv = [bm.verts.new(p) for p in pts]
    for t in geometry.tessellate_polygon(loops):
        try:
            bm.faces.new([bv[i] for i in t])
        except ValueError:
            pass
    for k, cuts in ((0, us), (1, vs)):
        for c in cuts:
            co = [0, 0, 0]
            co[k] = c
            no = [0, 0, 0]
            no[k] = 1
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, dist=1e-5)
    if cells:
        cid = lambda fc: (sum(fc.calc_center_median().x > c for c in us), sum(fc.calc_center_median().y > c for c in vs))
        kill = [e for e in bm.edges if len(e.link_faces) == 2 and cid(e.link_faces[0]) == cid(e.link_faces[1])]
        bmesh.ops.dissolve_edges(bm, edges=kill, use_verts=False)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for v in bm.verts:
        v.co = f(v.co.x, v.co.y)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = link(bpy.data.objects.new(name, me))
    me.materials.append(mat(m))
    return soft(o, a)


def inset(poly, d):
    """Shrink a convex-ish polygon by d."""
    n = len(poly)
    out = []
    A = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
    s = 1 if A > 0 else -1
    for i in range(n):
        p0, p, p1 = Vector(poly[i - 1]), Vector(poly[i]), Vector(poly[(i + 1) % n])
        a = (p - p0).normalized()
        b = (p1 - p).normalized()
        na = Vector((-a.y, a.x)) * s
        nb = Vector((-b.y, b.x)) * s
        h = (na + nb).normalized()
        out.append(tuple(p + h * d / max(0.35, h.dot(na))))
    return out


def rounded(poly, r, k=2):
    """Cut the corners of a polygon round."""
    out = []
    n = len(poly)
    for i in range(n):
        p0, p, p1 = Vector(poly[i - 1]), Vector(poly[i]), Vector(poly[(i + 1) % n])
        a = p + (p0 - p).normalized() * r
        b = p + (p1 - p).normalized() * r
        for j in range(k + 1):
            t = j / k
            out.append(tuple(a * (1 - t) ** 2 + p * 2 * t * (1 - t) + b * t * t))
    return out


def nz(x, y, z=0.0, s=1.0, seed=0):
    return noise.noise(Vector((x * s + seed * 7.13, y * s - seed * 3.7, z * s + seed * 1.9)))


def snow_pad(
    name,
    outline,
    zf,
    H,
    seed=0,
    lump=0.25,
    lip=0.015,
    rings=((1.0, -0.02), (None, 0.35), (0.95, 0.75), (0.80, 0.95), (0.45, 1.0)),
    m="snow",
    scale=2.0,
    under=0.0,
):
    """Soft thick snow lying on a surface. outline: xy loop, zf(x,y): ground under it, H: thickness."""
    n = len(outline)
    cx = sum(p[0] for p in outline) / n
    cy = sum(p[1] for p in outline) / n
    vs = []
    fs = []
    for k, (q, h) in enumerate(rings):
        for x, y in outline:
            d = Vector((x - cx, y - cy))
            L = d.length or 1e-6
            e = d * (1 + lip / L) if q is None else d * q
            X, Y = cx + e.x, cy + e.y
            j = 1 + lump * nz(X, Y, 0, scale, seed) * 2 * (1 if k else 0)
            bx = cx + min(1, e.length / L) * d.x
            by = cy + min(1, e.length / L) * d.y
            vs.append((X, Y, zf(bx, by) + h * H * j - (under if k == 0 else 0)))
    vs.append((cx, cy, zf(cx, cy) + H * (1 + lump * nz(cx, cy, 0, scale, seed) * 2)))
    R = len(rings)
    for k in range(R - 1):
        for i in range(n):
            fs.append((k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i))
    for i in range(n):
        fs.append(((R - 1) * n + i, (R - 1) * n + (i + 1) % n, R * n))
    o = soft(mesh(name, vs, fs, m), 75)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    return o


def ao_reach(d):
    """Contact shading only looks this far (metres)."""
    w = bpy.context.scene.world or bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.light_settings.distance = d


_paint0 = common._paint
DIRT = [None]


def _paint_car(objs, ao, samples, ground):
    """Glass and lit faces must not darken what is behind them. Then dirt, then the exact normals."""
    gl = [o for o in objs if o.name.startswith("glass")]
    lit = [o for o in objs if o.name in ("lamps_on", "dials_on")]
    rest = [o for o in objs if o not in gl and o not in lit]
    for o in gl + lit:
        o.hide_render = True
    _paint0(rest, ao, samples, ground)
    for o in gl + lit:
        o.hide_render = False
    if gl + lit:
        _paint0(gl + lit, False, samples, False)
    for o in objs:
        me = o.data
        if DIRT[0]:
            A = me.color_attributes["Color"]
            k = [m.name for m in me.materials]
            T = o.matrix_world
            for p in me.polygons:
                kind = k[p.material_index]
                for l in p.loop_indices:
                    c = A.data[l].color
                    r = DIRT[0](o.name, kind, T @ me.vertices[me.loops[l].vertex_index].co, tuple(c)[:3])
                    if r:
                        A.data[l].color = (*r, 1)
        if "N" in me.attributes:
            q = [0.0] * (3 * len(me.loops))
            me.attributes["N"].data.foreach_get("vector", q)
            me.attributes.remove(me.attributes["N"])
            cn = [tuple(x.vector) for x in me.corner_normals]
            out = []
            for p in me.polygons:
                for l in p.loop_indices:
                    v = Vector(q[3 * l : 3 * l + 3])
                    if v.length < 0.5:
                        out.append(cn[l])
                        continue
                    v.normalize()
                    out.append(tuple(v if v.dot(p.normal) >= 0 else -v))
            me.normals_split_custom_set(out)


common._paint = _paint_car


# ---------- exact normals ----------
def setN(o, fn):
    """Store a normal per face corner: fn(polygon, vertex index) -> vector."""
    me = o.data
    a = me.attributes.new("N", "FLOAT_VECTOR", "CORNER")
    q = []
    for p in me.polygons:
        for l in p.loop_indices:
            q += list(fn(p, me.loops[l].vertex_index))
    a.data.foreach_set("vector", q)
    me.shade_smooth()
    return o


def fnormal(f, u, v, e=8e-4):
    a = Vector(f(u + e, v)) - Vector(f(u - e, v))
    b = Vector(f(u, v + e)) - Vector(f(u, v - e))
    n = a.cross(b)
    return n.normalized() if n.length > 1e-11 else Vector((0, 0, 0))


def surf(name, f, us, vs, m, keep=None, wrap=False):
    """Surface over explicit parameter lines (a number means that many equal steps), normals from f itself."""
    if isinstance(us, int):
        us = [i / us for i in range(us + 1)]
    if isinstance(vs, int):
        vs = [i / vs for i in range(vs + 1)]
    U = len(us)
    uv = [(u, v) for v in vs for u in us]
    fs = []
    for j in range(len(vs) - 1):
        for i in range(U - 1):
            if keep and not keep((us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2):
                continue
            fs.append((j * U + i, j * U + i + 1, (j + 1) * U + i + 1, (j + 1) * U + i))
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(f(*p)) for p in uv], [], fs)
    me.update()
    o = link(bpy.data.objects.new(name, me))
    me.materials.append(mat(m))

    def nn(p, vi):
        c = Vector((0, 0))
        for k in p.vertices:
            c += Vector(uv[k])
        c /= len(p.vertices)
        q = Vector(uv[vi]).lerp(c, 0.05)
        return fnormal(f, q.x, q.y)

    return setN(o, nn)


def dense(poly, step):
    out = []
    n = len(poly)
    for i in range(n):
        a, b = Vector(poly[i]), Vector(poly[(i + 1) % n])
        k = max(1, math.ceil((b - a).length / step - 1e-6))
        for j in range(k):
            out.append(tuple(a.lerp(b, j / k)))
    return out


def lip(name, P, N, O, r, depth, m, seg=2, closed=True):
    """Rolled edge: P points on the edge, N surface normals, O outward directions."""
    n = len(P)
    vs = []
    nn = []
    rows = seg + 2
    for k in range(rows):
        t = min(k, seg) / seg * math.pi / 2
        s, c = math.sin(t), math.cos(t)
        for p, a, o in zip(P, N, O):
            vs.append(Vector(p) + o * r * s - a * (r * (1 - c) if k <= seg else depth))
            nn.append(a * c + o * s)
    e = n if closed else n - 1
    fs = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(rows - 1) for i in range(e)]
    return setN(mesh(name, vs, fs, m), lambda p, vi: nn[vi])


def skinpanel(name, outline, holes, f, us=(), vs=(), m="body", r=0.0025, depth=0.016, step=0.17, seg=1, want=None):
    """Body panel in (u,v) with rolled edges and exact normals."""
    loops = [dense(l, step) for l in [outline] + list(holes)]
    L = [[Vector((*p, 0)) for p in l] for l in loops]
    pts = [p for l in L for p in l]
    bm = bmesh.new()
    bv = [bm.verts.new(p) for p in pts]
    for t in geometry.tessellate_polygon(L):
        try:
            bm.faces.new([bv[i] for i in t])
        except ValueError:
            pass
    for k, cuts in ((0, us), (1, vs)):
        for c in cuts:
            co = [0, 0, 0]
            co[k] = c
            no = [0, 0, 0]
            no[k] = 1
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, dist=1e-5)
    cid = lambda fc: (sum(fc.calc_center_median().x > c for c in us), sum(fc.calc_center_median().y > c for c in vs))
    kill = [e for e in bm.edges if len(e.link_faces) == 2 and cid(e.link_faces[0]) == cid(e.link_faces[1])]
    bmesh.ops.dissolve_edges(bm, edges=kill, use_verts=False)
    bmesh.ops.triangulate(bm, faces=[q for q in bm.faces if len(q.verts) > 4])
    bm.verts.index_update()
    uv = [(v.co.x, v.co.y) for v in bm.verts]
    for v in bm.verts:
        v.co = f(v.co.x, v.co.y)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = link(bpy.data.objects.new(name, me))
    me.materials.append(mat(m))

    def nn(p, vi):
        c = Vector((0, 0))
        for k in p.vertices:
            c += Vector(uv[k])
        q = Vector(uv[vi]).lerp(c / len(p.vertices), 0.06)
        return fnormal(f, *q)

    out = [setN(o, nn)]
    if want:
        orient(o, want)
    for h, l in enumerate(loops):
        n = len(l)
        A = sum(l[i][0] * l[(i + 1) % n][1] - l[(i + 1) % n][0] * l[i][1] for i in range(n))
        sg = (1 if A > 0 else -1) * (-1 if h else 1)
        P = []
        N = []
        O = []
        for i in range(n):
            a = (Vector(l[i]) - Vector(l[i - 1])).normalized()
            b = (Vector(l[(i + 1) % n]) - Vector(l[i])).normalized()
            t = Vector((a.y + b.y, -a.x - b.x)) * sg
            t = t.normalized() if t.length > 1e-6 else Vector((a.y, -a.x)) * sg
            u, v = l[i]
            p = Vector(f(u, v))
            q = Vector((u, v)) - t * 0.004
            nr = fnormal(f, q.x, q.y)
            ctr = Vector(f(u + t.x * 2e-3, v + t.y * 2e-3)) - Vector(f(u - t.x * 2e-3, v - t.y * 2e-3))
            d = (ctr - nr * ctr.dot(nr)).normalized()
            if want and nr.dot(Vector(want(p))) < 0:
                nr = -nr
            P.append(p)
            N.append(nr)
            O.append(d)
        if r:
            out.append(orient_soft(lip(name + "_e", P, N, O, r, depth, m, seg)))
    return out


def orient_soft(o):
    """Turn faces so that they agree with the stored normals."""
    me = o.data
    q = [0.0] * (3 * len(me.loops))
    me.attributes["N"].data.foreach_get("vector", q)
    bad = [
        p.index for p in me.polygons if sum((Vector(q[3 * l : 3 * l + 3]) for l in p.loop_indices), Vector()).dot(p.normal) < 0
    ]
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    bmesh.ops.reverse_faces(bm, faces=[bm.faces[i] for i in bad])
    bm.to_mesh(me)
    bm.free()
    return o


def weigh(o, limit=50):
    """Large faces keep their own normal, small bevels blend between them."""
    apply(o)
    me = o.data
    if "N" in me.attributes:
        return o
    vf = {}
    for p in me.polygons:
        for v in p.vertices:
            vf.setdefault(v, []).append(p)
    c = math.cos(math.radians(limit))

    def nn(p, vi):
        n = Vector((0, 0, 0))
        for q in vf[vi]:
            if q.normal.dot(p.normal) > c:
                n += q.normal * q.area**1.5
        return n.normalized()

    return setN(o, nn)


def rb(name, size, at, m, rot=(0, 0, 0), r=0.005, seg=None):
    """Box with soft rounded edges."""
    o = box(name, size, at, m, rot)
    if r <= 0.0021:
        return o
    seg = seg or 1
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(r, min(size) * 0.49), segments=seg, profile=0.5, affect="EDGES")
    bm.normal_update()
    bm.to_mesh(o.data)
    bm.free()
    return weigh(o, 70)


def kjoin(objs, name, origin=None):
    bpy.context.view_layer.update()
    for o in objs:
        apply(o)
        if "N" in o.data.attributes:
            M = o.matrix_world.to_3x3().inverted().transposed()
            a = o.data.attributes["N"]
            q = [0.0] * (3 * len(o.data.loops))
            a.data.foreach_get("vector", q)
            w = []
            for i in range(0, len(q), 3):
                v = M @ Vector(q[i : i + 3])
                w += list(v.normalized() if v.length > 1e-6 else v)
            a.data.foreach_set("vector", w)
    return join(objs, name, origin)


def loft(name, rings, m, a=40, cap0=False, cap1=False):
    """Skin over closed rings of equal length."""
    n = len(rings[0])
    vs = [p for r in rings for p in r]
    fs = [
        (k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i)
        for k in range(len(rings) - 1)
        for i in range(n)
    ]
    if cap0:
        fs.append(tuple(reversed(range(n))))
    if cap1:
        fs.append(tuple(range((len(rings) - 1) * n, len(rings) * n)))
    return weld(soft(mesh(name, vs, fs, m), a), 1e-5)


def squircle(w, h, n, p=0.35):
    """Rounded rectangle outline of n points."""
    return [
        (w / 2 * math.copysign(abs(math.cos(t)) ** p, math.cos(t)), h / 2 * math.copysign(abs(math.sin(t)) ** p, math.sin(t)))
        for t in [2 * math.pi * (i + 0.5) / n for i in range(n)]
    ]


def cspline(t, v):
    """Smooth curve through (v, x) pairs."""
    n = len(t)
    if v <= t[0][0]:
        s = (t[1][1] - t[0][1]) / (t[1][0] - t[0][0])
        return t[0][1] + s * (v - t[0][0])
    if v >= t[-1][0]:
        s = (t[-1][1] - t[-2][1]) / (t[-1][0] - t[-2][0])
        return t[-1][1] + s * (v - t[-1][0])
    for i in range(n - 1):
        if v <= t[i + 1][0]:
            break
    sl = lambda k: (t[min(k + 1, n - 1)][1] - t[max(k - 1, 0)][1]) / (t[min(k + 1, n - 1)][0] - t[max(k - 1, 0)][0])
    h = t[i + 1][0] - t[i][0]
    x = (v - t[i][0]) / h
    a, b = t[i][1], t[i + 1][1]
    ma, mb = sl(i) * h, sl(i + 1) * h
    return (2 * x**3 - 3 * x * x + 1) * a + (x**3 - 2 * x * x + x) * ma + (3 * x * x - 2 * x**3) * b + (x**3 - x * x) * mb


def sm(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def orient(o, want):
    """Turn each face so its normal agrees with want(centre) -> direction."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    bad = [f for f in bm.faces if f.normal.dot(Vector(want(f.calc_center_median()))) < 0]
    bmesh.ops.reverse_faces(bm, faces=bad)
    bm.to_mesh(o.data)
    bm.free()
    return o


def report(objs, k=14):
    dg = bpy.context.evaluated_depsgraph_get()
    d = {}
    for o in objs:
        n = o.name.split(".")[0]
        e = o.evaluated_get(dg).data
        d[n] = d.get(n, 0) + sum(len(p.vertices) - 2 for p in e.polygons)
    print("MODEL parts", sum(d.values()), sorted(d.items(), key=lambda x: -x[1])[:k])


def letters(name, s, size, at, m, rot, depth=0.0003, res=1):
    """text() with fewer triangles."""
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = s
    cu.size = size
    cu.extrude = 0
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.resolution_u = res
    o = link(bpy.data.objects.new(name, cu))
    cu.materials.append(mat(m))
    o.location = at
    o.rotation_euler = rot
    return to_mesh(o)


def drift(rx, ry, h, n=18, p=1.0, seed=0, cx=0, cy=0, m="snow", spread=1.28):
    """Ring of blown snow round the foot of something; p<1 makes the ring squarer."""
    V = []
    F = []
    for k, (q, z) in enumerate(((spread, -0.04), (1.06, 0.45), (0.86, 1.0))):
        for i in range(n):
            t = 2 * math.pi * i / n
            c, s = math.cos(t), math.sin(t)
            w = 1 + 0.10 * nz(c, s, k * 0.3, 1.6, seed)
            V.append(
                (
                    cx + rx * q * w * math.copysign(abs(c) ** p, c),
                    cy + ry * q * w * math.copysign(abs(s) ** p, s),
                    -0.04 if k == 0 else h * z * (1 + 0.7 * nz(c, s, 0, 1.4, seed + 2)),
                )
            )
    o = soft(
        mesh(
            "drift",
            V,
            [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in (0, 1) for i in range(n)],
            m,
        ),
        85,
    )
    return orient(o, lambda c: (0, 0, 1))


def tint(fn):
    """After baking, let fn(object, vertex co, colour) return a new linear rgb, for smooth gradients."""
    p0 = common._paint

    def p(objs, ao, samples, ground):
        p0(objs, ao, samples, ground)
        for o in objs:
            me = o.data
            A = me.color_attributes["Color"]
            for i, l in enumerate(me.loops):
                c = A.data[i].color
                A.data[i].color = (*fn(o, me.vertices[l.vertex_index].co, c), 1)

    common._paint = p


def lerp3(a, b, t):
    t = max(0, min(1, t))
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
