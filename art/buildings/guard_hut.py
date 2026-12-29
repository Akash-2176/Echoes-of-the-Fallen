# Guard hut in the fence line. Front door on -Y, open back doorway on +Y (hidden by false_wall at `at_wall`).
import sys, os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _kit import *

start(0.9)
g = G()
X, Y, T, F = 2.5, 2.0, 0.2, 0.05
for n, h in (
    ("sid_a", "4C6656"),
    ("sid_b", "466050"),
    ("sid_c", "526C5B"),
    ("brk_a", "6E4038"),
    ("brk_b", "633830"),
    ("brk_c", "7A483E"),
    ("brk_d", "55332D"),
    ("fl_a", "6B513D"),
    ("fl_b", "60473480"[:6]),
    ("fl_c", "745943"),
    ("dado", "5B7062"),
    ("cream", "C3B898"),
    ("ceil", "B5AC92"),
    ("trim", "D0C6AA"),
    ("iron", "2A2D31"),
    ("iron_b", "353A3F"),
    ("desk", "6E7B7C"),
    ("desk_top", "3E4A46"),
    ("box_b", "4A6480"),
    ("box_g", "557564"),
    ("box_r", "7C7468"),
    ("carton", "8A7358"),
    ("sheet", "737B80"),
):
    mat(n, h, "matte")
SILL = 0.92
CE = 2.50
WT = 2.72
# openings per wall: (u0,u1,v0,v1) in world x (front/back) or y (sides)
DOOR = (0.50, 1.70, 0, F + 2.17)
WF = (-1.80, -0.40, 1.02, 2.06)
BACK = (0.35, 1.45, 0, F + 2.15)
WW = (-1.55, -0.30, 1.02, 2.06)
WE = (-1.45, -0.35, 1.02, 2.06)
inside = lambda o, u, v: o[0] < u < o[1] and o[2] < v < o[3]


def wall(L, ops, place, ends):
    us = spans(-L, L, 0.56, *[q for o in ops for q in o[:2]], -L + T, L - T)
    vs = spans(0, WT, 0.6, F, 1.0, SILL, *[q for o in ops for q in o[2:]])
    g.plate(
        us,
        vs,
        lambda u, v: not any(inside(o, u, v) for o in ops),
        place,
        T,
        lambda u, v: "mortar" if v < SILL else "sid_b",
        lambda u, v: "dado" if v < 1.0 else "cream",
        "trim",
    )


P = {
    "S": lambda u, v, w: (u, -Y + w, v),
    "N": lambda u, v, w: (-u, Y - w, v),
    "W": lambda u, v, w: (-X + w, -u, v),
    "E": lambda u, v, w: (X - w, u, v),
}  # u runs left->right seen from outside
flip = lambda o: (-o[1], -o[0], o[2], o[3])
OPS = {"S": [DOOR, WF], "N": [flip(BACK)], "W": [flip(WW)], "E": [WE]}
LEN = {"S": X, "N": X, "W": Y, "E": Y}
for k in "SNWE":
    wall(LEN[k], OPS[k], P[k], 0)


# --- brick base and lapped boards, cut round the openings
def runs(k, v0, v1, m=0.0):
    r = [(-LEN[k], LEN[k])]
    for o in OPS[k]:
        if o[2] < v1 - 0.01 and o[3] > v0 + 0.01:
            q = []
            for a, b in r:
                if o[1] + m <= a or o[0] - m >= b:
                    q.append((a, b))
                    continue
                if o[0] - m > a:
                    q.append((a, o[0] - m))
                if o[1] + m < b:
                    q.append((o[1] + m, b))
            r = q
    return r


BR = ["brk_a", "brk_b", "brk_c", "brk_a", "brk_c", "brk_d"]
ch = SILL / 9
for k in "SNWE":
    p = P[k]
    for c in range(9):
        z = c * ch
        J = 0.006
        for a, b in runs(k, z, z + ch, 0.0):
            n = max(1, round((b - a) / 0.33))
            l = (b - a) / n
            xs = [a + l * i for i in range(n + 1)]
            if c % 2:
                xs = [a] + [x + l / 2 for x in xs[:-1]] + [b]
            for i in range(len(xs) - 1):
                u, v = xs[i] + J, xs[i + 1] - J
                g.quad(
                    p(u, z + J, -0.008),
                    p(v, z + J, -0.008),
                    p(v, z + ch - J, -0.008),
                    p(u, z + ch - J, -0.008),
                    random.choice(BR),
                )
    e = 0.1675
    n = int((WT - SILL - 0.05) / e) + 1
    for c in range(n):
        z = SILL + 0.05 + c * e
        zt = min(z + e + 0.012, WT)
        for a, b in runs(k, z, zt - 0.02):
            us = spans(a, b, 1.8)
            m = ("sid_a", "sid_b", "sid_c")[(c * 2 + ord(k)) % 3]
            g.strip([[p(u, z, -0.034) for u in us], [p(u, zt, -0.010) for u in us]], m)
            g.strip([[p(u, z, 0) for u in us], [p(u, z, -0.034) for u in us]], m)
    for a, b in runs(k, SILL - 0.02, SILL + 0.05, 0.075):  # stone course on top of the brick
        q0, q1 = p(a, SILL - 0.02, -0.045), p(b, SILL + 0.05, 0.0)
        c = [(q0[i] + q1[i]) / 2 for i in range(3)]
        s = [abs(q0[i] - q1[i]) for i in range(3)]
        g.box(s, c, "concrete", cut=1.6)
for sx in (-1, 1):
    for sy in (-1, 1):
        g.box(
            (0.11, 0.11, WT - SILL - 0.05),
            (sx * (X - 0.015), sy * (Y - 0.015), (WT + SILL + 0.05) / 2),
            "trim",
            cut=1.0,
            skip="-z+z",
        )


# --- openings: casings, windows
def bx(k, u0, u1, v0, v1, w0, w1, m, **kw):
    a, b = P[k](u0, v0, w0), P[k](u1, v1, w1)
    g.box([abs(a[i] - b[i]) for i in range(3)], [(a[i] + b[i]) / 2 for i in range(3)], m, **kw)


def casing(k, o, w0, w1, wd=0.08, bot=False, m="trim"):
    bx(k, o[0] - wd, o[0], o[2] if bot else max(o[2], F if w1 > 0 and w0 >= T - 0.01 else 0), o[3], w0, w1, m, cut=1.2)
    bx(k, o[1], o[1] + wd, o[2] if bot else max(o[2], F if w1 > 0 and w0 >= T - 0.01 else 0), o[3], w0, w1, m, cut=1.2)
    bx(k, o[0] - wd, o[1] + wd, o[3], o[3] + wd, w0, w1, m, cut=1.2)


def window(k, o, cols, snow=True):
    casing(k, o, -0.045, 0, bot=True)
    casing(k, o, T, T + 0.022, bot=True)
    bx(k, o[0] - 0.11, o[1] + 0.11, o[2] - 0.06, o[2], -0.09, 0.02, "trim", cut=1.0)
    bx(k, o[0] - 0.08, o[1] + 0.08, o[2] - 0.045, o[2], T - 0.02, T + 0.07, "trim", cut=1.0)
    a, b, c, d = o
    r = 0.035
    for q in ((a, a + r, c, d), (b - r, b, c, d)):
        bx(k, *q, 0.07, 0.12, "paint_grey")
    for q in ((a, b, c, c + r), (a, b, d - r, d)):
        bx(k, *q, 0.07, 0.12, "paint_grey")
    for i in range(1, cols):
        u = a + (b - a) * i / cols
        bx(k, u - 0.014, u + 0.014, c, d, 0.075, 0.115, "paint_grey")
    h = c + (d - c) * 0.66
    bx(k, a, b, h - 0.014, h + 0.014, 0.078, 0.112, "paint_grey")
    us = spans(a, b, 0.5)
    g.plate(us, [c, h, d], lambda u, v: 1, lambda u, v, w: P[k](u, v, 0.095), 0, "glass", None, None)
    for i in range(cols):  # snow blown into the pane corners
        u = a + (b - a) * i / cols + 0.014
        q = (b - a) / cols - 0.028
        t = 0.06 + 0.05 * nz(i, ord(k))
        V = [
            P[k](u, c + r, 0.07),
            P[k](u + q, c + r, 0.07),
            P[k](u + q, c + r + t * 2.0, 0.076),
            P[k](u + q * 0.62, c + r + t * 0.7, 0.066),
            P[k](u + q * 0.2, c + r + t * 0.55, 0.066),
            P[k](u, c + r + t * 1.3, 0.076),
        ]
        g.add(V, [(0, 1, 2, 3, 4, 5)], "snow")
    A, B = P[k](a - 0.08, c + 0.0, -0.042), P[k](b + 0.08, c + 0.0, -0.042)
    g.ridge(A, B, 0.09, 0.065, 5, ord(k), arc=4)


window("S", WF, 3)
window("W", flip(WW), 3)
window("E", WE, 2)
casing("S", DOOR, -0.045, 0, 0.085)
casing("S", DOOR, T, T + 0.022, 0.08)
for s in (0, 1):
    bx("S", (DOOR[0], DOOR[1] - 0.042)[s], (DOOR[0] + 0.042, DOOR[1])[s], 0, DOOR[3], -0.02, T + 0.005, "trim", cut=0.9)
bx("S", DOOR[0], DOOR[1], DOOR[3] - 0.042, DOOR[3], -0.02, T + 0.005, "trim")
bx("S", DOOR[0] + 0.04, DOOR[1] - 0.04, 0.0, F + 0.012, -0.03, T, "steel")
bo = flip(BACK)
casing("N", bo, -0.036, 0, 0.075)
casing("N", bo, T, T + 0.026, 0.075)
bx("N", bo[0], bo[1], 0, F + 0.006, -0.03, T, "wood_dark", cut=0.6)
# --- floor, skirting, ceiling
ix, iy = X - T, Y - T
NP = 12
pw = 2 * iy / NP
for i in range(NP):
    y = -iy + i * pw
    cut = [-ix, (-1.1, 0.5, -0.2, 1.3)[i % 4], ix]
    for a, b in zip(cut, cut[1:]):
        us = spans(a, b, 0.8)
        g.strip([[(u, y + 0.004, F) for u in us], [(u, y + pw - 0.004, F) for u in us]], random.choice(["fl_a", "fl_b", "fl_c"]))
g.quad((-ix, -iy, F - 0.004), (ix, -iy, F - 0.004), (ix, iy, F - 0.004), (-ix, iy, F - 0.004), "wood_dark")
g.box((2 * X + 0.16, 2 * Y + 0.16, 0.09), (0, 0, -0.005), "concrete", cut=0.9, skip="-z+z")


def skirt(a, b, ax, pos):
    if ax == "x":
        g.box((b - a, 0.018, 0.10), ((a + b) / 2, pos, F + 0.05), "trim", cut=1.2, skip="-z")
    else:
        g.box((0.018, b - a, 0.10), (pos, (a + b) / 2, F + 0.05), "trim", cut=1.2, skip="-z")


skirt(-ix, DOOR[0] - 0.08, "x", -iy + 0.009)
skirt(DOOR[1] + 0.08, ix, "x", -iy + 0.009)
skirt(-ix, BACK[0] - 0.075, "x", iy - 0.009)
skirt(BACK[1] + 0.075, ix, "x", iy - 0.009)
skirt(-iy, iy, "y", -ix + 0.009)
skirt(-iy, iy, "y", ix - 0.009)
for s in (-1, 1):
    None
g.plate(spans(-ix, ix, 0.6), spans(-iy, iy, 0.6), lambda u, v: 1, lambda u, v, w: (-u, v, CE), 0, "ceil", None, None)
for x in (-1.0, 1.0):
    g.box((0.10, 2 * iy, 0.10), (x, 0, CE - 0.05), "trim", cut=0.9, skip="+z")
# --- roof: rafter tails, deck, fascia, snow
sl = math.atan(-0.045)
R = lambda y: WT + 0.10 - 0.045 * y
RX, RY = 2.88, 2.40
g.box((2 * RX, 2 * RY, 0.10), (0, 0, R(0)), "wood_dark", rot=(sl, 0, 0), cut=0.95)
for i in range(9):
    x = -2.6 + i * 0.65
    for s in (-1, 1):
        g.box((0.06, 0.40, 0.09), (x, s * (Y + 0.19), R(s * (Y + 0.19)) - 0.09), "trim", rot=(sl, 0, 0))
for s in (-1, 1):
    g.box((2 * RX + 0.05, 0.035, 0.17), (0, s * (RY + 0.012), R(s * RY) - 0.01), "trim", cut=1.6)
    g.box((0.035, 2 * RY, 0.17), (s * (RX + 0.012), 0, R(0) - 0.01), "trim", rot=(sl, 0, 0), cut=1.6)
g.snow(2 * RX + 0.02, 2 * RY + 0.02, 0.31, (0, 0, R(0) + 0.065), rot=(sl, 0, 0), over=0.09, step=0.66, sd=4, drop=0.05)
for x, l in ((-2.62, 0.16), (-2.2, 0.25), (-0.2, 0.12), (0.25, 0.2), (2.1, 0.17), (2.6, 0.27)):
    g.lathe([(0.002, -l), (0.018, -0.02), (0.022, 0.03)], (x, -RY - 0.02, R(-RY) - 0.09), "ice", 5)
# --- outside dressing
g.box((1.7, 0.95, 0.11), (1.1, -Y - 0.50, -0.005), "concrete", cut=0.6, skip="-z")
g.drift((-2.62, -Y - 0.06, 0), (0.22, -Y - 0.06, 0), 0.75, 0.42, 8, 1, side=-1)
g.drift((1.9, -Y - 0.06, 0), (2.65, -Y - 0.06, 0), 0.6, 0.36, 4, 2, side=-1)
for s in (-1, 1):
    g.drift((s * (X + 0.06), -Y if s > 0 else Y, 0), (s * (X + 0.06), (Y if s > 0 else -Y), 0), 0.8, 0.46, 8, s * 3 + 5, side=-1)
g.drift((2.6, Y + 0.06, 0), (1.62, Y + 0.06, 0), 0.6, 0.34, 4, 6, side=-1)
g.drift((0.18, Y + 0.06, 0), (-2.6, Y + 0.06, 0), 0.75, 0.48, 7, 7, side=-1)
g.box((1.36, 0.03, 0.24), (-1.10, -Y - 0.06, 2.33), "paint_cream", cut=0.5)
block_text(g, "GUARD HUT", 0.125, (-1.10, -Y - 0.077, 2.268), "ink", gap=0.24)
g.box((0.30, 0.022, 0.40), (0.10, -Y - 0.055, 1.56), "paint_cream", cut=0.3)
g.box((0.30, 0.004, 0.10), (0.10, -Y - 0.068, 1.70), "paint_red", skip="+y")
g.text("STOP", 0.09, (0.10, -Y - 0.0715, 1.70), "paint_cream", depth=0, bold=0.01)
g.text("ALL VISITORS", 0.036, (0.10, -Y - 0.0675, 1.585), "ink", depth=0, bold=0.006)
g.text("SIGN IN HERE", 0.036, (0.10, -Y - 0.0675, 1.525), "ink", depth=0, bold=0.006)
# bulkhead lamp over the door (its glass is part of the shell; unlit), meter box with cable, stove pipe
g.box((0.20, 0.05, 0.13), (1.1, -Y - 0.06, 2.43), "iron", b=0.01)
g.box((0.14, 0.05, 0.08), (1.1, -Y - 0.10, 2.43), "plastic_grey", b=0.018)
g.box((0.13, 0.34, 0.46), (X + 0.10, 1.15, 1.55), "paint_grey", b=0.012)
g.pipe([(X + 0.09, 1.15, 1.78), (X + 0.09, 1.15, 2.3), (X + 0.09, 1.15, 2.64)], 0.02, "steel_dark", 5)
g.pipe([(X + 0.07, 1.15, 1.33), (X + 0.07, 1.15, 0.6), (X + 0.07, 1.15, -0.02)], 0.026, "steel_dark", 5)
g.lathe([(0.055, 0), (0.05, 0.02)], (X + 0.165, 1.15, 1.62), "plastic_grey", 9, "X", cap=(0, 1))
g.snow(0.15, 0.36, 0.08, (X + 0.10, 1.15, 1.785), step=0.4, low=True, sd=8)
sx, sy = -1.55, 1.28
g.lathe([(0.075, R(sy) - 0.05), (0.075, 3.42)], (sx, sy, 0), "iron_b", 10)
g.lathe([(0.14, 3.44), (0.03, 3.55)], (sx, sy, 0), "iron", 10, cap=(1, 1))
for i in range(3):
    a = 2.1 * i
    g.box((0.012, 0.012, 0.10), (sx + 0.068 * math.cos(a), sy + 0.068 * math.sin(a), 3.42), "iron")
g.lathe([(0.24, R(sy) + 0.33), (0.16, R(sy) + 0.40), (0.078, R(sy) + 0.42)], (sx, sy, 0), "snow", 10)
# ============ interior ============
# --- stove: pot-bellied cast iron on a hearth plate, pipe through the ceiling, shield on the wall
g.box((0.86, 0.86, 0.016), (sx, sy + 0.02, F + 0.008), "sheet", cut=0.45, skip="-z")
g.box((0.80, 0.012, 1.15), (sx, iy - 0.035, F + 0.62), "sheet", cut=0.6)
for q in (-0.34, 0.34):
    g.box((0.02, 0.03, 0.02), (sx + q, iy - 0.015, F + 0.95), "iron")
zb = F + 0.016
g.box((0.44, 0.44, 0.13), (sx, sy, zb + 0.17), "iron", b=0.018)
for a in (-1, 1):
    for b in (-1, 1):
        g.box((0.06, 0.06, 0.12), (sx + a * 0.18, sy + b * 0.18, zb + 0.055), "iron", rot=(b * -0.18, a * 0.18, 0))
g.box((0.22, 0.02, 0.075), (sx, sy - 0.225, zb + 0.17), "iron_b", b=0.004)
g.pipe(
    [
        (sx - 0.05, sy - 0.23, zb + 0.17),
        (sx - 0.05, sy - 0.265, zb + 0.17),
        (sx + 0.05, sy - 0.265, zb + 0.17),
        (sx + 0.05, sy - 0.23, zb + 0.17),
    ],
    0.007,
    "steel",
    4,
)
g.lathe(
    [
        (0.165, zb + 0.235),
        (0.185, zb + 0.26),
        (0.225, zb + 0.36),
        (0.235, zb + 0.45),
        (0.215, zb + 0.56),
        (0.165, zb + 0.66),
        (0.155, zb + 0.70),
        (0.20, zb + 0.72),
        (0.21, zb + 0.745),
    ],
    (sx, sy, 0),
    "iron",
    16,
    cap=(0, 1),
)
for z, r in ((0.36, 0.231), (0.555, 0.222)):
    g.lathe([(r, zb + z - 0.012), (r + 0.008, zb + z), (r, zb + z + 0.012)], (sx, sy, 0), "iron_b", 16)
g.lathe([(0.085, zb + 0.748), (0.085, zb + 0.76)], (sx - 0.0, sy - 0.09, 0), "iron_b", 10, cap=(0, 1))
g.pipe(
    [
        (sx - 0.03, sy - 0.09, zb + 0.765),
        (sx - 0.03, sy - 0.09, zb + 0.785),
        (sx + 0.03, sy - 0.09, zb + 0.785),
        (sx + 0.03, sy - 0.09, zb + 0.765),
    ],
    0.006,
    "steel",
    4,
)
dz = zb + 0.45
g.box((0.24, 0.035, 0.22), (sx, sy - 0.232, dz), "iron_b", b=0.012)
g.lathe([(0.016, 0), (0.016, 0.05)], (sx + 0.10, sy - 0.27, dz), "steel", 5)
g.box((0.10, 0.014, 0.02), (sx + 0.10, sy - 0.268, dz + 0.02), "steel")
for z in (-0.06, 0.06):
    g.box((0.03, 0.02, 0.035), (sx - 0.13, sy - 0.236, dz + z), "iron")
g.lathe([(0.075, zb + 0.745), (0.075, 1.5), (0.075, 1.52)], (sx, sy + 0.06, 0), "iron_b", 12)
g.lathe([(0.082, 1.50), (0.082, 1.56)], (sx, sy + 0.06, 0), "iron", 12)
g.lathe([(0.075, 1.55), (0.075, CE)], (sx, sy + 0.06, 0), "iron_b", 12)
g.lathe([(0.14, CE - 0.02), (0.14, CE - 0.002)], (sx, sy + 0.06, 0), "iron", 12, cap=(1, 0))
g.lathe([(0.08, 2.05), (0.08, 2.09)], (sx, sy + 0.06, 0), "iron", 12)
g.box((0.12, 0.008, 0.02), (sx + 0.09, sy + 0.06, 1.28), "steel")
# log crate and coal bucket
cx, cy = -2.03, 0.62
for s in (-1, 1):
    g.box((0.018, 0.52, 0.30), (cx + s * 0.19, cy, F + 0.16), "carton")
    g.box((0.38, 0.018, 0.30), (cx, cy + s * 0.26, F + 0.16), "carton")
for i, (dx, dz2) in enumerate(((-0.11, 0.09), (0.0, 0.08), (0.11, 0.09), (-0.06, 0.18), (0.06, 0.19), (0, 0.28), (0.115, 0.27))):
    g.pipe(
        [(cx + dx, cy - 0.22 + 0.02 * (i % 3), F + dz2 + 0.05), (cx + dx, cy + 0.21, F + dz2 + 0.05)],
        0.052,
        "bark",
        6,
        smooth=False,
        cap=False,
    )
    g.pipe(
        [(cx + dx, cy - 0.226 + 0.02 * (i % 3), F + dz2 + 0.05), (cx + dx, cy - 0.22 + 0.02 * (i % 3), F + dz2 + 0.05)],
        0.050,
        "wood_pale",
        6,
        smooth=False,
    )
g.lathe([(0.10, F), (0.14, F + 0.26), (0.13, F + 0.265), (0.10, F + 0.18)], (-2.05, 1.42, 0), "steel_dark", 10)
g.lathe([(0.115, F + 0.2), (0.05, F + 0.25)], (-2.05, 1.42, 0), "iron", 8, cap=(0, 1), smooth=False)
g.pipe(
    [(-2.05, 1.28, F + 0.25), (-2.05, 1.33, F + 0.36), (-2.05, 1.42, F + 0.40), (-2.05, 1.51, F + 0.36), (-2.05, 1.56, F + 0.25)],
    0.006,
    "steel",
    4,
)
# --- steel desk under the gate-side window
dy = -0.92
dxc = -1.86
dw = 0.74
dl = 1.52
top = 0.78
g.box((dw, dl, 0.035), (dxc, dy, top - 0.0175), "desk", b=0.008, cut=0.4)
g.box((dw - 0.05, dl - 0.05, 0.006), (dxc, dy, top + 0.001), "desk_top", cut=0.38, skip="-z")
g.box((dw - 0.06, dl - 0.06, 0.09), (dxc - 0.01, dy, top - 0.08), "desk", cut=0.5, skip="+z")
fx = dxc + dw / 2 - 0.035
for s, rows in ((-1, (0.14, 0.14, 0.14)), (1, (0.20, 0.24))):
    yc = dy + s * (dl / 2 - 0.23)
    h = sum(rows) + 0.02 * len(rows) + 0.01
    g.box((dw - 0.09, 0.40, h), (dxc - 0.015, yc, top - 0.125 - h / 2), "desk", cut=0.4)
    z = top - 0.135
    for r in rows:
        g.box((0.014, 0.36, r), (fx - 0.012, yc, z - r / 2), "desk", b=0.004)
        g.box((0.022, 0.11, 0.016), (fx + 0.004, yc, z - r * 0.32), "chrome")
        z -= r + 0.02
    for q in (-1, 1):
        g.box(
            (0.045, 0.045, top - 0.12 - F), (dxc + q * (dw / 2 - 0.07), dy + s * (dl / 2 - 0.055), (top - 0.12 + F) / 2), "desk"
        )
g.box((0.018, dl - 0.9, 0.40), (dxc - dw / 2 + 0.06, dy, top - 0.32), "desk")
g.box((0.014, 0.56, 0.055), (fx + 0.002, dy, top - 0.08), "desk", b=0.003)
D = top + 0.004
# on the desk: blotter, open log book, mug, pencils, tray, base radio with hand microphone, torch battery box
g.box((0.46, 0.66, 0.006), (dxc + 0.09, dy + 0.02, D + 0.003), "fabric_navy", skip="-z")


def flat(u, v, w, h, z, m, a=0, t=0.004):
    g.box((w, h, t), (u, v, z + t / 2), m, rot=(0, 0, a), skip="-z")


lb = (dxc + 0.03, dy - 0.52)
g.box((0.24, 0.34, 0.012), (*lb, D + 0.006), "fabric_navy", rot=(0, 0, 0.12), skip="-z")
for s in (-1, 1):
    flat(lb[0] - s * 0.082 * math.sin(0.12), lb[1] + s * 0.082 * math.cos(0.12), 0.22, 0.155, D + 0.012, "paper", 0.12, 0.012)
for s in (-1, 1):
    for i in range(5):
        flat(
            lb[0] - s * 0.082 * math.sin(0.12) - 0.07 + 0.032 * i,
            lb[1] + s * 0.082 * math.cos(0.12),
            0.004,
            0.12 - 0.02 * (i % 2),
            D + 0.0242,
            "ink",
            0.12,
            0.0008,
        )
g.lathe([(0.036, D), (0.040, D + 0.09), (0.034, D + 0.09), (0.030, D + 0.02)], (dxc - 0.20, dy - 0.28, 0), "paint_cream", 10)
g.lathe([(0.034, D + 0.07), (0.001, D + 0.071)], (dxc - 0.20, dy - 0.28, 0), "bark_dark", 10)
g.pipe(
    [
        (dxc - 0.20, dy - 0.243, D + 0.07),
        (dxc - 0.20, dy - 0.215, D + 0.06),
        (dxc - 0.20, dy - 0.215, D + 0.03),
        (dxc - 0.20, dy - 0.243, D + 0.02),
    ],
    0.006,
    "paint_cream",
    4,
)
g.lathe([(0.033, D), (0.033, D + 0.09)], (dxc - 0.27, dy - 0.42, 0), "steel_dark", 8, cap=(0, 0))
for i, m in enumerate(("paint_green", "paint_red", "ink")):
    g.pipe(
        [
            (dxc - 0.27, dy - 0.42, D + 0.01),
            (dxc - 0.27 + 0.03 * math.cos(i * 2.2), dy - 0.42 + 0.03 * math.sin(i * 2.2), D + 0.165),
        ],
        0.004,
        m,
        4,
        smooth=False,
    )
rxx, ry = dxc - 0.17, dy + 0.46
g.box((0.24, 0.40, 0.15), (rxx, ry, D + 0.082), "iron_b", b=0.01)
g.box((0.006, 0.37, 0.125), (rxx + 0.122, ry, D + 0.082), "steel")
g.box((0.004, 0.15, 0.09), (rxx + 0.126, ry - 0.095, D + 0.085), "iron", skip="-x")
for i in range(4):
    g.box((0.004, 0.13, 0.007), (rxx + 0.129, ry - 0.095, D + 0.055 + i * 0.02), "steel_dark", skip="-x")
g.lathe([(0.034, 0), (0.03, 0.02)], (rxx + 0.125, ry + 0.05, D + 0.095), "plastic_black", 10, "X", cap=(0, 1))
g.lathe([(0.018, 0), (0.016, 0.016)], (rxx + 0.125, ry + 0.125, D + 0.055), "plastic_black", 8, "X", cap=(0, 1))
g.box((0.004, 0.07, 0.035), (rxx + 0.126, ry + 0.125, D + 0.118), "paint_cream", skip="-x")
for q in (-0.14, 0.14):
    g.box((0.18, 0.02, 0.012), (rxx, ry + q, D + 0.004), "rubber")
g.pipe(
    [
        (rxx + 0.13, ry - 0.15, D + 0.03),
        (rxx + 0.20, ry - 0.17, D + 0.008),
        (rxx + 0.27, ry - 0.10, D + 0.008),
        (rxx + 0.30, ry - 0.02, D + 0.02),
    ],
    0.006,
    "rubber",
    4,
)
g.box((0.055, 0.085, 0.032), (rxx + 0.31, ry + 0.03, D + 0.017), "plastic_black", rot=(0, 0, -0.3), b=0.008)
g.pipe([(rxx - 0.05, ry + 0.15, D + 0.155), (rxx - 0.05, ry + 0.17, D + 0.55)], 0.003, "steel", 3, smooth=False)
# --- banker's chair, pushed back and half turned
ch = G()
cz = 0.46
ch.box((0.44, 0.42, 0.035), (0, 0, cz), "wood", b=0.012)
ch.box((0.36, 0.34, 0.03), (0, 0, cz - 0.03), "wood_dark")
ch.lathe([(0.05, 0.14), (0.045, 0.30), (0.028, 0.31), (0.028, cz - 0.04)], (0, 0, 0), "steel_dark", 9)
for i in range(4):
    a = math.pi / 4 + i * math.pi / 2
    c, s = math.cos(a), math.sin(a)
    ch.pipe([(0.03 * c, 0.03 * s, 0.17), (0.16 * c, 0.16 * s, 0.14), (0.27 * c, 0.27 * s, 0.075)], 0.026, "wood_dark", 5)
    ch.lathe([(0.028, -0.013), (0.028, 0.013)], (0.28 * c, 0.28 * s, 0.028), "iron", 8, "X", cap=(1, 1))
    ch.pipe([(0.28 * c, 0.28 * s, 0.03), (0.28 * c, 0.28 * s, 0.07)], 0.009, "steel", 4)
for s in (-1, 1):
    ch.pipe([(s * 0.19, 0.19, cz), (s * 0.20, 0.225, cz + 0.20), (s * 0.195, 0.255, cz + 0.42)], 0.018, "wood", 5)
for x in (-0.11, -0.037, 0.037, 0.11):
    ch.pipe([(x, 0.195, cz + 0.01), (x, 0.235, cz + 0.22), (x * 1.02, 0.262, cz + 0.38)], 0.010, "wood", 4)
rows = []
for z, r in ((cz + 0.36, 0), (cz + 0.46, 0.012)):
    rows.append(
        [(x, 0.235 + 0.05 * (1 - (x / 0.24) ** 2) + r, z) for x in (-0.24, -0.12, 0, 0.12, 0.24)]
        + [(x, 0.235 + 0.05 * (1 - (x / 0.24) ** 2) + r + 0.026, z) for x in (0.24, 0.12, 0, -0.12, -0.24)]
    )
ch.strip(rows, "wood", False, True)
ch.add(rows[1], [(0, 1, 8, 9), (1, 2, 7, 8), (2, 3, 6, 7), (3, 4, 5, 6)], "wood")
for s in (-1, 1):
    ch.pipe([(s * 0.198, 0.225, cz + 0.21), (s * 0.24, 0.08, cz + 0.21), (s * 0.23, -0.12, cz + 0.20)], 0.017, "wood", 5)
    ch.pipe([(s * 0.23, -0.10, cz + 0.20), (s * 0.20, -0.13, cz)], 0.013, "wood", 5)
M = Matrix.Translation((-1.06, -0.78, F)) @ Matrix.Rotation(math.radians(-62), 4, "Z")
for (m, sm), (V, Fc) in ch.d.items():
    g.add([M @ Vector(v) for v in V], Fc, m, sm)
# --- shelf unit with film boxes on the east wall
sx0 = ix - 0.17
y0, y1 = 0.42, 1.52
SH = [0.12, 0.58, 1.02, 1.42, 1.80]
for y in (y0, y1):
    for q in (-1, 1):
        g.box((0.035, 0.035, 1.86), (sx0 + q * 0.14, y, F + 0.93), "steel_dark", cut=1.0)
for z in SH:
    g.box((0.32, y1 - y0 + 0.03, 0.025), (sx0, (y0 + y1) / 2, F + z), "sheet", cut=0.4)
g.pipe([(sx0 + 0.15, y0, F + 0.2), (sx0 + 0.15, y1, F + 1.7)], 0.006, "steel_dark", 3, smooth=False)
g.pipe([(sx0 + 0.15, y1, F + 0.2), (sx0 + 0.15, y0, F + 1.7)], 0.006, "steel_dark", 3, smooth=False)


def filmbox(x, y, z, m, a=0.0, up=True):
    s = (0.042, 0.042, 0.062) if up else (0.062, 0.042, 0.042)
    g.box(s, (x, y, z + s[2] / 2), m, rot=(0, 0, a), skip="-z")
    g.box(
        (s[0] + 0.0012, s[1] + 0.0012, s[2] * 0.3) if up else (0.02, s[1] + 0.0012, s[2] + 0.0012),
        (x, y, z + s[2] * (0.34 if up else 0.5)),
        "paint_cream",
        rot=(0, 0, a),
        skip="-z+z" if up else "-z",
    )


zf = F + SH[2] + 0.0125  # the film shelf (1.08 m): loose boxes left and right, a clear spot in the middle for the pickup
k = 0
for r in range(3):
    for c in range(4):
        for h in range(2 if r else 1):
            filmbox(sx0 - 0.09 + c * 0.052, y0 + 0.10 + r * 0.052, zf + h * 0.062, ("box_b", "box_g", "box_b")[r], 0.0)
            k += 1
g.box((0.006, 0.40, 0.10), (sx0 - 0.166, y0 + 0.55, F + SH[2] - 0.045), "paper", skip="+x")
block_text(g, "FILM", 0.062, (sx0 - 0.1705, y0 + 0.55, F + SH[2] - 0.076), "ink", gap=0.28, rotz=-math.pi / 2)
for c, (a, b, r) in enumerate(((-0.07, 0.92, 0.2), (0.0, 0.96, -0.1), (-0.03, 1.02, 0.6))):
    filmbox(sx0 + a, y0 + b, zf, ("box_g", "box_b", "box_g")[c], r)
filmbox(sx0 - 0.02, y0 + 0.86, zf, "box_b", 0.3, False)


def carton(x, y, z, s, m="carton", a=0, lab=True):
    g.box(s, (x, y, z + s[2] / 2), m, rot=(0, 0, a), skip="-z")
    if lab:
        g.box(
            (0.003, s[1] * 0.5, s[2] * 0.35),
            (x - (s[0] / 2 + 0.001) * math.cos(a), y - (s[0] / 2 + 0.001) * math.sin(a), z + s[2] * 0.55),
            "paper",
            rot=(0, 0, a),
            skip="+x",
        )
    None


q = F + 0.0125
carton(sx0, y0 + 0.25, q + SH[0], (0.27, 0.38, 0.32))
carton(sx0, y0 + 0.72, q + SH[0], (0.27, 0.34, 0.25), "box_r", 0.05)
carton(sx0 + 0.01, y0 + 0.82, q + SH[1], (0.26, 0.36, 0.28), "carton", -0.06)
for i in range(6):
    m = ("fabric_navy", "box_r", "box_g", "fabric_navy", "box_r", "sid_a")[i]
    g.box((0.24, 0.055, 0.30), (sx0, y0 + 0.10 + i * 0.062, q + SH[1] + 0.15), m, rot=(0 if i < 5 else -0.12, 0, 0), skip="-z")
    g.box((0.003, 0.034, 0.08), (sx0 - 0.1215, y0 + 0.10 + i * 0.062, q + SH[1] + 0.20), "paper", skip="+x") if i < 5 else None
g.box((0.20, 0.30, 0.10), (sx0, y0 + 0.24, q + SH[3] + 0.05), "paint_green", b=0.01)
g.pipe(
    [
        (sx0, y0 + 0.17, q + SH[3] + 0.10),
        (sx0, y0 + 0.17, q + SH[3] + 0.13),
        (sx0, y0 + 0.31, q + SH[3] + 0.13),
        (sx0, y0 + 0.31, q + SH[3] + 0.10),
    ],
    0.006,
    "steel",
    4,
)
for i, (r, h, m) in enumerate(((0.045, 0.12, "steel"), (0.05, 0.10, "paint_cream"), (0.04, 0.14, "box_g"))):
    g.lathe([(r, 0), (r, h)], (sx0 + 0.02, y0 + 0.55 + i * 0.12, q + SH[3]), m, 9, cap=(0, 1))
carton(sx0, y0 + 0.36, q + SH[4], (0.26, 0.46, 0.20), "carton", 0.04)
g.lathe([(0.10, 0), (0.09, 0.12), (0.03, 0.13)], (sx0, y0 + 0.86, q + SH[4]), "iron_b", 10, cap=(0, 1))
# --- wall phone (north wall)
px, pz = -0.14, 1.45
py = iy
g.box((0.15, 0.018, 0.24), (px, py - 0.009, pz), "iron")
g.box((0.145, 0.075, 0.225), (px, py - 0.055, pz - 0.005), "plastic_black", b=0.022)
g.lathe([(0.050, -0.014), (0.054, 0)], (px + 0.012, py - 0.094, pz - 0.02), "plastic_black", 14, "Y", cap=(1, 0))
g.lathe([(0.020, -0.004), (0.020, 0)], (px + 0.012, py - 0.108, pz - 0.02), "paper", 10, "Y", cap=(1, 0))
for i in range(10):
    a = 0.5 + i * 0.5
    g.lathe(
        [(0.0075, -0.002), (0.0075, 0)],
        (px + 0.012 + 0.036 * math.cos(a), py - 0.108, pz - 0.02 + 0.036 * math.sin(a)),
        "steel",
        5,
        "Y",
        cap=(1, 0),
    )
hx = px - 0.055
g.pipe([(hx, py - 0.118, pz - 0.07), (hx, py - 0.126, pz + 0.02), (hx, py - 0.118, pz + 0.11)], 0.013, "plastic_black", 6)
for s, z in ((1, pz + 0.115), (-1, pz - 0.08)):
    g.lathe([(0.027, 0), (0.024, 0.028)], (hx, py - 0.125, z), "plastic_black", 9, "Y", cap=(1, 1))
C = [
    (
        hx + 0.012 * math.cos(t * 2.0) + 0.05 * math.sin(t / 24 * math.pi),
        py - 0.09 + 0.012 * math.sin(t * 2.0) + 0.05 * t / 24,
        pz - 0.10 - 0.30 * math.sin(t / 24 * math.pi) ** 0.8 * (1),
    )
    for t in range(25)
]
g.pipe(C, 0.004, "plastic_black", 3, cap=False, smooth=False)
g.pipe([(px, py - 0.008, pz + 0.12), (px, py - 0.008, CE)], 0.006, "trim", 4, smooth=False)
g.box((0.13, 0.004, 0.17), (px - 0.20, py - 0.004, pz + 0.02), "paper", skip="+y")
for i in range(6):
    g.box((0.09 - 0.015 * (i % 3), 0.002, 0.005), (px - 0.20, py - 0.0065, pz + 0.08 - i * 0.022), "ink", skip="+y")
# --- calendar, November 1987, last days crossed out
kx, kz = -0.72, 1.55
g.box((0.32, 0.006, 0.44), (kx, iy - 0.004, kz), "paper", skip="+y")
g.box((0.32, 0.002, 0.17), (kx, iy - 0.0085, kz + 0.135), "fabric_navy", skip="+y")
g.add(
    [
        (kx - 0.16, iy - 0.0105, kz + 0.05),
        (kx + 0.16, iy - 0.0105, kz + 0.05),
        (kx + 0.16, iy - 0.0105, kz + 0.09),
        (kx + 0.07, iy - 0.0105, kz + 0.165),
        (kx + 0.02, iy - 0.0105, kz + 0.115),
        (kx - 0.05, iy - 0.0105, kz + 0.19),
        (kx - 0.16, iy - 0.0105, kz + 0.10),
    ],
    [tuple(range(7))],
    "snow_shade",
)
g.text("NOV 1987", 0.045, (kx, iy - 0.0085, kz + 0.022), "ink", depth=0, bold=0.01)
for r in range(5):
    for c in range(7):
        if (r == 0 and c < 0) or r * 7 + c > 29:
            continue
        x, z = kx - 0.126 + c * 0.042, kz - 0.035 - r * 0.036
        d = r * 7 + c
        if d < 17:
            for s in (-1, 1):
                g.quad(
                    (x - 0.012, iy - 0.0085, z - s * 0.010 - 0.002),
                    (x + 0.012, iy - 0.0085, z + s * 0.010 - 0.002),
                    (x + 0.012, iy - 0.0085, z + s * 0.010 + 0.002),
                    (x - 0.012, iy - 0.0085, z - s * 0.010 + 0.002),
                    "paint_red" if d == 16 else "ink",
                )
        else:
            g.quad(
                (x - 0.011, iy - 0.0085, z - 0.009),
                (x + 0.011, iy - 0.0085, z - 0.009),
                (x + 0.011, iy - 0.0085, z + 0.009),
                (x - 0.011, iy - 0.0085, z + 0.009),
                "snow_shade",
            )
# --- coat rail with a left-behind parka and cap (south wall, between window and door)
wy = -iy
g.box((0.56, 0.022, 0.09), (0.05, wy + 0.011, 1.72), "wood", b=0.006)
for x in (-0.16, 0.0, 0.16, 0.27):
    g.pipe([(x, wy + 0.02, 1.70), (x, wy + 0.07, 1.70), (x, wy + 0.085, 1.735)], 0.007, "brass", 5)
    g.pipe([(x, wy + 0.02, 1.745), (x, wy + 0.055, 1.765)], 0.006, "brass", 4)
co = (-0.0, wy + 0.10)
prof = [
    (1.70, 0.05, 0.035),
    (1.66, 0.13, 0.06),
    (1.58, 0.21, 0.075),
    (1.35, 0.20, 0.085),
    (1.05, 0.21, 0.09),
    (0.86, 0.235, 0.095),
    (0.84, 0.225, 0.085),
]
rows = []
for z, w, d in prof[::-1]:
    rows.append(
        [
            (co[0] + w * math.cos(a) * (1 + 0.05 * math.sin(a * 5 + z * 3)), co[1] + d * (math.sin(a) + 0.1 * math.sin(a * 6)), z)
            for a in [2 * math.pi * j / 16 for j in range(16)]
        ]
    )
g.strip(rows, "fabric_navy", True, True)
g.add(rows[0], [tuple(range(16))[::-1]], "fabric_navy")
g.add(rows[-1], [tuple(range(16))], "fur")
for s in (-1, 1):
    g.pipe(
        [
            (co[0] + s * 0.15, co[1] + 0.0, 1.62),
            (co[0] + s * 0.215, co[1] + 0.03, 1.45),
            (co[0] + s * 0.235, co[1] + 0.045, 1.22),
            (co[0] + s * 0.225, co[1] + 0.05, 1.02),
        ],
        0.052,
        "fabric_navy",
        8,
        r2=0.045,
    )
    g.lathe([(0.05, 1.0), (0.05, 1.05)], (co[0] + s * 0.225, co[1] + 0.05, 0), "fabric_dark", 8, cap=(1, 1))
    g.box((0.12, 0.012, 0.13), (co[0] + s * 0.10, co[1] + 0.088, 1.08), "fabric_navy", b=0.004)
g.box((0.012, 0.01, 0.72), (co[0], co[1] + 0.094, 1.24), "steel_dark")
g.pipe(
    [
        (co[0] - 0.10, co[1] + 0.03, 1.66),
        (co[0] - 0.05, co[1] + 0.075, 1.62),
        (co[0] + 0.05, co[1] + 0.075, 1.62),
        (co[0] + 0.10, co[1] + 0.03, 1.66),
        (co[0] + 0.05, co[1] - 0.03, 1.71),
        (co[0] - 0.05, co[1] - 0.03, 1.71),
    ],
    0.035,
    "fur",
    6,
    closed=True,
)
# --- small things: clock, bin, mat, keys
cz = 2.27
g.lathe([(0.15, 0), (0.145, 0.035)], (-ix, -0.92, cz), "iron", 18, "X", cap=(0, 1))
g.lathe([(0.13, 0.0), (0.13, 0.002)], (-ix + 0.036, -0.92, cz), "paper", 18, "X", cap=(0, 1))
xk = -ix + 0.0395
for a, l, w in ((2.2, 0.07, 0.007), (0.75, 0.105, 0.005)):
    c, s = math.cos(a), math.sin(a)
    g.quad(
        (xk, -0.92 + s * w, cz - c * w),
        (xk, -0.92 + c * l + s * w, cz + s * l - c * w),
        (xk, -0.92 + c * l - s * w, cz + s * l + c * w),
        (xk, -0.92 - s * w, cz + c * w),
        "ink",
    )
for i in range(12):
    a = i * math.pi / 6
    c, s = math.cos(a), math.sin(a)
    g.quad(
        (xk, -0.92 + c * 0.105 + s * 0.004, cz + s * 0.105 - c * 0.004),
        (xk, -0.92 + c * 0.122 + s * 0.004, cz + s * 0.122 - c * 0.004),
        (xk, -0.92 + c * 0.122 - s * 0.004, cz + s * 0.122 + c * 0.004),
        (xk, -0.92 + c * 0.105 - s * 0.004, cz + s * 0.105 + c * 0.004),
        "ink",
    )
g.lathe([(0.11, F), (0.14, F + 0.30), (0.13, F + 0.30), (0.10, F + 0.05)], (-1.30, -1.58, 0), "steel_dark", 12)
for i in range(3):
    g.box(
        (0.09, 0.07, 0.06),
        (-1.30 + 0.03 * i - 0.03, -1.58 + 0.03 * (i % 2), F + 0.20 + 0.03 * i),
        "paper",
        rot=(i, 0.5 * i, i * 2),
    )
g.box((0.95, 0.55, 0.014), (1.10, -1.42, F + 0.007), "iron_b", cut=0.5, skip="-z")
# --- ceiling lamp over the desk side
lx, ly = -1.18, -0.55
g.pipe([(lx, ly, CE), (lx, ly, 2.24)], 0.007, "iron", 4)
g.lathe([(0.05, CE - 0.03), (0.05, CE)], (lx, ly, 0), "iron", 8, cap=(1, 0))
g.lathe([(0.20, 2.06), (0.16, 2.13), (0.055, 2.18), (0.04, 2.25)], (lx, ly, 0), "paint_green", 16, cap=(0, 1))
g.lathe([(0.05, 2.172), (0.155, 2.122), (0.195, 2.055)], (lx, ly, 0), "paint_cream", 16)
g.count()
g.obj("guard_hut")
b = G()
b.lathe([(0.018, -0.055), (0.038, -0.03), (0.036, 0), (0.02, 0.035)], m="glow_warm", n=9, cap=(1, 1))
o = b.obj("bulb")
o.location = (lx, ly, 2.105)
# glow behind the stove door slots
e = G()
for i in range(4):
    e.box((0.15, 0.006, 0.013), (0, 0, -0.055 + i * 0.034), "glow_warm", skip="+y")
o = e.obj("embers")
o.location = (sx, sy - 0.2505, dz)
# --- front door: hinge on the right jamb, opens into the room (rotation about up by -90 degrees)
d = G()
W = 1.106
H = 2.105
tk = 0.045
z0 = F + 0.015
st = 0.11
wz0, wz1 = 1.10, 1.92
for a, b_ in ((0, st), (W - st, W)):
    d.box((b_ - a, tk, H), (-(a + b_) / 2, 0, H / 2), "paint_green", cut=0.6)
for a, b_ in ((0, 0.24), (0.86, wz0), (wz1, H)):
    d.box((W - 2 * st, tk, b_ - a), (-W / 2, 0, (a + b_) / 2), "paint_green", cut=0.45)
d.box((W - 2 * st, 0.018, 0.62), (-W / 2, 0, 0.55), "sid_c", cut=0.45)
for s in (-1, 1):
    d.box((W - 2 * st - 0.10, 0.012, 0.52), (-W / 2, s * 0.012, 0.55), "sid_c", b=0.005)
d.box((W - 2 * st, 0.006, wz1 - wz0), (-W / 2, 0, (wz0 + wz1) / 2), "glass", skip="-x+x-z+z")
d.box((0.026, 0.03, wz1 - wz0), (-W / 2, 0, (wz0 + wz1) / 2), "paint_green")
d.box((W - 2 * st, 0.03, 0.026), (-W / 2, 0, (wz0 + wz1) / 2), "paint_green")
for s in (-1, 1):
    d.box((W - 0.04, 0.004, 0.20), (-W / 2, s * (tk / 2 + 0.002), 0.12), "steel", cut=0.6)
    d.box((0.055, 0.006, 0.19), (-W + st / 2, s * (tk / 2 + 0.003), 1.0), "brass")
    d.pipe(
        [
            (-W + st / 2, s * (tk / 2), 1.02),
            (-W + st / 2, s * (tk / 2 + 0.05), 1.02),
            (-W + st / 2 + 0.12, s * (tk / 2 + 0.055), 1.015),
        ],
        0.010,
        "brass",
        6,
    )
    d.lathe([(0.010, -0.004), (0.010, 0.004)], (-W + st / 2, s * (tk / 2 + 0.006), 0.95), "iron", 6, "Y", cap=(1, 1))
for z in (0.25, 1.05, 1.85):
    d.pipe([(0.004, tk / 2 + 0.004, z - 0.05), (0.004, tk / 2 + 0.004, z + 0.05)], 0.009, "steel", 6)
    d.box((0.07, 0.004, 0.09), (-0.035, tk / 2 + 0.002, z), "steel")
d.count()
o = d.obj("door_front")
o.location = (DOOR[1] - 0.047, -iy - 0.0 + 0.0 - tk / 2 + 0.004, z0)
marker("at_lamp", (lx, ly, 1.98))
marker("at_stove", (sx, sy - 0.30, dz))
marker("at_camera", (dxc + 0.17, dy + 0.09, D + 0.006))
marker("at_note", (dxc + 0.16, dy - 0.20, D + 0.006))
marker("at_film", (sx0 - 0.05, y0 + 0.55, zf))
marker("at_wall", ((BACK[0] + BACK[1]) / 2, Y - T / 2, F))
# --- colliders
wx = lambda n, a, b, y: col(n, (b - a, T + 0.02, WT), ((a + b) / 2, y, WT / 2))
col("col_floor", (2 * X, 2 * Y, 0.3), (0, 0, F - 0.15))
col("col_step", (1.7, 0.95, 0.2), (1.1, -Y - 0.50, 0.05 - 0.1))
wx("col_wall_s1", -X, DOOR[0] + 0.04, -Y + T / 2)
wx("col_wall_s2", DOOR[1] - 0.04, X, -Y + T / 2)
wx("col_wall_n1", -X, BACK[0], Y - T / 2)
wx("col_wall_n2", BACK[1], X, Y - T / 2)
col("col_wall_w", (T + 0.02, 2 * Y, WT), (-X + T / 2, 0, WT / 2))
col("col_wall_e", (T + 0.02, 2 * Y, WT), (X - T / 2, 0, WT / 2))
col("col_desk", (dw + 0.04, dl, 0.8), (dxc - 0.01, dy, 0.4))
col("col_chair", (0.46, 0.46, 0.95), (-1.06, -0.78, 0.5), math.radians(-62))
col("col_stove", (0.5, 0.52, 1.0), (sx, sy, 0.5))
col("col_stovepipe", (0.2, 0.2, 1.6), (sx, sy + 0.05, 1.75))
col("col_shelf", (0.36, 1.16, 1.95), (sx0, (y0 + y1) / 2, 1.0))
col("col_crate", (0.42, 0.56, 0.4), (cx, cy, 0.25))
col("col_bucket", (0.3, 0.3, 0.4), (-2.05, 1.42, 0.25))
preview_light((lx, ly, 2.0), 42)
preview_light((sx, sy - 0.5, dz), 7)


def pose():
    bpy.data.objects["door_front"].rotation_euler = (0, 0, math.radians(-88))


if "closed" not in os.environ.get("POSE", ""):
    preview_pose(pose)
finish(
    "guard_hut",
    14000,
    samples=64,
    dist=9.5,
    shots=[
        ("eye", (-0.3, -7.2, 1.65), (-0.1, 0, 1.55), None, 1, 32),
        ("in", (1.1, -1.75, 1.70), (-0.35, 1.4, 1.2), None, 1, 17),
        ("desk", (-0.35, -0.05, 1.65), (-1.9, -1.05, 0.95), None, 1, 20),
        ("camspot", (-1.0, -0.72, 1.55), (-1.72, -0.95, 0.78), None, 1, 28),
        ("north", (0.2, -1.2, 1.65), (-0.6, 1.8, 1.3), None, 1, 20),
        ("stove", (-0.75, 0.0, 1.45), (-1.7, 1.35, 0.7), None, 1, 22),
        ("shelf", (0.7, 0.6, 1.65), (2.3, 1.0, 1.1), None, 1, 22),
        ("south", (-0.2, 1.5, 1.65), (0.3, -1.9, 1.3), None, 1, 18),
    ],
)
