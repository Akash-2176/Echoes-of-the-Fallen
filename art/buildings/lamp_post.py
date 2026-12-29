# Timber yard-light pole with a steel bracket and a radial-wave enamel reflector (1950s).
import sys, os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _kit import *

start()
g = G()
rows = [(0.125, -0.02), (0.118, 0.35), (0.11, 1.5), (0.10, 3.0), (0.088, 4.6), (0.085, 5.0)]
g.lathe(rows, m="wood_dark", n=9)
g.lathe([(0.085, 5.0), (0.05, 5.05)], m="wood", n=9, cap=(0, 1))
for z in (1.2, 4.93):
    g.lathe([(0.118 if z < 2 else 0.092, z - 0.025), (0.118 if z < 2 else 0.092, z + 0.025)], m="steel", n=9)  # steel bands
g.box((0.1, 0.012, 0.14), (0, -0.116, 1.72), "paint_cream", skip="+y")
g.text("G7", 0.07, (0, -0.124, 1.72), "ink", depth=0)
# bracket: horizontal arm, curved brace, wall plate
Z = 4.62
Y = -1.25
g.box((0.11, 0.03, 0.34), (0, -0.095, Z - 0.08), "steel_dark", b=0.006)
for z in (Z + 0.05, Z - 0.21):
    g.lathe([(0.017, 0.108), (0.017, 0.128)], (0, -0.24, z), "steel", 5, "Y", cap=(1, 0))
g.pipe([(0, -0.09, Z), (0, -0.6, Z + 0.03), (0, -1.05, Z + 0.05), (0, -1.2, Z + 0.02), (0, Y, Z - 0.07)], 0.026, "paint_grey", 6)
g.pipe([(0, -0.09, Z - 0.2), (0, -0.42, Z - 0.10), (0, -0.72, Z + 0.02)], 0.014, "paint_grey", 5)
# socket housing + radial wave reflector
c = (0, Y, 0)
g.lathe([(0.075, Z - 0.235), (0.072, Z - 0.19), (0.062, Z - 0.06), (0.036, Z - 0.03)], c, "paint_grey", 8, cap=(0, 1))
wv = lambda j, k: (0.02, 0.012, 0)[k] * (1 if j % 2 else -1)
g.lathe([(0.31, Z - 0.32), (0.22, Z - 0.265), (0.07, Z - 0.225)], c, "paint_green", 24, wave=wv)
g.lathe(
    [(0.05, Z - 0.24), (0.22, Z - 0.279), (0.31, Z - 0.324)],
    c,
    "paint_cream",
    24,
    wave=lambda j, k: (0, 0.012, 0.02)[k] * (1 if j % 2 else -1),
)
g.lathe([(0.034, Z - 0.275), (0.034, Z - 0.235)], c, "brass", 6)
# feed cable down the pole, conduit guard at the foot
g.pipe(
    [(0.0, -0.10, Z + 0.02), (0.06, -0.06, Z + 0.12), (0.075, -0.04, Z + 0.0), (0.09, -0.045, 3.0), (0.10, -0.05, 1.5)],
    0.008,
    "rubber",
    4,
)
g.pipe([(0.1, -0.05, 1.55), (0.113, -0.055, -0.02)], 0.022, "steel_dark", 6)
# snow
g.lathe([(0.075, 5.035), (0.1, 5.06), (0.085, 5.11), (0.03, 5.14)], m="snow", n=9, cap=(0, 1))
g.ridge((0, -0.2, Z + 0.022), (0, -1.1, Z + 0.055), 0.05, 0.045, 4, 2, arc=4)
g.lathe([(0.085, Z - 0.205), (0.17, Z - 0.225), (0.2, Z - 0.245)][::-1] + [(0.16, Z - 0.18), (0.075, Z - 0.14)], c, "snow", 10)
g.lathe(
    [(0.55, -0.02), (0.36, 0.04), (0.2, 0.13), (0.115, 0.2)], m="snow", n=10, wave=lambda j, k: 0.05 * nz(j * 0.7, k) * (k > 0)
)
g.count()
g.obj("lamp_post")
b = G()
b.lathe([(0.03, -0.0), (0.055, -0.05), (0.055, -0.085), (0.028, -0.118)][::-1], (0, 0, 0), "glow_warm", 8, cap=(1, 1))
o = b.obj("bulb")
o.location = (0, Y, Z - 0.265)
marker("at_light", (0, Y, Z - 0.42))
col("post", (0.24, 0.24, 5), (0, 0, 2.5))
finish(
    "lamp_post",
    1000,
    samples=64,
    dist=8.5,
    shots=[("detail", (1.1, -2.6, 3.7), (0, -0.75, 4.5), None, 1, 45), ("eye", (1.6, -4.2, 1.65), (0, -0.3, 3.0), None, 1, 24)],
)
