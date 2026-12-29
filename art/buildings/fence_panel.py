# 3 m of chain-link security fence. Post in the middle, so panels tile edge to edge along X without doubled posts.
import sys, os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _kit import *

start()
g = G()
chainlink(g, -1.5, 1.5, 0.05, 2.0)
g.pipe([(0, 0.045, 0), (0, 0.045, 0.7), (0, 0.045, 1.4), (0, 0.045, 2.08)], 0.032, "steel_dark", 8)  # line post
g.pipe(
    [(-1.5, 0.045, 2.0), (-0.75, 0.045, 2.0), (0, 0.045, 2.0), (0.75, 0.045, 2.0), (1.5, 0.045, 2.0)],
    0.021,
    "steel_dark",
    6,
    cap=False,
)  # top rail
g.lathe([(0.04, 1.955), (0.042, 2.05), (0.03, 2.10)], (0, 0.045, 0), "steel", 8, cap=(True, True))  # post top / arm fitting
arm = [(0, 0.045, 2.06), (0, -0.045, 2.22), (0, -0.145, 2.395)]
g.pipe(arm, 0.02, "steel", 5)  # 45 degree outrigger towards the road
for i, f in enumerate((0.12, 0.52, 0.95)):
    p = Vector(arm[0]).lerp(Vector(arm[2]), f) + Vector((0, -0.012, 0.018))
    barbed(g, (-1.5, p.y, p.z), (1.5, p.y, p.z))
g.wire((-1.5, 0.006, 0.06), (1.5, 0.006, 0.06), 0.005, "steel")  # bottom tension wire
for z in (0.3, 0.75, 1.2, 1.65):
    g.pipe(
        [(-0.04, 0.01, z), (0, -0.012 + 0.0, z + 0.004), (0.04, 0.01, z), (0.03, 0.085, z), (-0.03, 0.085, z)],
        0.0035,
        "steel",
        3,
        closed=True,
        smooth=False,
    )
for x in (-1.2, -0.6, 0.6, 1.2):
    g.box((0.012, 0.05, 0.05), (x, 0.045, 2.0), "steel")
# snow: along the rail and the foot (same height at both ends, so it tiles)
for a, b, s in ((-1.5, -0.05, 1.0), (0.05, 1.5, 5.0)):
    g.ridge((a, 0.045, 2.02), (b, 0.045, 2.02), 0.05, 0.032, 5, s, ends=False, arc=4, amp=0.0)
g.ridge((0, 0.05, 2.085), (0, -0.13, 2.40), 0.045, 0.03, 2, 3, arc=4)
rows = []
for i in range(9):
    x = -1.5 + 3 * i / 8
    k = 1 + 0.45 * math.sin(2 * math.pi * i / 8) + 0.2 * math.cos(4 * math.pi * i / 8)
    w = 0.42
    rows.append([(x, -w, -0.01), (x, -w * 0.45, 0.07 * k), (x, 0.03, 0.15 * k), (x, w * 0.5, 0.08 * k), (x, w, -0.01)][::-1])
g.strip(rows, "snow", True)
g.count()
g.obj("fence_panel")
col("fence", (3, 0.12, 2.4), (0, 0.02, 1.2))
finish("fence_panel", 1500, samples=64, dist=5.2, shots=[("detail", (0.9, -1.6, 1.9), (0.1, 0, 2.0), None, 1, 45)])
