# Corrugated-iron generator shed: mono-pitch roof, timber frame, open doorway to the front (-Y).
import sys, os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _kit import *

start(1.0)
g = G()
X, Y = 2.4, 1.9
F = 0.05
for n, h in (
    ("zinc_a", "7E8A90"),
    ("zinc_b", "6F7B82"),
    ("zinc_c", "8B959A"),
    ("rusty", "6A4A3C"),
    ("in_a", "59636A"),
    ("in_b", "505A60"),
):
    mat(n, h, "matte")
ztop = lambda y: 2.66 - 0.105 * y  # roof line: high at the front, falls to the back


def sheet(A, B, z0, zt, mats, out, rows=2, amp=0.022, pitch=0.25, w=1.0, sd=0):
    """Corrugated wall from A to B; out = distance along the outward normal (right-hand side of A->B)."""
    A, B = Vector((*A, 0)), Vector((*B, 0))
    L = (B - A).length
    u = (B - A) / L
    n = Vector((u.y, -u.x, 0))
    N = max(1, round(L / pitch))
    st = N * 4
    segs = {}
    for i in range(st):
        segs.setdefault(int(i * L / st / w + sd), []).append(i)
    for k, ii in segs.items():
        cols = []
        for i in ii + [ii[-1] + 1]:
            p = A + u * (L * i / st) + n * (out + amp * (0, 1, 0, -1)[i % 4])
            a = z0(p) if callable(z0) else z0
            t = zt(p) if callable(zt) else zt
            cols.append([(p.x, p.y, a + (t - a) * j / rows) for j in range(rows + 1)])
        g.strip([[c[j] for c in cols] for j in range(rows + 1)], mats[k % len(mats)], True)


top = lambda p: ztop(p.y)
D = 0.72
DH = 2.25
OUT = ["zinc_a", "zinc_b", "zinc_a", "zinc_c", "rusty", "zinc_b", "zinc_a"]
f = -Y
walls = [
    ((-X, f), (-D, f), F, top),
    ((-D, f), (D, f), DH, top),
    ((D, f), (X, f), F, top),
    ((X, -Y), (X, Y), F, top),
    ((X, Y), (0.98, Y), F, top),
    ((0.98, Y), (0.40, Y), F, 1.25),
    ((0.98, Y), (0.40, Y), 1.95, top),
    ((0.40, Y), (-X, Y), F, top),
    ((-X, Y), (-X, 0.75), F, top),
    ((-X, 0.75), (-X, -0.25), F, 1.15),
    ((-X, 0.75), (-X, -0.25), 1.85, top),
    ((-X, -0.25), (-X, -Y), F, top),
]
for i, (a, b, z0, z1) in enumerate(walls):
    sheet(a, b, z0, z1, OUT, 0.04, 1 if z0 > 1 or z1 == 1.15 else 2, sd=i * 2 + 1)
    sheet(b, a, z0, z1, ["in_a", "in_b", "in_a"], 0.045, 1, sd=i)
# corner and opening trims
for x in (-X, X):
    for y in (-Y, Y):
        sx, sy = (1 if x > 0 else -1), (1 if y > 0 else -1)
        h = ztop(y)
        g.box((0.02, 0.16, h - F), (x + sx * 0.072, y, (h + F) / 2), "zinc_b", cut=2.7)
        g.box((0.16, 0.02, h - F), (x, y + sy * 0.072, (h + F) / 2), "zinc_b", cut=2.7)
for s in (-1, 1):
    g.box((0.10, 0.20, DH), (s * (D + 0.0), f, DH / 2 + F / 2), "wood_dark", b=0.008, cut=0.8)
g.box((2 * D + 0.26, 0.22, 0.13), (0, f, DH + 0.06), "wood_dark", b=0.008, cut=0.8)
# window with bars and frame
for z in (1.15, 1.85):
    g.box((0.18, 1.1, 0.05), (-X, 0.25, z), "wood_dark")
for y in (-0.25, 0.25, 0.75):
    g.box((0.16 if y != 0.25 else 0.05, 0.05, 0.72), (-X, y, 1.5), "wood_dark")
g.quad((-X - 0.02, -0.23, 1.17), (-X - 0.02, -0.23, 1.83), (-X - 0.02, 0.73, 1.83), (-X - 0.02, 0.73, 1.17), "glass")
g.snow(0.12, 1.12, 0.06, (-X - 0.08, 0.25, 1.175), step=0.5, low=True, over=0.02, sd=6)
# north window: looks across the grounds to the lift house
for z in (1.25, 1.95):
    g.box((0.66, 0.17, 0.05), (0.69, Y, z), "wood_dark")
for x in (0.40, 0.69, 0.98):
    g.box((0.05 if x != 0.69 else 0.03, 0.15 if x != 0.69 else 0.04, 0.70), (x, Y, 1.6), "wood_dark")
g.quad((0.42, Y + 0.01, 1.27), (0.96, Y + 0.01, 1.27), (0.96, Y + 0.01, 1.93), (0.42, Y + 0.01, 1.93), "glass")
g.snow(0.6, 0.11, 0.06, (0.69, Y + 0.1, 1.275), step=0.3, low=True, over=0.02, sd=9)
# intercom to the lift on the east wall
ix, iy, iz = X - 0.13, 1.42, 1.60
g.box((0.09, 0.25, 0.38), (ix, iy, iz), "paint_grey", b=0.012)
g.box((0.012, 0.20, 0.33), (ix - 0.049, iy, iz), "paint_cream", b=0.004)
for k in range(7):
    g.box((0.010, 0.14, 0.009), (ix - 0.058, iy, iz + 0.035 + k * 0.017), "steel_dark")
g.lathe([(0.022, -0.018), (0.026, 0)], (ix - 0.055, iy, iz - 0.06), "plastic_black", 10, "X", cap=(1, 0))
g.box((0.006, 0.12, 0.035), (ix - 0.058, iy, iz - 0.125), "paper")
g.pipe([(ix + 0.02, iy, iz - 0.19), (ix + 0.03, iy, 0.9), (ix + 0.03, iy, 0.2)], 0.012, "steel_dark", 5)
# timber frame inside
for x in (-1, 1):
    for y in (-1, 0, 1):
        yy = y * (Y - 0.10)
        xx = x * (X - 0.10)
        h = ztop(yy) - 0.12
        if x < 0 and y == 0:
            yy = -0.36
        g.box((0.09, 0.09, h - F), (xx, yy, (h + F) / 2), "wood", cut=0.9, skip="-z+z")
for z in (0.35, 2.18):
    g.box((2 * X - 0.3, 0.05, 0.09), (0, Y - 0.075, z), "wood", cut=2.2)
    g.box((0.05, 2 * Y - 0.3, 0.09), (X - 0.075, 0, z), "wood", cut=2.2)
    g.box((0.05, 2 * Y - 0.3, 0.09), (-X + 0.075, 0, z), "wood", cut=2.2)
for x in (-0.85, 1.0):
    g.box((0.09, 0.05, ztop(Y) - 0.1 - F), (x, Y - 0.075, (ztop(Y) - 0.1 + F) / 2), "wood", cut=0.9)
sl = math.atan(-0.105)
for x in (-2.28, -1.0, 0.2, 1.3, 2.28):
    g.box((0.06, 2 * Y, 0.13), (x, 0, ztop(0) - 0.06), "wood", rot=(sl, 0, 0), cut=2)
for y in (-1.75, -0.6, 0.6, 1.75):
    g.box((2 * X, 0.05, 0.05), (0, y, ztop(y) + 0.02), "wood_dark", cut=1.2)
# roof: corrugated sheet falling to the back, fascia, snow
R = lambda y: ztop(y) + 0.065
n = 20 * 4
rows = []
for y in (-2.16, 0, 2.16):
    rows.append([(-2.62 + 5.24 * i / n, y, R(y) + 0.022 * (0, 1, 0, -1)[i % 4]) for i in range(n + 1)])
g.strip(rows, "in_b", True)
g.box((5.24, 0.035, 0.16), (0, -2.15, R(-2.15) - 0.06), "wood_dark", cut=1.8)
g.box((5.24, 0.035, 0.10), (0, 2.15, R(2.15) - 0.05), "wood_dark", cut=1.8)
for s in (-1, 1):
    g.box((0.035, 4.3, 0.16), (s * 2.61, 0, R(0) - 0.05), "wood_dark", rot=(sl, 0, 0), cut=1.1)
g.snow(5.22, 4.32, 0.25, (0, 0, R(0) + 0.075), rot=(sl, 0, 0), over=0.09, step=0.68, sd=2, drop=0.05)
for x, l in ((-2.1, 0.20), (-1.7, 0.13), (-0.9, 0.24), (0.35, 0.15), (1.2, 0.22), (1.9, 0.12)):
    g.lathe([(0.002, -l), (0.016, -0.02), (0.02, 0.03)], (x, -2.19, R(-2.15) - 0.10), "ice", 5)
# flue: collects the generator's exhaust (at_smoke) and leaves through the roof
fx, fy = -1.07, 1.04
g.lathe([(0.13, 1.48), (0.05, 1.62), (0.05, 2.62)], (fx, fy, 0), "rust", 10)
g.lathe([(0.055, 2.6), (0.055, 3.25), (0.055, 3.27)], (fx, fy, 0), "rust", 10)
g.lathe([(0.12, 3.30), (0.02, 3.40)], (fx, fy, 0), "rust", 10, cap=(1, 1))
for k in range(3):
    a = k * 2.1
    g.box((0.012, 0.012, 0.12), (fx + 0.05 * math.cos(a), fy + 0.05 * math.sin(a), 3.27), "rust")
g.lathe([(0.18, R(fy) + 0.24), (0.12, R(fy) + 0.32), (0.056, R(fy) + 0.35)], (fx, fy, 0), "snow", 9)
g.box((0.02, 0.9, 0.02), (fx, fy + 0.42, 1.9), "steel_dark")
# floor
g.box((2 * X + 0.1, 2 * Y + 0.1, 0.10), (0, 0, 0), "concrete", cut=0.62, skip="-z")
g.box((1.5, 0.5, 0.08), (0, -Y - 0.26, 0.0), "concrete", cut=0.8, skip="-z")
g.lathe(
    [(0.5, F + 0.004), (0.22, F + 0.006)], (-0.5, 0.62, 0), "concrete_dark", 11, cap=(0, 1), wave=lambda j, k: 0, smooth=False
)  # old oil stain
# fuse panel board + conduit
bx = 1.45
g.box((0.75, 0.03, 1.02), (bx, Y - 0.115, 1.48), "wood", cut=0.4)
g.pipe(
    [
        (bx - 0.13, Y - 0.22, 1.13),
        (bx - 0.13, Y - 0.19, 0.95),
        (bx - 0.13, Y - 0.17, 0.30),
        (bx - 0.4, Y - 0.17, 0.16),
        (-0.1, Y - 0.17, 0.16),
        (-0.1, 1.2, 0.10),
    ],
    0.02,
    "steel_dark",
    6,
)
g.pipe(
    [
        (bx + 0.13, Y - 0.17, 1.12),
        (bx + 0.13, Y - 0.17, 0.98),
        (bx + 0.33, Y - 0.17, 0.98),
        (bx + 0.33, Y - 0.17, 2.30),
        (bx + 0.33, Y - 0.4, 2.42),
        (0, 0, 2.53),
    ],
    0.016,
    "steel_dark",
    6,
)
# shelf, cans, drum, tools
g.box((0.32, 1.25, 0.035), (X - 0.24, 0.55, 1.45), "wood", cut=0.6)
for y in (0.05, 1.05):
    g.box((0.26, 0.03, 0.03), (X - 0.22, y, 1.33), "steel_dark", rot=(0, 0.55, 0))
for y, h, r, m in ((0.05, 0.17, 0.055, "paint_green"), (0.20, 0.12, 0.06, "paint_cream"), (0.62, 0.20, 0.05, "steel_dark")):
    g.lathe([(r, 1.468), (r, 1.468 + h), (r * 0.9, 1.475 + h)], (X - 0.24, y, 0), m, 9, cap=(0, 1))
g.box((0.2, 0.34, 0.16), (X - 0.24, 0.92, 1.548), "wood_dark", b=0.008)
# the free place at .40 is for the film box
dx, dy = 2.0, -1.25
g.lathe(
    [
        (0.285, F),
        (0.285, 0.33),
        (0.30, 0.345),
        (0.285, 0.36),
        (0.285, 0.62),
        (0.30, 0.635),
        (0.285, 0.65),
        (0.285, 0.90),
        (0.295, 0.915),
        (0.27, 0.915),
        (0.27, 0.895),
    ],
    (dx, dy, 0),
    "paint_blue",
    14,
    cap=(0, 1),
)
g.lathe([(0.035, 0.895), (0.035, 0.925)], (dx - 0.14, dy, 0), "steel_dark", 6, cap=(0, 1))
for q, (jx, jy) in enumerate(((1.42, -1.62), (1.16, -1.60))):
    g.box((0.17, 0.33, 0.42), (jx, jy, F + 0.21), ("paint_green", "paint_grey")[q], rot=(0, 0, 0.1 * q), b=0.03)
    g.pipe(
        [(jx, jy - 0.10, F + 0.42), (jx, jy - 0.09, F + 0.47), (jx, jy + 0.06, F + 0.47), (jx, jy + 0.07, F + 0.42)],
        0.012,
        "steel_dark",
        5,
    )
tx = -X + 0.09
g.pipe([(tx, -1.2, 1.2), (tx, -1.2, 2.0)], 0.012, "steel", 5)
g.box((0.02, 0.09, 0.12), (tx, -1.2, 2.02), "steel")
g.box((0.03, 0.05, 1.35), (-X + 0.14, -1.55, 0.75), "wood_pale", rot=(0, -0.06, 0))
g.box((0.03, 0.24, 0.32), (-X + 0.18, -1.55, 0.24), "steel", rot=(0, -0.06, 0))
# door leaf slid open on its rail, plate over the doorway
rail = DH + 0.20
g.box((2.6, 0.03, 0.05), (1.0, f - 0.10, rail), "steel_dark", cut=1.3)

sheet((D + 0.12, f - 0.10), (D + 1.52, f - 0.10), 0.10, DH + 0.10, ["zinc_c", "zinc_a"], 0.02, 1, sd=1)
for z in (0.18, 1.15, 2.2):
    g.box((1.42, 0.03, 0.10), (D + 0.82, f - 0.165, z), "wood_dark", cut=1.2)
for s in (-0.68, 0.68):
    g.box((0.10, 0.032, 2.2), (D + 0.82 + s, f - 0.163, 1.2), "wood_dark", cut=1.2)
q = Vector((1.26, 0, 0.92))
g.box((q.length, 0.028, 0.09), (D + 0.82, f - 0.166, 1.67), "wood_dark", rot=(0, -math.atan2(0.92, 1.26), 0))
g.box((q.length, 0.028, 0.09), (D + 0.82, f - 0.166, 0.665), "wood_dark", rot=(0, -math.atan2(0.92, 1.26), 0))
for s in (-0.5, 0.5):
    g.box((0.05, 0.02, 0.22), (D + 0.82 + s, f - 0.19, rail - 0.06), "steel_dark")
    g.lathe([(0.05, -0.012), (0.05, 0.012)], (D + 0.82 + s, f - 0.135, rail + 0.04), "steel_dark", 9, "Y", cap=(1, 1))
g.box((1.05, 0.025, 0.22), (-1.50, f - 0.09, 1.75), "paint_cream", cut=0.6)
g.text("GENERATOR", 0.135, (-1.50, f - 0.105, 1.75), "ink", depth=0, bold=0.012, spacing=1.05)
# ground snow banked on the walls
g.drift((-X - 0.05, -Y - 0.07, 0), (-D - 0.15, -Y - 0.07, 0), 0.55, 0.34, 5, 1, side=-1)
g.drift((D + 0.2, -Y - 0.2, 0), (X + 0.05, -Y - 0.2, 0), 0.5, 0.26, 5, 2, side=-1)
g.drift((X + 0.07, -Y, 0), (X + 0.07, Y, 0), 0.7, 0.45, 8, 3, side=-1)
g.drift((X, Y + 0.07, 0), (-X, Y + 0.07, 0), 0.75, 0.5, 9, 4, side=-1)
g.drift((-X - 0.07, Y, 0), (-X - 0.07, -Y, 0), 0.65, 0.42, 8, 5, side=-1)
g.count()
g.obj("shed")
# pendant lamp (dead until the generator runs): `bulb` is its own node
l = G()
l.pipe([(0, -0.1, 2.60), (0, -0.1, 2.22)], 0.008, "rubber", 4)
l.lathe([(0.19, 2.06), (0.15, 2.12), (0.05, 2.17), (0.04, 2.24)], (0, -0.1, 0), "paint_green", 12, cap=(0, 1))
l.lathe([(0.05, 2.165), (0.145, 2.112), (0.185, 2.055)], (0, -0.1, 0), "paint_cream", 12)
l.obj("lamp_shade")
join([bpy.data.objects["shed"], bpy.data.objects["lamp_shade"]], "shed")
b = G()
b.lathe([(0.02, -0.05), (0.038, -0.03), (0.036, 0), (0.02, 0.035)], m="glow_warm", n=8, cap=(1, 1))
o = b.obj("bulb")
o.location = (0, -0.1, 2.10)
b = G()
b.lathe([(0.030, 0), (0.030, 0.02), (0.020, 0.042), (0.004, 0.05)], m="glow_red", n=10, cap=(1, 1))
o = b.obj("call_lamp")
o.location = (X - 0.14, 1.42, 1.80)
marker("at_phone", (X - 0.19, 1.42, 1.58))
marker("at_lamp", (0, -0.1, 2.0))
marker("at_generator", (-0.55, 0.75, F))
marker("at_fusebox", (bx, Y - 0.13 - 0.09, 1.13))
col("col_floor", (2 * X + 0.1, 2 * Y + 0.1, 0.3), (0, 0, F - 0.15))
col("col_step", (1.5, 0.5, 0.2), (0, -Y - 0.26, 0.04 - 0.1))
for n, s, a in (
    ("back", (5, 0.2, 2.8), (0, Y + 0.02, 1.4)),
    ("right", (0.2, 4, 2.8), (X + 0.02, 0, 1.4)),
    ("left", (0.2, 4, 2.8), (-X - 0.02, 0, 1.4)),
    ("front_l", (X - D, 0.25, 2.8), (-(X + D) / 2, -Y, 1.4)),
    ("front_r", (X - D, 0.35, 2.8), ((X + D) / 2, -Y - 0.05, 1.4)),
    ("lintel", (1.6, 0.25, 0.5), (0, -Y, 2.5)),
    ("drum", (0.6, 0.6, 0.95), (dx, dy, 0.5)),
    ("cans", (0.5, 0.36, 0.5), (1.29, -1.61, 0.3)),
    ("shelf", (0.36, 1.3, 0.4), (X - 0.24, 0.55, 1.55)),
):
    col(n, s, a)
preview_light((0, -0.1, 1.95), 45)
finish(
    "shed",
    6600,
    samples=64,
    shots=[
        ("eye", (0, -4.6, 1.65), (0, 0, 1.35), None, 1, 30),
        ("in", (0.55, -1.7, 1.65), (-0.4, 1.6, 1.2), None, 1, 20),
        ("in2", (-1.6, -1.4, 1.65), (2.2, 1.2, 1.1), None, 1, 20),
    ],
)
