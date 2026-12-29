"""Frost-split boulder: a ball cut by a few big planes, snow lying on every face that looks up."""

from _kit import *


def rock(name, size, seed, cuts=9, sub=3, snow=0.10, col_scale=0.82, flat=0.35, bury=0.12, ratio=0.8, m="rock", extra=()):
    sx, sy, sz = size
    rng = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    pl = []
    for i in range(cuts):
        a = i * 2.399 + rng.uniform(-0.4, 0.4)
        e = rng.uniform(-0.25, 0.75)
        pl.append((Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))), rng.uniform(0.56, 0.80)))
    pl.append((Vector((rng.uniform(-0.25, 0.25), rng.uniform(-0.25, 0.25), 1)).normalized(), rng.uniform(0.62, 0.72)))
    for v in bm.verts:
        for n, d in pl:
            k = v.co.dot(n) - d
            if k > 0:
                v.co -= n * k * 0.985
        v.co *= 1 + 0.09 * nz(*v.co, 1.7, seed) + 0.035 * nz(*v.co, 4, seed + 3)
    lo = [min(v.co[i] for v in bm.verts) for i in range(3)]
    hi = [max(v.co[i] for v in bm.verts) for i in range(3)]
    for v in bm.verts:
        v.co = Vector(
            (
                (v.co.x - (lo[0] + hi[0]) / 2) / (hi[0] - lo[0]) * sx,
                (v.co.y - (lo[1] + hi[1]) / 2) / (hi[1] - lo[1]) * sy,
                (v.co.z - lo[2]) / (hi[2] - lo[2]) * (sz * (1 + bury)) - sz * bury,
            )
        )
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z < -0.02 - sz * bury * 0.5], context="FACES")
    me = bpy.data.meshes.new("r")
    bm.to_mesh(me)
    bm.free()
    o = link(bpy.data.objects.new("r", me))
    me.materials.append(mat(m))
    me.materials.append(mat("rock_dark"))
    d = o.modifiers.new("d", "DECIMATE")
    d.ratio = ratio
    soft(o, 20)
    apply(o)
    for p in o.data.polygons:
        p.material_index = 1 if nz(*p.center, 2.2 / sx, seed + 9) > 0.12 else 0
    # snow: copy the upward faces, push them up, thick in the middle and tucked under at the rim
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    up = lambda f: f.normal.z > flat + 0.12 * nz(*f.calc_center_median(), 2.5 / sx, seed + 5)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not up(f)], context="FACES")
    small = []
    seen = set()
    for f in bm.faces:  # drop crumbs
        if f in seen:
            continue
        st = [f]
        isl = []
        seen.add(f)
        while st:
            g = st.pop()
            isl.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h not in seen:
                        seen.add(h)
                        st.append(h)
        if len(isl) < 4:
            small += isl
    bmesh.ops.delete(bm, geom=small, context="FACES")
    rim = {v for e in bm.edges if e.is_boundary for v in e.verts}
    dist = {v: 0 for v in rim}
    fr = list(rim)
    while fr:
        nx = []
        for v in fr:
            for e in v.link_edges:
                w = e.other_vert(v)
                if w not in dist:
                    dist[w] = dist[v] + 1
                    nx.append(w)
        fr = nx
    ed = [e for e in bm.edges if e.is_boundary]
    ex = bmesh.ops.extrude_edge_only(bm, edges=ed)["geom"]
    ev = [g for g in ex if isinstance(g, bmesh.types.BMVert)]
    skirt = {}
    for v in ev:  # skirt goes down to the stone, the old rim becomes the bulging lip
        o0 = min((e.other_vert(v) for e in v.link_edges if e.other_vert(v) not in ev), key=lambda w: (w.co - v.co).length)
        skirt[v] = (o0.co.copy(), o0)
    for v in bm.verts:
        if v in skirt:
            continue
        k = dist.get(v, 2)
        out = Vector((v.co.x, v.co.y, 0))
        out = out.normalized() if out.length else out
        v.co += Vector((0, 0, snow * (0.62 if k == 0 else 0.95 if k == 1 else 1.1) * (1 + 0.3 * nz(*v.co, 3 / sx, seed)))) + (
            out * snow * 0.16 if k == 0 else Vector()
        )
    for v, (c, _) in skirt.items():
        v.co = c - Vector((0, 0, snow * 0.12))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    sm = bpy.data.meshes.new("s")
    bm.to_mesh(sm)
    bm.free()
    s = link(bpy.data.objects.new("s", sm))
    sm.materials.clear()
    sm.materials.append(mat("snow"))
    for p in sm.polygons:
        p.material_index = 0
    soft(s, 80)
    orient(s, lambda c: (c.x * 0.8, c.y * 0.8, 0.6))
    # drift where it meets the ground
    dr = drift(sx * 0.46, sy * 0.46, sz * 0.13, 16, 1, seed)
    q = join([o, s, dr] + list(extra), name)
    col(name[-1], (sx * col_scale, sy * col_scale, sz * 0.92), (0, 0, sz * 0.46))
    return q
