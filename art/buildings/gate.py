# Double-leaf chain-link vehicle gate, 6 m between the outer faces of the posts. Leaves are separate nodes with hinge origins.
import sys, os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _kit import *

start()
PX = 2.91
HX = 2.78
z0, z1 = 0.14, 2.0
g = G()
for s in (-1, 1):
    g.pipe([(s * PX, 0, -0.02), (s * PX, 0, 1.2), (s * PX, 0, 2.36)], 0.083, "paint_grey", 12)
    g.lathe([(0.09, 2.35), (0.088, 2.385), (0.04, 2.42)], (s * PX, 0, 0), "steel_dark", 12, cap=(0, 1))
    g.lathe([(0.088, 2.40), (0.10, 2.44), (0.07, 2.50), (0.02, 2.52)], (s * PX, 0, 0), "snow", 12, cap=(0, 1))
    g.lathe([(0.24, -0.02), (0.24, 0.05), (0.20, 0.075)], (s * PX, 0, 0), "concrete", 10, cap=(0, 1))
    for z in (0.34, 1.78):  # strap and gudgeon
        g.lathe([(0.092, z - 0.035), (0.092, z + 0.035)], (s * PX, 0, 0), "steel_dark", 12)
        g.box((0.09, 0.05, 0.045), (s * (PX - 0.10), 0, z - 0.05), "steel_dark")
    g.lathe(
        [(0.75, -0.02), (0.5, 0.07), (0.3, 0.15), (0.1, 0.21)],
        (s * (PX - 0.02), 0.1, 0),
        "snow",
        11,
        wave=lambda j, k: 0.05 * nz(j * 0.8, k, s) * (k > 0),
    )
# electric gate operator, inside right: cabinet, conduit and a dead warning lamp on the post
OX = 3.11  # clear of the leaf when it swings in
g.box((0.34, 0.26, 0.62), (OX, 0.42, 0.36), "paint_green", b=0.014, cut=0.32)
g.box((0.40, 0.32, 0.05), (OX, 0.42, 0.02), "concrete")
g.box((0.22, 0.008, 0.12), (OX, 0.286, 0.50), "steel_dark")
g.snow(0.36, 0.28, 0.11, (OX, 0.42, 0.67), step=0.2, low=True, sd=3)
for i in range(4):
    g.box((0.20, 0.012, 0.012), (OX, 0.285, 0.22 + i * 0.04), "steel_dark", rot=(0.5, 0, 0))
g.pipe([(OX, 0.30, 0.62), (3.0, 0.18, 0.74), (PX + 0.02, 0.095, 0.87), (PX + 0.02, 0.095, 1.95)], 0.016, "steel_dark", 6)
g.box((0.12, 0.10, 0.10), (PX, 0.12, 2.0), "paint_grey", b=0.008)
g.lathe([(0.045, 2.05), (0.045, 2.14), (0.025, 2.17)], (PX, 0.12, 0), "plastic_grey", 8, cap=(0, 1))
g.count()
g.obj("gate")


def leaf(s):
    l = G()
    a, b = s * HX, s * 0.035
    r = 0.027
    A, B = min(a, b), max(a, b)
    zm = 1.05
    l.pipe([(a, 0, z0), (a, 0, z1), (b, 0, z1), (b, 0, z0)], r, "steel", 8, closed=True)
    l.pipe([(a, 0, zm), ((a + b) / 2, 0, zm), (b, 0, zm)], 0.02, "steel", 6, cap=False)
    l.pipe([(a, 0.012, z0), (b, 0.012, zm)], 0.016, "steel", 6, cap=False)
    l.pipe([(a, 0.012, zm), (b, 0.012, z1)], 0.016, "steel", 6, cap=False)
    # fabric, offset so it stays inside the frame
    chainlink(l, A + 0.02, B - 0.02, z0 + 0.02, z1 - 0.02, -0.022)
    for z in (0.34, 1.78):
        l.lathe([(0.022, z - 0.02), (0.022, z + 0.07)], (s * (HX + 0.035), 0, 0), "steel_dark", 7, cap=(1, 1))
        l.lathe([(0.033, z - 0.03), (0.033, z + 0.03)], (a, 0, 0), "steel_dark", 8)
        l.box((0.05, 0.03, 0.04), (s * (HX + 0.02), 0, z + 0.02), "steel_dark")
    # three strands on upright stubs
    for x in (a, (a + b) / 2, b):
        l.pipe([(x, 0, z1), (x, 0, z1 + 0.33)], 0.014, "steel_dark", 5)
    for z in (0.10, 0.205, 0.31):
        barbed(l, (A, -0.012, z1 + z), (B, -0.012, z1 + z), 0.2)
    # drop bolt at the meeting stile
    l.pipe([(b + s * 0.05, -0.035, 0.05), (b + s * 0.05, -0.035, 0.95), (b + s * 0.05, -0.075, 0.97)], 0.010, "steel_dark", 5)
    for z in (0.25, 0.7):
        l.box((0.05, 0.05, 0.03), (b + s * 0.045, -0.02, z), "steel_dark")
    l.ridge((A + 0.03, 0, z1 + 0.022), (B - 0.03, 0, z1 + 0.022), 0.06, 0.045, 8, s * 2, arc=4)
    l.ridge((A + 0.1, 0, zm + 0.016), (B - 0.1, 0, zm + 0.016), 0.045, 0.03, 7, s * 5, arc=3)
    if s < 0:
        x, z = -1.42, 1.38
        l.box((0.78, 0.012, 0.46), (x, -0.045, z), "paint_cream", b=0.0, cut=0.4)
        l.box((0.72, 0.006, 0.15), (x, -0.051, z + 0.12), "paint_red", skip="+y")
        l.text("NO ENTRY", 0.125, (x, -0.0555, z + 0.12), "paint_cream", depth=0, bold=0.012)
        l.text("GATE POWER OFF", 0.066, (x, -0.053, z - 0.035), "ink", depth=0, bold=0.01)
        l.text("REPORT TO GUARD HUT", 0.05, (x, -0.053, z - 0.135), "ink", depth=0, bold=0.008)
        for q in (-0.36, 0.36):
            for w in (-0.2, 0.2):
                l.box((0.018, 0.03, 0.018), (x + q, -0.042, z + w), "steel_dark")
        l.ridge((x - 0.37, -0.045, z + 0.225), (x + 0.37, -0.045, z + 0.225), 0.045, 0.035, 4, 3, arc=3)
    else:  # chain and padlock holding both stiles
        P = []
        for k in range(12):
            t = 2 * math.pi * k / 12
            P.append((0.085 * math.cos(t), 0.052 * math.sin(t), 1.22 + 0.03 * math.cos(t * 1) - 0.012 * math.sin(t * 3)))
        l.pipe(P, 0.011, "steel_dark", 5, closed=True)
        l.pipe([(-0.02, -0.055, 1.17), (-0.02, -0.058, 1.225), (0.025, -0.058, 1.225), (0.025, -0.055, 1.17)], 0.006, "steel", 5)
        l.box((0.075, 0.032, 0.075), (0.003, -0.056, 1.14), "brass", b=0.007)
    l.count()
    n = "leaf_l" if s < 0 else "leaf_r"
    o = l.obj(n, (s * (HX + 0.035), 0, 0))
    col("col_l" if s < 0 else "col_r", (HX - 0.02, 0.12, 2.3), (s * (HX / 2 + 0.01), 0, 1.2), parent=o)


leaf(-1)
leaf(1)
for s, n in ((-1, "l"), (1, "r")):
    col("col_post_" + n, (0.2, 0.2, 2.4), (s * PX, 0, 1.2))
col("operator", (0.4, 0.32, 0.75), (OX, 0.42, 0.37))


def pose():
    for n, a in (("leaf_l", -70), ("leaf_r", 70)):
        bpy.data.objects[n].rotation_euler = (0, 0, math.radians(-a))


preview_pose(pose)
finish(
    "gate",
    5000,
    samples=64,
    dist=8.5,
    shots=[("open", (1.2, -6, 1.65), (0, 0, 1.2), None, 1, 28)],
    views=("front", "back", "face"),
)
