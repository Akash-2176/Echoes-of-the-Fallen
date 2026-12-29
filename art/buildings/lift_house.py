# Concrete head building of the Ashmoor lift. Front -Y. Doors slide behind the front wall into its pocket.
import sys, os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _kit import *

start(1.1)
g = G()
F = 0.05
for n, h in (
    ("conc_a", "7F858B"),
    ("conc_b", "8A9095"),
    ("conc_c", "757B82"),
    ("car_wall", "8E979B"),
    ("car_low", "5E6B70"),
    ("stain", "666C70"),
):
    mat(n, h, "matte")
CM = ["conc_a", "conc_b", "conc_a", "conc_c"]
YF = -2.0
YB = 2.95
HB = 3.86
OW, OH = 1.1, 2.40  # front plane, back plane, body height, opening half width / height


# --- body: dark core with cast panels standing on it (shadow joints), tie holes
def panels(place, us, vs, hole=None, ties=True, mat_i=0, skip=""):
    for i in range(len(us) - 1):
        for j in range(len(vs) - 1):
            a, b, c, d = us[i], us[i + 1], vs[j], vs[j + 1]
            if hole and hole((a + b) / 2, (c + d) / 2):
                continue
            place((a + b) / 2, (c + d) / 2, b - a - 0.028, d - c - 0.028, CM[(i * 3 + j * 2 + mat_i) % 4], ties)


def front(u, v, w, h, m, ties):
    g.box((w, 0.06, h), (u, YF + 0.0, v), m, b=0.014, cut=0.75, skip="+y")
    if ties:
        for s in (-1, 1):
            for t in (-1, 1):
                g.add(
                    [
                        (u + s * (w / 2 - 0.17) + 0.021 * math.cos(a), YF - 0.0315, v + t * (h / 2 - 0.17) + 0.021 * math.sin(a))
                        for a in [k * math.pi / 2 for k in range(4)]
                    ],
                    [tuple(range(4))],
                    "steel_dark",
                )


us = [-4, -3.03, -2.06, -OW - 0.16, OW + 0.16, 2.06, 3.03, 4]
vs = [0, 1.28, OH + 0.16, HB]
panels(front, us, vs, lambda u, v: abs(u) < OW + 0.1 and v < OH)


def side(s):
    def f(u, v, w, h, m, ties):
        g.box((0.06, w, h), (s * 3.97, u, v), m, cut=1.25, skip="-x" if s > 0 else "+x")

    return f


sv = [0, 1.28, OH + 0.16, HB]
su = [YF - 0.03, -0.75, 0.5, 1.75, YB + 0.03]
panels(side(1), su, sv, mat_i=1)
panels(side(-1), su, sv, mat_i=2)
panels(
    lambda u, v, w, h, m, t: g.box((w, 0.06, h), (u, YB, v), m, cut=1.6, skip="-y"), [-4, -2, 0, 2, 4], [0, 1.28, OH + 0.16, HB]
)
g.box((7.88, 0.02, HB), (0, YB - 0.03, HB / 2), "steel_dark")
for s in (-1, 1):
    g.box((0.02, 4.9, HB), (s * 3.94, 0.47, HB / 2), "steel_dark")
    g.box((3.94 - OW, 0.02, HB), (s * (3.94 + OW) / 2, YF + 0.03, HB / 2), "steel_dark")
g.box((2 * OW, 0.02, HB - OH), (0, YF + 0.03, (HB + OH) / 2), "steel_dark")
# parapet and roof snow
g.box((8.08, 5.1, 0.10), (0, 0.475, HB + 0.05), "concrete_dark", b=0.02, cut=1.6)
g.snow(7.98, 5.0, 0.30, (0, 0.475, HB + 0.10), step=1.2, over=0.09, sd=1)
# lift motor room on the roof, louvres and a ladder
tx, ty, tw, td = 0, 0.75, 3.5, 2.9
tz0, tz1 = HB + 0.05, 4.70
for s in (-1, 1):
    g.box((0.10, td, tz1 - tz0), (s * tw / 2, ty, (tz0 + tz1) / 2), "conc_c", cut=1.5, skip="-z+z")
    g.box((tw, 0.10, tz1 - tz0), (tx, ty + s * td / 2, (tz0 + tz1) / 2), "conc_a", cut=1.2, skip="-z+z")
for x in (-0.95, 0.95):
    g.box((1.0, 0.06, 0.44), (x, ty - td / 2 - 0.045, 4.40), "steel_dark")
    for k in range(5):
        g.box((0.92, 0.07, 0.018), (x, ty - td / 2 - 0.085, 4.23 + k * 0.085), "paint_grey", rot=(0.7, 0, 0), skip="-x+x")
g.box((tw + 0.3, td + 0.3, 0.10), (tx, ty, tz1 + 0.05), "concrete_dark", b=0.02, cut=1.1)
g.snow(tw + 0.26, td + 0.26, 0.27, (tx, ty, tz1 + 0.09), step=0.8, over=0.07, sd=5)
# --- porch: two piers, a deep canopy, floor slab
for s in (-1, 1):
    g.box((0.36, 1.0, 2.90), (s * 3.05, -2.52, 1.45), "conc_b", b=0.03, cut=1.0)
    g.box((0.40, 1.04, 0.10), (s * 3.05, -2.52, 0.05), "concrete_dark")
g.box((6.9, 1.12, 0.26), (0, -2.55, 3.00), "conc_a", b=0.03, cut=0.7)
g.box((6.94, 0.04, 0.10), (0, -3.115, 3.02), "concrete_dark", cut=1.8)
g.snow(6.86, 0.98, 0.17, (0, -2.60, 3.13), step=0.6, over=0.07, sd=8, amp=0.10)
for x, l in ((-3.2, 0.22), (-2.6, 0.13), (-1.5, 0.19), (-0.4, 0.11), (0.9, 0.17), (2.2, 0.24), (2.75, 0.12), (3.3, 0.18)):
    g.lathe([(0.002, -l), (0.018, -0.02), (0.024, 0.03)], (x, -3.09, 2.89), "ice", 5)
g.box((6.6, 1.36, 0.10), (0, -2.67, 0.0), "concrete", cut=0.7, skip="-z")
# name: free-standing letters on a rail at the canopy edge
y = -2.98
zb = 3.36
g.box((5.3, 0.05, 0.05), (0, y + 0.05, zb - 0.03), "steel_dark", cut=1.4)
for x in (-2.5, -1.5, -0.5, 0.5, 1.5, 2.5):
    g.box((0.04, 0.04, 0.34), (x, y + 0.06, zb - 0.16), "steel_dark")
    g.pipe([(x, y + 0.06, zb + 0.30), (x, y + 0.32, zb - 0.16)], 0.012, "steel_dark", 4)
LW = block_text(g, "ASHMOOR", 0.66, (0, y, zb), depth=0.09, gap=0.24)
print("MODEL letters width", LW)
xs = -LW / 2
for c in "ASHMOOR":
    w = GLYPH[c][0] * 0.66
    a, b = (xs + 0.03, xs + w - 0.03)
    if c == "A":
        a, b = xs + w * 0.36, xs + w * 0.64
    if c in "OSR":
        a, b = xs + w * 0.18, xs + w * (0.72 if c == "R" else 0.82)
    if c in "HM":
        for q in (xs + 0.066, xs + w - 0.066):
            g.ridge((q - 0.075, y + 0.045, zb + 0.655), (q + 0.075, y + 0.045, zb + 0.655), 0.10, 0.06, 2, q, arc=4)
    else:
        g.ridge((a, y + 0.045, zb + 0.655), (b, y + 0.045, zb + 0.655), 0.10, 0.065, 3, xs, arc=4)
    xs += w + 0.24 * 0.66
# --- steel portal, indicator dial, call plate
pf = YF - 0.07
for s in (-1, 1):
    g.box((0.16, 0.40, OH + 0.10), (s * (OW + 0.08), YF + 0.13, (OH + 0.10) / 2), "paint_grey", b=0.012, cut=1.3)
g.box((2 * OW + 0.32, 0.40, 0.16), (0, YF + 0.13, OH + 0.08), "paint_grey", b=0.012, cut=1.3)
g.box((2 * OW, 0.42, 0.03), (0, YF + 0.14, F + 0.005), "steel", cut=1.1)
for k in (0, 1):
    g.box((2 * OW, 0.02, 0.012), (0, -1.67 + k * 0.06, F + 0.026), "steel_dark")
ix, iz = 0, 2.62
A = [math.pi * k / 12 for k in range(13)]


def fan(r, y, m, sc=1.0):
    g.add([(ix + r * math.cos(a), y, iz + r * math.sin(a) * sc) for a in A], [tuple(range(13))], m)


g.strip(
    [
        [(ix + r * math.cos(a), y_, iz + r * math.sin(a)) for a in A]
        for r, y_ in ((0.245, YF - 0.03), (0.245, YF - 0.075), (0.205, YF - 0.075), (0.205, YF - 0.05))
    ][::-1],
    "brass",
)
fan(0.206, YF - 0.05, "paint_cream")
g.box((0.49, 0.05, 0.03), (ix, YF - 0.055, iz - 0.012), "brass")
for i, a in enumerate((0.35, 0.96, 1.57, 2.18, 2.79)):
    c, s = math.cos(a), math.sin(a)
    p = lambda r, t: (ix + r * c - t * s, YF - 0.052, iz + r * s + t * c)
    g.quad(p(0.15, -0.008), p(0.195, -0.008), p(0.195, 0.008), p(0.15, 0.008), "ink")
a = 2.79
c, s = math.cos(a), math.sin(a)
g.add(
    [
        (ix + 0.016 * s, YF - 0.058, iz - 0.016 * c + 0.02),
        (ix - 0.016 * s, YF - 0.058, iz + 0.016 * c + 0.02),
        (ix + 0.17 * c, YF - 0.058, iz + 0.17 * s),
    ],
    [(0, 2, 1)],
    "paint_red",
)
g.lathe([(0.02, -0.012), (0.02, 0)], (ix, YF - 0.052, iz + 0.018), "brass", 8, "Y", cap=(1, 0))
cx = OW + 0.42
g.box((0.15, 0.025, 0.30), (cx, YF - 0.042, 1.20), "steel", b=0.005)
g.lathe([(0.032, -0.022), (0.036, 0)], (cx, YF - 0.055, 1.25), "paint_cream", 10, "Y", cap=(1, 0))
g.lathe([(0.016, -0.012), (0.016, 0)], (cx, YF - 0.055, 1.13), "steel_dark", 8, "Y", cap=(1, 0))
g.pipe([(cx, YF - 0.04, 1.35), (cx, YF - 0.04, 2.2), (cx, YF - 0.04, 2.86)], 0.014, "steel_dark", 5)
g.box((0.62, 0.02, 0.30), (-OW - 0.55, YF - 0.045, 1.62), "paint_cream", cut=0.4)
block_text(g, "LIFT", 0.12, (-OW - 0.55, YF - 0.057, 1.63), "ink", gap=0.25)
g.text("STATION STAFF ONLY", 0.042, (-OW - 0.55, YF - 0.057, 1.55), "ink", depth=0, bold=0.008)
# canopy lamp housing (the bulb is its own node), conduit
g.lathe([(0.20, 2.74), (0.17, 2.79), (0.10, 2.815), (0.10, 2.875)], (0, -2.5, 0), "paint_green", 14)
g.lathe([(0.10, 2.812), (0.165, 2.782), (0.195, 2.735)], (0, -2.5, 0), "paint_cream", 14)
g.pipe([(0.09, -2.5, 2.85), (cx, -2.5, 2.85), (cx, -2.06, 2.85)], 0.014, "steel_dark", 5)
# --- the lift car
X = 1.36
y0, y1 = -1.50, 1.10
CH = 2.42


def nx(z):
    return "car_low" if z < 1.0 else "car_wall"


zs = spans(F, CH, 0.5, 1.0)
ys = spans(y0, y1, 0.45)
for s in (-1, 1):
    pl = (lambda u, v, w: (X + w, u, v)) if s > 0 else (lambda u, v, w: (-X - w, -u, v))
    # inside skins, facing the passenger
    for j in range(len(zs) - 1):
        for i in range(len(ys) - 1):
            q = [(s * X, ys[i], zs[j]), (s * X, ys[i + 1], zs[j]), (s * X, ys[i + 1], zs[j + 1]), (s * X, ys[i], zs[j + 1])]
            g.quad(*(q if s < 0 else q[::-1]), nx((zs[j] + zs[j + 1]) / 2))
    g.box((0.03, y1 - y0, CH - F), (s * (X + 0.017), (y0 + y1) / 2, (CH + F) / 2), "car_wall", cut=1.3)
g.plate(spans(-X, X, 0.45), zs, lambda u, v: 1, lambda u, v, w: (u, y1 - w, v), 0.0, (lambda u, v: nx(v)), None, None)
g.plate(
    spans(-X, X, 0.34), spans(y0 - 0.0, y1, 0.33), lambda u, v: 1, lambda u, v, w: (u, v, F - w), 0.0, "steel_dark", None, None
)
g.plate(spans(-X, X, 0.6), spans(y0, y1, 0.5), lambda u, v: 1, lambda u, v, w: (-u, v, CH), 0.0, "car_wall", None, None)
for i in range(9):  # tread bars on the floor plate
    g.box((2.3, 0.022, 0.008), (0, y0 + 0.22 + i * 0.27, F + 0.003), "steel", skip="-z", cut=1.2)
for s in (-1, 1):
    for yy in (-0.85, -0.20, 0.45):
        g.box((0.018, 0.04, CH - F), (s * (X - 0.008), yy, (CH + F) / 2), "steel", cut=1.2)
    g.pipe([(s * (X - 0.07), y0 + 0.32, 0.98), (s * (X - 0.07), -0.2, 0.98), (s * (X - 0.07), y1 - 0.12, 0.98)], 0.02, "steel", 7)
    for yy in (y0 + 0.35, -0.2, y1 - 0.15):
        g.box((0.07, 0.03, 0.03), (s * (X - 0.035), yy, 0.98), "steel_dark")
    g.box((0.03, y1 - y0, 0.14), (s * (X - 0.014), (y0 + y1) / 2, F + 0.07), "steel_dark", cut=1.3)
    g.box((X - OW + 0.06, 0.06, CH - F), (s * (X + OW + 0.03) / 2, y0 + 0.02, (CH + F) / 2), "car_wall", cut=0.8)  # front returns
g.box((2 * X, 0.05, 0.05), (0, y0 - 0.0, CH - 0.02), "steel")
g.box((2 * OW + 0.1, 0.14, 0.03), (0, -1.55, OH + 0.02), "steel_dark")
g.box((2 * OW + 0.1, 0.16, 0.02), (0, -1.55, F), "steel")
for x in (-0.45, 0.45):
    g.box((0.04, 0.018, CH - F), (x, y1 - 0.008, (CH + F) / 2), "steel", cut=1.2)
g.pipe([(-X + 0.12, y1 - 0.07, 0.98), (0, y1 - 0.07, 0.98), (X - 0.12, y1 - 0.07, 0.98)], 0.02, "steel", 7)
g.box((2 * X, 0.03, 0.14), (0, y1 - 0.014, F + 0.07), "steel_dark", cut=1.3)
for x in (-0.9, 0, 0.9):
    g.box((0.03, 0.07, 0.03), (x, y1 - 0.035, 0.98), "steel_dark")
g.box((1.3, 0.74, 0.05), (0, -0.2, CH - 0.025), "steel", b=0.01)
# car control station, right wall near the doors; notice on the back wall
qy = -1.02
g.box((0.03, 0.30, 0.74), (X - 0.016, qy, 1.38), "brass", b=0.006)
for i in range(5):
    for d in (0, 1):
        g.box(
            (0.018, 0.036, 0.036),
            (X - 0.036, qy - 0.05 + d * 0.10, 1.16 + i * 0.085),
            "paint_cream" if d == 0 else "steel_dark",
            skip="+x",
        )
g.box((0.02, 0.20, 0.09), (X - 0.036, qy, 1.67), "plastic_black", skip="+x")
g.box((0.016, 0.05, 0.05), (X - 0.036, qy, 1.08), "paint_red", skip="+x")
g.box((0.52, 0.012, 0.36), (0, y1 - 0.014, 1.62), "paint_cream", skip="+y")
block_text(g, "LIFT", 0.07, (0, y1 - 0.022, 1.70), "ink", gap=0.25)
for i, w in enumerate((0.40, 0.34, 0.38, 0.26)):
    g.box((w, 0.002, 0.012), (-0.20 + w / 2, y1 - 0.0215, 1.64 - i * 0.038), "ink", skip="+y")
# --- extras outside: ladder, vent, pipes, drifts
for q in (1.15, 1.60):
    g.pipe([(4.17, q, 0.5), (4.17, q, 2.2), (4.17, q, 4.25), (3.95, q, 4.40)], 0.02, "steel_dark", 5)
for i in range(13):
    g.pipe([(4.17, 1.15, 0.65 + i * 0.28), (4.17, 1.60, 0.65 + i * 0.28)], 0.013, "steel_dark", 3, cap=False, smooth=False)
for z in (0.9, 2.2, 3.5):
    for q in (1.15, 1.60):
        g.box((0.2, 0.03, 0.03), (4.08, q, z), "steel_dark")
g.box((0.10, 1.0, 0.60), (-4.03, 0.3, 3.0), "paint_grey", b=0.012)
for k in range(6):
    g.box((0.05, 0.9, 0.02), (-4.085, 0.3, 2.78 + k * 0.09), "steel_dark", rot=(0, 0.6, 0), skip="-y+y")
g.pipe([(-4.08, 1.9, -0.02), (-4.08, 1.9, 2.0), (-4.08, 1.9, 3.80)], 0.055, "paint_grey", 8)
g.pipe([(-4.06, 2.15, -0.02), (-4.06, 2.15, 1.6), (-4.02, 2.15, 1.7)], 0.03, "steel_dark", 6)
g.drift((-4.0, YF - 0.03, 0), (-3.2, YF - 0.03, 0), 0.6, 0.42, 6, 1, side=-1)
g.drift((3.25, YF - 0.03, 0), (4.0, YF - 0.03, 0), 0.6, 0.45, 6, 2, side=-1)
g.drift((4.0, YF, 0), (4.0, YB, 0), 0.95, 0.55, 8, 3, side=-1)
g.drift((4, YB + 0.03, 0), (-4, YB + 0.03, 0), 1.0, 0.65, 11, 4, side=-1)
g.drift((-4.0, YB, 0), (-4.0, YF, 0), 0.95, 0.55, 8, 5, side=-1)
for s in (-1, 1):
    g.drift(
        (s * 2.85, -3.18, 0) if s < 0 else (0.95, -3.36, 0),
        (-0.95, -3.36, 0) if s < 0 else (2.85, -3.18, 0),
        0.55,
        0.13,
        6,
        s * 3 + 4,
    )
g.count()
g.obj("lift_house")
# --- sliding doors
for s, n in ((-1, "door_l"), (1, "door_r")):
    d = G()
    w = OW + 0.03
    cx_ = s * w / 2
    h = OH + 0.03 - F
    d.box((w - 0.006, 0.05, h), (cx_, 0, h / 2), "paint_blue", b=0.006, cut=0.62)
    for z, hh in ((0.52, 0.74), (1.98, 0.50)):  # pressed panels
        d.box((w - 0.24, 0.012, hh), (cx_, -0.028, z), "paint_blue")
        d.box((w - 0.24, 0.012, hh), (cx_, 0.028, z), "paint_blue")
    vx = cx_
    vz = 1.36
    for yy in (-1, 1):
        d.box((0.34, 0.014, 0.52), (vx, yy * 0.028, vz), "steel_dark", b=0.006)
        d.box((0.24, 0.008, 0.42), (vx, yy * 0.036, vz), "plastic_grey")
        for k in (-1, 0, 1):
            d.wire((vx + k * 0.07, yy * 0.0405, vz - 0.21), (vx + k * 0.07, yy * 0.0405, vz + 0.21), 0.004, "steel")
        for k in (-1, 0, 1):
            d.wire((vx - 0.12, yy * 0.0405, vz + k * 0.12), (vx + 0.12, yy * 0.0405, vz + k * 0.12), 0.004, "steel")
        d.box((w - 0.02, 0.006, 0.12), (cx_, yy * 0.026, 0.07), "steel")
    d.box((0.03, 0.056, h - 0.02), (s * 0.014, 0, h / 2), "rubber", cut=1.2)
    d.pipe(
        [(s * 0.10, -0.03, 0.95), (s * 0.10, -0.075, 0.97), (s * 0.10, -0.075, 1.18), (s * 0.10, -0.03, 1.20)], 0.012, "steel", 5
    )
    o = d.obj(n)
    o.location = (0, -1.645, F + 0.01)
b = G()
b.lathe([(0.03, -0.07), (0.055, -0.04), (0.05, 0.0), (0.03, 0.03)], m="glow_warm", n=9, cap=(1, 1))
o = b.obj("bulb")
o.location = (0, -2.5, 2.79)
b = G()
b.box((1.14, 0.58, 0.02), (0, 0, 0), "glow_warm", cut=0.6)
o = b.obj("car_light")
o.location = (0, -0.2, CH - 0.056)
marker("at_lamp", (0, -2.5, 2.62))
marker("at_inside", (0, -0.2, F))
marker("at_tess_a", (-2.0, -2.62, F))
marker("at_tess_b", (2.0, -2.62, F))
# --- colliders
col("col_floor", (6.6, 1.36, 0.3), (0, -2.67, F - 0.15))
col("col_car_floor", (2 * X, 3.15, 0.3), (0, -0.45, F - 0.15))
for s, n in ((-1, "l"), (1, "r")):
    col("col_wall_" + n, (4 - X, YB - YF + 0.06, 3.9), (s * (4 + X) / 2, (YB + YF) / 2, 1.95))
    col("col_jamb_" + n, (X - OW, 0.56, 2.6), (s * (X + OW) / 2, -1.75, 1.3))
    col("col_pier_" + n, (0.38, 1.02, 2.9), (s * 3.05, -2.52, 1.45))
col("col_back", (2 * X, YB - y1, 3.9), (0, (YB + y1) / 2, 1.95))
col("col_canopy", (6.9, 1.12, 0.4), (0, -2.55, 3.05))


def pose():
    for n, s in (("door_l", -1), ("door_r", 1)):
        bpy.data.objects[n].location.x = s * 1.08


preview_pose(pose)
preview_light((0, -2.5, 2.55), 60)
preview_light((0, -0.2, 2.2), 45)
finish(
    "lift_house",
    9000,
    samples=64,
    look=(0, -0.3, 2.2),
    dist=13,
    views=("front", "back", "face"),
    shots=[
        ("eye", (-1.6, -8.2, 1.65), (0, -1, 2.1), None, 1, 30),
        ("door", (0.3, -4.6, 1.65), (0, 0, 1.55), None, 1, 24),
        ("car", (0.0, -2.2, 1.65), (0.15, 1, 1.3), None, 1, 18),
        ("carout", (-0.7, 0.8, 1.65), (0.6, -2, 1.3), None, 1, 18),
    ],
)
