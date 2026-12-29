# Wall-mounted three-pole fuse switch box. Origin: bottom centre of its footprint, wall side at y = +0.09.
import sys, os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _kit import *

start(0.18)
g = G()
W, D, H = 0.5, 0.18, 0.7
t = 0.012
gr = "paint_grey"
mat("box_in", "8E9490", "matte")
mat("porcelain", "9C9B95", "gloss")
mat("label_green", "3F6A50", "matte")
yb = D / 2
yf = -D / 2 + 0.022
g.box((W, t, H), (0, yb - t / 2, H / 2), "box_in", cut=0.24)
for s in (-1, 1):
    g.box((t, yb - yf, H), (s * (W / 2 - t / 2), (yb + yf) / 2, H / 2), gr, cut=0.36)
for z in (t / 2, H - t / 2):
    g.box((W - 2 * t, yb - yf, t), (0, (yb + yf) / 2, z), gr)
for s in (-1, 1):  # mounting ears, conduits
    g.box((0.05, 0.008, 0.05), (s * 0.15, yb - 0.004, H + 0.02), gr)
    g.lathe([(0.008, -0.012), (0.008, 0)], (s * 0.15, yb - 0.008, H + 0.025), "steel_dark", 5, "Y", cap=(1, 0))
for x in (-0.13, 0.13):
    g.lathe([(0.034, -0.028), (0.034, 0.0)], (x, 0.01, 0), "steel_dark", 8, cap=(1, 0))
    g.pipe([(x, 0.01, -0.02), (x, 0.01, -0.10), (x, 0.045, -0.15)], 0.022, "steel_dark", 7)
# three fuse carriers; the middle fuse is gone
XS = (-0.135, 0, 0.135)
zc = 0.475
g.box((0.44, 0.02, 0.26), (0, yb - 0.035, zc), "plastic_black")
for k, x in enumerate(XS):
    g.box((0.10, 0.022, 0.23), (x, yb - 0.05, zc), "porcelain")
    for s in (-1, 1):
        z = zc + s * 0.047
        for q in (-1, 1):
            g.box((0.005, 0.045, 0.026), (x + q * 0.021, yb - 0.08, z), "brass", rot=(0, 0, q * 0.16))
        g.box((0.05, 0.008, 0.03), (x, yb - 0.062, z), "brass")
        g.lathe([(0.011, -0.008), (0.011, 0.0)], (x, yb - 0.061, zc + s * 0.098), "brass", 6, "Y", cap=(1, 0))
    if k != 1:
        y = yb - 0.085
        g.lathe([(0.017, zc - 0.034), (0.017, zc + 0.034)], (x, y, 0), "paper", 14)
        g.lathe([(0.0173, zc - 0.007), (0.0173, zc + 0.007)], (x, y, 0), "label_green", 14)
        for s in (-1, 1):
            g.lathe([(0.0195, zc + s * 0.047 - 0.015), (0.0195, zc + s * 0.047 + 0.015)], (x, y, 0), "brass", 14, cap=(1, 1))
# knife switch and wiring below
g.box((0.40, 0.018, 0.15), (0, yb - 0.026, 0.235), "porcelain")
for x in XS:
    for z in (0.185, 0.285):
        g.box((0.026, 0.03, 0.022), (x, yb - 0.05, z), "brass")
    g.box((0.007, 0.022, 0.13), (x, yb - 0.068, 0.235), "brass")
    g.pipe(
        [
            (x, yb - 0.05, 0.175),
            (x, yb - 0.055, 0.11),
            ((x + (0.13 if x > -0.1 else -0.13)) / 2, yb - 0.06, 0.06),
            ((0.13 if x > 0.1 else 0.11) if x > -0.1 else -0.13, 0.01, 0.01),
        ],
        0.007,
        ("rubber", "paint_red", "fabric_navy")[XS.index(x)],
        4,
    )
    g.pipe([(x, yb - 0.05, 0.295), (x, yb - 0.062, 0.325), (x, yb - 0.055, 0.36)], 0.007, "rubber", 4)
g.box((0.33, 0.016, 0.018), (0, yb - 0.082, 0.215), "plastic_black")
# main switch lever on the right-hand side
g.lathe([(0.032, 0), (0.032, 0.02)], (W / 2, 0.02, 0.30), "steel_dark", 8, "X", cap=(0, 1))
g.box((0.014, 0.026, 0.15), (W / 2 + 0.026, 0.02, 0.365), "steel")
g.box((0.022, 0.036, 0.07), (W / 2 + 0.026, 0.02, 0.45), "plastic_black", b=0.006)
g.obj("fusebox")
# cover: hinge on the left edge
c = G()
hy = -D / 2 + 0.011
hx = -W / 2
c.box((W + 0.012, 0.016, H + 0.012), (0, -D / 2 + 0.010, H / 2), gr, b=0.005, cut=0.36)
c.box((W - 0.12, 0.008, H - 0.13), (0, -D / 2, H / 2), gr, b=0.003)  # pressed panel
for z in (0.12, 0.58):
    c.pipe([(hx - 0.006, hy - 0.004, z - 0.045), (hx - 0.006, hy - 0.004, z + 0.045)], 0.010, "steel_dark", 6)
c.box((0.03, 0.02, 0.10), (W / 2 - 0.032, -D / 2 - 0.008, 0.36), "plastic_black", b=0.005)  # latch
c.box((0.15, 0.004, 0.15), (0, -D / 2 - 0.006, 0.47), "paint_cream", rot=(0, math.pi / 4, 0), skip="+y")
bolt = [(0.012, 0.062), (-0.036, -0.006), (-0.004, -0.006), (-0.014, -0.062), (0.036, 0.012), (0.004, 0.012)]
c.add([(x, -D / 2 - 0.0095, 0.47 + z) for x, z in bolt], [(0, 1, 2), (3, 4, 5), (0, 2, 5), (2, 3, 5)], "paint_red")
c.box((0.20, 0.003, 0.05), (0, -D / 2 - 0.006, 0.22), "paint_cream", skip="+y")
c.text("MAIN", 0.042, (0, -D / 2 - 0.0085, 0.22), "ink", depth=0)
c.box((0.24, 0.003, 0.30), (0, -D / 2 + 0.0205, 0.40), "paper", skip="-y")  # wiring card inside
for i in range(5):
    c.quad(
        (0.09, -D / 2 + 0.0225, 0.50 - i * 0.045),
        (-0.09 + 0.02 * (i % 2), -D / 2 + 0.0225, 0.50 - i * 0.045),
        (-0.09 + 0.02 * (i % 2), -D / 2 + 0.0225, 0.508 - i * 0.045),
        (0.09, -D / 2 + 0.0225, 0.508 - i * 0.045),
        "ink",
    )
o = c.obj("cover", (hx, hy, 0))
marker("at_fuse", (0, yb - 0.085, zc))
col("box", (W, D, H), (0, 0, H / 2))
preview_pose(lambda: setattr(bpy.data.objects["cover"], "rotation_euler", (0, 0, math.radians(-115))))
finish(
    "fusebox",
    1700,
    samples=96,
    ground=False,
    views=("front", "face"),
    shots=[("open", (0.35, -1.25, 0.75), (-0.12, 0, 0.36), None, 1, 45), ("open2", (0.1, -0.55, 0.55), (0, 0, 0.4), None, 1, 35)],
)
