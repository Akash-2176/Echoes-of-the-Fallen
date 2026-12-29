"""3 m logs stacked 1.2 m deep and high between stakes, snow on top."""

import sys, os

sys.path.insert(0, os.path.dirname(__file__))
from _kit import *

reset()
rng = random.Random(6)
o = []
R = 0.135
rows = []
z = R
for k, c in enumerate((4, 3, 4, 3)):
    for i in range(c):
        y = (i - (c - 1) / 2) * R * 2.06 + rng.uniform(-0.012, 0.012)
        rows.append((y, z + rng.uniform(-0.01, 0.01), R * rng.uniform(0.86, 1.02), k))
    z += R * 1.80
n = 8
for y, zz, r, k in rows:
    a = rng.uniform(-0.09, 0.09)
    L = 1.5 + rng.uniform(-0.07, 0.05)
    r2 = r * rng.uniform(0.82, 0.96)
    s0 = rng.random()
    A, B = (r, r2) if rng.random() < 0.5 else (r2, r)
    vs = []
    for x, q in ((-L + a, A), (0, (A + B) / 2), (L + a, B)):
        for i in range(n):
            t = 2 * math.pi * (i + s0) / n
            w = 1 + 0.05 * math.cos(3 * t + s0 * 9)
            vs.append((x, y + q * w * math.cos(t), zz + q * w * math.sin(t)))
    o.append(
        orient(
            soft(
                mesh(
                    "log",
                    vs,
                    [
                        (j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)
                        for j in (0, 1)
                        for i in range(n)
                    ],
                    rng.choice(("bark", "bark", "bark_dark")),
                ),
                40,
            ),
            lambda c: (0, c.y - y, c.z - zz),
        )
    )
    for x, q, s in ((-L + a, A, -1), (L + a, B, 1)):
        ring = [
            (x, y + q * f * math.cos(2 * math.pi * (i + s0) / n), zz + q * f * math.sin(2 * math.pi * (i + s0) / n))
            for f in (1, 0.86)
            for i in range(n)
        ]
        o.append(
            orient(
                mesh("rim", ring, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], "bark_dark"), lambda c: (s, 0, 0)
            )
        )
        o.append(
            orient(
                mesh(
                    "end",
                    [
                        (
                            x + s * 0.002,
                            y + q * f * math.cos(2 * math.pi * (i + s0) / n),
                            zz + q * f * math.sin(2 * math.pi * (i + s0) / n),
                        )
                        for f in (0.86, 0.40)
                        for i in range(n)
                    ],
                    [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)],
                    "wood_pale",
                ),
                lambda c: (s, 0, 0),
            )
        )
        o.append(
            orient(
                mesh(
                    "heart",
                    [
                        (
                            x + s * 0.002,
                            y + q * 0.40 * math.cos(2 * math.pi * (i + s0) / n),
                            zz + q * 0.40 * math.sin(2 * math.pi * (i + s0) / n),
                        )
                        for i in range(n)
                    ],
                    [tuple(range(n))],
                    "wood",
                ),
                lambda c: (s, 0, 0),
            )
        )
for x in (-1.0, 1.0):
    for s in (1, -1):
        o.append(limb("stake", [(x, s * 0.60, -0.1), (x + 0.01, s * 0.615, 1.22)], [0.036, 0.030], "wood_dark", 5, True))
top = lambda x, y: 1.02 - 0.50 * max(0, abs(y) - 0.22) ** 1.3
ring = []
for i in range(20):
    t = 2 * math.pi * i / 20
    c, s = math.cos(t), math.sin(t)
    ring.append(
        (
            1.44 * math.copysign(abs(c) ** 0.35, c) + 0.05 * nz(c, s, 0, 3),
            0.44 * math.copysign(abs(s) ** 0.45, s) + 0.05 * nz(c, s, 4, 3),
        )
    )
o.append(
    snow_pad(
        "cap",
        ring,
        top,
        0.17,
        2,
        0.22,
        0.03,
        rings=((1, -0.35), (None, 0.25), (0.95, 0.72), (0.72, 1.0), (0.35, 1.05)),
        scale=1.6,
    )
)
for s in (1, -1):  # snow caught in the steps of the stack and drifted at the foot
    q = [
        (1.22 * math.copysign(abs(math.cos(t)) ** 0.4, math.cos(t)), s * 0.50 + 0.085 * math.sin(t))
        for t in (2 * math.pi * i / 12 for i in range(12))
    ]
    o.append(
        snow_pad("ledge", q, lambda x, y: 0.60, 0.07, 3 + s, 0.3, 0.01, rings=((1, -0.3), (None, 0.3), (0.75, 0.9)), scale=2)
    )
o.append(drift(1.50, 0.62, 0.15, 26, 0.55, 3, spread=1.2))
join(o, "log_pile")
col("pile", (3.0, 1.2, 1.15), (0, 0, 0.575))
finish("log_pile", 2000, views=("front", "back"), dist=5.6)
