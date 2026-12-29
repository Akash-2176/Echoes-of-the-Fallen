"""8 m dead spruce snag: grey, barkless, snapped top, crooked limbs with snow lying along them."""

import sys, os

sys.path.insert(0, os.path.dirname(__file__))
from _kit import *

reset()
rng = random.Random(17)
mat("snag", "6E6860", "matte")
o = []
ax = lambda z: Vector((0.16 * math.sin(z * 0.55) + 0.012 * z * z * 0.5, 0.12 * math.sin(z * 0.8 + 1), z))
zs = [-0.1, 0.25, 0.9, 2.2, 3.7, 5.2, 6.5, 7.35]
rr = [0.34, 0.225, 0.185, 0.165, 0.140, 0.112, 0.085, 0.070]
o.append(limb("trunk", [ax(z) for z in zs], rr, "snag", 8))
t = ax(7.35)  # snapped top: long splinters
for i in range(6):
    a = i * 2 * math.pi / 6
    q = t + Vector((math.cos(a) * 0.062, math.sin(a) * 0.062, -0.05))
    b = t + Vector((math.cos(a + 0.9) * 0.062, math.sin(a + 0.9) * 0.062, -0.05))
    h = (0.55, 0.16, 0.34, 0.70, 0.22, 0.10)[i]
    o.append(
        mesh(
            "spl",
            [q, b, t, (q + b) / 2 + Vector((math.cos(a) * 0.03, 0, h))],
            [(0, 1, 3), (1, 2, 3), (2, 0, 3)],
            "wood_pale" if i % 2 else "snag",
        )
    )


def snowline(P, R):  # snow only where the limb lies flat enough
    up = Vector((0, 0, 1))
    keep = [i for i in range(len(P) - 1) if abs((P[i + 1] - P[i]).normalized().z) < 0.62]
    for i in keep:
        A, B = P[i].lerp(P[i + 1], 0.06), P[i].lerp(P[i + 1], 0.94)
        o.append(
            limb(
                "sn",
                [A + up * R[i] * 0.7, A.lerp(B, 0.5) + up * (R[i] * 0.9 + 0.012), B + up * R[i + 1] * 0.7],
                [R[i] * 0.55, R[i] * 0.95 + 0.012, R[i + 1] * 0.5],
                "snow",
                3,
            )
        )


L = [
    (1.55, 0.55, 0.45, -0.1),
    (2.25, 2.9, 1.35, 0.05),
    (2.75, 4.6, 1.75, 0.18),
    (3.35, 1.1, 1.55, 0.30),
    (3.9, 3.4, 1.45, 0.12),
    (4.45, 5.5, 1.40, 0.40),
    (4.95, 2.1, 1.15, 0.35),
    (5.5, 4.1, 1.05, 0.55),
    (5.95, 0.3, 0.95, 0.45),
    (6.4, 2.8, 0.70, 0.7),
    (6.8, 5.0, 0.55, 0.6),
]
for z, a, l, rise in L:
    d = Vector((math.cos(a), math.sin(a), rise))
    p = ax(z)
    r0 = 0.030 + 0.026 * l
    k = Vector((-d.y, d.x, 0)) * rng.choice((1, -1))
    P = [
        p,
        p + d * l * 0.38 + k * 0.05 * l,
        p + d * l * 0.72 + k * 0.20 * l - Vector((0, 0, 0.10 * l)),
        p + d * l + k * 0.12 * l + Vector((0, 0, 0.10 * l)),
    ]
    R = [r0, r0 * 0.72, r0 * 0.45, 0.008]
    o.append(limb("lim", P, R, "snag", 4))
    snowline(P, R)
    if l > 0.9:
        for t_, s in ((1, 1), (2, -1)):
            q = P[t_]
            e = (d.normalized() * 0.55 + k.normalized() * s * 0.75 + Vector((0, 0, rng.uniform(-0.1, 0.45)))).normalized()
            m = l * rng.uniform(0.30, 0.46)
            W = [q, q + e * m * 0.55 + Vector((0, 0, 0.03)), q + e * m + Vector((0, 0, rng.uniform(-0.10, 0.16)))]
            o.append(limb("tw", W, [R[t_] * 0.75, R[t_] * 0.45, 0.005], "snag", 4))
            snowline(W[:2] + [W[2]], [R[t_] * 0.75, R[t_] * 0.45, 0.005])
for i in range(7):
    z = rng.uniform(0.8, 6.8)
    a = rng.random() * 6.28
    d = Vector((math.cos(a), math.sin(a), rng.uniform(-0.1, 0.3)))
    o.append(limb("stub", [ax(z) + d * 0.08, ax(z) + d * rng.uniform(0.26, 0.42)], [0.026, 0.012], "snag", 4, True))
o.append(drift(0.36, 0.36, 0.20, 14, 1, 6, spread=1.6))
o.append(
    limb(
        "plaster",
        [ax(z) + Vector((-0.145 + 0.012 * z, 0.05, 0)) for z in (0.3, 1.2, 2.3, 3.3)],
        [0.09, 0.075, 0.055, 0.01],
        "snow",
        5,
    )
)
join(o, "dead_tree")
col("trunk", (0.45, 0.45, 2.6), (0, 0, 1.3))
finish("dead_tree", 1500, views=("side", "front"), dist=15, shots=[("near", (1.4, -4.2, 1.65), (0, 0, 2.9), None, 1, 24)])
