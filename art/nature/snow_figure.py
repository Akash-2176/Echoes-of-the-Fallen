"""Someone standing under the snow. 1.85 m. Head bowed, arms drawn in, no face: only a hollow where it was."""

import sys, os

sys.path.insert(0, os.path.dirname(__file__))
from _kit import *

reset()
parts = []


def e(c, r, rot=(0, 0, 0)):
    b = ball("b", 1, (0, 0, 0), "snow", sub=3)
    b.scale = r
    b.location = c
    b.rotation_euler = rot
    parts.append(b)


def c(p, q, a, b):
    P, Q = Vector(p), Vector(q)
    for i in range(9):
        t = i / 8
        e(P.lerp(Q, t), (a + (b - a) * t,) * 3)


# legs together, long coat, chest, slumped shoulders (one lower), forearms folded to the belly, head sunk forward
c((0.10, 0.02, 0.10), (0.09, 0.02, 0.85), 0.165, 0.17)
c((-0.11, -0.02, 0.10), (-0.08, 0.01, 0.85), 0.17, 0.17)
e((0, 0.02, 0.80), (0.215, 0.165, 0.26))
e((0, 0.04, 1.10), (0.185, 0.135, 0.27))
e((0, 0.045, 1.33), (0.225, 0.135, 0.13))
c((0.20, 0.04, 1.375), (0.292, 0.035, 1.115), 0.090, 0.076)
c((0.292, 0.035, 1.115), (0.02, -0.200, 1.035), 0.074, 0.060)
c((-0.205, 0.05, 1.345), (-0.300, 0.05, 1.075), 0.090, 0.076)
c((-0.300, 0.05, 1.075), (0.06, -0.195, 0.925), 0.074, 0.060)
e((0, 0.030, 1.485), (0.135, 0.125, 0.10))
c((0, 0.05, 1.50), (0.17, 0.05, 1.42), 0.10, 0.10)
c((0, 0.05, 1.49), (-0.18, 0.06, 1.385), 0.10, 0.10)
e((0.05, 0.13, 1.15), (0.19, 0.12, 0.36))
e((0.012, -0.045, 1.625), (0.108, 0.125, 0.142), (0.42, 0.10, 0))
# the load of snow: on the skull, on each shoulder, in the crook of the arms, a skirt round the feet
e((0.020, 0.004, 1.735), (0.138, 0.152, 0.105))
e((0.05, 0.065, 1.61), (0.12, 0.115, 0.16))
e((0.185, 0.05, 1.425), (0.135, 0.130, 0.085))
e((-0.195, 0.06, 1.395), (0.140, 0.135, 0.085))
e((0.0, 0.055, 1.47), (0.20, 0.125, 0.085))
e((0, 0.115, 1.42), (0.16, 0.09, 0.10))
e((0.10, -0.135, 1.10), (0.09, 0.05, 0.030))
e((0, 0.0, 0.10), (0.36, 0.34, 0.22))
e((0.05, 0.03, 0.25), (0.25, 0.24, 0.26))
e((-0.10, 0.10, 0.02), (0.42, 0.36, 0.13))
o = join(parts, "f")
r = o.modifiers.new("r", "REMESH")
r.mode = "VOXEL"
r.voxel_size = 0.022
r.use_smooth_shade = True
sm = o.modifiers.new("s", "SMOOTH")
sm.factor = 0.6
sm.iterations = 12
apply(o)
F = Vector((0.012, -0.168, 1.625))  # face hollow
bm = bmesh.new()
bm.from_mesh(o.data)
bm.normal_update()
for v in bm.verts:
    p = v.co.copy()
    q = p - F
    k = (q.x / 0.080) ** 2 + (q.y / 0.16) ** 2 + (q.z / 0.104) ** 2
    if k < 1.0:
        v.co.y += 0.046 * (1 - k) ** 1.1
    n = v.normal
    v.co += n * min(1, max(0, k - 0.9)) * (0.016 * nz(p.x, p.y, p.z * 0.7, 6, 3) + 0.010 * nz(*p, 15, 5))
    if p.z > 0.3:
        v.co += (
            Vector((0.022, 0.012, 0)) * max(0, nz(p.x * 2, p.y * 2, p.z * 7, 1.6, 8)) * max(0, n.x) * 2.2
        )  # wind-packed ridges on one side
    if v.co.z < 0:
        v.co.z = -0.03
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z < -0.02], context="FACES")
bm.to_mesh(o.data)
bm.free()
z = max(v.co.z for v in o.data.vertices)
s = 1.85 / z
for v in o.data.vertices:
    v.co.z *= s
vg = o.vertex_groups.new(name="w")
for v in o.data.vertices:
    q = v.co - F
    vg.add([v.index], 1.0 if (q.x / 0.10) ** 2 + (q.z / 0.13) ** 2 > 1 or v.co.y > 0 else 0.30, "REPLACE")
d = o.modifiers.new("d", "DECIMATE")
d.vertex_group = "w"
d.ratio = 1440 / tris(o)
apply(o)
F.z *= s
DK = common._lin("1E2A3A")
tint(
    lambda o, v, c: (
        lerp3(c, DK, 0.95 * max(0, 1 - ((v.x - F.x) / 0.078) ** 2 - ((v.z - F.z) / 0.102) ** 2) ** 0.8)
        if v.y < -0.02 and v.y < F.y + 0.14
        else c[:3]
    )
)
soft(o, 180)
o.name = "snow_figure"
bpy.context.view_layer.update()
col("body", (0.62, 0.56, 1.85), (0, 0, 0.925))
finish(
    "snow_figure",
    1500,
    views=("face", "side"),
    dist=3.6,
    look=(0, 0, 0.93),
    shots=[
        ("near", (0.35, -1.7, 1.62), (0, 0, 1.30), None, 1, 32),
        ("q", (1.7, -2.2, 1.62), (0, 0, 0.95), None, 1, 32),
        ("far", (3, -14, 1.65), (0, 0, 0.9), None, 1, 60),
    ],
)
