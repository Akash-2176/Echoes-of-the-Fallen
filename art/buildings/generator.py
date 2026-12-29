# Open-frame three-cylinder diesel generator set, 2 m skid. Radiator left (-X), alternator and controls right.
import sys, os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _kit import *

start(0.45)
g = G()
EG = "paint_green"
mat("skid", "2B3036", "matte")
mat("core", "23282D", "matte")
mat("green_dk", "3A5044", "matte")
Z = 0.62  # shaft height of fan / crank line is lower
# --- skid
for s in (-1, 1):
    y = s * 0.36
    g.box((2.0, 0.02, 0.14), (0, y, 0.07), "skid", cut=0.34)
    for z in (0.008, 0.132):
        g.box((2.0, 0.07, 0.016), (0, y - s * 0.025, z), "skid", cut=0.5)
    for x in (-0.72, 0.72):
        g.lathe([(0.034, -0.012), (0.034, 0.012)], (x, y, 0.07), "core", 8, "Y", cap=(1, 1))
for x in (-0.97, -0.55, 0.12, 0.6, 0.97):
    g.box((0.06, 0.70, 0.12), (x, 0, 0.07), "skid")
for x, y in ((-0.45, 0.24), (-0.45, -0.24), (0.05, 0.24), (0.05, -0.24), (0.72, 0.2), (0.72, -0.2)):
    g.lathe([(0.045, 0.14), (0.036, 0.165), (0.045, 0.19)], (x, y, 0), "rubber", 8)
    g.box((0.12, 0.10, 0.018), (x, y, 0.198), "steel_dark")
# --- radiator
rx = -0.875
g.box((0.10, 0.78, 0.09), (rx, 0, 0.185), "skid", b=0.01)
g.box((0.13, 0.78, 0.13), (rx, 0, 1.085), "skid", b=0.03)
for s in (-1, 1):
    g.box((0.10, 0.07, 0.86), (rx, s * 0.355, 0.64), "skid", b=0.008, cut=0.45)
g.box((0.05, 0.66, 0.82), (rx, 0, 0.63), "core", cut=0.28)
for i in range(15):
    g.box((0.012, 0.64, 0.012), (rx - 0.045, 0, 0.27 + i * 0.053), "steel_dark", rot=(0, 0.6, 0), skip="-y+y")
for y in (-0.16, 0.16):
    g.box((0.008, 0.012, 0.78), (rx - 0.052, y, 0.63), "steel_dark")
g.lathe([(0.034, 1.15), (0.034, 1.175), (0.02, 1.185)], (rx, -0.2, 0), "brass", 8, cap=(0, 1))
g.pipe([(rx + 0.05, 0.18, 1.08), (-0.70, 0.18, 1.09), (-0.58, 0.13, 1.03), (-0.53, 0.10, 0.98)], 0.028, "rubber", 7)
g.pipe([(rx + 0.05, -0.22, 0.25), (-0.72, -0.20, 0.25), (-0.6, -0.17, 0.33), (-0.55, -0.15, 0.38)], 0.028, "rubber", 7)
# shroud ring + wire fan guard
g.lathe([(0.335, 0.05), (0.335, 0.13), (0.345, 0.13), (0.345, 0.05)][::-1], (rx - 0.01, 0, Z), "skid", 20, "X")
gx = -0.665
for r in (0.33, 0.22, 0.11):
    g.pipe(
        [(gx, r * math.cos(a), Z + r * math.sin(a)) for a in [2 * math.pi * k / 16 for k in range(16)]],
        0.005,
        "steel",
        3,
        closed=True,
        smooth=False,
    )
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    g.wire((gx, 0.07 * math.cos(a), Z + 0.07 * math.sin(a)), (gx, 0.335 * math.cos(a), Z + 0.335 * math.sin(a)), 0.005)
    if k % 2:
        g.wire((gx, 0.335 * math.cos(a), Z + 0.335 * math.sin(a)), (rx + 0.1, 0.34 * math.cos(a), Z + 0.34 * math.sin(a)), 0.006)
# --- engine
g.box((0.70, 0.36, 0.44), (-0.20, 0, 0.54), EG, b=0.018, cut=0.24)
g.box((0.62, 0.28, 0.13), (-0.20, 0, 0.275), "green_dk", b=0.03, cut=0.3)
g.box((0.72, 0.42, 0.03), (-0.20, 0, 0.345), EG, b=0.006, cut=0.3)
CX = (-0.43, -0.205, 0.02)
for x in CX:
    g.box((0.195, 0.34, 0.13), (x, 0, 0.83), EG, b=0.012)
    g.box((0.165, 0.25, 0.085), (x, 0.02, 0.935), "green_dk", b=0.028)
    g.lathe([(0.014, 0.977), (0.014, 0.995)], (x, 0.02, 0), "steel", 6, cap=(0, 1))
    for y in (-0.15, 0.155):
        for q in (-0.07, 0.07):
            g.lathe([(0.013, 0.893), (0.013, 0.91)], (x + q, y, 0), "steel_dark", 6, cap=(0, 1))
    # injector and its steel pipe down to the pump
    g.lathe([(0.018, 0.895), (0.018, 0.955), (0.01, 0.985)], (x + 0.02, -0.145, 0), "steel", 6, cap=(0, 1))
    px = -0.33 + CX.index(x) * 0.055
    g.pipe(
        [
            (x + 0.02, -0.145, 0.975),
            (x + 0.02, -0.20, 0.985),
            (x + 0.02 - 0.02, -0.245, 0.93),
            ((x + px) / 2, -0.265, 0.80),
            (px, -0.265, 0.72),
            (px, -0.25, 0.655),
        ],
        0.0065,
        "steel",
        5,
    )
    g.box((0.10, 0.012, 0.09), (x, -0.185, 0.66), "green_dk", b=0.004) if x > -0.1 else None
# injection pump, fuel + oil filter, starter, dipstick (front side)
g.box((0.24, 0.12, 0.14), (-0.275, -0.235, 0.58), "steel", b=0.015)
g.lathe([(0.055, -0.43), (0.06, -0.40)], (0, -0.235, 0.57), "steel_dark", 10, "X", cap=(1, 1))
for i in range(3):
    g.lathe([(0.016, 0.64), (0.016, 0.665)], (-0.33 + i * 0.055, -0.245, 0), "steel_dark", 6)
g.box((0.09, 0.09, 0.04), (0.03, -0.235, 0.625), "steel_dark", b=0.006)
g.lathe([(0.02, 0.445), (0.05, 0.455), (0.052, 0.60), (0.045, 0.607)], (0.03, -0.245, 0), "paint_cream", 10, cap=(1, 0))
g.pipe([(0.0, -0.245, 0.64), (-0.05, -0.27, 0.67), (-0.12, -0.275, 0.64), (-0.16, -0.25, 0.60)], 0.007, "brass", 5)
g.lathe([(0.05, -0.12), (0.055, -0.10), (0.055, 0.10), (0.045, 0.12)], (0.02, -0.25, 0.42), "steel_dark", 10, "X", cap=(1, 1))
g.lathe([(0.028, -0.09), (0.028, 0.07)], (0.03, -0.25, 0.49), "steel_dark", 8, "X", cap=(1, 1))
g.pipe([(-0.52, -0.17, 0.38), (-0.52, -0.23, 0.5), (-0.52, -0.22, 0.72)], 0.006, "steel", 5)
g.pipe([(-0.52, -0.22, 0.72), (-0.50, -0.22, 0.76), (-0.54, -0.22, 0.76)], 0.006, "brass", 4, closed=True)
# crank and water-pump pulleys with V-belt
for z, r in ((0.40, 0.085), (Z, 0.06)):
    g.lathe([(r, -0.05), (r * 0.82, -0.035), (r, -0.02)], (-0.555, 0, z), "steel_dark", 12, "X", cap=(1, 1))
B = [(-0.59, 0.088 * math.cos(a), 0.40 + 0.088 * math.sin(a)) for a in [math.pi + k * math.pi / 5 for k in range(6)]] + [
    (-0.59, 0.063 * math.cos(a), Z + 0.063 * math.sin(a)) for a in [k * math.pi / 4 for k in range(5)]
]
g.pipe(B, 0.011, "rubber", 4, closed=True, smooth=False)
g.lathe([(0.035, -0.665), (0.035, -0.55)], (0, 0, Z), "steel_dark", 8, "X")
# air cleaner (oil-bath canister) on top left
g.lathe(
    [(0.075, 0.99), (0.095, 1.0), (0.095, 1.14), (0.108, 1.15), (0.108, 1.185), (0.05, 1.215)],
    (-0.49, -0.05, 0),
    "skid",
    14,
    cap=(1, 1),
)
g.lathe([(0.014, 1.21), (0.014, 1.235)], (-0.49, -0.05, 0), "steel", 6, cap=(0, 1))
g.lathe([(0.042, -0.42), (0.042, 0.06)], (0, -0.05, 1.03), "skid", 9, "X", cap=(1, 1))
for x in CX[1:]:
    g.pipe([(x + 0.02, -0.05, 1.03), (x + 0.02, -0.09, 0.99), (x + 0.02, -0.12, 0.90)], 0.026, "skid", 7)
# exhaust: manifold at the back, silencer, stack
for x in CX:
    g.pipe([(x, 0.15, 0.84), (x, 0.23, 0.84), (x + 0.03, 0.255, 0.82)], 0.028, "rust", 7)
g.lathe([(0.042, -0.50), (0.045, -0.46), (0.045, 0.07), (0.03, 0.09)], (0, 0.265, 0.82), "rust", 9, "X", cap=(1, 1))
g.pipe([(-0.18, 0.265, 0.84), (-0.18, 0.275, 0.95), (-0.18, 0.29, 1.06)], 0.032, "rust", 8)
g.box((0.10, 0.10, 0.014), (-0.18, 0.27, 0.90), "steel_dark")
g.lathe([(0.03, -0.46), (0.082, -0.43), (0.082, 0.02), (0.03, 0.05)], (0, 0.29, 1.10), "rust", 12, "X", cap=(1, 1))
g.pipe([(-0.43, 0.29, 1.10), (-0.49, 0.29, 1.11), (-0.52, 0.29, 1.16), (-0.52, 0.29, 1.30)], 0.030, "rust", 8, cap=False)
# --- bell housing + alternator
ax = 0.50
g.lathe([(0.23, 0.13), (0.30, 0.155), (0.30, 0.27), (0.27, 0.30)], (0, 0, ax), EG, 18, "X", cap=(1, 1))
for k in range(9):
    a = 2 * math.pi * k / 9
    g.lathe([(0.012, 0.27), (0.012, 0.285)], (0, 0.283 * math.cos(a), ax + 0.283 * math.sin(a)), "steel", 5, "X", cap=(0, 1))
g.lathe(
    [(0.265, 0.30), (0.265, 0.42), (0.25, 0.425), (0.25, 0.70), (0.265, 0.705), (0.265, 0.80), (0.235, 0.86), (0.10, 0.875)],
    (0, 0, ax),
    "paint_grey",
    18,
    "X",
    cap=(0, 1),
)
for k in range(18):
    a = 2 * math.pi * (k + 0.5) / 18
    q = (0, 0, 0)
    if math.sin(a) > 0.55:
        continue
    g.box((0.26, 0.016, 0.022), (0.563, 0.256 * math.cos(a), ax + 0.256 * math.sin(a)), "paint_grey", rot=(a, 0, 0))
for k in range(12):
    a = 2 * math.pi * (k + 0.5) / 12
    g.box((0.010, 0.075, 0.026), (0.862, 0.17 * math.cos(a), ax + 0.17 * math.sin(a)), "core", rot=(a, 0, 0), skip="-x")
for y in (-0.2, 0.2):
    g.box((0.30, 0.08, 0.10), (0.60, y, 0.255), "paint_grey", b=0.008)
g.box((0.40, 0.34, 0.12), (0.565, 0, 0.79), "paint_grey", b=0.012)
# --- control cabinet, face towards the player
px, pz, py = 0.565, 1.07, -0.12
g.box((0.50, 0.24, 0.44), (px, 0, pz), "paint_green", b=0.014, cut=0.26)
fy = py - 0.004
g.box((0.44, 0.012, 0.38), (px, fy, pz), "plastic_black", b=0.003)
ND = []


def dial(x, z, r, ang):
    g.lathe([(r * 1.14, -0.016), (r * 1.14, 0)], (x, fy - 0.004, z), "steel_dark", 14, "Y", cap=(0, 0))
    g.lathe([(r, -0.012), (r, 0)], (x, fy - 0.004, z), "paint_cream", 14, "Y", cap=(1, 0))
    y = fy - 0.0175
    ND.append((x, z, r))
    for a in (-0.6, 0.2, 1.05, 1.9, 2.75, 3.6):
        g.add(
            [
                (x + math.cos(a) * r * 0.74 - 0.002, y, z + math.sin(a) * r * 0.74),
                (x + math.cos(a) * r * 0.95 + 0.002, y, z + math.sin(a) * r * 0.95),
                (x + math.cos(a + 0.1) * r * 0.95, y, z + math.sin(a + 0.1) * r * 0.95),
            ],
            [
                (0, 1, 2),
            ],
            "ink",
        )


dial(px - 0.14, pz + 0.095, 0.054, 3.4)
dial(px, pz + 0.095, 0.054, 3.4)
dial(px + 0.14, pz + 0.095, 0.054, 3.4)
dial(px - 0.165, pz - 0.03, 0.03, 3.3)
dial(px - 0.085, pz - 0.03, 0.03, 3.3)
for i, m in enumerate(("glass", "glass", "paint_red")):
    g.lathe(
        [(0.014, -0.018), (0.017, 0)],
        (px + 0.03 + i * 0.055, fy - 0.004, pz - 0.025),
        m if m != "glass" else "plastic_grey",
        8,
        "Y",
        cap=(1, 0),
    )
g.lathe([(0.022, -0.012), (0.022, 0)], (px - 0.16, fy - 0.004, pz - 0.125), "brass", 8, "Y", cap=(1, 0))
g.box((0.008, 0.02, 0.03), (px - 0.16, fy - 0.02, pz - 0.125), "steel")
g.box((0.115, 0.004, 0.034), (px - 0.035, fy - 0.007, pz - 0.105), "paint_cream", skip="+y")
g.text("START", 0.03, (px - 0.035, fy - 0.0095, pz - 0.105), "ink", depth=0)
g.box((0.13, 0.02, 0.10), (px + 0.125, fy - 0.008, pz - 0.10), "steel_dark", b=0.004)
g.box((0.10, 0.006, 0.012), (px + 0.125, fy - 0.02, pz - 0.10), "core")
g.pipe(
    [(px + 0.18, 0.0, pz - 0.2), (px + 0.27, -0.02, pz - 0.24), (px + 0.27, -0.05, 0.60), (px + 0.2, -0.05, 0.55)],
    0.014,
    "rubber",
    6,
)
# battery and leads on the skid
g.box((0.26, 0.17, 0.17), (0.27, -0.265, 0.245), "plastic_black", b=0.008)
g.box((0.27, 0.18, 0.02), (0.27, -0.265, 0.155), "skid")
for q, m in ((-0.09, "rubber"), (0.09, "paint_red")):
    g.lathe([(0.013, 0.33), (0.013, 0.355)], (0.27 + q, -0.265, 0), "steel", 6, cap=(0, 1))
    g.pipe(
        [(0.27 + q, -0.265, 0.35), (0.27 + q - 0.02, -0.285, 0.40), (0.18 + q * 0.3, -0.29, 0.43), (0.12, -0.27, 0.42)],
        0.009,
        m,
        5,
    )
g.count()
g.obj("generator")
f = G()
f.lathe([(0.055, -0.03), (0.055, 0.03)], m="steel_dark", n=10, axis="X", cap=(1, 1))
for k in range(6):
    a = k * math.pi / 3
    R = Euler((a, 0, 0)).to_matrix()
    tw = Euler((0, 0, 0.0)).to_matrix()
    P = []
    for r, w, p in ((0.04, 0.030, 0.9), (0.17, 0.062, 0.6), (0.295, 0.070, 0.42)):
        for s in (-1, 1):
            P.append(R @ Vector((s * w * math.sin(p), s * w * math.cos(p), r)))
    n = len(P)
    q = [p + Vector((0.006, 0, 0)) for p in P]
    f.add(
        P + q,
        [
            (0, 1, 3, 2),
            (2, 3, 5, 4),
            (6, 8, 9, 7),
            (8, 10, 11, 9),
            (0, 2, 8, 6),
            (2, 4, 10, 8),
            (1, 7, 9, 3),
            (3, 9, 11, 5),
            (4, 5, 11, 10),
        ],
        "steel",
    )
o = f.obj("fan")
o.location = (-0.715, 0, Z)
l = G()
l.lathe([(0.016, -0.03), (0.016, 0.03)], m="steel", n=8, axis="X", cap=(1, 1))
l.box((0.014, 0.10, 0.018), (0, -0.05, 0), "steel")
l.box((0.024, 0.075, 0.032), (0, -0.125, 0), "paint_cream", b=0.008)
o = l.obj("lever")
o.location = (px + 0.125, fy - 0.02, pz - 0.10)
o.rotation_euler = (math.radians(38), 0, 0)
for i, (x, z, r) in enumerate(ND):  # needles point left at rest and turn clockwise about the dial's axis
    n = G()
    n.add([(-r * 0.18, 0, 0.0045), (-r * 0.18, 0, -0.0045), (r * 0.82, 0, 0)], [(0, 1, 2)], "paint_red")
    n.add([(-r * 0.18, 0, 0.0045), (-r * 0.18, 0, -0.0045), (r * 0.82, 0, 0)], [(0, 2, 1)], "paint_red")
    o = n.obj(f"needle_{i}")
    o.location = (x, fy - 0.0205, z)
    o.rotation_euler = (0, -math.radians(215), 0)
n = G()
n.lathe([(0.013, -0.022), (0.016, 0)], m="glow_warm", n=10, axis="Y", cap=(1, 0))
o = n.obj("run_lamp")
o.location = (px + 0.03, fy - 0.005, pz - 0.025)
marker("at_smoke", (-0.52, 0.29, 1.32))
col("body", (2.0, 0.9, 1.3), (0, 0, 0.65))
finish(
    "generator",
    7000,
    samples=64,
    shots=[
        ("eye", (0.5, -1.9, 1.65), (-0.05, 0, 0.68), None, 1, 32),
        ("panel", (0.75, -1.0, 1.35), (0.45, 0, 1.0), None, 1, 40),
        ("left", (-1.5, -1.5, 1.2), (-0.3, 0, 0.65), None, 1, 35),
    ],
)
