"""Sawn spruce stump 0.6 m, root flare, growth rings, thick snow cushion."""

import sys, os

sys.path.insert(0, os.path.dirname(__file__))
from _kit import *

reset()
n = 18
H = 0.44


def r(t, h):
    f = max(0, 1 - h / 0.30)
    return (
        0.235 * (1 + 0.05 * nz(math.cos(t), math.sin(t), h, 2.2, 3))
        + f**2 * (0.10 + 0.055 * math.cos(5 * t + 0.6) + 0.03 * math.cos(2 * t))
        + 0.010 * math.cos(9 * t)
    )


V = [
    (r(t, h) * math.cos(t), r(t, h) * math.sin(t), h + (0 if h < H else 0.02 * math.cos(t)))
    for h in (-0.05, 0.08, 0.22, H)
    for t in (2 * math.pi * i / n for i in range(n))
]
o = [
    soft(
        mesh(
            "bark",
            V,
            [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(3) for i in range(n)],
            "bark",
        ),
        40,
    )
]
top = lambda q, dz: [
    (r(t, H) * q * math.cos(t), r(t, H) * q * math.sin(t), H + 0.02 * math.cos(t) * q + dz)
    for t in (2 * math.pi * i / n for i in range(n))
]
for a, b, m in ((1.0, 0.90, "bark_dark"), (0.90, 0, "wood_pale")):
    A = top(a, 0)
    B = top(b, 0.001) if b else [(0, 0, H)]
    o.append(
        mesh(
            "cut",
            A + B,
            [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] if b else [(i, (i + 1) % n, n) for i in range(n)],
            m,
        )
    )
# splinter ridge where the trunk tore off the saw cut
for i in range(4):
    x = -0.13 + i * 0.045
    o.append(
        mesh(
            "sp",
            [(x - 0.022, 0.10, H), (x + 0.022, 0.10, H), (x + 0.004 * i, 0.115, H + 0.05 + 0.035 * (i % 2)), (x, 0.135, H)],
            [(0, 1, 2), (1, 3, 2), (3, 0, 2)],
            "wood",
        )
    )
ring = [
    (
        0.035 + 0.225 * (1 + 0.10 * nz(math.cos(t), math.sin(t), 0, 1.5, 8)) * math.cos(t),
        0.055 + 0.185 * (1 + 0.10 * nz(math.cos(t), math.sin(t), 3, 1.5, 8)) * math.sin(t),
    )
    for t in (2 * math.pi * i / 16 for i in range(16))
]
o.append(
    snow_pad(
        "cap",
        ring,
        lambda x, y: H,
        0.155,
        4,
        0.16,
        0.022,
        rings=((0.94, -0.10), (None, 0.32), (0.93, 0.75), (0.62, 1.0)),
        scale=3,
    )
)
o.append(drift(0.34, 0.34, 0.13, 16, 1, 2, spread=1.5))
join(o, "stump")
col("stump", (0.52, 0.52, 0.56), (0, 0, 0.28))
finish("stump", 500, views=("front", "back"), dist=2.3)
