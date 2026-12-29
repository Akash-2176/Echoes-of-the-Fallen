# Routed timber station sign on two square posts, with a red CLOSED board screwed on later.
import sys, os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _kit import *

start(0.8)
g = G()
mat("sign_brown", "4A2E22", "matte")
mat("sign_brown2", "412820", "matte")
for s in (-1, 1):
    g.box((0.15, 0.15, 2.0), (s * 1.12, 0.06, 0.98), "wood_dark", b=0.012, cut=0.8, skip="-z")
    g.snow(0.15, 0.15, 0.09, (s * 1.12, 0.06, 1.98), step=1, over=0.025, sd=s, low=True)
# board of three planks with cut corners and a routed cream border
W, z0, z1 = 2.4, 0.78, 1.78
c = 0.11
h = (z1 - z0) / 3


def ch(z):
    return max(0, c - (z - z0), c - (z1 - z))


for k in range(3):
    a, b = z0 + k * h + 0.004, z0 + (k + 1) * h - 0.004
    zs = [a] + ([z0 + c] if k == 0 else [z1 - c] if k == 2 else []) + [b]
    P = [(W / 2 - ch(z), z) for z in zs]
    P = P + [(-x, z) for x, z in P[::-1]]
    n = len(P)
    y0, y1 = -0.055, -0.015
    g.add(
        [(x, y0, z) for x, z in P] + [(x, y1, z) for x, z in P],
        [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)],
        ("sign_brown", "sign_brown2", "sign_brown")[k],
    )


def loop(d, q=0.016):
    f = lambda i: [
        (W / 2 - c * 1.0 - i * 0.6, z1 - i),
        (W / 2 - i, z1 - c - i * 0.4),
        (W / 2 - i, z0 + c + i * 0.4),
        (W / 2 - c - i * 0.6, z0 + i),
    ]
    A, B = [p + [(-x, z) for x, z in p[::-1]] for p in (f(d), f(d + q))]
    n = 8
    V = [(x, -0.058, z) for x, z in A + B]
    g.add(V, [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], "paint_cream")


loop(0.035)
g.box((2.1, 0.012, 0.94), (0, -0.012, 1.28), "sign_brown2", cut=0.8)
y = -0.063
w1 = block_text(g, "ASHMOOR", 0.29, (0, y - 0.004, 1.385), gap=0.22)
w2 = g.text("RESEARCH STATION", 0.165, (0, y, 1.215), depth=0.0, bold=0.012, spacing=1.1, res=2)
print("MODEL text widths", w1, w2)
for s in (-1, 1):
    for z in (0.93, 1.6):
        g.box((0.03, 0.012, 0.03), (s * 1.10, -0.06, z), "steel", rot=(0, 0.785, 0))
# the later board: red, slightly crooked, over the lower edge
r = (0, math.radians(2.2), 0)
g.box((1.55, 0.03, 0.25), (0.10, -0.075, 0.86), "paint_red", rot=r, b=0.0, cut=0.8)
g.text(
    "CLOSED 1987", 0.17, (0.10, -0.095, 0.86), res=2, rot=(math.pi / 2, -r[1] * 0 + r[1], 0), depth=0.0, bold=0.014, spacing=1.08
)
for x in (-0.6, 0.8):
    g.box((0.022, 0.01, 0.022), (x, -0.092, 0.86 - (x - 0.1) * 0.038), "steel_dark")
# snow
g.snow(W - 0.2, 0.12, 0.10, (0, -0.02, z1), step=0.42, over=0.03, sd=2, drop=0.0)
g.ridge((-0.62, -0.085, 1.018), (0.05, -0.085, 0.992), 0.04, 0.022, 3, 2, arc=3)
for s in (-1, 1):
    g.lathe(
        [(0.42, -0.02), (0.24, 0.06), (0.1, 0.14), (0.075, 0.15)],
        (s * 1.12, 0.06, 0),
        "snow",
        9,
        wave=lambda j, k: 0.04 * nz(j * 0.8, k, s) * (k > 0),
    )
g.count()
g.obj("sign_ashmoor")
col("board", (2.45, 0.2, 2.0), (0, 0.0, 1.0))
finish("sign_ashmoor", 1500, samples=64, views=("front", "back", "face"), dist=4)
