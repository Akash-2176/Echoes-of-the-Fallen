"""Old rounded Appalachian ridges all round, 700 m out: a wooded nearer line and a higher snowy one behind it."""

import sys, os

sys.path.insert(0, os.path.dirname(__file__))
from _kit import *

reset()
mat("ridge", "43566E", "matte")
o = []


def fbm(a, s, seed):
    return sum(nz(math.cos(a) * s * 2**k, math.sin(a) * s * 2**k, k * 3.1, 1, seed) * 0.5**k for k in range(5))


def ring(nm, n, R0, lo, hi, s, seed, depth):
    raw = [fbm(2 * math.pi * i / n, s, seed) for i in range(n)]
    a, b = min(raw), max(raw)
    H = [lo + (hi - lo) * ((r - a) / (b - a)) ** 1.15 for r in raw]
    rows = ((0, 0), (0.16, 0.30), (0.42, 0.62), (0.74, 0.88), (1.0, 1.0), (1.35, 0.70))
    V = []
    F = []
    M = []
    for q, h in rows:
        for i in range(n):
            t = 2 * math.pi * i / n
            sp = 0.17 * nz(math.cos(t) * 11, math.sin(t) * 11, h * 2, 1, seed + 4) * (0 < q < 1)
            w = 1 + 0.05 * nz(math.cos(t) * 4, math.sin(t) * 4, 0, 1, seed + 1)
            r = (R0 + depth * (q + sp * 1.6)) * w
            V.append((r * math.cos(t), r * math.sin(t), -12 if q == 0 else H[i] * (h + sp)))
    for j in range(len(rows) - 1):
        for i in range(n):
            F.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    m = mesh(nm, V, F, "ridge")
    soft(m, 60)
    return orient(m, lambda c: (-c.x, -c.y, 300))


o.append(ring("near", 110, 560, 28, 98, 2.6, 3, 95))
o.append(ring("far", 170, 690, 92, 220, 2.1, 11, 190))
L = common._lin
A, B, C_, D = L("1A2636"), L("2C3C52"), L("3A4C64"), L("95ABC2")


def shade(o, v, c):
    r = math.hypot(v.x, v.y)
    k = nz(v.x / 90, v.y / 90, v.z / 60, 1, 5)
    if r < 668:
        return lerp3(A, B, v.z / 95 + 0.5 * k)  # wooded, nearly black
    t = (v.z - 85) / 115 + 0.75 * k
    return lerp3(C_, D, t * t * (3 - 2 * t) if 0 < t < 1 else t)  # snow gathers on the high ground


tint(shade)
join(o, "ridge_far")
E_ = (0, 0, 1.7)
finish(
    "ridge_far",
    3000,
    ao=False,
    ground=False,
    views=(),
    shots=[(l, E_, (100 * x, 100 * y, 11), None, 1, 28) for l, x, y in (("n", 0, 1), ("e", 1, 0), ("s", 0, -1), ("w", -1, 0))]
    + [("top", (0, -1500, 900), (0, 0, 0), None, 1, 35)],
)
