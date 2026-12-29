# 200-litre oil drum used as a fire barrel: two rolling hoops, punched air holes, burning logs.
import sys, os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _kit import *

start(0.8)
g = G()
R = 0.29
N = 16
mat("burnt", "3A2C28", "matte")
mat("char", "191615", "matte")
mat("sooty", "2A2523", "matte")
L = [(R, 0.02), (R + 0.008, 0.03), (R, 0.05)]
g.lathe([(R + 0.012, 0.0), (R + 0.012, 0.03), (R, 0.04), (R, 0.27), (R + 0.016, 0.29), (R, 0.31)], m="burnt", n=N)
g.lathe([(R, 0.31), (R, 0.56), (R + 0.016, 0.58), (R, 0.60)], m="rust", n=N)
g.lathe([(R, 0.60), (R, 0.80)], m="burnt", n=N)
g.lathe([(R, 0.80), (R + 0.004, 0.875), (R + 0.014, 0.885), (R + 0.012, 0.9), (R - 0.006, 0.9)], m="sooty", n=N)
g.lathe([(R - 0.008, 0.9), (R - 0.012, 0.62)], m="char", n=N)
# air holes: glowing slots with a bent-out lip above
e = G()
for z, off in ((0.14, 0), (0.45, 0.5)):
    for k in range(4 if z < 0.3 else 3):
        A = 2 * math.pi * (k + off) / (4 if z < 0.3 else 3) - math.pi / 2 + 0.2
        c, s = math.cos(A), math.sin(A)
        q = 0.055 if z < 0.3 else 0.035
        P = lambda t, h, r: (r * c - t * s, r * s + t * c, z + h)
        r1 = R + 0.004
        e.add([P(-q, -0.03, r1), P(q, -0.03, r1), P(q * 0.75, 0.03, r1), P(-q * 0.75, 0.03, r1)], [(0, 1, 2, 3)], "glow_warm")
        g.add(
            [P(-q * 1.05, 0.028, r1), P(q * 1.05, 0.028, r1), P(q * 0.8, 0.05, r1 + 0.04), P(-q * 0.8, 0.05, r1 + 0.04)],
            [(0, 1, 2, 3)],
            "sooty",
        )
# coals
co = []
n = 10
e.lathe(
    [(0.27, 0.74), (0.20, 0.80), (0.10, 0.83)],
    m="glow_warm",
    n=n,
    cap=(0, 1),
    smooth=False,
    wave=lambda j, k: 0.035 * nz(j * 1.3, k * 2.1) * 2,
)
for i in range(7):
    A = i * 2.4
    r = 0.09 + 0.13 * ((i * 37) % 10) / 10
    g.box((0.09, 0.08, 0.07), (r * math.cos(A), r * math.sin(A), 0.815 - 0.12 * r), "char", rot=(A, 0.5 * i, A * 2))


# logs leaning out of the drum
def log(a, b, r, m="bark_dark"):
    a, b = Vector(a), Vector(b)
    g.pipe([a, b], r, m, 6, cap=False, smooth=False)
    d = (b - a).normalized()
    g.pipe([b, b + d * 0.006], r * 0.86, "wood_pale", 6, smooth=False)
    e.pipe([a + d * 0.05, a + d * 0.2], r * 1.04, "glow_warm", 6, cap=False, smooth=False)


log((0.1, 0.06, 0.70), (-0.25, 0.2, 1.22), 0.042)
log((-0.1, 0.0, 0.72), (0.36, 0.10, 1.16), 0.036)
log((0.03, -0.05, 0.74), (0.0, 0.33, 1.08), 0.034)
# melted ring: bare earth, then a soft snow bank
g.lathe([(0.46, 0.006), (0.27, 0.012)], m="earth", n=14)
g.lathe(
    [(0.85, -0.01), (0.66, 0.05), (0.5, 0.045), (0.42, 0.0)],
    m="snow",
    n=14,
    wave=lambda j, k: 0.03 * nz(j * 0.8, k) * (0 < k < 3),
)
g.count()
e.count()
g.obj("brazier")
e.obj("embers")
f = G()


def tongue(x, y, r, h, tw, sd):
    f.lathe([(r * 0.55, 0), (r, h * 0.22), (r * 0.62, h * 0.55), (0.004, h)], (x, y, 0), "glow_warm", 5, smooth=True)
    V, F = f.d[("glow_warm", True)]
    for i in range(len(V) - 20, len(V)):
        a = V[i]
        t = a[2] / h
        V[i] = (a[0] + tw * t * t + 0.03 * math.sin(t * 5 + sd), a[1] + 0.03 * math.cos(t * 4 + sd), a[2])


tongue(0, 0, 0.13, 0.46, 0.05, 0)
tongue(-0.11, -0.05, 0.085, 0.30, -0.05, 1)
tongue(0.12, -0.03, 0.09, 0.34, 0.06, 2)
tongue(0.02, 0.12, 0.08, 0.27, 0.0, 3.5)
o = f.obj("flames")
o.location = (0, 0, 0.80)
marker("at_light", (0, 0, 1.15))
col("drum", (0.6, 0.6, 0.9), (0, 0, 0.45))
preview_light((0, -0.0, 1.4), 30)
finish("brazier", 1000, samples=64, dist=2.6)
