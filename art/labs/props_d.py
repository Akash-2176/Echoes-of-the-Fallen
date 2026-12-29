"""Furniture and small things that make the Labs look used. Floor and table things stand on z=0, wall things have their back at y=0 and their centre at the origin. Front -Y."""

import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _lab import *
from props_c import clip


def coat_stand():
    """Turned post on three iron feet, a lab coat on the front hook; its owner never came back for it."""
    g = new(0.4)
    q = random.Random(3)
    g.lathe(
        [
            (0.030, 0.10),
            (0.034, 0.13),
            (0.024, 0.16),
            (0.021, 0.30),
            (0.026, 0.33),
            (0.021, 0.36),
            (0.019, 1.55),
            (0.026, 1.58),
            (0.030, 1.62),
            (0.022, 1.65),
            (0.018, 1.76),
            (0.028, 1.79),
            (0.030, 1.82),
            (0.016, 1.85),
            (0, 1.86),
        ],
        (0, 0, 0),
        "wood",
        10,
        cap=(1, 0),
    )
    for k in range(3):
        a = math.radians(90 + 120 * k)
        c, s = math.cos(a), math.sin(a)
        g.pipe(
            [(0.02 * c, 0.02 * s, 0.20), (0.10 * c, 0.10 * s, 0.17), (0.20 * c, 0.20 * s, 0.055), (0.255 * c, 0.255 * s, 0.020)],
            0.014,
            "black_crackle",
            6,
        )
        g.lathe([(0.024, 0), (0.024, 0.012), (0.012, 0.024)], (0.262 * c, 0.262 * s, 0), "black_crackle", 8, cap=(1, 1))
    for k in range(5):
        a = math.radians(-90 + 72 * k)
        c, s = math.cos(a), math.sin(a)
        f = lambda r, z: (r * c, r * s, z)
        g.pipe([f(0.02, 1.70), f(0.07, 1.69), f(0.115, 1.735), f(0.125, 1.775)], 0.0065, "brass", 6)
        g.lathe([(0, -0.010), (0.010, -0.004), (0.010, 0.004), (0, 0.010)], f(0.125, 1.782), "brass", 8)
        g.pipe([f(0.02, 1.64), f(0.062, 1.615), f(0.082, 1.64)], 0.0055, "brass", 5)
    # the coat: rings of cloth from the collar to the hem, folds grow downwards
    m = "coat_fabric"
    cx, cy = 0, -0.155
    rows = []
    n = 44
    Z = [1.655, 1.63, 1.60, 1.555, 1.49, 1.38, 1.24, 1.10, 0.96, 0.82, 0.70, 0.655]
    W = [0.050, 0.070, 0.115, 0.175, 0.205, 0.205, 0.200, 0.205, 0.215, 0.225, 0.232, 0.234]
    D = [0.030, 0.036, 0.045, 0.055, 0.066, 0.075, 0.078, 0.080, 0.084, 0.088, 0.092, 0.092]
    A = [0.0, 0.002, 0.004, 0.005, 0.006, 0.007, 0.010, 0.013, 0.017, 0.022, 0.026, 0.027]
    for i, z in enumerate(Z):
        r = []
        for j in range(n):
            t = 2 * math.pi * j / n
            ct, st = math.cos(t), math.sin(t)
            f = A[i] * (math.sin(t * 9 + 0.6 + z * 0.7) + 0.55 * math.sin(t * 5 + 2.0 + z * 1.4))
            e = 0.62
            x = W[i] * math.copysign(abs(ct) ** e, ct)
            y = D[i] * math.copysign(abs(st) ** e, st)
            L = math.hypot(x, y)
            k = 1 + f / max(0.05, L)
            r.append(
                (
                    cx + x * k + 0.010 * math.sin(z * 4),
                    cy + y * k + (0.012 if st < 0 else 0) * (1 - z / 1.7),
                    z + 0.012 * math.sin(t * 3 + 1) * (i == len(Z) - 1),
                )
            )
        rows.append(r)
    g.strip(rows[::-1], m, True, True)
    g.strip(
        [[(cx + (p[0] - cx) * 0.96, cy + (p[1] - cy) * 0.94, p[2] + 0.002) for p in r] for r in (rows[-1], rows[-3], rows[-6])],
        "coat_fabric_dark",
        True,
        True,
    )

    def front(x, z):  # y of the cloth at the front
        i = min(range(len(Z)), key=lambda i: abs(Z[i] - z))
        i = max(0, min(len(Z) - 2, i if Z[i] >= z else i - 1))
        t = (Z[i] - z) / (Z[i] - Z[i + 1])
        g_ = lambda r: min((p for p in r if p[1] < cy), key=lambda p: abs(p[0] - x))[1]
        return g_(rows[i]) * (1 - t) + g_(rows[i + 1]) * t

    for s in (-1, 1):  # sleeves hang straight down
        P = [
            (s * 0.165, cy, 1.565),
            (s * 0.212, cy - 0.012, 1.49),
            (s * 0.232, cy - 0.022, 1.36),
            (s * 0.243, cy - 0.020, 1.22),
            (s * 0.250, cy - 0.032, 1.08),
            (s * 0.246, cy - 0.045, 0.965),
        ]
        R = [0.050, 0.056, 0.052, 0.049, 0.047, 0.050]
        sr = []
        for i, (p, r) in enumerate(zip(P, R)):
            sr.append(
                [
                    (
                        p[0] + r * math.cos(t) * (1 + 0.12 * math.sin(3 * t + i * 1.7)),
                        p[1] + r * 0.86 * math.sin(t) * (1 + 0.12 * math.sin(4 * t + i)),
                        p[2] + (0.012 * math.sin(t + i) if 0 < i < 5 else 0),
                    )
                    for t in [2 * math.pi * j / 12 for j in range(12)]
                ]
            )
        g.strip(sr[::-1], m, True, True)
        g.add(sr[0], [tuple(range(12))], m)
        g.add(
            [(a + (P[-1][0] - a) * 0.06, b + (P[-1][1] - b) * 0.06, c + 0.004) for a, b, c in sr[-1]],
            [tuple(range(12))[::-1]],
            "coat_fabric_dark",
        )
        g.strip(
            [
                [(P[-1][0] + (a - P[-1][0]) * 1.05, P[-1][1] + (b - P[-1][1]) * 1.05, c + dz) for a, b, c in sr[-1]]
                for dz in (-0.002, 0.032)
            ],
            m,
            True,
            True,
        )
        # lapel and collar
        L = [
            (s * 0.004, 1.40),
            (s * 0.062, 1.535),
            (s * 0.050, 1.560),
            (s * 0.085, 1.575),
            (s * 0.052, 1.640),
            (s * 0.016, 1.642),
        ]
        V = [(x, front(x, min(z, 1.60)) - 0.010 - (0.012 if z > 1.6 else 0), z) for x, z in L]
        g.add(V, [tuple(range(6))[::s]], m)
        V2 = [(x, y + 0.004, z) for x, y, z in V]
        g.strip([V, V2], "coat_fabric_dark")
    s = [(x, front(0.004, z) - 0.0045, z) for z in (1.40, 1.25, 1.10, 0.95, 0.80, 0.665) for x in (0.0035,)]
    g.strip([[(p[0] - 0.0018, p[1], p[2]) for p in s], [(p[0] + 0.0018, p[1], p[2]) for p in s]], "coat_fabric_dark")
    for z in (1.34, 1.19, 1.04, 0.89):
        g.lathe(
            [(0.0, -0.0045), (0.0075, -0.004), (0.009, 0)],
            (-0.018, front(-0.018, z) - 0.001, z),
            "print_dark" if z != 1.04 else "print_mid",
            9,
            "Y",
        )
    for x, z, w, h in ((0.105, 1.36, 0.085, 0.095), (-0.115, 1.00, 0.13, 0.15), (0.115, 1.00, 0.13, 0.15)):  # pockets
        C = [
            (x - w / 2, z + h / 2),
            (x + w / 2, z + h / 2),
            (x + w / 2, z - h / 2 + 0.012),
            (x + w / 2 - 0.012, z - h / 2),
            (x - w / 2 + 0.012, z - h / 2),
            (x - w / 2, z - h / 2 + 0.012),
        ]
        y = min(front(a, b) for a, b in C) - 0.004
        V = [(a, y, b) for a, b in C]
        g.add(
            V + [(a, y + 0.018, b) for a, _, b in V],
            [(5, 4, 3, 2, 1, 0)] + [(i, (i + 1) % 6, (i + 1) % 6 + 6, i + 6) for i in range(6)],
            m,
        )
        g.quad(
            (x - w / 2 + 0.004, y - 0.0008, z + h / 2 - 0.014),
            (x + w / 2 - 0.004, y - 0.0008, z + h / 2 - 0.014),
            (x + w / 2 - 0.004, y - 0.0008, z + h / 2 - 0.0125),
            (x - w / 2 + 0.004, y - 0.0008, z + h / 2 - 0.0125),
            "coat_fabric_dark",
        )
        if z > 1.2:
            for i, c in enumerate(("card_blue", "red_paint")):
                g.pipe(
                    [
                        (x - 0.012 + 0.016 * i, y + 0.006, z + 0.02),
                        (x - 0.012 + 0.016 * i, y + 0.004, z + h / 2 + 0.028 - 0.008 * i),
                    ],
                    0.0038,
                    c,
                    6,
                )
            b = hung(g, x, z - 0.004, y - 0.0012, 0.05, 0.064, 0.026, None, 2, 0.5)
            b.body("paper_white", 2, 1)
            b.type("T. HARLAN", 0, 0.0015, 0.0068, mono=False, align="C", bold=0.16, wob=0)
            b.type("NIGHT TECHNICIAN", 0, -0.0085, 0.0034, align="C")
    aged(
        lambda p, n, su, c: (
            lerp(
                c,
                (c[0] * 0.5, c[1] * 0.42, c[2] * 0.30),
                max(0, min(0.75, (0.80 - p.z) * 2.4 * (0.6 + nz(p.x * 8, p.y * 8, p.z * 3)))),
            )
            if su == 11 and p.z < 0.80
            else None
        )
    )
    col("col_a", (0.5, 0.5, 1.86), (0, -0.03, 0.93))
    done(g, "coat_stand", 6000, views=("front", "back"), shots=[shot("coat", (0.25, -1.1, 1.5), (0, -0.1, 1.3))])


def waste_bin():
    g = new(0.25)
    prof = [
        (0.108, 0),
        (0.112, 0.006),
        (0.118, 0.05),
        (0.121, 0.055),
        (0.1185, 0.06),
        (0.132, 0.22),
        (0.135, 0.225),
        (0.1325, 0.23),
        (0.1385, 0.300),
    ]
    g.lathe(prof, (0, 0, 0), "grey_hammer_paint", 20, cap=(1, 0))
    g.lathe(
        [(0.1385, 0.300), (0.1425, 0.302), (0.1425, 0.309), (0.137, 0.309), (0.106, 0.01), (0.0, 0.01)],
        (0, 0, 0),
        "grey_hammer_paint",
        20,
    )
    [
        chips(
            g,
            (0.139 * math.cos(a), 0.139 * math.sin(a), 0.300),
            (0.139 * math.cos(a + 0.35), 0.139 * math.sin(a + 0.35), 0.300),
            (math.cos(a + 0.17), math.sin(a + 0.17), 0),
            (0, 0, 1),
            2,
            0.010,
            0.002,
            seed=int(a * 9),
        )
        for a in (3.9, 4.8, 5.3)
    ]
    q = random.Random(6)
    for i, (x, y, z, r) in enumerate(
        (
            (0.03, 0.04, 0.235, 0.048),
            (-0.055, 0.02, 0.24, 0.044),
            (0.015, -0.055, 0.245, 0.050),
            (-0.02, 0.01, 0.305, 0.045),
            (0.066, -0.012, 0.272, 0.040),
            (0.235, -0.06, 0.030, 0.036),
            (-0.215, -0.13, 0.026, 0.031),
        )
    ):
        crumple(
            g,
            x,
            y,
            z,
            r,
            i,
            ("paper_white", "paper_yellow", "paper_white", "paper_old", "paper_blue", "paper_white", "paper_old")[i],
            8,
            6,
        )
    s = Sheet(
        g,
        (-0.06, 0.052, 0.315),
        (0.8, 0.5, 0.15),
        (-0.25, 0.15, 0.95),
        0.13,
        0.15,
        lambda u, v: 0.012 * math.sin(u * 40) + 0.01 * math.sin(v * 30),
        3,
        0.4,
    )
    s.body("paper_white", 5, 5)
    s.type("DEAR MOTHER,\nI AM WELL.\nTHE WORK IS", -0.055, 0.045, 0.0070, gap=2.0)
    g.lathe(
        [(0.027, 0), (0.034, 0.080), (0.035, 0.081), (0.033, 0.079), (0.026, 0.003)],
        (0.105, -0.200, 0.034),
        "paper_white",
        10,
        "X",
        cap=(1, 0),
    )
    col("col_a", (0.29, 0.29, 0.31), (0, 0, 0.155))
    done(g, "waste_bin", 1600)


def clock_wall():
    """School clock, stopped at 03:20. hand_h, hand_m and hand_s are nodes with their origin on the axle."""
    g = new(0.12, low=0)
    R = 0.155
    g.lathe(
        [(R + 0.012, 0), (R + 0.014, -0.030), (R + 0.010, -0.042), (R + 0.002, -0.046), (R - 0.004, -0.040), (R - 0.004, -0.022)][
            ::-1
        ],
        (0, 0, 0),
        "black_crackle",
        36,
        "Y",
    )
    s = hung(g, 0, 0, -0.020, 0, 2 * R, 2 * R, None, 4, 0.8)
    g.lathe(
        [(R - 0.002, -0.0200), (R * 0.72, -0.0200), (R * 0.36, -0.0200), (0.0001, -0.0200)][::-1], (0, 0, 0), "dial_face", 30, "Y"
    )
    aged(
        lambda p, n, su, c: (
            lerp(
                c,
                (c[0] * 0.62, c[1] * 0.50, c[2] * 0.32),
                max(0, min(0.7, (math.hypot(p.x, p.z) / R - 0.68) * 1.6 * (0.7 + nz(p.x * 14, p.z * 14)))),
            )
            if p.y < -0.0195 and p.y > -0.0203 and su == 19
            else None
        )
    )
    for k in range(60):
        a = k * math.pi / 30
        b = k % 5 == 0
        r0, r1 = R - 0.020 if b else R - 0.013, R - 0.007
        u = (math.sin(a), math.cos(a))
        v = (math.cos(a), -math.sin(a))
        w = 0.0021 if b else 0.0007
        s.fill([(u[0] * r + v[0] * w * e, u[1] * r + v[1] * w * e) for r, e in ((r0, 1), (r1, 1), (r1, -1), (r0, -1))], "ink")
    for h in range(1, 13):
        a = h * math.pi / 6
        s.head(str(h), 0.034, (R - 0.040) * math.sin(a), (R - 0.040) * math.cos(a) - 0.001, "ink", 0.012, res=2)
    s.type("ASHMOOR STATION", 0, 0.044, 0.0062, "ink_soft", align="C")
    s.type("ELECTRIC", 0, -0.052, 0.0052, "ink_soft", align="C")
    for nm, a, l, t, w, m, y in (
        ("hand_h", 100, 0.078, 0.016, 0.0062, "black_crackle", -0.026),
        ("hand_m", 120, 0.116, 0.020, 0.0044, "black_crackle", -0.029),
        ("hand_s", 7, 0.120, 0.032, 0.0014, "red_paint", -0.032),
    ):
        k = G()
        a = math.radians(a)
        u = (math.sin(a), math.cos(a))
        v = (math.cos(a), -math.sin(a))
        P = [
            (u[0] * r + v[0] * e * w, y + d, u[1] * r + v[1] * e * w)
            for d in (0, 0.0012)
            for r, e in ((-t, 0.8), (-t, -0.8), (l * 0.86, -1), (l, -0.15), (l, 0.15), (l * 0.86, 1))
        ]
        k.add(P, [tuple(range(6)), tuple(range(11, 5, -1))] + [(i, i + 6, (i + 1) % 6 + 6, (i + 1) % 6) for i in range(6)], m)
        k.obj(nm, (0, y, 0))
    g.lathe([(0, -0.036), (0.006, -0.035), (0.007, -0.022)], (0, 0, 0), "brass", 10, "Y")
    c = hung(g, 0, 0, -0.0385, 0, 0.3, 0.3)  # crack across the glass
    [
        c.ink(P, 0.0007, "print_white")
        for P in (
            [(-0.02, 0.148), (-0.012, 0.085), (0.022, 0.030), (0.030, -0.045), (0.075, -0.128)],
            [(-0.012, 0.085), (-0.075, 0.040), (-0.146, 0.030)],
            [(0.022, 0.030), (0.090, 0.052), (0.142, 0.040)],
        )
    ]
    [screw(g, (x * (R + 0.007), -0.0445, 0), (0, -1, 0), 0.0035, "steel") for x in (-1, 1)]
    [
        chips(
            g,
            ((R + 0.013) * math.cos(a), -0.036, (R + 0.013) * math.sin(a)),
            ((R + 0.013) * math.cos(a + 0.3), -0.036, (R + 0.013) * math.sin(a + 0.3)),
            (0, -1, 0),
            (math.cos(a + 0.15), 0, math.sin(a + 0.15)),
            2,
            0.008,
            0.003,
            seed=int(a * 5),
        )
        for a in (3.6, 4.9, 0.7)
    ]
    done(g, "clock_wall", 2000, wall=True, views=("face", "front"))


def sink_unit():
    """Cast-iron sink with a high back, two taps, a trap underneath; years of drops have painted the bowl."""
    g = new(0.4)
    W, D = 0.66, 0.48
    zr = 0.86
    cy = -0.01
    y1 = D / 2
    m = "enamel"
    L = [
        rloop(W - 0.17, D - 0.17, 0.05, zr - 0.235, 0, cy),
        rloop(W - 0.13, D - 0.13, 0.06, zr - 0.20, 0, cy),
        rloop(W - 0.08, D - 0.08, 0.06, zr - 0.035, 0, cy),
        rloop(W - 0.03, D - 0.03, 0.06, zr - 0.020, 0, cy),
        rloop(W, D, 0.06, zr - 0.012, 0, cy),
        rloop(W, D, 0.06, zr - 0.002, 0, cy),
        rloop(W - 0.012, D - 0.012, 0.055, zr + 0.004, 0, cy),
        rloop(W - 0.045, D - 0.045, 0.05, zr, 0, cy),
        rloop(W - 0.075, D - 0.075, 0.05, zr - 0.03, 0, cy),
        rloop(W - 0.12, D - 0.12, 0.05, zr - 0.17, 0, cy),
        rloop(W - 0.17, D - 0.17, 0.05, zr - 0.190, 0, cy),
        rloop(0.10, 0.10, 0.049, zr - 0.198, 0, cy),
    ]
    g.strip(L, m, True, True)
    g.add(L[0], [tuple(range(len(L[0])))[::-1]], m)
    g.lathe([(0.034, 0.004), (0.030, 0.006), (0.024, 0.002), (0, 0.001)][::-1], (0, cy, zr - 0.199), "brass", 12)
    [g.box((0.044, 0.004, 0.002), (0, cy + k * 0.011, zr - 0.196), "black_crackle") for k in (-1, 0, 1)]
    g.add(rloop(0.10, 0.10, 0.049, zr - 0.1985, 0, cy), [tuple(range(16))], "brass")
    # the back
    B = [
        (-W / 2 + 0.01, zr - 0.01),
        (W / 2 - 0.01, zr - 0.01),
        (W / 2 - 0.01, zr + 0.24),
        (W / 2 - 0.03, zr + 0.30),
        (W / 2 - 0.09, zr + 0.325),
        (-W / 2 + 0.09, zr + 0.325),
        (-W / 2 + 0.03, zr + 0.30),
        (-W / 2 + 0.01, zr + 0.24),
    ]
    n = 8
    f = [(x, y1 - 0.050, z) for x, z in B]
    k = [(x * 0.985, y1 - 0.058, zr + (z - zr) * 0.985 + 0.002) for x, z in B]
    b = [(x, y1, z) for x, z in B]
    g.strip([b, f, k][::-1], m, False, True)
    g.add(k, [tuple(range(n))], m)
    yb = y1 - 0.058
    for s, c in ((-1, "print_dark"), (1, "card_red")):  # taps
        x = s * 0.105
        z = zr + 0.17
        g.lathe([(0.030, 0), (0.030, -0.006), (0.018, -0.010)][::-1], (x, yb, z), "brass", 12, "Y")
        g.pipe([(x, yb, z), (x, yb - 0.075, z), (x, yb - 0.105, z - 0.010), (x, yb - 0.115, z - 0.045)], 0.0125, "brass", 9)
        g.lathe([(0.014, -0.046), (0.016, -0.044), (0.016, -0.030), (0.013, -0.028)], (x, yb - 0.115, z), "brass", 9, cap=(1, 0))
        g.lathe([(0.014, 0.005), (0.012, 0.030), (0.0075, 0.034), (0.0075, 0.052)], (x, yb - 0.058, z), "brass", 9)
        a = 0.5 * s
        [
            g.pipe(
                [
                    (x - 0.036 * math.cos(a + e), yb - 0.058 - 0.036 * math.sin(a + e), z + 0.056),
                    (x + 0.036 * math.cos(a + e), yb - 0.058 + 0.036 * math.sin(a + e), z + 0.056),
                ],
                0.0052,
                "brass",
                6,
            )
            for e in (0, math.pi / 2)
        ]
        g.lathe([(0.009, 0.052), (0.009, 0.061), (0.0, 0.063)], (x, yb - 0.058, z), c, 8)
    g.box((0.10, 0.004, 0.034), (0, yb - 0.002, zr + 0.255), "sticker_white_paint", b=0.001)
    t = hung(g, 0, zr + 0.255, yb - 0.0044, 0, 0.1, 0.03)
    t.type("WASH HANDS", 0, 0.003, 0.0072, mono=False, align="C", bold=0.15, wob=0)
    t.type("HOT WATER 18:00 - 22:00", 0, -0.0095, 0.0036, align="C")
    g.box((0.10, 0.055, 0.014), (-0.235, yb - 0.030, zr + 0.045), m, b=0.004)
    g.box((0.058, 0.032, 0.017), (-0.235, yb - 0.032, zr + 0.060), "paper_yellow", b=0.007, rot=(0, 0, 0.2))  # soap
    # trap, wall pipes, brackets
    p = "steel_worn"
    g.lathe([(0.032, 0), (0.032, -0.03), (0.022, -0.035), (0.022, -0.07)][::-1], (0, cy, zr - 0.235), "brass", 10)
    g.pipe(
        [
            (0, cy, zr - 0.30),
            (0, cy, zr - 0.42),
            (0.0, cy + 0.03, zr - 0.46),
            (0, cy + 0.075, zr - 0.46),
            (0, cy + 0.10, zr - 0.42),
            (0, cy + 0.10, zr - 0.36),
            (0, cy + 0.13, zr - 0.33),
            (0, y1, zr - 0.33),
        ],
        0.021,
        p,
        10,
    )
    [g.lathe([(0.027, -0.012), (0.027, 0.012)], (0, cy + d, z), p, 8, cap=(1, 1)) for d, z in ((0, zr - 0.40), (0.10, zr - 0.40))]
    g.lathe([(0.042, -0.004), (0.042, 0)], (0, y1, zr - 0.33), p, 12, "Y", cap=(1, 0))
    for s in (-1, 1):
        x = s * 0.105
        g.pipe([(x, y1 - 0.02, zr - 0.03), (x, y1 - 0.02, 0.30), (x, y1, 0.28)], 0.009, p, 6)
        g.lathe([(0.013, -0.02), (0.013, 0.02)], (x, y1 - 0.02, 0.42), "brass", 7, cap=(1, 1))
        g.box((0.034, 0.006, 0.010), (x, y1 - 0.046, 0.42), "brass")
        X = s * (W / 2 - 0.07)
        g.box((0.022, 0.30, 0.035), (X, 0.075, zr - 0.245), "black_crackle", b=0.004)
        g.add(
            [(X + d, y1, zr - 0.26) for d in (-0.009, 0.009)]
            + [(X + d, y1, 0.40) for d in (-0.009, 0.009)]
            + [(X + d, -0.05, zr - 0.26) for d in (-0.009, 0.009)],
            [(0, 2, 4), (1, 5, 3), (2, 3, 5, 4)],
            "black_crackle",
        )
    q = random.Random(2)
    [
        chips(
            g,
            (-W / 2 + 0.08, -D / 2 + cy, zr - 0.004),
            (W / 2 - 0.08, -D / 2 + cy, zr - 0.004),
            (0, -1, 0),
            (0, 0, 1),
            5,
            0.016,
            0.004,
            m,
            1,
        )
        for m in ("black_crackle",)
    ]
    [
        blot(g, (x, yb - 0.0002, z), (0, -1, 0), r, "rust_spot", 8, int(x * 99))
        for x, z, r in ((0.26, zr + 0.10, 0.010), (-0.20, zr + 0.22, 0.007), (0.02, zr + 0.06, 0.006))
    ]
    aged(
        lambda p, nn, su, c: (
            lerp(
                c,
                (0.17, 0.075, 0.028),
                max(
                    0,
                    min(
                        0.80,
                        1.15
                        * math.exp(-(((p.x - 0.105) / 0.045) ** 2))
                        * (p.z < zr + 0.10)
                        * (p.z > zr - 0.21)
                        * (p.y > cy - 0.03)
                        * (nn.z > 0.2 or nn.y < -0.3)
                        + 1.0 * math.exp(-((math.hypot(p.x, p.y - cy) / 0.075) ** 2)) * (zr - 0.21 < p.z < zr - 0.15),
                    ),
                ),
            )
            if su == 8
            else None
        )
    )
    # a towel over a rail on the side
    g.pipe(
        [
            (W / 2 - 0.02, -0.13, zr - 0.075),
            (W / 2 + 0.045, -0.13, zr - 0.075),
            (W / 2 + 0.045, 0.10, zr - 0.075),
            (W / 2 - 0.02, 0.10, zr - 0.075),
        ],
        0.006,
        p,
        6,
    )
    R = []
    for i in range(9):
        t = i / 8
        h = (0.30 * (1 - t * 2) - 0) if t < 0.5 else 0.22 * (t * 2 - 1)
        X = W / 2 + 0.045 + (0.010 if t < 0.5 else -0.010) * (1 if h > 0.02 else 0.4) * (-1)
        R.append(
            [
                (
                    X + (0.009 if t < 0.5 else -0.009) + 0.006 * math.sin(j * 1.9 + i * 0.3),
                    -0.105 + 0.18 * j / 8 + 0.008 * math.sin(i),
                    zr - 0.066 - h + 0.008 * math.sin(j * 1.1) * (i in (0, 8)),
                )
                for j in range(9)
            ]
        )
    g.strip(R, "linen_fabric", True)
    col("col_a", (W, D, 1.1), (0, 0, 0.55))
    done(g, "sink_unit", 5000, views=("front", "face"), shots=[shot("bowl", (0.25, -0.85, 1.45), (0, 0, 0.88))])


def reagent_shelf():
    """Two oak boards on iron brackets; every bottle has its name."""
    g = new(0.25, low=0)
    W, H, D = 1.0, 0.58, 0.17
    q = random.Random(4)
    g.box((W, 0.016, 0.09), (0, -0.008, H / 2 - 0.045), "wood", cut=0.4)
    [g.box((W, D, 0.022), (0, -D / 2, z), "wood", b=0.003, cut=0.35) for z in (-0.24, 0.05)]
    [g.box((W, 0.008, 0.016), (0, -D + 0.004, z + 0.034), "brass") for z in (-0.24, 0.05)]
    [
        g.box((0.006, 0.008, 0.03), (x, -D + 0.004, z + 0.022), "brass")
        for z in (-0.24, 0.05)
        for x in (-W / 2 + 0.01, 0, W / 2 - 0.01)
    ]
    for x in (-W / 2 + 0.06, W / 2 - 0.06):
        g.box((0.022, 0.018, H), (x, -0.009, 0), "black_crackle", b=0.003)
        [screw(g, (x, -0.018, z), (0, -1, 0), 0.0055, "steel_worn") for z in (-0.27, -0.04, 0.26)]
        [
            g.pipe([(x, -0.012, z - 0.115), (x, -0.07, z - 0.085), (x, -D + 0.02, z - 0.014)], 0.006, "black_crackle", 6)
            for z in (-0.24, 0.05)
        ]
    G_ = ("amber_glass", "jar_flint_glass", "green_glass", "amber_glass")
    i = 0
    for z, X in (
        (-0.229, (-0.43, -0.325, -0.21, -0.095, 0.115, 0.225, 0.335, 0.435)),
        (0.061, (-0.42, -0.29, -0.18, 0.02, 0.13, 0.40)),
    ):
        for x in X:
            r = q.uniform(0.036, 0.047)
            h = q.uniform(0.15, 0.205)
            jar(
                g,
                x,
                -0.085 + q.uniform(-0.012, 0.012),
                z,
                r,
                h,
                G_[(i * 3 + int(z > 0)) % 4],
                CHEM[i % len(CHEM)],
                q.uniform(-0.3, 0.3),
                ("bakelite_plastic", "cream", "bakelite_plastic", "red_paint")[i % 4],
                seed=i + 1,
                tm="ink_red" if CHEM[i % len(CHEM)][0] in ("ETHER", "ACETONE") else "ink",
            )
            i += 1
    # one lies on its side and has run dry; one is missing, its ring is still in the dust
    g.lathe(
        [(0.032, 0), (0.036, 0.005), (0.036, 0.10), (0.033, 0.113), (0.021, 0.128), (0.015, 0.134), (0.015, 0.146)],
        (0.235, -0.075, 0.061 + 0.036),
        "jar_flint_glass",
        11,
        "X",
        cap=(1, 1),
    )
    blot(g, (0.35, -0.095, 0.0612), (0, 0, 1), 0.030, "ink_coffee", 11, 2, 1.4)
    s = flat(g, -0.065, -0.085, 0.0612)
    s.ring(0, 0, 0.036, 0.004, "ink_coffee", k=22)
    [drip(g, (x, -D - 0.0006, 0.058), (0, -1, 0), 0.018, 0.008, "ink_coffee", seed=k) for k, x in enumerate((0.345, 0.365))]
    b = hung(g, 0, H / 2 - 0.045, -0.0166, 0, 0.26, 0.05, None, 3, 0.8)
    b.body("paper_old", 3, 1)
    b.type("REAGENTS", 0, -0.001, 0.0150, mono=False, align="C", bold=0.15, wob=0)
    b.type("PUT THEM BACK IN ORDER", 0, -0.0175, 0.0062, "ink_soft", align="C")
    done(
        g,
        "reagent_shelf",
        6000,
        wall=True,
        views=("face", "front"),
        shots=[shot("close", (-0.25, -0.62, -0.08), (-0.25, 0, -0.13))],
    )


def slide_box():
    """Flat wooden box of microscope slides, lid open, three slides left out."""
    g = new(0.1, low=0)
    W, D, H = 0.20, 0.115, 0.032
    w = "wood"
    t = 0.005
    g.box((W, D, t), (0, 0, t / 2), w)
    [g.box((W, t, H), (0, s * (D / 2 - t / 2), H / 2), w, b=0.0008) for s in (-1, 1)]
    [g.box((t, D - 2 * t, H), (s * (W / 2 - t / 2), 0, H / 2), w) for s in (-1, 1)]
    g.box((t, D - 2 * t, H * 0.8), (0, 0, H * 0.4), w)
    (
        [
            g.box(
                (0.0022, 0.010, H - 0.006),
                (sx * (0.004 + 0.0077 * k + 0.0035) + 0, s * (D / 2 - t - 0.004), H / 2),
                "wood_dark",
                skip="-z",
            )
            for sx in (-1, 1)
            for k in range(0, 12)
            for s in (-1, 1)
        ]
        if 0
        else None
    )
    q = random.Random(7)
    for sx in (-1, 1):
        for k in range(12):
            if q.random() < 0.17:
                continue
            x = sx * (0.0095 + 0.0072 * k)
            y = 0.0
            a = q.uniform(-0.09, 0.09)
            g.box((0.0011, 0.076, 0.025), (x, y, t + 0.0128), "glass", rot=(0, a, 0))
            g.box(
                (0.0014, 0.020, 0.0252),
                (x, -0.027, t + 0.0129),
                ("paper_white", "paper_yellow", "paper_pink")[k % 3],
                rot=(0, a, 0),
            )
            g.box((0.0013, 0.008, 0.008), (x, 0.012, t + 0.013), ("flesh_a", "flesh_b")[k % 2], rot=(0, a, 0))
    # lid leans back on its hinges
    R = Euler((math.radians(-112), 0, 0)).to_matrix()
    o = Vector((0, D / 2 + 0.001, H))
    P = lambda x, y, z: o + R @ Vector((x, y, z))

    def lb(sx, sy, sz, x, y, z):
        V = [
            P(x + a * sx / 2, y + b * sy / 2, z + c * sz / 2)
            for a, b, c in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1))
        ]
        g.add(V, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], w)

    lb(W, D, 0.005, 0, -D / 2, 0.0095)
    lb(W, 0.005, 0.012, 0, -0.0025, 0.004)
    lb(W, 0.005, 0.012, 0, -D + 0.0025, 0.004)
    [lb(0.005, D, 0.012, s * (W / 2 - 0.0025), -D / 2, 0.004) for s in (-1, 1)]
    [g.lathe([(0.0028, -0.010), (0.0028, 0.010)], (s * 0.06, D / 2 + 0.002, H), "brass", 7, "X", cap=(1, 1)) for s in (-1, 1)]
    g.box((0.018, 0.002, 0.012), (0, -D / 2 - 0.001, H - 0.007), "brass", b=0.0004)
    g.lathe([(0.0022, -0.004), (0.0022, 0)], (0, -D / 2 - 0.002, H - 0.007), "brass_bright", 7, "Y", cap=(1, 0))
    c = P(0, -D / 2, 0.0068)
    s = Sheet(g, c, R @ Vector((1, 0, 0)), R @ Vector((0, -1, 0)), 0.150, 0.080, None, 2, 0.6)
    s.n = -(s.n) if s.n.dot(Vector((0, -1, 0.3))) < 0 else s.n
    s.body("paper_old", 3, 2)
    s.head("SLIDES 41 - 64", 0.0125, 0, 0.024, "ink", 0.012)
    [
        s.hand(x, -0.068, v, 0.0068)
        for x, v in (
            ("41-48  red mold, day 1", 0.006),
            ("49-56  day 3: it has moved", -0.0085),
            ("57-64  do not leave open", -0.023),
        )
    ]
    for i, (x, y, a) in enumerate(((-0.135, -0.095, 0.5), (-0.02, -0.105, -0.12), (0.085, -0.098, 0.25))):
        c_, s_ = math.cos(a), math.sin(a)
        g.box((0.076, 0.026, 0.0012), (x, y, 0.0008 + 0.0), "glass", rot=(0, 0, a))
        f = flat(g, x - c_ * 0.027, y - s_ * 0.027, 0.0016, a, 0.022, 0.026, None, i, 0.5)
        f.l = 0.0002
        f.body("paper_white", 1, 1)
        f.type(("49", "56", "61")[i], 0, -0.002, 0.0085, "ink_blue", mono=False, align="C", wob=0.6, bold=0.12)
        blot(g, (x + c_ * 0.010, y + s_ * 0.010, 0.0014), (0, 0, 1), 0.0068, "flesh_a", 10, i, 0.8)
    done(g, "slide_box", 2000, views=("desk", "front"))


def mug():
    """Enamel mug: chipped rim, blue edge, coffee dried to a crust."""
    g = new(0.08, dust=0.1, low=0)
    r = 0.041
    g.lathe([(0.034, 0), (0.038, 0.003), (r, 0.010), (r + 0.0005, 0.084)], (0, 0, 0), "enamel", 22, cap=(1, 0))
    g.lathe([(r + 0.0005, 0.084), (r + 0.0022, 0.0865), (r + 0.0010, 0.089), (r - 0.0022, 0.087)], (0, 0, 0), "card_blue", 22)
    g.lathe([(r - 0.0022, 0.087), (r - 0.0026, 0.012), (r - 0.008, 0.007)], (0, 0, 0), "enamel", 22)
    g.lathe([(r - 0.0026, 0.020), (0.016, 0.019), (0, 0.0195)], (0, 0, 0), "water_plain_ink", 22)
    for z, k in ((0.034, 1), (0.047, 2)):
        s = [(r - 0.0030, z + 0.0022 * math.sin(j * 1.1 * k)) for j in range(23)]
        g.strip(
            [
                [
                    (
                        (r - 0.0031) * math.cos(j * math.pi / 11),
                        (r - 0.0031) * math.sin(j * math.pi / 11),
                        z + d + 0.0022 * math.sin(j * 2 * math.pi / 11 * k),
                    )
                    for j in range(23)
                ]
                for d in (0.0016, 0)
            ],
            "ink_coffee",
        )
    cable(
        g,
        [
            (r - 0.002, 0, 0.071),
            (r + 0.016, 0, 0.073),
            (r + 0.027, 0, 0.061),
            (r + 0.027, 0, 0.044),
            (r + 0.017, 0, 0.028),
            (r - 0.002, 0, 0.022),
        ],
        0.0048,
        "enamel",
        7,
        3,
    )
    s = Sheet(
        g, (0, -r - 0.0006, 0.044), (1, 0, 0), (0, 0, 1), 0.07, 0.05, lambda u, v: -(r - math.sqrt(max(1e-8, r * r - u * u)))
    )
    s.l = 0.0003
    s.type("NIGHT", 0, 0.006, 0.0115, "card_blue", mono=False, align="C", bold=0.17, wob=0)
    s.type("SHIFT", 0, -0.0115, 0.0115, "card_blue", mono=False, align="C", bold=0.17, wob=0)
    for a, z, rr in ((-2.2, 0.079, 0.0065), (-0.9, 0.010, 0.0060), (-2.6, 0.018, 0.0045), (-1.9, 0.0855, 0.004)):
        n = (math.cos(a), math.sin(a), 0)
        blot(g, ((r + 0.0008) * n[0], (r + 0.0008) * n[1], z), n, rr, "black_crackle", 8, int(z * 999), 0.8, 0.0006)
        blot(g, ((r + 0.0008) * n[0], (r + 0.0008) * n[1], z), n, rr * 0.55, "rust_spot", 7, int(z * 99), 0.8, 0.0010)
    done(g, "mug", 1500, views=("front", "desk"))


def telephone_desk():
    """Desk telephone of the sixties: moulded black case, finger wheel, handset on its cradle (node handset), coiled lead."""
    g = new(0.15, dust=0.35, low=0)
    m = "bakelite_plastic"
    L = []
    for z, y0, y1, w, r in (
        (0, -0.112, 0.108, 0.202, 0.024),
        (0.006, -0.116, 0.112, 0.208, 0.026),
        (0.026, -0.114, 0.111, 0.206, 0.026),
        (0.034, -0.108, 0.110, 0.203, 0.026),
        (0.070, -0.052, 0.104, 0.186, 0.026),
        (0.100, -0.004, 0.096, 0.166, 0.024),
        (0.107, 0.008, 0.090, 0.154, 0.020),
        (0.109, 0.018, 0.082, 0.140, 0.016),
    ):
        L.append(rloop(w, y1 - y0, r, z, 0, (y0 + y1) / 2, 4))
    g.strip(L, m, True, True)
    g.add(L[-1], [tuple(range(len(L[-1])))], m)
    [g.lathe([(0.012, 0), (0.010, 0.004)], (sx * 0.075, y, -0.0), "rubber", 7) for sx in (-1, 1) for y in (-0.08, 0.075)]
    # the dial lies on the sloping front
    d = Vector((0, 0.107, 0.069)).normalized()
    c = Vector((0, -0.060, 0.0665))
    s = Sheet(g, c, (1, 0, 0), d, 0.2, 0.2)
    s.l = 0
    n = s.n
    ring = lambda r, h, k=28: [s.P(r * math.cos(2 * math.pi * j / k), r * math.sin(2 * math.pi * j / k), h) for j in range(k)]
    g.strip([ring(0.062, -0.004), ring(0.062, 0.0025), ring(0.058, 0.0042), ring(0.045, 0.0036)], m, True, True)
    g.strip(
        [
            ring(0.0445, 0.0036),
            ring(0.0445, 0.0085),
            ring(0.0425, 0.0098),
            ring(0.0175, 0.0098),
            ring(0.0165, 0.0112),
            ring(0.0155, 0.0112),
        ],
        "black_crackle",
        True,
        True,
    )
    g.strip([ring(0.0158, 0.0113, 20), ring(0.0001, 0.0113, 20)], "paper_old", False, True)
    s.l = 0.0118
    s.type("NIGHT\nDESK", 0, 0.0012, 0.0042, align="C", mono=False, bold=0.16, wob=0, gap=1.7)
    for i in range(10):
        a = math.radians(60 + 30 * i)
        u, v = 0.0305 * math.cos(a), 0.0305 * math.sin(a)
        s.l = 0.0101
        s.fill([(u + 0.0066 * math.cos(k * 0.628), v + 0.0066 * math.sin(k * 0.628)) for k in range(10)], "print_mid")
        s.l = 0.0104
        s.fill(
            [(u + 0.0054 * math.cos(k * 0.628) + 0.0006, v + 0.0054 * math.sin(k * 0.628) - 0.0008) for k in range(10)],
            "bakelite_plastic",
        )
        s.l = 0.0044
        s.type(
            str((i + 1) % 10),
            0.0515 * math.cos(a),
            0.0515 * math.sin(a) - 0.0032,
            0.0070,
            "sticker_white_paint",
            mono=False,
            align="C",
            bold=0.16,
            wob=0,
        )
    a = math.radians(-12)
    s.g.pipe(
        [
            s.P(0.055 * math.cos(a), 0.055 * math.sin(a), 0.006),
            s.P(0.046 * math.cos(a), 0.046 * math.sin(a), 0.0135),
            s.P(0.030 * math.cos(a - 0.1), 0.030 * math.sin(a - 0.1), 0.0135),
        ],
        0.0016,
        "chrome_bright",
        5,
    )
    for sx in (-1, 1):
        g.box((0.022, 0.062, 0.020), (sx * 0.045, 0.050, 0.114), m, b=0.006)
        [g.box((0.020, 0.012, 0.026), (sx * 0.045, 0.050 + e * 0.030, 0.130), m, b=0.005) for e in (-1, 1)]
        g.lathe([(0.0045, 0), (0.0045, 0.006)], (sx * 0.045, 0.050, 0.124), "chrome_bright", 7, cap=(0, 1))
    h = G()
    hz = 0.150
    P = [
        (-0.088, 0.050, hz + 0.006),
        (-0.070, 0.050, hz + 0.017),
        (-0.040, 0.050, hz + 0.022),
        (0.040, 0.050, hz + 0.022),
        (0.070, 0.050, hz + 0.017),
        (0.088, 0.050, hz + 0.006),
    ]
    h.pipe(P, 0.0145, m, 10)
    for sx in (-1, 1):
        ax = Vector((sx * 0.34, 0, -1)).normalized()
        ex = Vector((0, 1, 0))
        ey = ax.cross(ex)
        o = Vector((sx * 0.090, 0.050, hz + 0.012))
        h.strip(
            [
                [o + ax * t + (ex * math.cos(2 * math.pi * j / 16) + ey * math.sin(2 * math.pi * j / 16)) * r for j in range(16)]
                for t, r in (
                    (-0.012, 0.004),
                    (-0.008, 0.016),
                    (0.004, 0.024),
                    (0.016, 0.0275),
                    (0.022, 0.0275),
                    (0.025, 0.024),
                    (0.026, 0.010),
                )
            ],
            m,
            True,
            True,
        )
        [
            h.add(
                [
                    o
                    + ax * 0.0262
                    + ex * (math.cos(k * 1.05) * 0.012 + math.cos(q * 1.57) * 0.0014)
                    + ey * (math.sin(k * 1.05) * 0.012 + math.sin(q * 1.57) * 0.0014)
                    for q in range(4)
                ],
                [(0, 1, 2, 3)],
                "print_mid",
            )
            for k in range(6)
        ]
    h.obj("handset", (0, 0.050, hz))
    C = []
    A = [
        Vector(p)
        for p in (
            (-0.098, 0.050, 0.140),
            (-0.130, 0.040, 0.085),
            (-0.150, 0.0, 0.030),
            (-0.175, -0.055, 0.012),
            (-0.160, -0.105, 0.011),
            (-0.125, -0.095, 0.012),
            (-0.104, -0.070, 0.014),
        )
    ]
    seg = len(A) - 1
    N = 150
    for i in range(N + 1):
        t = i / N * seg
        k = min(seg - 1, int(t))
        f = t - k
        p0, p1, p2, p3 = A[max(0, k - 1)], A[k], A[k + 1], A[min(seg, k + 2)]
        p = 0.5 * ((2 * p1) + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (3 * p1 - p0 - 3 * p2 + p3) * f**3)
        v = ((p2 - p0) + (2 * p0 - 5 * p1 + 4 * p2 - p3) * 2 * f + (3 * p1 - p0 - 3 * p2 + p3) * 3 * f * f).normalized()
        e1 = v.cross(Vector((0, 0, 1)) if abs(v.z) < 0.9 else Vector((0, 1, 0))).normalized()
        e2 = v.cross(e1)
        a = i * 2 * math.pi / 5
        C.append(p + (e1 * math.cos(a) + e2 * math.sin(a)) * 0.0058)
    g.pipe(C, 0.0017, "rubber", 4)
    cable(g, [(0.03, 0.110, 0.010), (0.06, 0.155, 0.004), (0.13, 0.185, 0.004), (0.16, 0.24, 0.004)], 0.0026, "rubber", 5)
    screw(g, (0.0, -0.1165, 0.014), (0, -1, 0), 0.003)
    done(g, "telephone_desk", 5500, views=("front", "desk"))


def ashtray():
    g = new(0.08, dust=0.2, low=0)
    n = 24
    w = lambda j, k: (-0.006 if j % 6 == 0 and k in (2, 3) else 0)
    g.lathe(
        [(0.050, 0), (0.058, 0.004), (0.063, 0.026), (0.055, 0.027), (0.046, 0.010), (0.030, 0.0075), (0, 0.0075)],
        (0, 0, 0),
        "amber_glass",
        n,
        cap=(1, 0),
        wave=w,
    )
    g.lathe([(0.040, 0.0095), (0.025, 0.0115), (0, 0.0125)], (0.004, 0, 0), "ash_ink", 12)
    q = random.Random(2)
    for i, (x, y, a, z, t) in enumerate(
        (
            (0.052, 0.0, 3.0, 0.026, -0.28),
            (-0.018, 0.018, 0.7, 0.016, 0.0),
            (0.008, -0.022, 2.2, 0.015, 0.03),
            (-0.012, -0.006, 4.1, 0.019, 0.05),
            (0.020, 0.012, 5.2, 0.018, 0.0),
        )
    ):
        d = Vector((math.cos(a) * math.cos(t), math.sin(a) * math.cos(t), math.sin(t)))
        p = Vector((x, y, z))
        L = 0.020 if i else 0.034
        g.pipe([p - d * 0.012, p + d * 0.006], 0.0040, "butt_paper", 7)
        g.pipe([p + d * 0.006, p + d * (0.006 + L * 0.5), p + d * (0.006 + L) + Vector((0, 0, -0.001))], 0.0039, "paper_white", 7)
        g.pipe([p + d * (0.006 + L), p + d * (0.010 + L)], 0.0038, "ash_ink" if i else "print_dark", 6, r2=0.0028)
    g.box((0.0022, 0.040, 0.0022), (-0.01, -0.012, 0.0205), "wood_pale", rot=(0.06, 0, 1.0))
    g.box((0.0028, 0.005, 0.0028), (-0.027, -0.0235, 0.0190), "black_crackle", rot=(0, 0, 1.0))
    [
        blot(g, (0.085 + 0.012 * k, -0.02 + 0.017 * (k % 2), 0.0002), (0, 0, 1), 0.006 - 0.001 * k, "ash_ink", 8, k)
        for k in range(3)
    ]
    done(g, "ashtray", 1200, views=("front", "desk"))


def radio_small():
    """Portable set in a leather case; the needle stands between two stations."""
    g = new(0.12, dust=0.3, low=0)
    W, H, D = 0.25, 0.165, 0.078
    g.box((W, D, H), (0, 0, H / 2), "leather", b=0.007, cut=0.12)
    y = -D / 2
    g.box((W - 0.022, 0.004, H - 0.028), (0, y - 0.001, H / 2 - 0.002), "cream_dark_paint", b=0.0015, cut=0.10)
    s = hung(g, 0, H / 2, y - 0.0032, 0, W, H)
    u0 = -W / 2 + 0.02
    g.box((W - 0.030, 0.003, 0.072), (0, y - 0.0035, 0.052), "mesh_steel", b=0.001)
    [g.box((W - 0.036, 0.0016, 0.0014), (0, y - 0.0056, 0.021 + 0.0052 * k), "chrome_bright") for k in range(13)]
    [g.box((0.0014, 0.0012, 0.066), (-0.10 + 0.0125 * k, y - 0.0053, 0.052), "chrome_bright") for k in range(17)]
    g.box((0.150, 0.004, 0.040), (0, y - 0.003, 0.122), "black_crackle", b=0.001)
    s.l = 0.0024
    [
        s.type(t, -0.062 + 0.031 * k, 0.0475, 0.0058, "dial_face", mono=False, align="C", bold=0.14, wob=0)
        for k, t in enumerate(("550", "700", "900", "1200", "1600"))
    ]
    [
        s.rule(-0.062 + 0.0062 * k, 0.0395, -0.062 + 0.0062 * k, 0.0435 if k % 5 else 0.0455, 0.0005, "dial_face")
        for k in range(21)
    ]
    s.rule(-0.066, 0.0385, 0.066, 0.0385, 0.0006, "dial_face")
    s.type("KILOCYCLES", 0, 0.0265, 0.0046, "dial_face", align="C")
    s.l = 0.0034
    s.rule(0.0415, 0.024, 0.0405, 0.055, 0.0011, "ink_red")
    for x, z, t in ((-0.099, 0.122, "VOLUME"), (0.099, 0.122, "TUNING")):
        g.lathe(
            [(0.0165, -0.004), (0.0165, -0.013), (0.0145, -0.0155), (0.004, -0.0165), (0, -0.0165)][::-1],
            (x, y, z),
            "chrome_bright",
            18,
            "Y",
        )
        g.lathe([(0.0095, -0.0170), (0.0002, -0.0172)][::-1], (x, y, z), "brass_bright", 14, "Y")
        [
            g.box(
                (0.0012, 0.004, 0.0022),
                (x + 0.0165 * math.cos(a), y - 0.009, z + 0.0165 * math.sin(a)),
                "black_crackle",
                rot=(0, -a, 0),
            )
            for a in [k * math.pi / 6 for k in range(12)]
        ]
        s.l = 0.0006
        s.type(t, x, -0.0235 + 0.043, 0.0038, align="C") if 0 else None
    cable(
        g,
        [
            (-0.085, 0, H - 0.002),
            (-0.080, 0, H + 0.022),
            (-0.045, 0, H + 0.046),
            (0, 0, H + 0.053),
            (0.045, 0, H + 0.046),
            (0.080, 0, H + 0.022),
            (0.085, 0, H - 0.002),
        ],
        0.0065,
        "leather",
        7,
        3,
    )
    [g.lathe([(0.009, -0.012), (0.009, 0.012)], (sx * 0.085, 0, H + 0.002), "brass", 8, "Y", cap=(1, 1)) for sx in (-1, 1)]
    g.pipe([(W / 2 - 0.018, D / 2 - 0.012, H - 0.01), (W / 2 + 0.030, D / 2 - 0.004, H + 0.165)], 0.0022, "chrome_bright", 6)
    g.lathe([(0, 0.004), (0.0035, 0.0), (0, -0.004)], (W / 2 + 0.031, D / 2 - 0.004, H + 0.168), "chrome_bright", 6)
    for z in (0.012, H - 0.008):  # stitching
        for k in range(15):
            x = -W / 2 + 0.015 + 0.0157 * k
            g.quad(
                (x, y - 0.0006, z),
                (x + 0.007, y - 0.0006, z),
                (x + 0.007, y - 0.0006, z + 0.0012),
                (x, y - 0.0006, z + 0.0012),
                "coat_fabric",
            )
    t = hung(g, 0.062, 0.018, y - 0.0072, -0.06, 0.075, 0.018, None, 2, 0.6)
    t.body("tape_clear_paper", 2, 1)
    t.hand("do not tune!", -0.034, -0.004, 0.0078, "ink_red")
    marker("at_sound", (0, y, H / 2))
    done(g, "radio_small", 2800, views=("front", "face"))


def vent_grille():
    """Louvred air grille; rust, grey fluff, one screw gone and the corner bent out."""
    g = new(0.15, low=0)
    W, H = 0.52, 0.36
    F = 0.036
    m = "cream_dark_paint"
    [g.box((W, 0.012, F), (0, -0.006, s * (H / 2 - F / 2)), m, b=0.003, cut=0.2) for s in (-1, 1)]
    [g.box((F, 0.012, H - 2 * F), (s * (W / 2 - F / 2), -0.006, 0), m, b=0.003, cut=0.2) for s in (-1, 1)]
    g.quad(
        (-W / 2 + F, -0.0008, -H / 2 + F),
        (W / 2 - F, -0.0008, -H / 2 + F),
        (W / 2 - F, -0.0008, H / 2 - F),
        (-W / 2 + F, -0.0008, H / 2 - F),
        "plastic_black",
    )
    q = random.Random(5)
    n = 10
    for k in range(n):
        z = -H / 2 + F + 0.014 + (H - 2 * F - 0.028) * k / (n - 1)
        b = 0.35 if k == 3 else 0
        g.box(
            (W - 2 * F + 0.004, 0.020, 0.0022),
            (0, -0.0095, z - (0.004 if b else 0)),
            m,
            rot=(0.72 + b, 0, 0.0 + b * 0.12),
            cut=0.16,
        )
        for j in range(3):
            x = q.uniform(-0.2, 0.2)
            (
                crumple(g, x, -0.013, z + 0.004, q.uniform(0.004, 0.008), k * 7 + j, "fluff_paper", 5, 4, 0.6)
                if q.random() < 0.55
                else None
            )
    g.box((0.010, 0.006, H - 2 * F), (0, -0.018, 0), m)
    for a in (-1, 1):
        for b in (-1, 1):
            x, z = a * (W / 2 - F / 2), b * (H / 2 - F / 2)
            if a == 1 and b == -1:
                blot(g, (x, -0.0121, z), (0, -1, 0), 0.0042, "plastic_black", 9, 3)
                blot(g, (x, -0.0118, z), (0, -1, 0), 0.010, "rust_spot", 9, 4)
                continue
            screw(g, (x, -0.012, z), (0, -1, 0), 0.0062, "steel_worn")
            drip(g, (x, -0.0122, z - 0.006), (0, -1, 0), 0.012 if b < 0 else 0.05, 0.007, seed=a + b * 2)
    boxchips(g, (W, 0.012, H), (0, -0.006, 0), 6, 0.013, 0.003, 3)
    [drip(g, (x, -0.0122, -H / 2 + F - 0.002), (0, -1, 0), 0.026, 0.007, seed=k) for k, x in enumerate((-0.15, -0.02, 0.11))]
    V = _bend(g, lambda p: Vector((p.x, p.y - 0.05 * max(0, (p.x - p.z - 0.30) / 0.14) ** 1.6, p.z)) if p.x - p.z > 0.30 else p)
    done(g, "vent_grille", 2600, wall=True, views=("front", "face"))


def _bend(g, f):
    for (m, s), (V, F) in g.d.items():
        V[:] = [tuple(f(Vector(v))) for v in V]


def cable_mess():
    """Leads torn out of the machines and left on the floor."""
    g = new(0.2, dust=0.08)
    q = random.Random(9)

    def loose(a, b, k, sp, z=0.0045):
        P = [Vector(a)]
        [
            P.append(Vector(a).lerp(Vector(b), i / (k + 1)) + Vector((q.uniform(-sp, sp), q.uniform(-sp, sp), 0)))
            for i in range(1, k + 1)
        ]
        P.append(Vector(b))
        return [(p.x, p.y, z + (i % 3) * z * 0.9) for i, p in enumerate(P)]

    for i, (a, b, r, m, k) in enumerate(
        (
            ((-0.58, 0.12), (0.46, -0.24), 0.0045, "rubber", 5),
            ((-0.50, -0.22), (0.52, 0.18), 0.0045, "rubber", 5),
            ((-0.10, 0.36), (0.18, -0.36), 0.0040, "print_mid", 4),
            ((0.54, -0.06), (-0.36, 0.28), 0.0036, "cream_dark_paint", 4),
        )
    ):
        P = loose((*a, 0), (*b, 0), k, 0.12, r)
        cable(g, P, r, m if m != "print_mid" else "plastic_grey", 6, 6)
        d = Vector(P[-1]) - Vector(P[-2])
        d.z = 0
        e = Vector(P[-1])
        e.z = 0.011
        plug(g, e, d, ("plastic_black", "cream_dark_paint")[i % 2])
        d = Vector(P[0]) - Vector(P[1])
        d.z = 0
        d.normalize()
        p = Vector(P[0])
        [
            g.pipe(
                [p, p + d * 0.018 + Vector((d.y, -d.x, 0)) * e_ * 0.010, p + d * 0.034 + Vector((d.y, -d.x, 0.2)) * e_ * 0.016],
                0.0014,
                c,
                4,
            )
            for e_, c in ((-1, "card_blue"), (0, "wood_dark"), (1, "card_green"))
        ]
    # a coil of thin electrode leads, held by tape
    for i, c in enumerate(("card_red", "card_blue", "sticker_yellow_paint", "card_green", "sticker_white_paint", "print_dark")):
        x0, y0 = 0.16 + 0.008 * i, 0.10 - 0.006 * i
        P = [
            (
                x0 + (0.095 + 0.004 * math.sin(j + i)) * math.cos(j * 0.7 + i * 0.2),
                y0 + (0.075 + 0.004 * math.cos(j * 1.3 + i)) * math.sin(j * 0.7 + i * 0.2),
                0.006 + 0.0022 * ((i + j // 9) % 4),
            )
            for j in range(17)
        ]
        e = (-0.10 - 0.055 * i, -0.10 - 0.02 * (i % 3) - 0.03 * i * 0.3, 0.003)
        P += [(P[-1][0] - 0.06, P[-1][1] - 0.07 - 0.012 * i, 0.004), e]
        cable(g, P, 0.0013, c, 3, 2)
        g.lathe([(0.0055, 0), (0.0050, 0.0022), (0.002, 0.0032)], (e[0], e[1], 0.001), "brass_bright", 9, cap=(0, 1))
    g.lathe([(0.0175, -0.010), (0.0185, 0), (0.0175, 0.010)], (0.162 + 0.095, 0.095, 0.012), "tape_clear_paper", 8, "Y")
    g.box((0.055, 0.030, 0.026), (-0.28, -0.02, 0.013), "cream_dark_paint", b=0.004, rot=(0, 0, 0.4))
    [
        g.lathe(
            [(0.0045, 0.0265), (0.0, 0.0266)][::-1],
            (-0.28 + 0.014 * k * math.cos(0.4), -0.02 + 0.014 * k * math.sin(0.4), 0),
            "black_crackle",
            8,
        )
        for k in (-1, 0, 1)
    ]
    t = flat(g, -0.02, 0.22, 0.0012, 0.7, 0.12, 0.03, lambda u, v: 0.004 + 0.004 * math.sin(u * 50), 3, 0.6)
    t.body("tape_clear_paper", 8, 1)
    t.hand("ch. 4 - 6", -0.045, -0.005, 0.0105, "ink")
    done(g, "cable_mess", 5500, views=("desk", "front"))


def broken_glass():
    """Splinters of a flask and a pane on the floor: a neck, a curved wall, many flat pieces."""
    g = new(0.2, low=0)
    q = random.Random(12)
    for i in range(46):
        a = q.random() * 6.283
        d = 0.36 * q.random() ** 0.75
        x, y = d * math.cos(a) * 1.15, d * math.sin(a) * 0.85
        r = 0.007 + 0.052 * q.random() ** 2.6 * (1.2 - d)
        k = 3 if q.random() < 0.6 else 4
        b = q.random() * 6.28
        tl = q.uniform(-0.13, 0.13) * (r < 0.03)
        P = [
            Vector(
                (
                    x + r * q.uniform(0.5, 1.35) * math.cos(b + j * 6.283 / k),
                    y + r * q.uniform(0.5, 1.35) * math.sin(b + j * 6.283 / k),
                    0,
                )
            )
            for j in range(k)
        ]
        z = 0.0012
        T = [(p.x, p.y, z + 0.0028 + abs(tl) * r * (j == 0) * 3) for j, p in enumerate(P)]
        B = [(p[0], p[1], p[2] - 0.0024) for p in T]
        g.add(T + B, [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))], "glass")
        g.add(T + B, [(j, j + k, (j + 1) % k + k, (j + 1) % k) for j in range(k)], "clear_jar")
    n = 16
    f = [
        [(r * math.cos(2 * math.pi * j / n) * 1.0, r * math.sin(2 * math.pi * j / n), z) for j in range(n + 1)]
        for r, z in ((0.021, 0.075), (0.018, 0.071), (0.018, 0.030))
    ]
    jag = [(0.018 + 0.010 * q.random(), 0.030 - 0.030 * q.random()) for _ in range(n)]
    jag.append(jag[0])
    f.append(
        [(jag[j][0] * math.cos(2 * math.pi * j / n), jag[j][0] * math.sin(2 * math.pi * j / n), jag[j][1]) for j in range(n + 1)]
    )
    R = Euler((0, math.radians(82), 0.6)).to_matrix()
    g.strip([[R @ Vector(p) + Vector((-0.13, 0.02, 0.0215)) for p in r] for r in f], "glass", True)  # neck of the flask
    rows = [
        [
            (0.10 + 0.055 * math.cos(t), -0.07 + 0.055 * math.sin(t), z * (1 + 0.35 * math.sin(t * 7 + 1)) if z > 0.01 else 0.001)
            for t in [1.9 + j * 0.22 for j in range(9)]
        ]
        for z in (0, 0.022, 0.046)
    ]
    g.strip(rows, "glass", True)
    g.lathe([(0, 0.002), (0.055, 0.002), (0.056, 0.007), (0.0, 0.007)], (0.10, -0.07, 0), "glass", 18)
    s = flat(g, 0.02, 0.10, 0.0004)
    [
        s.fill(
            [
                (
                    0.05 * math.cos(k * 0.45) * (1 + 0.35 * math.sin(k * 2.1 + e)) + e * 0.03,
                    0.034 * math.sin(k * 0.45) * (1 + 0.3 * math.sin(k * 1.7 + e)),
                )
                for k in range(14)
            ],
            m,
            0.0003 + 0.0002 * e,
        )
        for e, m in enumerate(("ink_coffee", "ink_stain"))
    ]
    done(g, "broken_glass", 1500, views=("desk", "front"))


def ceiling_panel_fallen():
    """A ceiling board that came down: broken in two, wet stains, a bent rail and its wire."""
    g = new(0.3, dust=0)
    mat("board_a", "C6C1B2", "matte")
    mat("board_wet", "8A7450", "matte")
    mat("board_core", "9B9284", "matte")
    q = random.Random(4)
    t = 0.018
    edge = [
        (-0.30, 0.02),
        (-0.21, -0.03),
        (-0.15, 0.015),
        (-0.05, -0.02),
        (0.03, 0.045),
        (0.12, 0.01),
        (0.20, 0.04),
        (0.30, -0.01),
    ]

    def half(sg, M):
        P = edge + [(0.30, sg * 0.30), (-0.30, sg * 0.30)]
        P = P[::sg] if sg > 0 else P[::-1]
        P = P if sg > 0 else P
        n = len(P)
        T = [M @ Vector((x, y, t)) for x, y in P]
        B = [M @ Vector((x, y, 0)) for x, y in P]
        a = sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n))
        if a < 0:
            T, B = T[::-1], B[::-1]
        c = sum(T, Vector()) / n
        g.add(T + [c], [(i, (i + 1) % n, n) for i in range(n)], "board_a")
        g.add(B, [tuple(range(n))[::-1]], "board_wet")
        g.add(T + B, [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], "board_core")
        for i in range(13):
            for j in range(5):
                x, y = -0.27 + 0.045 * i, sg * (0.27 - 0.045 * j)
                g.add(
                    [M @ Vector((x + a * 0.0035, y + b * 0.0035, t + 0.0004)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
                    [(0, 1, 2, 3)],
                    "print_mid",
                    False,
                )

    half(1, Matrix.Translation((0.03, 0.06, 0.002)) @ Euler((0.0, 0, 0.12)).to_matrix().to_4x4())
    half(
        -1,
        Matrix.Translation((-0.05, -0.06, 0.004))
        @ Euler((-0.16, 0.05, -0.18)).to_matrix().to_4x4()
        @ Matrix.Translation((0, 0, 0.0)),
    )
    aged(
        lambda p, n, s, c: (
            lerp(
                c,
                (c[0] * 0.55, c[1] * 0.40, c[2] * 0.24),
                max(
                    0,
                    min(
                        0.85,
                        0.9 * math.exp(-(((p.x - 0.10) / 0.16) ** 2 + ((p.y - 0.20) / 0.12) ** 2))
                        + 0.5 * max(0, nz(p.x * 7, p.y * 7)),
                    ),
                ),
            )
            if s == 22
            else None
        )
    )
    for i in range(26):
        a = q.random() * 6.28
        d = 0.10 + 0.32 * q.random()
        r = 0.006 + 0.020 * q.random() ** 2
        x, y = d * math.cos(a), d * math.sin(a) * 0.9
        crumple(g, x, y, r * 0.45, r, i, ("board_a", "board_core")[i % 2], 5, 4, 0.6)
    for i in range(7):
        blot(
            g,
            (q.uniform(-0.38, 0.38), q.uniform(-0.34, 0.34), 0.0002),
            (0, 0, 1),
            q.uniform(0.03, 0.07),
            "dust_ink",
            10,
            i,
            0.7,
            0.0003 + 0.00005 * i,
        )
    P = [(-0.46, 0.30, 0.004), (-0.18, 0.335, 0.006), (0.12, 0.33, 0.030), (0.42, 0.26, 0.012)]
    g.strip(
        [[Vector(p) + Vector((0, -0.012, 0.0)) for p in P], [Vector(p) + Vector((0, 0.012, 0.0)) for p in P]], "cream_dark_paint"
    )
    g.strip([[Vector(p) for p in P], [Vector(p) + Vector((0, 0, 0.028)) for p in P]], "cream_dark_paint")
    cable(
        g,
        [(0.12, 0.33, 0.058), (0.16, 0.30, 0.12), (0.23, 0.27, 0.07), (0.30, 0.18, 0.006), (0.26, 0.06, 0.024)],
        0.0014,
        "steel_worn",
        4,
    )
    done(g, "ceiling_panel_fallen", 1800, views=("front", "desk"))


def wheelchair():
    """Folding chair with chrome tubes, green vinyl, spoked wheels. wheel_l and wheel_r turn on their axles."""
    g = new(0.4)
    m = "chrome_bright"
    X = 0.215
    R = 0.30
    ay, az = 0.175, R
    S = 8
    for s in (-1, 1):
        x = s * X
        g.pipe([(x, 0.30, 0.915), (x, 0.215, 0.905), (x, 0.195, 0.87), (x, 0.185, 0.50), (x, 0.18, 0.12)], 0.0115, m, S)
        g.lathe(
            [(0.015, -0.075), (0.0165, -0.02), (0.0165, 0.03), (0.014, 0.036)],
            (x, 0.245 + 0.02, 0.909),
            "rubber",
            9,
            "Y",
            cap=(1, 1),
        )
        g.pipe([(x, 0.185, 0.50), (x, -0.215, 0.50), (x, -0.245, 0.485), (x, -0.255, 0.45), (x, -0.275, 0.13)], 0.0115, m, S)
        g.pipe([(x, 0.18, 0.16), (x, -0.27, 0.16)], 0.0105, m, S)
        g.pipe([(x, -0.215, 0.50), (x, -0.205, 0.16)], 0.0105, m, S)
        ax = s * (X + 0.022)
        g.pipe(
            [(ax, 0.185, 0.62), (ax, 0.18, 0.70), (ax, 0.14, 0.715), (ax, -0.13, 0.715), (ax, -0.17, 0.70), (ax, -0.18, 0.50)],
            0.0095,
            m,
            7,
        )
        g.box((0.040, 0.27, 0.030), (ax, -0.005, 0.732), "vinyl_green_leather", b=0.010, cut=0.14)
        g.box((0.003, 0.33, 0.17), (ax - s * 0.004, 0.0, 0.605), m, cut=0.2, b=0)  # arm and side plate
        g.pipe([(x, -0.275, 0.16), (x, -0.33, 0.13), (x * 0.92, -0.375, 0.105)], 0.0095, m, 7)
        (
            g.box((0.155, 0.115, 0.010), (s * 0.118, -0.395, 0.098), "steel_worn", b=0.003, rot=(-0.14 if s < 0 else 1.15, 0, 0))
            if s < 0
            else g.box((0.010, 0.115, 0.150), (x * 0.90, -0.392, 0.165), "steel_worn", b=0.003)
        )  # one plate down, one folded up
        cx, cy = x, -0.245
        g.pipe([(cx, cy + 0.0, 0.17), (cx, cy + 0.02, 0.125), (cx, cy + 0.045, 0.068)], 0.0085, m, 6)
        [g.box((0.003, 0.022, 0.075), (cx + e * 0.018, cy + 0.045, 0.088), m) for e in (-1, 1)]
        g.lathe([(0.055, -0.011), (0.0675, -0.010), (0.0675, 0.010), (0.055, 0.011)], (cx, cy + 0.045, 0.0675), "rubber", 16, "X")
        g.lathe([(0.008, -0.014), (0.008, 0.014)], (cx, cy + 0.045, 0.0675), m, 8, "X", cap=(1, 1))
        [
            g.pipe(
                [
                    (cx, cy + 0.045 + 0.008 * math.cos(a), 0.0675 + 0.008 * math.sin(a)),
                    (cx, cy + 0.045 + 0.056 * math.cos(a), 0.0675 + 0.056 * math.sin(a)),
                ],
                0.004,
                "steel_worn",
                4,
                cap=False,
            )
            for a in [k * math.pi / 3 for k in range(6)]
        ]
        w = G()
        wx = s * (X + 0.062)
        c = (wx, ay, az)
        w.lathe(
            [(R - 0.022, -0.012), (R - 0.004, -0.0125), (R, -0.006), (R, 0.006), (R - 0.004, 0.0125), (R - 0.022, 0.012)],
            c,
            "rubber",
            32,
            "X",
        )
        w.lathe([(R - 0.024, 0.010), (R - 0.030, 0.004), (R - 0.030, -0.004), (R - 0.024, -0.010)][::-1], c, m, 32, "X")
        w.pipe(
            [
                (wx + s * 0.030, ay + (R - 0.022) * math.cos(k * math.pi / 14), az + (R - 0.022) * math.sin(k * math.pi / 14))
                for k in range(28)
            ],
            0.0065,
            m,
            5,
            closed=True,
        )
        w.lathe([(0.020, -0.024), (0.020, 0.024)], c, m, 10, "X", cap=(1, 1))
        [
            w.pipe(
                [
                    (wx + s * 0.0, ay + (R - 0.026) * math.cos(a), az + (R - 0.026) * math.sin(a)),
                    (wx + s * 0.030, ay + (R - 0.024) * math.cos(a), az + (R - 0.024) * math.sin(a)),
                ],
                0.003,
                m,
                4,
                cap=False,
            )
            for a in [k * math.pi / 3 + 0.2 for k in range(6)]
        ]
        for k in range(24):
            a = k * math.pi / 12
            e = (-1 if k % 2 else 1) * 0.018
            b = a + (0.35 if k % 4 < 2 else -0.35)
            w.pipe(
                [
                    (wx + e, ay + 0.019 * math.cos(b), az + 0.019 * math.sin(b)),
                    (wx, ay + (R - 0.028) * math.cos(a), az + (R - 0.028) * math.sin(a)),
                ],
                0.0012,
                "steel_worn",
                3,
                cap=False,
                smooth=False,
            )
        w.obj("wheel_l" if s < 0 else "wheel_r", c)
        g.pipe([(s * (X - 0.01), ay, az), (s * (X + 0.10), ay, az)], 0.008, "steel_worn", 7)
        g.pipe([(s * (X + 0.012), -0.10, 0.52), (s * (X + 0.030), -0.12, 0.60)], 0.006, "steel_worn", 6)
        g.lathe([(0.009, -0.02), (0.009, 0.02)], (s * (X + 0.030), -0.12, 0.612), "rubber", 7, cap=(1, 1))
    for a, b in ((-1, 1), (1, -1)):
        g.pipe([(a * X, -0.02 + 0.012 * a, 0.175), (b * (X - 0.01), -0.02 + 0.012 * a, 0.485)], 0.0100, m, 7)
    g.lathe([(0.012, -0.020), (0.012, 0.020)], (0, -0.02, 0.330), "steel_worn", 8, "Y", cap=(1, 1))
    v = "vinyl_green_leather"
    seat = [
        [
            (
                -X + 2 * X * i / 10,
                -0.235 + 0.40 * j / 8,
                0.505 - 0.055 * math.sin(math.pi * i / 10) ** 0.8 + 0.004 * nz(i * 0.9, j * 0.8),
            )
            for i in range(11)
        ]
        for j in range(9)
    ]
    g.strip(seat, v, True)
    g.strip([[(x, y, z - 0.007) for x, y, z in r] for r in seat][::-1], "coat_fabric_dark", True)
    g.strip([[(x, y, z - 0.007) for x, y, z in seat[0]], seat[0]], v, True)
    bk = [
        [
            (-X + 2 * X * i / 10, 0.190 + 0.045 * math.sin(math.pi * i / 10) ** 0.8 + 0.004 * nz(i, j, 2), 0.53 + 0.345 * j / 7)
            for i in range(11)
        ]
        for j in range(8)
    ]
    g.strip(bk, v, True)
    g.strip([[(x, y + 0.007, z) for x, y, z in r] for r in bk][::-1], v, True)
    g.strip([bk[-1], [(x, y + 0.007, z) for x, y, z in bk[-1]]], v, True)
    for u in (-0.12, -0.04, 0.04, 0.12):
        i = (u + X) / (2 * X)
        y = 0.190 + 0.045 * math.sin(math.pi * i) ** 0.8
        g.quad(
            (u - 0.0012, y - 0.0025, 0.56),
            (u + 0.0012, y - 0.0025, 0.56),
            (u + 0.0012, y - 0.0025, 0.85),
            (u - 0.0012, y - 0.0025, 0.85),
            "black_crackle",
        )  # seams
    [
        blot(g, p, (0, -0.25, 1), r, mm, 9, k)
        for k, (p, r, mm) in enumerate(
            (((0.07, -0.10, 0.4555), 0.030, "mattress_fabric"), ((-0.09, 0.02, 0.463), 0.015, "mattress_fabric"))
        )
    ]
    t = Sheet(g, (0, 0.243, 0.79), (-1, 0, 0), (0, 0, 1), 0.20, 0.045)
    t.l = 0.0002
    t.type("SLEEP LAB  2", 0, -0.008, 0.020, "sticker_white_paint", mono=False, align="C", wob=0.1, bold=0.16)
    aged(
        lambda p, n, s, c: (
            lerp(c, (0.10, 0.045, 0.02), max(0, min(0.7, (0.35 - p.z) * 1.8 * (0.4 + nz(p.x * 20, p.y * 20, p.z * 20)))))
            if s == 10 and p.z < 0.35
            else None
        )
    )
    col("col_a", (0.62, 0.80, 0.92), (0, -0.03, 0.46))
    done(g, "wheelchair", 8000, views=("front", "back"), shots=[shot("seat", (0.7, -1.0, 1.25), (0, 0, 0.55))])


def iv_stand():
    g = new(0.35)
    m = "chrome_bright"
    for k in range(5):
        a = k * 1.2566 + 0.3
        c, s = math.cos(a), math.sin(a)
        g.pipe(
            [(0.02 * c, 0.02 * s, 0.115), (0.13 * c, 0.13 * s, 0.10), (0.265 * c, 0.265 * s, 0.075)],
            0.0115,
            "steel_worn",
            7,
            r2=0.009,
        )
        g.pipe([(0.265 * c, 0.265 * s, 0.080), (0.265 * c, 0.265 * s, 0.052)], 0.007, "steel_worn", 6)
        [
            g.box(
                (0.034, 0.003, 0.030), (0.265 * c + e * -s * 0.012, 0.265 * s + e * c * 0.012, 0.040), "steel_worn", rot=(0, 0, a)
            )
            for e in (-1, 1)
        ]
        ex = (-s, c)
        g.strip(
            [
                [
                    (
                        0.265 * c + r * math.cos(j * 0.5236) * c + ex[0] * w,
                        0.265 * s + r * math.cos(j * 0.5236) * s + ex[1] * w,
                        0.026 + r * math.sin(j * 0.5236),
                    )
                    for j in range(12)
                ]
                for r, w in ((0.018, -0.009), (0.026, -0.008), (0.026, 0.008), (0.018, 0.009))
            ],
            "rubber",
            True,
            True,
        )
    g.lathe(
        [(0.030, 0.095), (0.034, 0.10), (0.034, 0.13), (0.020, 0.145), (0.017, 0.16)], (0, 0, 0), "steel_worn", 12, cap=(1, 0)
    )
    g.pipe([(0, 0, 0.12), (0, 0, 1.12)], 0.0135, m, 10)
    g.lathe([(0.0135, 1.09), (0.020, 1.095), (0.020, 1.135), (0.0145, 1.14)], (0, 0, 0), "black_crackle", 10, cap=(1, 1))
    g.pipe([(0.018, 0, 1.115), (0.040, 0, 1.115)], 0.004, "steel", 6)
    g.lathe([(0.012, -0.006), (0.012, 0.006)], (0.044, 0, 1.115), "black_crackle", 8, "X", cap=(1, 1))
    g.pipe([(0, 0, 1.12), (0, 0, 1.90)], 0.0085, m, 8)
    for s in (-1, 1):
        g.pipe(
            [
                (0, 0, 1.885),
                (s * 0.08, 0, 1.915),
                (s * 0.125, 0, 1.900),
                (s * 0.135, 0, 1.870),
                (s * 0.120, 0, 1.850),
                (s * 0.105, 0, 1.862),
            ],
            0.0045,
            m,
            6,
        )
    x, z = 0.118, 1.585
    g.pipe(
        [
            (x - 0.030, 0, z + 0.055),
            (x - 0.020, 0, z + 0.215),
            (x, 0, z + 0.262),
            (x + 0.020, 0, z + 0.215),
            (x + 0.030, 0, z + 0.055),
        ],
        0.0016,
        "steel",
        4,
    )
    g.lathe(
        [
            (0.0, 0.215),
            (0.034, 0.212),
            (0.040, 0.200),
            (0.041, 0.085),
            (0.036, 0.060),
            (0.016, 0.040),
            (0.0145, 0.020),
            (0.017, 0.016),
            (0.017, 0.004),
        ][::-1],
        (x, 0, z),
        "glass",
        16,
        cap=(0, 0),
    )
    g.lathe(
        [(0.0, 0.120), (0.0385, 0.120), (0.0385, 0.086), (0.034, 0.062), (0.013, 0.040), (0.0125, 0.02)][::-1],
        (x, 0, z),
        "saline_ink",
        14,
    )
    g.lathe([(0.018, -0.004), (0.018, 0.012)], (x, 0, z), "rubber", 10, cap=(1, 1))
    g.lathe([(0.0425, 0.075), (0.0425, 0.082)], (x, 0, z), "steel", 16)
    label(g, x, 0, z + 0.140, 0.041, 0.062, 0.062, ("SALINE 0.9 %", "500 ML", "BED 2"), 0.0078, "paper_white", seed=3)
    g.lathe([(0.003, -0.012), (0.010, -0.016), (0.010, -0.055), (0.003, -0.062)][::-1], (x, 0, z), "glass", 10)
    cable(
        g,
        [
            (x, 0, z - 0.06),
            (x + 0.010, -0.02, 1.35),
            (x + 0.050, -0.05, 1.08),
            (x + 0.045, -0.03, 0.86),
            (x - 0.01, -0.045, 0.80),
            (x - 0.045, -0.035, 0.92),
            (x - 0.055, -0.03, 1.02),
        ],
        0.0024,
        "cream_dark_paint",
        5,
        5,
    )
    g.box((0.020, 0.014, 0.030), (x + 0.047, -0.048, 1.09), "sticker_white_paint", b=0.003, rot=(0, 0.15, 0))
    g.pipe([(x - 0.055, -0.03, 1.02), (x - 0.058, -0.028, 1.045)], 0.0035, "card_blue", 6)
    g.pipe([(x - 0.058, -0.028, 1.045), (x - 0.062, -0.026, 1.080)], 0.0009, "steel", 4)
    g.pipe([(-0.010, -0.012, 1.04), (0.03, -0.022, 1.05)], 0.003, "tape_clear_paper", 4) if 0 else None
    col("col_a", (0.44, 0.44, 1.9), (0, 0, 0.95))
    done(
        g,
        "iv_stand",
        3500,
        views=("front",),
        shots=[shot("bottle", (0.35, -0.85, 1.75), (0.09, 0, 1.62)), shot("base", (0.5, -1.0, 0.6), (0, 0, 0.12))],
    )


def _crate(g, x, y, z, W, D, H, a, words, sd, lid=True):
    """Nailed boards on battens; the letters went on with a stencil."""
    q = random.Random(sd)
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, "Z")
    k = G()
    t = 0.018
    n = max(2, round(H / 0.15))
    h = H / n
    for i in range(n):
        for s in (-1, 1):
            e = q.uniform(-0.0025, 0.0025)
            k.box(
                (W, t, h - 0.006),
                (0, s * (D / 2 - t / 2) + e, h * (i + 0.5)),
                "wood_pale" if q.random() < 0.35 else "wood",
                b=0.002,
                skip="+y" if s < 0 else "-y",
            )
            k.box(
                (t, D - 2 * t, h - 0.006),
                (s * (W / 2 - t / 2) + e, 0, h * (i + 0.5)),
                "wood_pale" if q.random() < 0.35 else "wood",
            )
    for sx in (-1, 1):
        [k.box((0.055, t, H), (sx * (W / 2 - 0.03), s * (D / 2 + t / 2), H / 2), "wood", b=0.003) for s in (-1, 1)]
        [
            screw(
                k,
                (sx * (W / 2 - 0.03) + e * 0.012, -D / 2 - t, h * (i + 0.5) + e * 0.02),
                (0, -1, 0),
                0.0042,
                "rust_spot",
                "rust_spot",
            )
            for i in range(n)
            for e in (-1, 1)
        ]
        k.box((0.10, 0.012, 0.03), (0, 0, 0), "wood") if 0 else None
        k.pipe(
            [
                (sx * W / 2, -0.07, H * 0.66),
                (sx * (W / 2 + 0.030), -0.05, H * 0.62),
                (sx * (W / 2 + 0.032), 0.05, H * 0.62),
                (sx * W / 2, 0.07, H * 0.66),
            ],
            0.008,
            "mattress_fabric",
            6,
        )
    k.box((W - 0.04, D - 0.04, 0.012), (0, 0, 0.010), "wood_dark")
    if lid:
        m = max(3, round(D / 0.14))
        [
            k.box(
                (W + 0.004, (D + 2 * t) / m - 0.006, t),
                (0, -D / 2 - t + (D + 2 * t) * (i + 0.5) / m, H + t / 2),
                "wood_pale" if q.random() < 0.3 else "wood",
                b=0.002,
            )
            for i in range(m)
        ]
    s = hung(k, 0, 0, -D / 2 - 0.0030, 0, W, H)
    s.l = 0.0004
    for t_, u, v, size in words:
        s.type(t_, u, v, size, "black_crackle", mono=False, align="C", wob=0, bold=0.17)
    for (mm, sm), (V, F) in k.d.items():
        g.add([M @ Vector(p) for p in V], F, mm, sm)
    return M


def crate_stack():
    g = new(0.45)
    _crate(
        g,
        -0.30,
        0.02,
        0,
        0.74,
        0.52,
        0.46,
        0.03,
        [("ASHMOOR STATION", 0, 0.32, 0.045), ("GLASS  40 MM", 0, 0.21, 0.052), ("2 SHEETS", 0, 0.12, 0.045)],
        1,
    )
    _crate(g, 0.42, -0.03, 0, 0.58, 0.50, 0.40, -0.10, [("RED LAMPS", 0, 0.24, 0.048), ("12 PIECES", 0, 0.14, 0.040)], 2, False)
    M = _crate(
        g, -0.26, 0.0, 0.479, 0.60, 0.46, 0.36, -0.07, [("ASHMOOR", 0, 0.255, 0.052), ("THIS SIDE UP", 0, 0.055, 0.040)], 3
    )
    s = Sheet(g, M @ Vector((0, -0.2333, 0.0)), M.to_3x3() @ Vector((1, 0, 0)), (0, 0, 1), 0.6, 0.36)
    s.l = 0.0004
    for e in (-1, 1):
        s.fill(
            [
                (e * 0.16 - 0.012, 0.12),
                (e * 0.16 + 0.012, 0.12),
                (e * 0.16 + 0.012, 0.175),
                (e * 0.16 + 0.034, 0.175),
                (e * 0.16, 0.225),
                (e * 0.16 - 0.034, 0.175),
                (e * 0.16 - 0.012, 0.175),
            ],
            "black_crackle",
        )
    q = random.Random(5)
    [
        g.pipe(
            [
                (0.42 + q.uniform(-0.24, 0.24), -0.03 + q.uniform(-0.20, 0.20), 0.33),
                (0.42 + q.uniform(-0.24, 0.24), -0.03 + q.uniform(-0.20, 0.20), 0.37 + 0.05 * q.random()),
                (0.42 + q.uniform(-0.27, 0.27), -0.03 + q.uniform(-0.24, 0.24), 0.36),
            ],
            0.0026,
            "strap_canvas_fabric" if i % 3 else "paper_yellow",
            3,
            cap=False,
            smooth=False,
        )
        for i in range(70)
    ]
    g.add(
        [
            (0.42 + dx, -0.03 + dy, 0.33 + 0.02 * nz(dx * 9, dy * 9))
            for dx, dy in ((-0.27, -0.21), (0.27, -0.25), (0.25, 0.21), (-0.25, 0.23))
        ],
        [(0, 1, 2, 3)],
        "strap_canvas_fabric",
    )
    for i, (x, y) in enumerate(((0.32, -0.08), (0.45, 0.02))):
        g.lathe(
            [(0.0, 0.06), (0.022, 0.055), (0.034, 0.030), (0.034, 0.012), (0.020, -0.02), (0.020, -0.05)],
            (x, y, 0.395),
            "vinyl_red_leather",
            12,
        )  # red lamps in the straw
    g.box((0.62, 0.14, 0.018), (0.60, -0.375, 0.115), "wood", b=0.002, rot=(1.15, 0, 0.10))
    g.box((0.62, 0.13, 0.018), (0.50, -0.33, 0.010), "wood_pale", b=0.002, rot=(0, 0, 0.35))
    g.pipe([(0.05, -0.02, 0.875), (0.17, -0.24, 0.880), (0.20, -0.26, 0.900)], 0.009, "steel_worn", 6)
    g.pipe([(0.05, -0.02, 0.875), (0.03, 0.02, 0.870), (0.015, 0.03, 0.862)], 0.009, "steel_worn", 6, r2=0.004)
    col("col_a", (0.80, 0.58, 0.87), (-0.29, 0.01, 0.435))
    col("col_b", (0.64, 0.58, 0.42), (0.42, -0.03, 0.21), -0.10)
    done(g, "crate_stack", 6000, views=("front", "face"))


def _box(g, x, y, z, a, words, sd, lid=True, W=0.33, D=0.40, H=0.26):
    q = random.Random(sd)
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, "Z")
    k = G()
    c = "archive_carton"
    dent = q.uniform(0.0, 0.02)
    k.box((W, D, H), (0, 0, H / 2), c, b=0.003, cut=0.14, skip="+z" if not lid else "")
    if lid:
        k.box((W + 0.012, D + 0.012, 0.055), (0, 0, H - 0.020), "archive_lid_carton", b=0.004, cut=0.14)
    else:
        k.box((W - 0.008, D - 0.008, H - 0.01), (0, 0, H / 2 + 0.003), "paper_dark", skip="+z")
    V = [
        (0.042 * math.cos(t) + (0.022 if math.cos(t) > 0 else -0.022), -D / 2 - 0.0009, H * 0.70 + 0.014 * math.sin(t) - 0.012)
        for t in [2 * math.pi * j / 14 for j in range(14)]
    ]
    k.add(V, [tuple(range(14))], "plastic_black")  # hand hole
    s = hung(k, 0.0, H * 0.35, -D / 2 - 0.0006, q.uniform(-0.03, 0.03), 0.20, 0.095, None, sd, 0.7)
    s.body("paper_white", 3, 2)
    s.frame(-0.095, -0.042, 0.095, 0.042, 0.0010, "ink_red")
    s.type(words[0], -0.088, 0.024, 0.0088, "ink_red", bold=0.15, wob=0)
    [s.hand(t, -0.084, 0.0015 - 0.0225 * i, 0.0165, "ink", bold=0.10) for i, t in enumerate(words[1:])]
    if q.random() < 0.6:
        (
            k.quad(
                (-0.028, -D / 2 - 0.0070, H - 0.045),
                (0.028, -D / 2 - 0.0070, H - 0.045),
                (0.028, -D / 2 - 0.0070, H + 0.004),
                (-0.028, -D / 2 - 0.0070, H + 0.004),
                "tape_clear_paper",
            )
            if lid
            else None
        )
    for (mm, sm), (V, F) in k.d.items():
        P = [Vector(v) for v in V]
        P = [
            Vector(
                (
                    p.x - (dent * (p.z / H) if p.x > W / 2 - 0.01 and p.y < -D / 2 + 0.06 else 0),
                    p.y + (dent * (p.z / H) * 0.8 if p.x > W / 2 - 0.05 and p.y < -D / 2 + 0.02 and mm == c else 0),
                    p.z,
                )
            )
            for p in P
        ]
        g.add([M @ p for p in P], F, mm, sm)
    return M


def filing_boxes():
    """Archive cartons, written on by hand; one is open and somebody has taken a file out."""
    g = new(0.35)
    T = "ASHMOOR  FILES"
    _box(g, -0.36, 0.02, 0, 0.04, (T, "Subject 1 - 3", "1984, closed"), 1)
    _box(g, 0.0, 0.0, 0, -0.03, (T, "Subject 4 - 6", "1986, closed"), 2)
    _box(g, -0.34, 0.01, 0.264, -0.06, (T, "Night reports", "Jan - Oct 87"), 3)
    _box(g, 0.385, -0.02, 0, 0.09, (T, "Photographs", "every room"), 5)
    M = _box(g, 0.02, -0.01, 0.264, 0.10, (T, "Subject 7", "not closed"), 4, False)
    q = random.Random(8)
    R = M.to_3x3()
    for i in range(13):
        y = -0.140 + 0.0240 * i
        up = 0.05 if i == 4 else q.uniform(-0.012, 0.004)
        m = ("card_blue", "paper_brown", "card_green", "paper_brown", "card_red")[i % 5]
        tl = q.uniform(-0.09, 0.05)
        if i == 5:
            continue
        o = M @ Vector((0, y, 0.012 + up))
        k = G()
        k.box((0.305, 0.0022, 0.235), (0, 0, 0.1175), m, rot=(tl, 0, 0))
        k.box((0.07, 0.0022, 0.016), (-0.10 + 0.05 * (i % 4), -math.sin(tl) * 0.24, 0.242), m, rot=(tl, 0, 0))
        k.box((0.295, 0.004, 0.225), (0, 0.004, 0.1165), "paper_white", rot=(tl, 0, 0))
        [g.add([o + R @ Vector(v) for v in V], F, mm, sm) for (mm, sm), (V, F) in k.d.items()]
    # the file lies open in front
    g.box((0.24, 0.31, 0.002), (-0.13, -0.40, 0.001), "paper_brown", rot=(0, 0, 0.25))
    g.box((0.24, 0.31, 0.002), (0.105, -0.338, 0.002), "paper_brown", rot=(0, 0.02, 0.25))
    s = flat(g, -0.13, -0.40, 0.0030, 0.27, curl=corner(0.21, 0.297, 1, -1, 0.08, 0.02), seed=2)
    s.body()
    s.head("SUBJECT 7", 0.018, 0, 0.112, "ink", 0.013)
    s.type("SEE THE FILM.  DO NOT TRUST\nTHE WRITTEN REPORTS OF THIS NIGHT.", -0.088, 0.085, 0.0050, gap=2.0)
    s.rect(-0.05, -0.075, 0.05, 0.045, "print_white", 0.0006)
    s.rect(-0.044, -0.060, 0.044, 0.039, "print_dark", 0.0010)
    s.l = 0.0013
    s.fill([(-0.030, -0.060), (0.030, -0.060), (0.030, 0.015), (-0.030, 0.015)], "print_mid")
    s.l = 0.0016
    [
        s.fill(
            [(e * 0.013 + 0.0062 * math.cos(k * 0.785), -0.008 + 0.0075 * math.sin(k * 0.785)) for k in range(8)], "print_light"
        )
        for e in (-1, 1)
    ]
    [
        s.fill(
            [
                (e * 0.013 - 0.008, -0.050),
                (e * 0.013 + 0.008, -0.050),
                (e * 0.013 + 0.0045, -0.016),
                (e * 0.013 - 0.0045, -0.016),
            ],
            "print_light",
        )
        for e in (-1, 1)
    ]
    s.l = 0.0008
    s.hand("two, on one film", -0.048, -0.095, 0.0085, "ink_red")
    col("col_a", (1.12, 0.46, 0.27), (0.0, 0, 0.135))
    col("col_b", (0.72, 0.44, 0.27), (-0.16, 0, 0.40))
    done(g, "filing_boxes", 6000, views=("front", "face"), shots=[shot("open", (0.1, -0.85, 0.95), (0, -0.15, 0.35))])


T = [
    coat_stand,
    waste_bin,
    clock_wall,
    sink_unit,
    reagent_shelf,
    slide_box,
    mug,
    telephone_desk,
    ashtray,
    radio_small,
    vent_grille,
    cable_mess,
    broken_glass,
    ceiling_panel_fallen,
    wheelchair,
    iv_stand,
    crate_stack,
    filing_boxes,
]
if __name__ == "__main__":
    run(T)
