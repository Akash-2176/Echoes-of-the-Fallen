"""Paper, print and signs of the Labs. Every word can be read; dates fit together: the last night is Thursday 19 November 1987, 03:20.
Wall things: back at y=0, centre at the origin. Table things stand on z=0."""

import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _lab import *


def pile(g, x, y, n, w=0.21, h=0.297, a=0.0, seed=1, t=0.004, z=0.0, m=("paper_white", "paper_old", "paper_white", "paper_blue")):
    """A loose stack; returns the height."""
    q = random.Random(seed)
    for i in range(n):
        d = t * q.uniform(0.5, 1.3)
        g.box(
            (w, h, d - 0.0003),
            (x + q.uniform(-0.006, 0.006), y + q.uniform(-0.006, 0.006), z + d / 2),
            m[i % len(m)],
            rot=(0, 0, a + q.uniform(-0.09, 0.09)),
            skip="-z",
        )
        z += d
    return z


def clip(s, u, v, m="steel_worn"):
    P = [
        (-0.0035, -0.018),
        (-0.0035, 0.006),
        (-0.0018, 0.0085),
        (0.0018, 0.0085),
        (0.0035, 0.006),
        (0.0035, -0.020),
        (0.0018, -0.0225),
        (-0.0012, -0.0225),
        (-0.0024, -0.020),
        (-0.0024, 0.001),
        (-0.001, 0.003),
        (0.001, 0.003),
        (0.0024, 0.001),
        (0.0024, -0.014),
    ]
    s.g.pipe([s.P(u + a, v + b, 0.0012) for a, b in P], 0.0006, m, 4)


def pin(g, x, z, m, y=-0.012):
    g.lathe(
        [(0, -0.011), (0.0035, -0.010), (0.0038, -0.007), (0.0022, -0.005), (0.0045, -0.001), (0.0045, 0)], (x, y, z), m, 7, "Y"
    )


def stamp(s, t, u, v, size, rot=0.12, m="ink_stamp", w=None):
    W = size * 0.8 * len(t) * 0.98
    s.type(t, u - W / 2 * math.cos(rot), v - W / 2 * math.sin(rot), size, m, bold=0.17, rot=rot, wob=0.05)
    c, sn = math.cos(rot), math.sin(rot)
    f = lambda a, b: (u + a * c - b * sn, v + a * sn + b * c)
    s.ink(
        [
            f(-W / 2 - size * 0.6, -size * 0.6),
            f(W / 2 + size * 0.4, -size * 0.6),
            f(W / 2 + size * 0.4, size * 1.6),
            f(-W / 2 - size * 0.6, size * 1.6),
            f(-W / 2 - size * 0.6, -size * 0.6),
        ],
        size * 0.14,
        m,
    )


def waves(kind, n, q):
    """Real shapes of the sleeping brain, about ten seconds: list of heights, -1..1 is 100 microvolts."""
    out = []
    ph = [q.random() * 6.28 for _ in range(12)]
    for i in range(n):
        t = 10 * i / n
        s = lambda f, k: math.sin(2 * math.pi * f * t + ph[k] + 1.1 * math.sin(t * 1.3 + k))
        r = q.uniform(-1, 1)
        if kind == "awake":
            y = 0.10 * r + 0.10 * s(9.5, 0) * (1 if t > 4.5 else 0.25) + 0.05 * s(17, 1)
        elif kind == "s1":
            y = (
                0.13 * s(5.2, 0)
                + 0.08 * s(6.7, 1)
                + 0.05 * r
                + (0.40 * math.exp(-(((t - 6.8) / 0.09) ** 2)) - 0.22 * math.exp(-(((t - 7.02) / 0.12) ** 2)))
            )
        elif kind == "s2":
            y = 0.14 * s(3.4, 0) + 0.09 * s(5.3, 1) + 0.04 * r
            for c in (2.2, 7.6):
                y += 0.33 * math.sin(2 * math.pi * 13 * t) * math.exp(-(((t - c) / 0.42) ** 2))  # sleep spindle
            y += 0.95 * math.exp(-(((t - 4.75) / 0.10) ** 2)) - 0.80 * math.exp(-(((t - 5.10) / 0.22) ** 2))  # K-complex
        elif kind == "s3":
            y = 0.38 * s(1.5, 0) * (0.6 + 0.4 * s(0.23, 3)) + 0.18 * s(3.1, 1) + 0.07 * r
        elif kind == "s4":
            y = 0.62 * s(0.85, 0) + 0.26 * s(1.6, 1) + 0.05 * r
        else:
            y = (
                0.10 * s(6, 0) + 0.08 * r + (0.20 * (2 * ((t * 2.7) % 1) - 1) if 3 < t < 5.4 else 0.05 * s(11, 2))
            )  # REM with saw teeth
        out.append(y)
    return out


def trace(s, u0, u1, v, ys, amp, t=0.0008, m="ink"):
    n = len(ys)
    s.ink([(u0 + (u1 - u0) * i / (n - 1), v + y * amp) for i, y in enumerate(ys)], t, m)


def calendar_wall():
    """November 1987 began on a Sunday. Crossed out up to the 18th; the 19th has a red ring."""
    import datetime

    assert datetime.date(1987, 11, 1).weekday() == 6
    g = new(0.12, low=0)
    W, H = 0.34, 0.56
    q = random.Random(4)
    cl = lambda u, v: 0.045 * max(0, ((u - W / 2) - (v + H / 2) * 0.9 + 0.115) / 0.115) ** 1.7 + 0.004 * (1 - (v + H / 2) / H)
    for k in range(3):
        Sheet(g, (0, -0.0012 - 0.0006 * k, -0.0), (1, 0, 0), (0, 0, 1), W - 0.002 * k, H - 0.002 - 0.003 * k, None, k, 0.5).body(
            "paper_old", 2, 2
        )
    s = Sheet(g, (0, -0.0036, 0), (1, 0, 0), (0, 0, 1), W, H, cl, 3, 0.45)
    s.body("paper_white", 12, 16)
    top = H / 2
    # the picture: a lake in the mountains in autumn, printed in flat colours
    a, b, c, d = -W / 2 + 0.012, W / 2 - 0.012, 0.045, top - 0.034
    f = lambda u, v: (a + (b - a) * max(0, min(1, u)), c + (d - c) * v)
    s.rect(a, c, b, d, "print_sky", 0.0003)
    s.l = 0.0005
    s.fill([f(*p) for p in ((0, 0.80), (0.28, 0.88), (0.6, 0.83), (1, 0.91), (1, 1), (0, 1))], "print_white")
    s.l = 0.0007
    s.fill([f(0.68 + 0.055 * math.cos(k * 0.6283), 0.80 + 0.075 * math.sin(k * 0.6283)) for k in range(10)], "print_light")
    s.l = 0.0009
    s.fill(
        [
            f(*p)
            for p in (
                (0, 0.42),
                (0, 0.62),
                (0.10, 0.70),
                (0.19, 0.63),
                (0.33, 0.82),
                (0.45, 0.66),
                (0.55, 0.71),
                (0.70, 0.60),
                (0.84, 0.72),
                (1, 0.62),
                (1, 0.42),
            )
        ],
        "print_hill_far",
    )
    s.l = 0.0011
    s.fill(
        [f(*p) for p in ((0.285, 0.755), (0.33, 0.82), (0.385, 0.745), (0.355, 0.755), (0.335, 0.735), (0.31, 0.765))],
        "print_white",
    )
    s.l = 0.0013
    s.fill(
        [f(*p) for p in ((0, 0.36), (0, 0.52), (0.16, 0.56), (0.36, 0.47), (0.58, 0.53), (0.80, 0.46), (1, 0.55), (1, 0.36))],
        "print_hill",
    )
    s.l = 0.0015
    s.fill([f(*p) for p in ((0, 0.0), (0, 0.37), (0.4, 0.35), (1, 0.38), (1, 0))], "print_sky")
    s.l = 0.0017
    [
        s.fill([f(x, y), f(x + w, y), f(x + w * 0.9, y + 0.012), f(x + 0.02, y + 0.012)], "print_white")
        for x, y, w in ((0.42, 0.27, 0.30), (0.52, 0.21, 0.18), (0.30, 0.15, 0.22), (0.62, 0.31, 0.2))
    ]
    s.fill([f(*p) for p in ((0, 0), (0, 0.16), (0.14, 0.13), (0.34, 0.04), (0.42, 0))], "print_tree")
    s.fill([f(*p) for p in ((1, 0), (1, 0.20), (0.88, 0.15), (0.74, 0.05), (0.66, 0))], "print_tree")
    s.l = 0.0021
    for x, y, h in ((0.05, 0.12, 0.50), (0.13, 0.10, 0.40), (0.21, 0.07, 0.30), (0.94, 0.16, 0.52), (0.86, 0.12, 0.38)):
        for k in range(4):
            z = y + h * (0.16 + 0.21 * k)
            w = 0.075 * (1 - 0.21 * k) * h / 0.4
            s.fill([f(x - w, z), f(x + w, z), f(x, z + h * 0.36)], "print_tree")
    s.l = 0.0025
    s.rect(*f(0.66, 0.355), *f(0.73, 0.42), "print_dark")
    s.fill([f(0.65, 0.42), f(0.74, 0.42), f(0.72, 0.47), f(0.67, 0.47)], "ink_red")
    s.rect(*f(0.69, 0.355), *f(0.70, 0.39), "paper_yellow")
    s.l = 0.0004
    g.box((W + 0.004, 0.010, 0.020), (0, -0.005, top - 0.006), "steel_worn", b=0.002)
    g.pipe([(-0.03, -0.004, top + 0.003), (0, -0.002, top + 0.028), (0.03, -0.004, top + 0.003)], 0.0012, "steel_worn", 5)
    g.lathe([(0.005, -0.012), (0.005, -0.010), (0.0018, -0.009), (0.0018, 0)], (0, 0, top + 0.0265), "steel", 8, "Y", cap=(1, 0))
    s.head("NOVEMBER", 0.034, -0.045, 0.012, "ink", 0.012)
    s.head("1987", 0.034, 0.118, 0.012, "ink_red", 0.012)
    s.rule(-W / 2 + 0.012, -0.009, W / 2 - 0.012, -0.009, 0.001, "ink")
    cw = (W - 0.024) / 7
    ch = 0.0425
    x0 = -W / 2 + 0.012
    y0 = -0.026
    for i, n in enumerate(("SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT")):
        s.type(n, x0 + cw * (i + 0.5), -0.0215, 0.0072, "ink_red" if i == 0 else "ink", align="C", bold=0.15, wob=0)
    for r in range(6):
        s.rule(x0, y0 - ch * r, x0 + 7 * cw, y0 - ch * r, 0.0006, "ink_soft")
    for k in range(8):
        s.rule(x0 + cw * k, y0, x0 + cw * k, y0 - ch * 5, 0.0006, "ink_soft")
    for day in range(1, 31):
        i = day - 1
        cx, cy = x0 + cw * (i % 7), y0 - ch * (i // 7)
        s.type(str(day), cx + 0.004, cy - 0.0165, 0.0125, "ink_red" if i % 7 == 0 else "ink", mono=False, bold=0.15, wob=0)
        if day <= 18:
            j = lambda: q.uniform(-0.0025, 0.0025)
            s.l = 0.0007
            s.ink(
                [
                    (cx + 0.004 + j(), cy - 0.005 + j()),
                    (cx + cw * 0.55 + j(), cy - ch * 0.55 + j()),
                    (cx + cw - 0.005 + j(), cy - ch + 0.006 + j()),
                ],
                0.0011,
                "ink_blue",
            )
            s.ink(
                [
                    (cx + cw - 0.006 + j(), cy - 0.005 + j()),
                    (cx + cw * 0.5 + j(), cy - ch * 0.5 + j()),
                    (cx + 0.005 + j(), cy - ch + 0.006 + j()),
                ],
                0.0011,
                "ink_blue",
            )
            s.l = 0.0004
    c19 = (x0 + cw * 4.5, y0 - ch * 2.5)
    s.l = 0.0009
    s.ink(
        [
            (
                c19[0] + (0.0232 + 0.0011 * k / 6) * math.cos(0.9 + k * 0.449),
                c19[1] + (0.0215 + 0.0010 * k / 6) * math.sin(0.9 + k * 0.449),
            )
            for k in range(17)
        ],
        0.0016,
        "ink_red",
    )
    s.l = 0.0005
    s.hand("no. 7", c19[0] - 0.0155, c19[1] - 0.0145, 0.0085, "ink_red", bold=0.13)
    s.hand("film", x0 + cw * 2 + 0.004, y0 - ch * 0.5 - 0.017, 0.0075)
    s.hand("home", x0 + cw * 5 + 0.003, y0 - ch * 3 + 0.0055, 0.0075)
    s.hand("lamps", x0 + cw + 0.002, y0 - ch * 4 + 0.006, 0.007)
    s.type("KEEP THIS MONTH TIDY. TURN OUT THE LIGHT.", -W / 2 + 0.014, -H / 2 + 0.0125, 0.0045, "ink_soft")
    done(
        g,
        "calendar_wall",
        6000,
        wall=True,
        views=("face", "front"),
        shots=[shot("close", (0.05, -0.42, -0.12), (0.02, 0, -0.13))],
    )


def rota(s, u, v):
    return s.table(
        u,
        v,
        (0.040, 0.034, 0.034, 0.034, 0.034),
        [
            ("NIGHT", "DESK", "SLEEP", "POWER", "CELL"),
            ("MON 16", "HARLAN", "PENN", "OAKES", "OAKES"),
            ("TUE 17", "HARLAN", "PENN", "OAKES", "-"),
            ("WED 18", "PENN", "HARLAN", "OAKES", "-"),
            ("THU 19", "HARLAN", "HARLAN", "OAKES", "VORNE"),
            ("FRI 20", "", "", "", ""),
        ],
        0.0085,
        0.0040,
    )


def papers_a():
    """The night report and the inventory that does not add up."""
    g = new(0.12, low=0)
    z = pile(g, -0.17, 0.02, 7, a=0.10, seed=2)
    s = flat(g, -0.17, 0.02, z + 0.0006, 0.10, curl=corner(0.21, 0.297, 1, 1, 0.09, 0.022), seed=1)
    s.body()
    u = -0.088
    s.head("ASHMOOR STATION", 0.0125, 0, 0.122, "ink", 0.012)
    s.type("SLEEP LABORATORY    NIGHT REPORT", 0, 0.108, 0.0044, align="C", bold=0.14)
    s.rule(-0.09, 0.102, 0.09, 0.102)
    s.type("DATE 17 NOV 1987\nSUBJECT 7", u, 0.091, 0.0042)
    s.type("NIGHT 30\nT. HARLAN", 0.028, 0.091, 0.0042)
    s.rule(-0.09, 0.077, 0.09, 0.077)
    s.type(
        "23:10 LIGHTS OUT. SHE IS CALM.\n00:45 STAGE 4. NO MOVEMENT.\n02:30 REM. SHE TALKS IN HER SLEEP.\n      THE VOICE COMES FROM THE CELL.\n03:20 ALL PENS STOP FOR 40 SECONDS.\n03:21 PENS START AGAIN. WE COUNT\n      ONE HEART TOO MANY.",
        u,
        0.062,
        0.0045,
        gap=2.0,
    )
    s.hand("Told Dr Vorne. He only smiled.   T.H.", u, -0.018, 0.0068)
    s.rule(u, -0.040, 0.09, -0.040)
    s.type("NEXT NIGHT  WED 18 NOV", u, -0.052, 0.0042)
    [s.rule(u, -0.066 - 0.012 * k, 0.088, -0.066 - 0.012 * k, 0.0003, "ink_line") for k in range(5)]
    b = flat(g, 0.075, -0.02, 0.0008, -0.16, seed=5, old=0.4)
    b.body("paper_old")
    b.head("INVENTORY", 0.013, 0, 0.118, "ink", 0.012)
    b.type("PREPARATION ROOM     OCTOBER 1987", 0, 0.103, 0.0042, align="C")
    e = b.table(
        -0.088,
        0.092,
        (0.076, 0.050, 0.050),
        [
            ("ITEM", "ORDERED", "COUNTED"),
            ("STOOLS", "6", "7"),
            ("CHAIRS", "4", "5"),
            ("TROLLEYS", "2", "2"),
            ("GAS BOTTLES", "3", "4"),
            ("LAMPS", "9", "9"),
        ],
        0.0115,
        0.0048,
        hand=(2,),
    )
    b.ink([(0.049 + 0.012 * math.cos(k * 0.55), e + 0.051 + 0.009 * math.sin(k * 0.55)) for k in range(13)], 0.0009, "ink_red")
    b.hand("who brings them in?", -0.02, e - 0.018, 0.0085, "ink_red", rot=0.06)
    b.hand("count again, with the camera", -0.085, e - 0.040, 0.0075)
    b.ring(0.045, -0.095, 0.038, 0.0040, a0=0.5, a1=6.4)
    c = flat(g, 0.225, 0.055, 0.0018, 0.32, 0.148, 0.21, curl=lambda u, v: 0.030 * max(0, -v / 0.105) ** 2.2, seed=7, old=0.3)
    c.body("paper_blue")
    c.head("NIGHT ROTA", 0.010, 0, 0.088, "ink", 0.012)
    c.type("16 - 20 NOVEMBER", 0, 0.076, 0.0040, align="C")
    c.table(
        -0.066,
        0.068,
        (0.029, 0.0265, 0.0265, 0.0265, 0.0235),
        [
            ("", "DESK", "SLEEP", "POWER", "CELL"),
            ("MON", "HARLAN", "PENN", "OAKES", "-"),
            ("TUE", "HARLAN", "PENN", "OAKES", "-"),
            ("WED", "PENN", "HARLAN", "OAKES", "-"),
            ("THU", "HARLAN", "HARLAN", "OAKES", "VORNE"),
            ("FRI", "", "", "", ""),
        ],
        0.0095,
        0.0036,
    )
    g.pipe([(0.13, -0.155, 0.004), (0.27, -0.115, 0.004)], 0.0036, "stripe_yellow_paint", 6)
    g.pipe([(0.27, -0.115, 0.004), (0.281, -0.1118, 0.004)], 0.0036, "print_skin", 6, r2=0.0006)
    done(g, "papers_a", 6500, views=("desk", "front"), shots=[shot("close", (-0.17, -0.20, 0.34), (-0.17, 0.03, 0))])


def papers_b():
    """Memos of the director, a strip from the pen writer, a coffee ring, a paper clip."""
    g = new(0.12, low=0)
    z = pile(g, 0.12, 0.01, 5, a=-0.07, seed=6)
    s = flat(g, 0.12, 0.01, z + 0.0006, -0.07, curl=corner(0.21, 0.297, -1, -1, 0.08, 0.024), seed=3)
    s.body()
    u = -0.086
    s.head("MEMORANDUM", 0.0165, 0, 0.118, "ink", 0.014)
    s.type("FROM  DR A. VORNE, DIRECTOR\nTO    ALL NIGHT STAFF\nDATE  2 NOVEMBER 1987", u, 0.098, 0.0044, gap=1.9)
    s.rule(u, 0.077, 0.088, 0.077, 0.0006)
    s.type(
        "1  DO NOT GIVE IT A NAME.\n2  DO NOT ANSWER WHEN IT USES\n   YOUR OWN VOICE.\n3  TAKE A PHOTOGRAPH OF EVERY ROOM\n   BEFORE YOU SIT DOWN IN IT.\n4  THE SEALED DOOR STAYS SEALED.",
        u,
        0.060,
        0.0049,
        gap=2.05,
    )
    s.hand("A. Vorne", 0.018, -0.022, 0.013, "ink_blue", bold=0.08, slant=0.35)
    s.rule(0.012, -0.027, 0.086, -0.027, 0.0004)
    s.hand("and who gave it Helen's voice?", -0.08, -0.055, 0.0072, "ink", rot=0.05)
    s.ring(-0.03, -0.098, 0.037, 0.0042, a0=2.0, a1=7.6)
    [
        blot(g, s.P(0.028 + 0.012 * k, -0.088 - 0.009 * k), (0, 0, 1), 0.0022 - 0.0004 * k, "ink_coffee", 7, k, lift=0.0005)
        for k in range(3)
    ]
    clip(s, -0.072, 0.144)
    b = flat(g, -0.115, 0.045, 0.0008, 0.13, seed=9, old=0.45)
    b.body("paper_old")
    b.head("ORDER FORM", 0.0125, -0.03, 0.122, "ink", 0.012)
    b.type("NO. 0412", 0.052, 0.120, 0.0045, "ink_red")
    b.table(
        -0.09,
        0.106,
        (0.106, 0.030, 0.044),
        [
            ("GOODS", "NO.", "PRICE"),
            ("PHOTO FILM, 36 EXP.", "40", "96.00"),
            ("GLASS, 40 MM, 2 SHEETS", "2", "810.00"),
            ("RED LAMPS", "12", "54.00"),
            ("LEATHER STRAPS", "8", "31.60"),
        ],
        0.0095,
        0.0040,
    )
    b.hand("approved   A.V.", 0.004, 0.034, 0.0095)
    stamp(b, "PAID", 0.055, -0.005, 0.011, 0.18)
    r = Sheet(
        g,
        (-0.03, -0.150, 0.0022),
        (math.cos(-0.10), math.sin(-0.10), 0),
        (-math.sin(-0.10), math.cos(-0.10), 0),
        0.44,
        0.105,
        lambda u, v: 0.020 * max(0, (u - 0.10) / 0.12) ** 2 + 0.0015 * (1 - math.cos(u * 42)),
        11,
        0.25,
    )
    r.body("paper_white", 16, 2)
    q = random.Random(3)
    [r.rule(-0.22 + 0.0275 * k, -0.05, -0.22 + 0.0275 * k, 0.05, 0.0003, "paper_pink") for k in range(17)]
    for i, k in enumerate(("s2", "s4", "s1")):
        y = waves(k, 84, q)
        y = [v * (0 if 48 < j < 61 else 1) for j, v in enumerate(y)]
        trace(r, -0.205, 0.215, 0.030 - 0.030 * i, y, 0.013, 0.0007)
    r.type("03:20", 0.045, -0.046, 0.0055, "ink_red", bold=0.14)
    r.hand("nothing. 40 s", 0.075, -0.046, 0.0062, "ink_red")
    done(g, "papers_b", 6000, views=("desk", "front"), shots=[shot("close", (0.10, -0.22, 0.33), (0.10, 0.0, 0))])


def papers_c():
    """The order to send the girl home, refused; an open folder."""
    g = new(0.12, low=0)
    g.box((0.235, 0.315, 0.0016), (-0.13, 0, 0.0008), "card_blue", rot=(0, 0, 0.05))
    g.box((0.235, 0.315, 0.0016), (0.105, -0.012, 0.0012), "card_blue", rot=(0.0, 0, 0.05))
    g.box((0.07, 0.018, 0.0014), (0.165, 0.147, 0.0012), "card_blue", rot=(0, 0, 0.05))
    z = pile(g, -0.13, 0, 4, a=0.03, seed=8, z=0.0018, t=0.0022)
    s = flat(g, -0.13, 0, z + 0.0005, 0.04, seed=4)
    s.body()
    u = -0.086
    s.head("TRANSFER ORDER", 0.0145, 0, 0.118, "ink", 0.013)
    s.type("SUBJECT   7\nNAME      HELEN MARSH\nAGE       9 YEARS\nSTAYING   SINCE 19 OCTOBER 1987", u, 0.096, 0.0046, gap=1.9)
    s.rule(u, 0.066, 0.088, 0.066, 0.0005)
    s.type(
        "THE CHILD IS WELL AND ASKS EVERY\nDAY WHEN SHE MAY GO HOME. I ASK\nTHAT SHE TRAVELS ON FRIDAY\n20 NOVEMBER, IN THE MORNING.",
        u,
        0.050,
        0.0048,
        gap=2.0,
    )
    s.hand("Tess Harlan", -0.082, -0.006, 0.0105, "ink_blue", bold=0.09)
    s.type("NIGHT TECHNICIAN", u, -0.018, 0.0038, "ink_soft")
    stamp(s, "REFUSED", 0.030, -0.062, 0.0145, 0.16, "ink_red")
    s.hand("after the 19th.  V.", -0.075, -0.112, 0.0085, "ink")
    p = flat(g, 0.105, 0.0, 0.0030, -0.02, 0.17, 0.225, seed=6, old=0.55)
    p.body("paper_yellow")
    [p.rule(-0.082, 0.085 - 0.0125 * k, 0.082, 0.085 - 0.0125 * k, 0.0003, "ink_line") for k in range(15)]
    p.rule(-0.062, 0.112, -0.062, -0.112, 0.0003, "ink_red")
    p.hand("Things Helen asked for:", -0.058, 0.0875, 0.0072)
    p.hand(
        "- a blue blanket\n- the lamp left on\n- crayons\n- somebody to stop the\n  other girl copying her",
        -0.056,
        0.0625,
        0.0072,
        gap=1.735,
    )
    p.hand("There is no other girl.", -0.058, -0.026, 0.0076, "ink_red")
    clip(p, 0.055, 0.108)
    c = flat(g, 0.255, -0.075, 0.0034, -0.42, 0.105, 0.148, curl=lambda u, v: 0.012 * (abs(u) / 0.05) ** 2, seed=2, old=0.2)
    c.body("paper_white", 6, 4)
    c.hand("Tess,\nshe drew on\nthe wall again.\nPlease leave it.\nL. Penn", -0.043, 0.048, 0.0078, "ink_green", gap=1.9)
    done(g, "papers_c", 6000, views=("desk", "front"), shots=[shot("close", (-0.12, -0.24, 0.32), (-0.12, 0, 0))])


def papers_floor():
    """Sheets on the floor; a boot went over one of them."""
    g = new(0.12, low=0)
    q = random.Random(5)
    crumple = lambda k, sd: (lambda u, v: k * (0.5 + nz(u * 13 + sd, v * 11, sd)) + 0.006 * max(0, abs(u) * 9 - 0.5) ** 2)
    for i, (x, y, a, m) in enumerate(
        (
            (-0.42, 0.18, 0.5, "paper_old"),
            (0.34, 0.26, -1.1, "paper_white"),
            (0.05, -0.34, 2.4, "paper_blue"),
            (-0.30, -0.28, -0.25, "paper_white"),
            (0.46, -0.16, 0.85, "paper_old"),
        )
    ):
        s = flat(g, x, y, 0.002, a, curl=crumple(0.012, i * 3.0), seed=i, old=0.55)
        s.body(m, 6, 7)
        s.l = 0.0008
        if i == 0:
            s.head("EVACUATION PLAN", 0.0125, 0, 0.115, "ink", 0.012)
            s.type(
                "1  LEAVE EVERYTHING.\n2  WALK TO THE LIFT.\n3  DO NOT SPEAK TO ANYBODY YOU MEET.\n4  LOCK THE CELL. LOSE THE KEY.",
                -0.088,
                0.088,
                0.0047,
                gap=2.1,
            )
            s.table(
                -0.088,
                0.03,
                (0.09, 0.085),
                [("ROOM", "LAST PERSON OUT"), ("NIGHT DESK", ""), ("SLEEP LAB", ""), ("CONTAINMENT", "")],
                0.011,
                0.0043,
            )
        if i == 1:
            s.type("PAGE 3 OF 3", -0.088, 0.125, 0.0042)
            s.type(
                "THE SUBJECT SLEEPS ON THIS SIDE OF\nTHE GLASS. ON THE OTHER SIDE THE\nROOM IS EMPTY. BOTH MICROPHONES\nHEAR SOMEBODY BREATHE.",
                -0.088,
                0.10,
                0.0047,
                gap=2.0,
            )
            s.type("A. VORNE", 0.03, 0.05, 0.0045)
            # print of a boot sole: heel, sole with bars
            c, sn = math.cos(0.35), math.sin(0.35)
            f = lambda a, b: (a * c - b * sn + 0.005, a * sn + b * c - 0.012)
            for k in range(13):
                v = -0.125 + 0.0205 * k
                w = 0.036 if k < 4 else 0.0 if k == 4 else 0.030 + 0.018 * math.sin((k - 4) / 8.6 * math.pi) if k < 13 else 0.02
                if w:
                    [
                        s.fill(
                            [f(sd * 0.003, v), f(sd * w, v + 0.004), f(sd * w * 0.97, v + 0.0165), f(sd * 0.003, v + 0.0125)][
                                ::sd
                            ],
                            "ink_shoe",
                            0.0014,
                        )
                        for sd in (-1, 1)
                        if q.random() < 0.93
                    ]
        if i == 2:
            s.head("LIFT  OUT OF USE", 0.014, 0, 0.04, "ink_red", 0.012)
            s.type("USE THE SERVICE LIFT.\nKEY AT THE NIGHT DESK.", 0, 0.012, 0.0055, align="C", gap=2.0)
        if i == 3:
            s.table(
                -0.09,
                0.125,
                (0.036, 0.036, 0.036, 0.036, 0.036),
                [("TIME", "PULSE", "TEMP", "STAGE", "NAME")]
                + [
                    (t, str(p), e, st, "TH")
                    for t, p, e, st in (
                        ("23:30", 78, "36.8", "1"),
                        ("00:30", 70, "36.6", "3"),
                        ("01:30", 64, "36.4", "4"),
                        ("02:30", 88, "36.5", "REM"),
                        ("03:20", 0, "36.5", "-"),
                        ("03:21", 152, "36.5", "-"),
                    )
                ],
                0.0105,
                0.0040,
                hand=(1, 2, 3, 4),
            )
            s.hand("two at once?", -0.02, 0.030, 0.0085, "ink_red")
        if i == 4:
            s.hand(
                "Dear Maren,\n\nyou were right to leave.\nIt has learned my voice now,\nand it is patient. I will write\nagain when I am sure that it\nis me who writes.\n\n              A. Vorne",
                -0.085,
                0.10,
                0.0082,
                gap=1.75,
            )
    for x, y, r in ((0.12, 0.05, 0.030), (-0.08, -0.10, 0.022)):  # crumpled balls
        V = []
        n = 7
        for i in range(6):
            for j in range(n):
                t = math.pi * i / 5
                p = 2 * math.pi * j / n + i * 0.5
                k = r * q.uniform(0.72, 1.1)
                V.append(
                    (x + k * math.sin(t) * math.cos(p), y + k * math.sin(t) * math.sin(p), r * 0.85 + k * math.cos(t) * 0.85)
                )
        g.add(
            V,
            [
                (i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j)[::-1]
                for i in range(5)
                for j in range(n)
            ],
            "paper_white",
        )
    done(g, "papers_floor", 6500, views=("desk", "front"), shots=[shot("shoe", (0.34, -0.12, 0.45), (0.34, 0.24, 0))])


def photo(s, u, v, w=0.13, h=0.088, scratch=True):
    """Group picture as a print of flat greys: five people before the lift house; one face scratched away."""
    s.rect(u - w / 2, v - h / 2, u + w / 2, v + h / 2, "print_white", 0.0006)
    a, b, c, d = u - w / 2 + 0.005, u + w / 2 - 0.005, v - h / 2 + 0.005, v + h / 2 - 0.005
    s.rect(a, c, b, d, "print_light", 0.0009)
    f = lambda x, y: (a + (b - a) * x, c + (d - c) * y)
    s.l = 0.0012
    s.fill([f(0, 0), f(1, 0), f(1, 0.30), f(0, 0.26)], "print_mid")
    s.fill([f(0.12, 0.25), f(0.88, 0.25), f(0.88, 0.92), f(0.12, 0.92)], "print_mid")
    s.l = 0.0014
    s.fill([f(0.38, 0.25), f(0.62, 0.25), f(0.62, 0.78), f(0.38, 0.78)], "print_dark")
    s.rect(*f(0.2, 0.82), *f(0.8, 0.88), "print_light")
    for i, (x, hh, coat) in enumerate(((0.14, 0.60, 1), (0.32, 0.66, 1), (0.50, 0.74, 0), (0.68, 0.64, 1), (0.86, 0.58, 1))):
        y = 0.06 + 0.03 * (i % 2)
        s.l = 0.0016
        m = "print_white" if coat else "print_dark"
        s.fill([f(x - 0.035, y), f(x + 0.035, y), f(x + 0.03, y + hh * 0.3), f(x - 0.03, y + hh * 0.3)], "print_dark")
        s.l = 0.0018
        s.fill(
            [
                f(x - 0.062, y + hh * 0.18),
                f(x + 0.062, y + hh * 0.18),
                f(x + 0.070, y + hh * 0.62),
                f(x + 0.045, y + hh * 0.74),
                f(x - 0.045, y + hh * 0.74),
                f(x - 0.070, y + hh * 0.62),
            ],
            m,
        )
        s.l = 0.0020
        s.fill(
            [f(x + 0.034 * math.cos(k * 0.785), y + hh * 0.865 + 0.075 * math.sin(k * 0.785)) for k in range(8)], "print_light"
        )
        s.l = 0.0022
        s.fill([f(x + 0.036 * math.cos(k * 0.628), y + hh * 0.885 + 0.075 * math.sin(k * 0.628)) for k in range(6)], "print_dark")
        s.l = 0.0023
        if coat:
            s.ink([f(x, y + hh * 0.2), f(x, y + hh * 0.55), f(x - 0.022, y + hh * 0.73)], 0.0004, "print_mid")
            s.ink([f(x, y + hh * 0.55), f(x + 0.022, y + hh * 0.73)], 0.0004, "print_mid")
        else:
            s.fill([f(x - 0.014, y + hh * 0.74), f(x + 0.014, y + hh * 0.74), f(x, y + hh * 0.52)], "print_white")
    if scratch:
        s.l = 0.0026
        q = random.Random(2)
        x, y = 0.68, 0.08 + 0.64 * 0.87
        s.ink([f(x + q.uniform(-0.045, 0.045), y + q.uniform(-0.10, 0.10)) for _ in range(16)], 0.0006, "paper_white")
    s.l = 0.0004


def notice_board():
    g = new(0.12, low=0)
    W, H = 1.2, 0.80
    F = 0.028
    g.box((W - 0.02, 0.010, H - 0.02), (0, -0.005, 0), "cork_carton", cut=0.12)
    [g.box((W, 0.020, F), (0, -0.010, s * (H / 2 - F / 2)), "wood", b=0.004) for s in (-1, 1)]
    [g.box((F, 0.020, H - 2 * F), (s * (W / 2 - F / 2), -0.010, 0), "wood", b=0.004) for s in (-1, 1)]
    [screw(g, (a * (W / 2 - F / 2), -0.020, b * (H / 2 - F / 2)), (0, -1, 0), 0.005, "brass") for a in (-1, 1) for b in (-1, 1)]
    q = random.Random(6)
    [
        blot(
            g,
            (q.uniform(-0.55, 0.55), -0.0101, q.uniform(-0.36, 0.36)),
            (0, -1, 0),
            q.uniform(0.0018, 0.004),
            ("print_dark", "wood_pale")[k % 2],
            6,
            k,
            lift=0.0003,
        )
        for k in range(46)
    ]
    Y = -0.0112
    up = lambda w, h, k: (lambda u, v: k * max(0, (-v - h * 0.05) / (h * 0.55)) ** 2)

    def S(x, z, a, w, h, m, k=0.012, sd=1, old=0.35, y=Y, pc="card_red"):
        s = hung(g, x, z, y, a, w, h, up(w, h, k), sd, old)
        s.body(m, 4, 6)
        p = s.P(0, h / 2 - 0.009)
        pin(g, p.x, p.z, pc, p.y + 0.0005)
        return s

    s = S(-0.415, 0.135, 0.015, 0.250, 0.215, "paper_white", sd=1)
    s.head("NIGHT ROTA", 0.020, 0, 0.078, "ink", 0.013)
    s.type("SLEEP LABORATORY   NOVEMBER", 0, 0.062, 0.0055, align="C")
    s.table(
        -0.113,
        0.052,
        (0.052, 0.0435, 0.0435, 0.0435, 0.0435),
        [
            ("NIGHT", "DESK", "SLEEP", "POWER", "CELL"),
            ("MON 16", "HARLAN", "PENN", "OAKES", "-"),
            ("TUE 17", "HARLAN", "PENN", "OAKES", "-"),
            ("WED 18", "PENN", "HARLAN", "OAKES", "-"),
            ("THU 19", "HARLAN", "HARLAN", "OAKES", "VORNE"),
            ("FRI 20", "", "", "", ""),
        ],
        0.0170,
        0.0062,
    )
    s.hand("swap with me?  L.", -0.05, -0.095, 0.0088, "ink_green")
    s.ink([(-0.062, -0.021), (-0.02, -0.024), (0.05, -0.021), (0.105, -0.023)], 0.0011, "ink_red")
    s = S(-0.09, 0.17, -0.03, 0.19, 0.255, "paper_yellow", 0.016, 2, pc="brass_bright")
    s.head("BEFORE YOU SIT", 0.0175, 0, 0.088, "ink", 0.013)
    s.rule(-0.082, 0.074, 0.082, 0.074, 0.0009, "ink")
    s.type(
        "COUNT THE CHAIRS.\nCOUNT THEM AGAIN.\nIF THERE IS ONE MORE,\nLEAVE THE ROOM.\nWALK. DO NOT RUN.",
        0,
        0.050,
        0.0074,
        align="C",
        gap=2.05,
        bold=0.14,
    )
    s.type("SAFETY OFFICER  R. OAKES", 0, -0.040, 0.0050, align="C")
    s.hand("not funny!", -0.06, -0.078, 0.0125, "ink_blue", rot=0.12)
    s.hand("not a joke. R.", -0.045, -0.104, 0.0105, "ink_red", rot=0.05)
    s = S(0.175, 0.215, 0.045, 0.172, 0.135, "paper_white", 0.004, 3, old=0.5)
    photo(s, 0, 0.004, 0.156, 0.106)
    s.type("ASHMOOR, SUMMER 1986", 0, -0.0605, 0.0056, "ink_soft", align="C")
    # a child's picture: the sun, a house, two people
    s = S(0.44, 0.155, -0.05, 0.235, 0.175, "paper_white", 0.020, 4, old=0.2, pc="card_green")
    C = lambda P, m, t=0.0026: s.ink(P, t, m)
    C([(-0.10, -0.052), (-0.03, -0.056), (0.05, -0.050), (0.108, -0.055)], "wax_green_ink", 0.004)
    C([(-0.08, -0.05), (-0.082, 0.012), (-0.02, 0.014), (-0.018, -0.052)], "wax_brown_ink")
    C([(-0.09, 0.010), (-0.05, 0.050), (-0.010, 0.012), (-0.09, 0.010)], "wax_red_ink")
    C([(-0.058, -0.05), (-0.058, -0.022), (-0.042, -0.022), (-0.042, -0.05)], "wax_blue_ink")
    C([(0.080 + 0.016 * math.cos(k * 0.7), 0.055 + 0.016 * math.sin(k * 0.7)) for k in range(10)], "wax_yellow_ink", 0.004)
    [
        C(
            [
                (0.080 + 0.022 * math.cos(k * 0.9), 0.055 + 0.022 * math.sin(k * 0.9)),
                (0.080 + 0.032 * math.cos(k * 0.9), 0.055 + 0.032 * math.sin(k * 0.9)),
            ],
            "wax_yellow_ink",
        )
        for k in range(7)
    ]
    for x, h, m in ((0.030, 0.055, "wax_blue_ink"), (0.068, 0.040, "wax_red_ink")):
        y = -0.05
        C([(x + 0.0085 * math.cos(k * 0.7), y + h + 0.0085 * math.sin(k * 0.7)) for k in range(10)], m)
        C([(x, y + h - 0.009), (x, y + h * 0.35), (x - 0.008, y)], m)
        C([(x, y + h * 0.35), (x + 0.008, y)], m)
        C([(x - 0.013, y + h * 0.52), (x, y + h * 0.70), (x + 0.014, y + h * 0.55)], m)
    s.hand("for Tess from Helen", -0.095, -0.079, 0.0095, "wax_brown_ink", bold=0.14, slant=0, wob=1.1)
    s = S(-0.44, -0.205, -0.02, 0.21, 0.16, "paper_green", 0.010, 5)
    s.head("CANTEEN", 0.0165, 0, 0.050, "ink", 0.013)
    s.type(
        "MON  PEA SOUP, BREAD\nTUE  FISH, POTATOES\nWED  PEA SOUP AGAIN\nTHU  MEAT PIE\nFRI  CLOSED",
        -0.085,
        0.026,
        0.0068,
        gap=2.05,
    )
    s = S(-0.19, -0.17, 0.06, 0.13, 0.13, "paper_pink", 0.018, 6, pc="steel_worn")
    s.hand("LOST\nmy voice, on\nMonday night.\nIf you hear it,\ndo not answer.\nL. Penn", -0.052, 0.034, 0.0092, "ink", gap=1.75)
    s = S(0.055, -0.13, -0.02, 0.21, 0.297, "paper_white", 0.022, 7, pc="card_blue")
    s.head("TO ALL STAFF", 0.0165, 0, 0.110, "ink", 0.013)
    s.type("THE STATION CLOSES ON\nFRIDAY 20 NOVEMBER 1987.", 0, 0.088, 0.0062, align="C", gap=1.9, bold=0.14)
    s.rule(-0.09, 0.066, 0.09, 0.066)
    s.type(
        "HAND IN YOUR KEYS AT THE NIGHT\nDESK. TAKE NO PAPERS WITH YOU.\nTHE LAST CAR LEAVES AT 08:00.\n\nWHAT IS IN THE CELL STAYS IN THE\nCELL.",
        -0.088,
        0.048,
        0.0055,
        gap=2.1,
    )
    s.hand("A. Vorne", 0.015, -0.075, 0.013, "ink_blue", bold=0.08, slant=0.35)
    s.type("DIRECTOR", 0.020, -0.088, 0.0042, "ink_soft")
    s = S(0.255, -0.09, 0.03, 0.125, 0.09, "paper_white", 0.006, 8)
    s.head("LIFT", 0.017, 0, 0.012, "ink_red", 0.013)
    s.type("MAX. 4 PERSONS\nOR 300 KG", 0, -0.006, 0.0062, align="C", gap=1.9)
    s = S(0.45, -0.14, -0.035, 0.20, 0.275, "paper_blue", 0.030, 9, old=0.3)
    s.head("FIRE", 0.028, 0, 0.088, "ink_red", 0.013)
    s.type("1  RAISE THE ALARM.\n2  CLOSE THE DOOR.\n3  GO TO THE LIFT.\n4  WAIT AT THE GATE.", -0.082, 0.060, 0.0070, gap=2.3)
    s.rule(-0.082, -0.022, 0.082, -0.022)
    s.type("GAS STOPS BY ITSELF.\nHOLD YOUR BREATH.", -0.082, -0.040, 0.0062, gap=2.0)
    s = hung(g, 0.27, -0.27, Y, 0.10, 0.118, 0.072, None, 12, 0.6)
    s.body("paper_yellow")
    s.hand("Found: one\nchild's shoe, left.\nNight desk.", -0.052, 0.010, 0.0082, gap=1.65)
    p = s.P(0, 0.029)
    pin(g, p.x, p.z, "card_red", p.y)
    [
        pin(g, x, z, m, -0.010)
        for x, z, m in (
            (0.30, 0.02, "card_blue"),
            (-0.30, -0.33, "card_red"),
            (-0.02, -0.34, "brass_bright"),
            (0.56, 0.30, "card_green"),
        )
    ]
    t = hung(g, -0.30, -0.335, Y, 0.3, 0.030, 0.022, None, 3, 0.6)
    t.body("paper_white", 1, 1)  # a torn-off corner still under its pin
    done(
        g,
        "notice_board",
        12000,
        wall=True,
        views=("face", "front"),
        shots=[shot("left", (-0.33, -0.72, 0.05), (-0.33, 0, 0.05)), shot("right", (0.3, -0.72, 0.05), (0.3, 0, 0.05))],
    )


def clipboard_chart():
    g = new(0.10, low=0)
    W, H = 0.24, 0.345
    g.box((W, 0.004, H), (0, -0.002, 0), "wood_dark", b=0.0012)
    [
        chips(
            g,
            (sx * W / 2, -0.004, -0.16),
            (sx * W / 2, -0.004, 0.15),
            (0, -1, 0),
            (sx, 0, 0),
            4,
            0.008,
            0.0012,
            "wood_pale",
            seed=sx + 2,
        )
        for sx in (-1, 1)
    ]
    g.box((0.115, 0.007, 0.026), (0, -0.0075, H / 2 - 0.022), "steel_worn", b=0.002)
    g.pipe(
        [
            (-0.045, -0.012, H / 2 - 0.012),
            (-0.045, -0.017, H / 2 + 0.004),
            (0.045, -0.017, H / 2 + 0.004),
            (0.045, -0.012, H / 2 - 0.012),
        ],
        0.0022,
        "steel_worn",
        6,
    )
    g.pipe([(-0.05, -0.011, H / 2 - 0.012), (0.05, -0.011, H / 2 - 0.012)], 0.0045, "steel_worn", 8)
    [g.lathe([(0.004, -0.0125), (0.004, -0.011)], (x, 0, H / 2 - 0.027), "steel", 7, "Y", cap=(1, 0)) for x in (-0.045, 0.045)]
    for k in range(3):
        hung(g, 0.002 * k - 0.002, -0.018 - 0.001 * k, -0.0046 - 0.0004 * k, 0.012 * (k - 1), 0.21, 0.29, None, k, 0.4).body(
            "paper_old", 2, 2
        )
    s = hung(g, 0, -0.018, -0.0062, 0, 0.21, 0.29, corner(0.21, 0.29, 1, -1, 0.07, 0.018), 4, 0.3)
    s.body("paper_white")
    s.head("SUBJECT 7", 0.021, -0.036, 0.109, "ink", 0.014)
    s.type("ASHMOOR STATION\nSLEEP LABORATORY", 0.034, 0.112, 0.0040, "ink_soft", gap=1.9)
    s.rule(-0.095, 0.094, 0.095, 0.094, 0.0008, "ink")
    s.type("NAME\nAGE\nBED", -0.092, 0.083, 0.0044, gap=2.1)
    s.hand("Helen Marsh\n9\n2, next to the window", -0.066, 0.0828, 0.0068, gap=1.36, bold=0.11)
    s.rule(-0.095, 0.058, 0.095, 0.058)
    # pulse of the last nights, as a line over a grid
    x0, y0, w, h = -0.075, -0.030, 0.165, 0.072
    [s.rule(x0, y0 + h * k / 6, x0 + w, y0 + h * k / 6, 0.0003, "ink_line") for k in range(7)]
    [s.rule(x0 + w * k / 11, y0, x0 + w * k / 11, y0 + h, 0.0003, "ink_line") for k in range(12)]
    [s.type(str(40 + 20 * k), x0 - 0.004, y0 + h * k / 6 - 0.0018, 0.0040, align="R") for k in range(0, 7, 2)]
    [s.type(str(9 + k), x0 + w * k / 11, y0 - 0.0072, 0.0038, align="C") for k in range(0, 11)]
    s.type("PULSE", -0.0925, y0 + h + 0.0075, 0.0038)
    P = [72, 70, 74, 71, 69, 76, 74, 82, 95, 118, 152]
    s.l = 0.0007
    s.ink([(x0 + w * k / 11, y0 + h * (p - 40) / 120) for k, p in enumerate(P)], 0.0011, "ink_red")
    [s.ring(x0 + w * k / 11, y0 + h * (p - 40) / 120, 0.0008, 0.0010, "ink_red", k=5, a1=6.28, l=0.0008) for k, p in enumerate(P)]
    s.l = 0.0004
    s.hand(
        "Sleeps well with the lamp on.\nTalks, but her lips do not move.\n18 Nov: asked me which of us\nis Tess. We laughed.",
        -0.090,
        -0.056,
        0.0074,
        gap=1.9,
    )
    s.hand("T. Harlan", 0.032, -0.127, 0.0088, "ink_blue", bold=0.09)
    cable(g, [(-0.10, -0.004, H / 2 - 0.03), (-0.128, -0.006, 0.08), (-0.120, -0.006, -0.02)], 0.0011, "coat_fabric", 4)
    g.pipe([(-0.120, -0.007, -0.02), (-0.116, -0.007, -0.135)], 0.0036, "bakelite_plastic", 7)
    g.pipe([(-0.116, -0.007, -0.135), (-0.1155, -0.007, -0.146)], 0.0036, "brass_bright", 7, r2=0.0008)
    done(g, "clipboard_chart", 4500, wall=True, views=("face", "front"), shots=[shot("close", (0, -0.36, 0.0), (0, 0, 0.0))])


def poster_safety():
    """A printed poster of the seventies: a finger on the lips."""
    g = new(0.12, low=0)
    W, H = 0.50, 0.70
    s = hung(
        g,
        0,
        0,
        -0.0012,
        0.006,
        W,
        H,
        lambda u, v: 0.032 * max(0, (u - v - 0.44) / 0.16) ** 2 + 0.0012 * max(0, -v - 0.12) * (1 + nz(u * 8, v * 8)),
        5,
        0.65,
    )
    s.body("paper_white", 12, 14)
    f = lambda u, v: (u * W / 2, v * H / 2)
    s.rect(-W / 2 + 0.018, -0.105, W / 2 - 0.018, H / 2 - 0.018, "card_green", 0.0006)
    s.l = 0.0010
    s.fill(
        [(0.005 + 0.150 * math.cos(k * 0.2618), 0.125 + 0.150 * math.sin(k * 0.2618)) for k in range(24)], "paper_yellow"
    )  # the moon behind the head
    s.l = 0.0014
    head = [
        (-0.105, -0.105),
        (-0.095, -0.06),
        (-0.050, -0.035),
        (-0.048, 0.010),
        (-0.074, 0.045),
        (-0.082, 0.10),
        (-0.070, 0.158),
        (-0.030, 0.192),
        (0.025, 0.196),
        (0.066, 0.172),
        (0.084, 0.135),
        (0.086, 0.112),
        (0.080, 0.098),
        (0.105, 0.062),
        (0.088, 0.054),
        (0.092, 0.042),
        (0.084, 0.032),
        (0.090, 0.020),
        (0.082, -0.004),
        (0.050, -0.010),
        (0.040, -0.036),
        (0.10, -0.066),
        (0.125, -0.105),
    ]
    s.fill(head, "print_dark")
    s.l = 0.0018
    s.fill([(-0.034, 0.090), (-0.036, 0.108), (-0.024, 0.120), (-0.010, 0.112), (-0.012, 0.092), (-0.022, 0.082)], "card_green")
    s.ink([(0.050, 0.108), (0.062, 0.112), (0.076, 0.108)], 0.0032, "paper_yellow")  # ear, closed eye
    s.l = 0.0022
    s.fill([(0.094, -0.105), (0.150, -0.105), (0.150, -0.052), (0.139, -0.030), (0.105, -0.026), (0.092, -0.044)], "paper_yellow")
    s.fill([(0.1035, -0.030), (0.1185, -0.030), (0.1170, 0.052), (0.1110, 0.061), (0.1045, 0.052)], "paper_yellow")
    [s.rule(0.108 + 0.0125 * k, -0.066, 0.106 + 0.0125 * k, -0.030, 0.0018, "print_dark") for k in range(1, 4)]
    s.l = 0.0010
    s.type("z", -0.150, 0.150, 0.050, "paper_yellow", mono=False, bold=0.13, wob=0)
    s.type("z", -0.185, 0.205, 0.036, "paper_yellow", mono=False, bold=0.13, wob=0)
    s.type("z", -0.205, 0.250, 0.026, "paper_yellow", mono=False, bold=0.13, wob=0)
    s.l = 0.0005
    s.head("QUIET.", 0.082, 0, -0.143, "ink", 0.014, res=2)
    s.head("SOMEBODY IS ASLEEP", 0.0345, 0, -0.196, "ink", 0.012, res=2)
    s.rule(-W / 2 + 0.03, -0.222, W / 2 - 0.03, -0.222, 0.0016, "ink")
    s.type(
        "WEAR SOFT SHOES.  CLOSE DOORS BY HAND.\nWEAR YOUR COAT.   WASH YOUR HANDS.\nREPORT EVERY LAMP THAT FAILS.",
        -0.219,
        -0.245,
        0.0138,
        gap=1.85,
        bold=0.14,
    )
    s.type("ASHMOOR STATION  SAFETY OFFICE  NO. 14", 0, -H / 2 + 0.012, 0.0065, "ink_soft", align="C")
    for a, b, r in ((-1, 1, 0.7), (1, 1, -0.75), (-1, -1, -0.7)):
        p = s.P(a * (W / 2 - 0.012), b * (H / 2 - 0.012), 0.0012)
        c, sn = math.cos(r), math.sin(r)
        tape(g, p, (c, 0, sn), (-sn, 0, c), 0.060, 0.019)
    [s.rule(-W / 2, v, W / 2, v, 0.0007, "paper_dark") for v in (0.117, -0.117)]
    s.rule(0, -H / 2, 0, H / 2, 0.0007, "paper_dark")  # it was folded once
    done(g, "poster_safety", 3500, wall=True, views=("face", "front"))


def poster_eeg():
    """Stages of sleep, ten seconds of each, with the shapes a pen writer really draws."""
    g = new(0.12, low=0)
    W, H = 0.62, 0.84
    [g.pipe([(-W / 2 - 0.012, -0.010, z), (W / 2 + 0.012, -0.010, z)], 0.009, "wood_dark", 8) for z in (H / 2, -H / 2)]
    [
        g.lathe(
            [(0.0, -0.012), (0.011, -0.008), (0.012, 0.004), (0.008, 0.010)],
            (sx * (W / 2 + 0.018), -0.010, z),
            "wood_dark",
            8,
            "X",
        )
        for sx in (-1, 1)
        for z in (H / 2, -H / 2)
    ]
    cable(
        g, [(-0.22, -0.008, H / 2 + 0.006), (0, -0.004, H / 2 + 0.058), (0.22, -0.008, H / 2 + 0.006)], 0.0014, "coat_fabric", 4
    )
    g.lathe([(0.005, -0.012), (0.0022, -0.010), (0.0022, 0)], (0, 0, H / 2 + 0.056), "steel", 7, "Y", cap=(1, 0))
    s = hung(g, 0, 0, -0.010, 0, W, H, lambda u, v: -0.004 + 0.0028 * math.sin(v * 6 + 1), 6, 0.75)
    s.body("paper_old", 8, 14)
    s.head("STAGES OF SLEEP", 0.043, 0, 0.368, "ink", 0.013, res=2)
    s.type("WHAT THE PENS DRAW IN TEN SECONDS", 0, 0.332, 0.0105, "ink_soft", align="C", bold=0.13)
    s.rule(-W / 2 + 0.03, 0.320, W / 2 - 0.03, 0.320, 0.0014, "ink")
    q = random.Random(8)
    L = (
        ("AWAKE", "awake", "EYES CLOSED: ALPHA WAVES, 8 TO 12 A SECOND", 0.062, "ink"),
        ("STAGE 1", "s1", "THE MIND DRIFTS. SLOW EYES.", 0.050, "ink"),
        ("STAGE 2", "s2", "SPINDLES, AND ONE LARGE K-COMPLEX", 0.027, "ink"),
        ("STAGE 3", "s3", "SLOW WAVES BEGIN", 0.040, "ink"),
        ("STAGE 4", "s4", "DEEPEST SLEEP. HARD TO WAKE.", 0.028, "ink"),
        ("REM", "rem", "DREAMS. THE BODY CANNOT MOVE.", 0.075, "ink_red"),
    )
    for i, (a, k, t, amp, m) in enumerate(L):
        v = 0.268 - 0.079 * i
        s.rect(-W / 2 + 0.03, v - 0.030, W / 2 - 0.03, v + 0.030, "paper_white", 0.0004)
        s.l = 0.0008
        [s.rule(-0.165 + 0.0445 * j, v - 0.030, -0.165 + 0.0445 * j, v + 0.030, 0.0004, "paper_pink") for j in range(11)]
        s.l = 0.0011
        s.type(a, -0.272, v + 0.004, 0.0135, m, mono=False, bold=0.16, wob=0)
        trace(s, -0.165, 0.275, v, waves(k, 150, q), amp, 0.0012, m)
        s.l = 0.0005
        s.type(t, -0.165, v - 0.0415, 0.0066, "ink_soft", bold=0.13)
    x0, x1, y0 = -0.165, 0.275, -0.352
    s.type("ONE NIGHT", -0.272, -0.231, 0.0100, "ink", mono=False, bold=0.16, wob=0)
    St = ["AWAKE", "REM", "1", "2", "3", "4"]
    [s.type(n, x0 - 0.008, y0 + 0.100 - 0.0195 * k, 0.0072, align="R") for k, n in enumerate(St)]
    [s.rule(x0, y0 + 0.1035 - 0.0195 * k, x1, y0 + 0.1035 - 0.0195 * k, 0.0004, "ink_line") for k in range(6)]
    N = [
        (0, 0),
        (0.25, 2),
        (0.4, 3),
        (0.7, 4),
        (1.0, 5),
        (1.7, 3),
        (1.85, 1),
        (2.05, 3),
        (2.3, 4),
        (2.6, 5),
        (3.1, 3),
        (3.3, 1),
        (3.65, 2),
        (3.8, 3),
        (4.5, 4),
        (4.8, 3),
        (5.0, 1),
        (5.5, 3),
        (6.2, 1),
        (6.8, 2),
        (7.0, 0),
        (7.3, 3),
        (7.5, 1),
        (8, 0),
    ]
    P = []
    for (a, k), (b, _) in zip(N, N[1:]):
        P += [(x0 + (x1 - x0) * a / 8, y0 + 0.1035 - 0.0195 * k), (x0 + (x1 - x0) * b / 8, y0 + 0.1035 - 0.0195 * k)]
    s.l = 0.0009
    s.ink(P, 0.0018, "ink")
    [s.type(str((23 + k) % 24) + ":00", x0 + (x1 - x0) * k / 8, y0 - 0.012, 0.0060, align="C") for k in range(0, 9, 2)]
    u = x0 + (x1 - x0) * 4.33 / 8
    s.ink([(u, y0 - 0.002), (u, y0 + 0.112)], 0.0016, "ink_red")
    s.hand("03:20 every night", u + 0.006, y0 + 0.0925 + 0.003, 0.0098, "ink_red")
    [
        s.fill(
            [(sx * W / 2, 0.30), (sx * W / 2, 0.30 - l), (sx * (W / 2 - 0.008 * k), 0.30 - l * 0.45)][::sx], "print_dark", 0.0003
        )
        for sx, l, k in ((1, 0.05, 1), (1, 0.09, 0.7))
    ]
    done(g, "poster_eeg", 6000, wall=True, views=("face",), shots=[shot("close", (-0.05, -0.62, 0.14), (-0.05, 0, 0.14))])


def sign_exit():
    """Lit box over the lift, dark now: sheet steel case, green glass, one corner broken."""
    g = new(0.12)
    W, H, D = 0.42, 0.20, 0.075
    g.box((W, D - 0.012, H), (0, -(D - 0.012) / 2, 0), "grey_hammer_paint", b=0.005)
    F = 0.014
    [g.box((W, 0.014, F), (0, -D + 0.007, s * (H / 2 - F / 2)), "grey_hammer_paint", b=0.003) for s in (-1, 1)]
    [g.box((F, 0.014, H - 2 * F), (s * (W / 2 - F / 2), -D + 0.007, 0), "grey_hammer_paint", b=0.003) for s in (-1, 1)]
    [screw(g, (a * (W / 2 - F / 2), -D, b * (H / 2 - F / 2)), (0, -1, 0), 0.0045, "steel_worn") for a in (-1, 1) for b in (-1, 1)]
    hw, hh = W / 2 - F, H / 2 - F
    y = -D + 0.005
    pane = [
        (-hw, -hh),
        (hw, -hh),
        (hw, hh - 0.050),
        (hw - 0.030, hh - 0.038),
        (hw - 0.046, hh - 0.012),
        (hw - 0.070, hh),
        (-hw, hh),
    ]
    g.add([(x, y, z) for x, z in pane], [tuple(range(7))], "exit_green_paint")
    g.quad(
        (hw - 0.075, y + 0.012, hh - 0.055),
        (hw, y + 0.012, hh - 0.055),
        (hw, y + 0.012, hh),
        (hw - 0.075, y + 0.012, hh),
        "plastic_black",
    )
    g.pipe([(hw - 0.060, y + 0.006, hh - 0.020), (hw - 0.004, y + 0.006, hh - 0.020)], 0.006, "tube_off_glass", 7)
    s = hung(g, -0.030, 0, y, 0, 0.3, 0.15)
    s.l = 0.0008
    s.head("EXIT", 0.118, 0, -0.002, "exit_glow_off", 0.022, res=2)
    x = hw - 0.052
    g.add(
        [
            (x - 0.022, y - 0.0008, -0.030),
            (x + 0.004, y - 0.0008, -0.030),
            (x + 0.004, y - 0.0008, -0.046),
            (x + 0.034, y - 0.0008, -0.020),
            (x + 0.004, y - 0.0008, 0.006),
            (x + 0.004, y - 0.0008, -0.010),
            (x - 0.022, y - 0.0008, -0.010),
        ],
        [tuple(range(7))],
        "exit_glow_off",
    )
    for P in (
        [(hw - 0.030, hh - 0.038), (hw - 0.060, 0.02), (hw - 0.105, -0.012)],
        [(hw - 0.046, hh - 0.012), (hw - 0.12, hh - 0.030)],
        [(hw, hh - 0.050), (hw - 0.03, -0.005)],
    ):
        s2 = hung(g, 0, 0, y, 0, 0.3, 0.2)
        s2.l = 0.0012
        s2.ink(P, 0.0009, "black_crackle")
    boxchips(g, (W, D, H), (0, -D / 2, 0), 5, 0.010, 0.004, 3)
    g.pipe(
        [(W / 2 - 0.07, -0.03, H / 2), (W / 2 - 0.07, -0.03, H / 2 + 0.05), (W / 2 - 0.07, -0.004, H / 2 + 0.07)],
        0.008,
        "steel_worn",
        7,
    )
    [drip(g, (x, -D - 0.0004, -H / 2 + 0.013), (0, -1, 0), 0.012, 0.004, seed=k) for k, x in enumerate((-0.12, 0.05, 0.13))]
    [blot(g, (-0.13 + 0.02 * k, -0.02, -H / 2 - 0.0), (0, 0, -1), 0.012, "rust_spot", 7, k) for k in range(2)]
    done(g, "sign_exit", 1800, wall=True, views=("front", "face"))


def sign_containment():
    """Enamelled steel plate, shot-blasted by eleven years: chips to the rust at the holes."""
    g = new(0.12, low=0)
    W, H = 0.72, 0.46
    g.box((W, 0.004, H), (0, -0.006, 0), "sticker_yellow_paint", b=0.0015, cut=0.12)
    s = hung(g, 0, 0, -0.0082, 0, W, H)
    s.l = 0.0006
    bar = 0.052
    s.rect(-W / 2 + 0.012, H / 2 - 0.012 - bar, W / 2 - 0.012, H / 2 - 0.012, "black_crackle", 0.0004)
    s.rect(-W / 2 + 0.012, -H / 2 + 0.012, W / 2 - 0.012, -H / 2 + 0.012 + bar, "black_crackle", 0.0004)
    s.l = 0.0009
    for sd in (-1, 1):
        v0 = (H / 2 - 0.012 - bar) if sd > 0 else (-H / 2 + 0.012)
        for k in range(9):
            u = -W / 2 + 0.030 + 0.078 * k
            s.fill(
                [
                    (u, v0),
                    (u + 0.034, v0),
                    (min(W / 2 - 0.012, u + 0.034 + bar * 0.7), v0 + bar),
                    (min(W / 2 - 0.012, u + bar * 0.7), v0 + bar),
                ],
                "sticker_yellow_paint",
            )
    s.l = 0.0006
    s.head("CONTAINMENT", 0.083, 0, 0.088, "black_crackle", 0.018, res=2)
    s.head("NO ENTRY WITHOUT THE DIRECTOR", 0.0275, 0, 0.024, "black_crackle", 0.016)
    s.type("KEEP THE DOOR CLOSED.  KEEP YOUR VOICE DOWN.", 0, -0.018, 0.0130, "black_crackle", align="C", bold=0.15, wob=0)
    s.type("IF THE LAMP IS RED, DO NOT ANSWER.", 0, -0.046, 0.0130, "black_crackle", align="C", bold=0.15, wob=0)
    s.head("LEVEL 1", 0.034, -0.24, -0.108, "black_crackle", 0.016)
    s.head("CELL 1", 0.034, 0.25, -0.108, "black_crackle", 0.016)
    s.fill([(0.0, -0.074), (-0.042, -0.140), (0.042, -0.140)], "black_crackle")
    s.l = 0.0010
    s.fill([(0.0, -0.087), (-0.030, -0.133), (0.030, -0.133)], "sticker_yellow_paint")
    s.l = 0.0014
    s.fill([(-0.0045, -0.100), (-0.0030, -0.119), (0.0030, -0.119), (0.0045, -0.100)], "black_crackle")
    s.rect(-0.0032, -0.129, 0.0032, -0.123, "black_crackle")
    q = random.Random(4)
    for a in (-1, 1):
        for b in (-1, 1):
            x, z = a * (W / 2 - 0.024), b * (H / 2 - 0.038)
            blot(g, (x, -0.0095, z), (0, -1, 0), 0.013, "rust_spot", 10, int(a + 2 * b + 5), lift=0.0012)
            blot(g, (x, -0.0095, z), (0, -1, 0), 0.009, "bare_steel", 9, int(a + 2 * b + 15), lift=0.0016)
            screw(g, (x, -0.0108, z), (0, -1, 0), 0.0065, "steel_worn")
            drip(
                g,
                (x, -0.0095, z - 0.008),
                (0, -1, 0),
                q.uniform(0.05, 0.11) if b > 0 else 0.022,
                0.008,
                seed=int(a * 2 + b) + 5,
                lift=0.0013,
            )
    [
        blot(g, (x, -0.0095, z), (0, -1, 0), r, m, 9, k, 1.2, l)
        for k, (x, z, r, m, l) in enumerate(
            (
                (0.20, 0.17, 0.014, "rust_spot", 0.0014),
                (0.20, 0.17, 0.0095, "bare_steel", 0.0018),
                (-0.30, -0.03, 0.011, "rust_spot", 0.0012),
                (-0.30, -0.03, 0.007, "bare_steel", 0.0016),
                (0.33, 0.02, 0.008, "rust_spot", 0.0012),
            )
        )
    ]
    boxchips(g, (W, 0.004, H), (0, -0.006, 0), 9, 0.010, 0.0015, 2, edges="tfflfrbf", m="rust_spot")
    done(g, "sign_containment", 3000, wall=True, views=("face", "front"))


PLATES = (
    ("plate_prep", "PREPARATION", "LAB COATS ONLY"),
    ("plate_sleep", "SLEEP LABORATORY", "SILENCE AFTER 22:00"),
    ("plate_night", "NIGHT DESK", "RING ONCE"),
    ("plate_power", "POWER", "DANGER  380 V"),
    ("plate_office", "DR A. VORNE", "DIRECTOR"),
    ("plate_store", "COLD STORE", "KEEP CLOSED"),
)


def door_plates():
    """Six separate nodes, each centred on its own origin; they are only spread out here so that they can be seen side by side."""
    new(0.12, low=0)
    W, H = 0.30, 0.075
    for i, (n, a, b) in enumerate(PLATES):
        o = (0, 0, 0.3 - 0.12 * i)
        g = G()
        x, y, z = o
        q = random.Random(i)
        g.box((W, 0.004, H), (x, -0.002, z), "brass_bright" if n == "plate_office" else "black_crackle", b=0.0014)
        s = hung(g, x, z, -0.0042, 0, W, H)
        tm = "ink" if n == "plate_office" else "sticker_white_paint"
        s.type(a, 0, 0.0005, 0.0190 if len(a) < 13 else 0.0165, tm, mono=False, align="C", wob=0, bold=0.15, wide=0.86)
        s.type(b, 0, -0.0235, 0.0082, tm if n != "plate_power" else "sticker_yellow_paint", align="C", wob=0, bold=0.15)
        s.frame(-W / 2 + 0.006, -H / 2 + 0.006, W / 2 - 0.006, H / 2 - 0.006, 0.0010, tm)
        [
            screw(
                g,
                (x + c * (W / 2 - 0.0135), -0.004, z),
                (0, -1, 0),
                0.0042,
                "brass" if n != "plate_store" or c < 0 else "rust_spot",
            )
            for c in (-1, 1)
        ]
        chips(g, (-W / 2, -0.004, z + H / 2), (W / 2, -0.004, z + H / 2), (0, 0, 1), (0, -1, 0), 3, 0.006, 0.0014, seed=i)
        s.l = 0.0007
        [
            s.rule(u, v, u + q.uniform(0.01, 0.04), v + q.uniform(-0.012, 0.012), 0.0003, "print_mid")
            for u, v in ((q.uniform(-0.13, 0.1), q.uniform(-0.028, 0.028)) for _ in range(4))
        ]
        g.obj(n, o)
    done(G(), "door_plates", 4500, wall=True, views=("face",), shots=[shot("close", (0, -0.42, 0.18), (0, 0, 0.18))])


def wax(s, P, t, m, q, gap=0.05, passes=1):
    """A crayon line on plaster: it wobbles, gets thin, and skips where the wall is rough."""
    for k in range(passes):
        L = []
        o = t * 0.5 * k
        for a, b in zip(P, P[1:]):
            n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 0.016))
            L += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
        L.append(P[-1])
        L = [(a + q.uniform(-1, 1) * t * 0.22 + o, b + q.uniform(-1, 1) * t * 0.22 - o) for a, b in L]
        run = []
        for p in L + [None]:
            if p is None or q.random() < gap:
                if len(run) > 1:
                    A, B = ribbon(run, t)
                    A = [c + (a - c) * w for a, c, w in ((a, (a + b) / 2, q.uniform(0.45, 1.25)) for a, b in zip(A, B))]
                    n = len(A)
                    s.g.add(
                        [s.P(p_.x, p_.y, s.l) for p_ in B] + [s.P(p_.x, p_.y, s.l) for p_ in A],
                        [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)],
                        m,
                    )
                run = []
            if p:
                run.append(p)
    s.l += 0.00006


def hatch(s, x0, y0, x1, y1, n, t, m, q, gap=0.06, lean=0.3):
    """Filling in: to and fro."""
    P = []
    for i in range(n + 1):
        y = y0 + (y1 - y0) * i / n
        a, b = x0 + q.uniform(-1, 1) * t, x1 + q.uniform(-1, 1) * t
        P += [(a, y), (b, y + (y1 - y0) / n * 0.6)] if i % 2 else [(b, y), (a, y + (y1 - y0) / n * 0.6)]
    wax(s, P, t, m, q, gap)


def ringp(x, y, rx, ry, q, k=14, a=0.4, over=2):
    return [
        (
            x + rx * math.cos(a + 2 * math.pi * i / k) * (1 + q.uniform(-0.07, 0.07)),
            y + ry * math.sin(a + 2 * math.pi * i / k) * (1 + q.uniform(-0.07, 0.07)),
        )
        for i in range(k + over)
    ]


def _wall():
    g = new(0.1, dust=0, low=0)
    s = hung(g, 0, 0, -0.0004, 0, 0.9, 0.7)
    s.l = 0.0003
    return g, s


def drawing_a():
    """A house, a sun, and something at the edge that is far too tall."""
    g, s = _wall()
    q = random.Random(1)
    w = lambda P, m, t=0.0075, gap=0.05, k=1: wax(s, P, t, m, q, gap, k)
    w(
        [(-0.44, -0.275), (-0.25, -0.285), (-0.05, -0.275), (0.15, -0.287), (0.33, -0.278), (0.44, -0.284)],
        "wax_green_ink",
        0.009,
        0.04,
        2,
    )
    [
        w([(x, -0.278), (x + q.uniform(-0.012, 0.012), -0.278 + q.uniform(0.02, 0.04))], "wax_green_ink", 0.006)
        for x in [-0.42 + 0.047 * i for i in range(18)]
    ]
    w([(-0.33, -0.27), (-0.335, -0.03), (-0.055, -0.025), (-0.05, -0.275), (-0.33, -0.27)], "wax_brown_ink", 0.008, 0.04)
    w([(-0.37, -0.032), (-0.195, 0.125), (-0.018, -0.028), (-0.37, -0.032)], "wax_red_ink", 0.0085, 0.04)
    hatch(s, -0.265, 0.0, -0.125, 0.065, 5, 0.007, "wax_red_ink", q, 0.12)
    w([(-0.10, 0.06), (-0.10, 0.135), (-0.068, 0.135), (-0.068, 0.035)], "wax_brown_ink")
    w([(-0.085, 0.145), (-0.07, 0.170), (-0.095, 0.190), (-0.065, 0.215), (-0.09, 0.245)], "wax_blue_ink", 0.005, 0.1)
    w([(-0.215, -0.27), (-0.215, -0.15), (-0.150, -0.15), (-0.150, -0.27)], "wax_blue_ink")
    w(ringp(-0.164, -0.21, 0.006, 0.006, q, 6), "wax_yellow_ink", 0.005)
    for x in (-0.297, -0.118):
        w([(x, -0.145), (x, -0.075), (x + 0.048, -0.075), (x + 0.048, -0.145), (x, -0.145)], "wax_blue_ink", 0.006)
        w([(x + 0.024, -0.145), (x + 0.024, -0.075)], "wax_blue_ink", 0.005)
        w([(x, -0.11), (x + 0.048, -0.11)], "wax_blue_ink", 0.005)
    hatch(s, -0.294, -0.142, -0.252, -0.078, 4, 0.006, "wax_yellow_ink", q, 0.1)  # one window is lit
    w(ringp(0.05, 0.235, 0.052, 0.050, q, 16), "wax_yellow_ink", 0.0085, 0.04, 2)
    hatch(s, 0.018, 0.205, 0.082, 0.265, 6, 0.007, "wax_yellow_ink", q, 0.1)
    [
        w(
            [
                (0.05 + 0.070 * math.cos(a), 0.235 + 0.068 * math.sin(a)),
                (0.05 + q.uniform(0.10, 0.125) * math.cos(a), 0.235 + q.uniform(0.10, 0.12) * math.sin(a)),
            ],
            "wax_yellow_ink",
            0.007,
        )
        for a in [k * 0.698 for k in range(9)]
    ]
    x = 0.325
    b = "wax_black_ink"
    w(ringp(x, 0.285, 0.020, 0.032, q, 12), b, 0.008, 0.03, 2)
    hatch(s, x - 0.012, 0.262, x + 0.012, 0.308, 5, 0.008, b, q, 0.03)
    w([(x, 0.252), (x - 0.004, 0.12), (x + 0.003, -0.02)], b, 0.014, 0.02, 3)
    hatch(s, x - 0.022, -0.02, x + 0.020, 0.225, 13, 0.008, b, q, 0.04)  # neck, body
    w([(x - 0.010, 0.0), (x - 0.022, -0.14), (x - 0.020, -0.278)], b, 0.010, 0.03, 2)
    w([(x + 0.008, 0.0), (x + 0.022, -0.13), (x + 0.030, -0.280)], b, 0.010, 0.03, 2)
    w([(x - 0.018, 0.215), (x - 0.055, 0.10), (x - 0.070, -0.06), (x - 0.082, -0.16)], b, 0.008, 0.03, 2)
    w([(x + 0.018, 0.215), (x + 0.050, 0.09), (x + 0.060, -0.07), (x + 0.066, -0.175)], b, 0.008, 0.03, 2)
    [w([(x - 0.082, -0.16), (x - 0.082 + d, -0.205)], b, 0.0045) for d in (-0.018, -0.006, 0.007, 0.019)]
    [w([(x + 0.066, -0.175), (x + 0.066 + d, -0.220)], b, 0.0045) for d in (-0.018, -0.006, 0.007, 0.019)]
    s.type("HOME", -0.385, 0.275, 0.050, "wax_blue_ink", mono=False, wob=0.9, bold=0.13)
    done(g, "drawing_a", 5000, wall=True, views=("face",), shots=[shot("close", (0.25, -0.6, 0.05), (0.25, 0, 0.05))])


def drawing_b():
    """Chairs and stools in a row. One of them looks back."""
    g, s = _wall()
    q = random.Random(2)
    w = lambda P, m, t=0.0075, gap=0.05, k=1: wax(s, P, t, m, q, gap, k)
    w([(-0.44, -0.225), (-0.2, -0.232), (0.05, -0.224), (0.25, -0.233), (0.44, -0.226)], "wax_brown_ink", 0.008, 0.05)

    def chair_(x, m, h=0.17):
        w([(x - 0.045, -0.222), (x - 0.043, -0.222 + h * 0.52), (x + 0.043, -0.222 + h * 0.50), (x + 0.046, -0.225)], m)
        w(
            [
                (x - 0.043, -0.222 + h * 0.52),
                (x - 0.047, -0.222 + h * 1.5),
                (x + 0.034, -0.222 + h * 1.53),
                (x + 0.040, -0.222 + h * 0.55),
            ],
            m,
        )
        hatch(s, x - 0.040, -0.222 + h * 1.12, x + 0.030, -0.222 + h * 1.42, 4, 0.007, m, q, 0.1)
        w([(x - 0.020, -0.222 + h * 0.5), (x - 0.021, -0.19)], m, 0.0055)
        w([(x + 0.020, -0.222 + h * 0.5), (x + 0.022, -0.19)], m, 0.0055)

    def stool_(x, m, h=0.17):
        w(ringp(x, -0.222 + h, 0.050, 0.013, q, 12), m, 0.007, 0.03, 2)
        [w([(x + d * 0.5, -0.222 + h - 0.012), (x + d, -0.224)], m, 0.0065) for d in (-0.045, -0.013, 0.018, 0.046)]
        w([(x - 0.038, -0.160), (x + 0.036, -0.163)], m, 0.005)

    chair_(-0.365, "wax_blue_ink")
    stool_(-0.225, "wax_brown_ink")
    chair_(-0.085, "wax_red_ink")
    stool_(0.345 + 0.02, "wax_brown_ink", 0.155)
    x = 0.155
    r = "wax_red_ink"
    b = "wax_black_ink"
    w(
        [
            (x - 0.055, -0.222),
            (x - 0.060, -0.09),
            (x - 0.075, 0.03),
            (x - 0.050, 0.12),
            (x, 0.150),
            (x + 0.052, 0.115),
            (x + 0.074, 0.02),
            (x + 0.060, -0.10),
            (x + 0.056, -0.224),
        ],
        r,
        0.009,
        0.03,
        2,
    )  # nearly a chair
    w([(x - 0.060, -0.095), (x + 0.060, -0.092)], r, 0.008)
    [
        w([(x + d, -0.10), (x + d * 1.25 + q.uniform(-0.01, 0.01), -0.16), (x + d * 1.1, -0.222)], b, 0.005)
        for d in (-0.040, -0.022, -0.004, 0.014, 0.032)
    ]
    hatch(s, x - 0.052, -0.080, x + 0.052, 0.10, 11, 0.0075, r, q, 0.10)
    for i, (a, c, R) in enumerate(((x - 0.026, 0.052, 0.019), (x + 0.024, 0.056, 0.021))):
        w(ringp(a, c, R, R * 1.08, q, 12), b, 0.0065, 0.0, 2)
        w(ringp(a + 0.004, c - 0.003, 0.0055, 0.0065, q, 6), b, 0.008, 0.0, 2)
    [
        w(
            [(x + 0.085 * math.cos(a), 0.03 + 0.13 * math.sin(a)), (x + 0.115 * math.cos(a), 0.03 + 0.165 * math.sin(a))],
            b,
            0.005,
            0.1,
        )
        for a in (0.15, 0.75, 1.35, 1.8, 2.4, 2.95)
    ]
    [
        s.type(str(i + 1), x_ - 0.018, 0.215 + 0.006 * (i % 2), 0.056, "wax_blue_ink", mono=False, wob=0.8, bold=0.12)
        for i, x_ in enumerate((-0.365, -0.225, -0.085, 0.155, 0.365))
    ]
    s.l += 0.0001
    w([(0.118, 0.200), (0.205, 0.290)], r, 0.009, 0.03, 2)
    w([(0.205, 0.202), (0.118, 0.286)], r, 0.009, 0.03, 2)
    done(g, "drawing_b", 5000, wall=True, views=("face",), shots=[shot("close", (0.12, -0.6, 0.0), (0.12, 0, 0.0))])


def drawing_c():
    """Two girls, the same in everything, hand in hand through a line like a mirror."""
    g, s = _wall()
    q = random.Random(3)
    w = lambda P, m, t=0.0075, gap=0.05, k=1: wax(s, P, t, m, q, gap, k)
    w([(-0.42, -0.272), (-0.2, -0.280), (-0.02, -0.274)], "wax_green_ink", 0.009, 0.05, 2)
    w([(0.02, -0.274), (0.2, -0.280), (0.42, -0.272)], "wax_green_ink", 0.009, 0.05, 2)

    def girl(x, f, m, sd):
        X = lambda P: [(x + f * a, b) for a, b in P]
        w(
            [(x + f * 0.052 * math.cos(0.4 + k * 0.449), 0.135 + 0.056 * math.sin(0.4 + k * 0.449)) for k in range(16)],
            "wax_brown_ink",
            0.007,
            0.03,
        )
        w(X([(-0.050, 0.150), (-0.072, 0.10), (-0.066, 0.055)]), "wax_yellow_ink", 0.010, 0.03, 2)
        w(X([(0.050, 0.150), (0.072, 0.10), (0.066, 0.055)]), "wax_yellow_ink", 0.010, 0.03, 2)
        w(X([(-0.050, 0.150), (-0.03, 0.197), (0.0, 0.205), (0.032, 0.196), (0.050, 0.150)]), "wax_yellow_ink", 0.012, 0.03, 2)
        [w(X([(a, 0.165), (a * 1.1, 0.195)]), "wax_yellow_ink", 0.008) for a in (-0.028, -0.010, 0.010, 0.028)]
        [w(ringp(x + a, 0.142, 0.0045, 0.006, q, 6), "wax_blue_ink", 0.0065, 0) for a in (-0.019, 0.019)]
        w(X([(-0.017, 0.107), (-0.004, 0.100), (0.016, 0.108)]), "wax_red_ink", 0.006, 0)
        w(
            X([(-0.008, 0.078), (-0.030, 0.070), (-0.078, -0.120), (0.078, -0.120), (0.030, 0.070), (0.008, 0.078)]),
            m,
            0.0085,
            0.03,
        )
        hatch(s, x - 0.050, -0.108, x + 0.050, 0.050, 11, 0.0075, m, q, 0.10)
        w(X([(-0.028, -0.122), (-0.028, -0.262), (-0.050, -0.268)]), "wax_brown_ink", 0.0075)
        w(X([(0.028, -0.122), (0.028, -0.262), (0.050, -0.268)]), "wax_brown_ink", 0.0075)
        w(X([(0.034, 0.055), (0.095, -0.010), (0.150, -0.030)]), "wax_brown_ink", 0.0075)
        w(X([(-0.034, 0.055), (-0.082, 0.0), (-0.105, -0.050)]), "wax_brown_ink", 0.0075)
        [w(X([(-0.105, -0.050), (-0.105 - d, -0.070)]), "wax_brown_ink", 0.0045) for d in (-0.008, 0.002, 0.012)]

    girl(-0.185, 1, "wax_red_ink", 1)
    girl(0.185, -1, "wax_red_ink", 2)
    w([(0.0, -0.31), (0.004, -0.16), (-0.003, -0.06)], "wax_blue_ink", 0.009, 0.03, 2)
    w([(-0.003, 0.01), (0.004, 0.14), (0.0, 0.32)], "wax_blue_ink", 0.009, 0.03, 2)
    [w([(sx * 0.018, y), (sx * 0.045, y + 0.020)], "wax_blue_ink", 0.005, 0.05) for sx in (-1, 1) for y in (0.22, 0.25, -0.22)]
    w([(-0.040, -0.034), (-0.016, -0.028), (0.016, -0.030), (0.040, -0.034)], "wax_brown_ink", 0.012, 0, 2)
    s.type("ME", -0.235, 0.245, 0.048, "wax_blue_ink", mono=False, wob=0.8, bold=0.13)
    s.type("ME", 0.145, 0.245, 0.048, "wax_black_ink", mono=False, wob=0.8, bold=0.13)
    done(g, "drawing_c", 5000, wall=True, views=("face",), shots=[shot("close", (-0.1, -0.6, 0.05), (-0.1, 0, 0.05))])


T = [
    calendar_wall,
    papers_a,
    papers_b,
    papers_c,
    papers_floor,
    notice_board,
    clipboard_chart,
    poster_safety,
    poster_eeg,
    sign_exit,
    sign_containment,
    door_plates,
    drawing_a,
    drawing_b,
    drawing_c,
]
if __name__ == "__main__":
    run(T)
