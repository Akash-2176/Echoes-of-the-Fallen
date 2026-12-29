# Timber stringer footbridge. Deck top is z = 0; spans 7 m along Y.
import sys, os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _kit import *

start(1.0)
g = G()
L = 7.0
mat("plank_a", "8A6E54", "matte")
mat("plank_b", "6C523D", "matte")
# three log stringers on sill timbers
for x in (-0.68, 0, 0.68):
    g.pipe([(x, -3.45, -0.27), (x, -1.2, -0.27), (x, 1.2, -0.27), (x, 3.45, -0.27)], 0.15, "bark", 7)
for y in (-3.2, 3.2):
    g.box((2.3, 0.3, 0.3), (0, y, -0.55), "wood_dark", cut=1.2)
# deck planks with gaps, slightly uneven ends
n = 29
p = L / n
for i in range(n):
    y = -L / 2 + (i + 0.5) * p
    m = random.choice(["wood", "plank_a", "plank_b", "wood"])
    g.box(
        (1.96 + random.uniform(-0.05, 0.05), p - 0.022, 0.06),
        (random.uniform(-0.015, 0.015), y, -0.03),
        m,
        rot=(0, 0, random.uniform(-0.006, 0.006)),
        skip="-z" if i % 2 else "",
        cut=1.05,
    )
# posts, outrigger bearers, braces, rails
ys = [-3.3, -1.65, 0, 1.65, 3.3]
for y in ys:
    g.box((2.7, 0.13, 0.14), (0, y, -0.155), "wood_dark")
    for s in (-1, 1):
        g.box((0.12, 0.12, 1.36), (s * 0.96, y, 0.36), "wood_dark", b=0.0, cut=0.7)
        a = Vector((s * 1.28, y, -0.13))
        b = Vector((s * 1.01, y, 0.52))
        d = b - a
        g.box((0.07, 0.08, d.length), (a + b) / 2, "wood", rot=(0, math.atan2(d.x, d.z), 0), skip="-z+z")
        for z in (0.05, 0.62):
            g.lathe([(0.016, -0.0), (0.012, 0.015)], (s * 0.90, y, z), "steel_dark", 5, "X") if s > 0 else None
for s in (-1, 1):
    for k in range(4):
        g.box((0.05, 1.63, 0.13), (s * 0.875, (ys[k] + ys[k + 1]) / 2, 0.52), ("wood", "plank_a")[k % 2], cut=0.85, skip="")
    for a, b in ((-3.55, -0.01), (0.01, 3.55)):
        g.box((0.2, b - a, 0.06), (s * 0.96, (a + b) / 2, 1.07), "wood", cut=1.2)
# snow: caps on the rails, banks along the kerbs, trodden middle
for s in (-1, 1):
    g.ridge((s * 0.96, -3.5, 1.10), (s * 0.96, -0.1, 1.10), 0.2, 0.085, 6, s * 3)
    g.ridge((s * 0.96, -0.02, 1.10), (s * 0.96, 3.5, 1.10), 0.2, 0.085, 6, s * 7)
    g.drift((s * 0.70, -3.56, 0), (s * 0.70, 3.56, 0), 0.52, 0.10, 20, s * 2.3, amp=0.4, arc=6)
    g.ridge((s * 0.875, -3.2, 0.585), (s * 0.875, -0.05, 0.585), 0.045, 0.03, 4, s, arc=3)
    g.ridge((s * 0.875, 0.05, 0.585), (s * 0.875, 3.2, 0.585), 0.045, 0.03, 4, s * 4, arc=3)
g.count()
g.obj("bridge")
col("col_deck", (2.0, L, 0.3), (0, 0, -0.15))
col("col_rail_l", (0.24, L + 0.1, 1.35), (-0.96, 0, 0.55))
col("col_rail_r", (0.24, L + 0.1, 1.35), (0.96, 0, 0.55))
finish(
    "bridge",
    3000,
    samples=64,
    ground=False,
    dist=9,
    shots=[("walk", (0.1, -5.2, 1.65), (0, 0, 0.2), None, 1, 30), ("low", (4, -3.6, -0.35), (0, 0, 0.1), None, 1, 35)],
)
