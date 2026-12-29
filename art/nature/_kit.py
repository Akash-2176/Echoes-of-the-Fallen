"""Shared shapes for the nature models: lathe, sweep, panels with holes, snow pads, seeded noise."""

import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import common
from common import *
import random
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


def _paint_noglass(objs, ao, samples, ground):
    """Glass must not darken what is behind it."""
    gl = [o for o in objs if o.name.startswith("glass")]
    rest = [o for o in objs if o not in gl]
    for o in gl:
        o.hide_render = True
    _paint0(rest, ao, samples, ground)
    for o in gl:
        o.hide_render = False
    if gl:
        _paint0(gl, False, samples, False)


common._paint = _paint_noglass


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
    print("MODEL parts", sorted(d.items(), key=lambda x: -x[1])[:k])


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
