"""Core papers: the pressure chart, Vorne's diary, the row of hooks with helmets and coats.
References (from general knowledge and mine or plant museums, nothing copied): enamelled pipe charts with colour coded lines, bound engineers' day books, safety helmets of about 1970 with a short brim and ridges, waxed work coats."""

import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "wards"))
from _wards import *


def valve_chart():
    """Framed chart on a board, 0.62 x 0.46: three coloured pipes run to one lock, each with a dial and its number."""
    g = new(0.12, dust=0.12, low=0)
    W, H, F = 0.62, 0.46, 0.022
    g.box((W, 0.012, H), (0, -0.006, 0), "oak_dark_wood")
    [g.box((W, 0.022, F), (0, -0.011, s * (H / 2 - F / 2)), "oak_wood", b=0.004) for s in (-1, 1)]
    [g.box((F, 0.022, H - 2 * F), (s * (W / 2 - F / 2), -0.011, 0), "oak_wood", b=0.004) for s in (-1, 1)]
    [screw(g, (a * (W / 2 - F / 2), -0.022, b * (H / 2 - F / 2)), (0, -1, 0), 0.004, "brass") for a in (-1, 1) for b in (-1, 1)]
    s = hung(
        g,
        0,
        0,
        -0.0128,
        0,
        W - 2 * F - 0.008,
        H - 2 * F - 0.008,
        corner(W - 2 * F - 0.008, H - 2 * F - 0.008, 1, -1, 0.07, 0.018),
        3,
        0.60,
    )
    s.body("paper_white", 10, 8)
    w, h = s.w / 2, s.h / 2
    s.head("BRIDGE LOCK", 0.034, -0.131, h - 0.034, "ink", 0.013)
    s.type("WORKING PRESSURE", -0.225, h - 0.062, 0.0085, "ink", mono=False, bold=0.14)
    s.type("ASHMOOR CORE\nSHEET 7 OF 9", w - 0.014, h - 0.030, 0.0068, "ink_soft", align="R", gap=1.9)
    s.rule(-w + 0.014, h - 0.072, w - 0.014, h - 0.072, 0.0010, "ink")
    Y = (0.070, -0.010, -0.090)
    box_ = (0.165, -0.125, 0.245, 0.105)
    for i, (n, k, m, v) in enumerate(
        (("RED", "4", "pipe_red_ink", 0.070), ("BLUE", "2", "pipe_blue_ink", -0.010), ("YELLOW", "5", "pipe_yellow_ink", -0.090))
    ):
        s.l = 0.0007
        s.type(n, -0.262, v - 0.0065, 0.0145, m, mono=False, bold=0.17, wob=0)
        s.ink([(-0.165, v), (-0.045, v)], 0.012, m)
        s.ink([(0.045, v), (0.120, v), (0.120, v), (box_[0], v)], 0.012, m)
        [s.rect(a - 0.003, v - 0.010, a + 0.003, v + 0.010, m) for a in (-0.150, -0.060, 0.060, 0.150)]
        s.l = 0.0010
        s.ink(
            [(-0.110 + 0.017 * math.cos(a), v + 0.017 * math.sin(a)) for a in [2 * math.pi * j / 16 for j in range(17)]],
            0.0032,
            "ink",
        )
        s.ink([(-0.127, v), (-0.093, v)], 0.0022, "ink")
        s.ink([(-0.110, v - 0.017), (-0.110, v + 0.017)], 0.0022, "ink")  # the hand wheel, from the front
        # the dial 0 to 6 with the needle on the right number
        R = 0.036
        s.l = 0.0010
        s.fill([(R * math.cos(a), v + R * math.sin(a)) for a in [2 * math.pi * j / 26 for j in range(26)]], "paper_old", 0.0010)
        s.l = 0.0013
        s.ink([(R * math.cos(a), v + R * math.sin(a)) for a in [2 * math.pi * j / 26 for j in range(27)]], 0.0022, "ink")
        for d in range(7):
            a = math.pi / 2 + 1.8 - 0.6 * d
            s.ink(
                [(R * 0.80 * math.cos(a), v + R * 0.80 * math.sin(a)), (R * 0.95 * math.cos(a), v + R * 0.95 * math.sin(a))],
                0.0010,
                "ink",
            )
            s.type(
                str(d),
                R * 0.60 * math.cos(a) + 0.0008,
                v + R * 0.60 * math.sin(a) - 0.0032,
                0.0064,
                "ink",
                mono=False,
                align="C",
                bold=0.15,
                wob=0,
            )
        a = math.pi / 2 + 1.8 - 0.6 * int(k)
        s.ink([(-0.006 * math.cos(a), v - 0.006 * math.sin(a)), (R * 0.46 * math.cos(a), v + R * 0.46 * math.sin(a))], 0.0024, m)
        s.ink(
            [(R * 0.74 * math.cos(a), v + R * 0.74 * math.sin(a)), (R * 0.97 * math.cos(a), v + R * 0.97 * math.sin(a))],
            0.0040,
            m,
        )
        s.head(k, 0.060, 0.090, v + 0.0285, m, 0.02) if 0 else None
        s.type(k, 0.1425, v + 0.012, 0.022, m, mono=False, align="C", bold=0.17, wob=0)
    s.l = 0.0010
    s.frame(*box_, 0.0020, "ink")
    s.type("LOCK", 0.205, 0.060, 0.0125, "ink", mono=False, align="C", bold=0.16, wob=0)
    s.ink([(0.187, -0.020), (0.187, 0.012), (0.193, 0.022), (0.217, 0.022), (0.223, 0.012), (0.223, -0.020)], 0.0040, "ink")
    s.rect(0.178, -0.062, 0.232, -0.018, "ink")
    s.fill(
        [(0.205 + 0.006 * math.cos(a), -0.036 + 0.006 * math.sin(a)) for a in [j * 0.8 for j in range(8)]], "paper_old", 0.0013
    )
    s.rect(0.2025, -0.052, 0.2075, -0.036, "paper_old", 0.0013)
    s.type("ALL THREE", 0.205, -0.090, 0.0072, "ink", mono=False, align="C", bold=0.15, wob=0)
    s.type("AT ONCE", 0.205, -0.103, 0.0072, "ink", mono=False, align="C", bold=0.15, wob=0)
    s.l = 0.0010
    s.rule(-w + 0.014, -0.135, w - 0.014, -0.135, 0.0008, "ink")
    s.type(
        "WRONG PRESSURE: HORN, AND THE LIGHT GOES. WAIT FIVE SECONDS. STAND STILL.",
        -0.262,
        -0.152,
        0.0062,
        "ink",
        mono=False,
        bold=0.13,
    )
    s.hand("I would rather it stayed up.  V.", 0.010, -0.178, 0.0105, "ink_blue", bold=0.09, slant=0.30)
    # coffee: a ring and a run that dried
    s.l = 0.0016
    s.ring(0.055, 0.158, 0.040, 0.0040, "ink_coffee", 0.2, 6.1, 34, 0.0016)
    s.ring(0.055, 0.158, 0.037, 0.0020, "ink_coffee_thin", 1.0, 5.0, 26, 0.0016)
    q = random.Random(5)
    [
        s.fill(
            [
                (u + r * math.cos(a) * q.uniform(0.8, 1.2), v + r * math.sin(a) * q.uniform(0.8, 1.2))
                for a in [j * 0.785 for j in range(8)]
            ],
            "ink_coffee_thin",
            0.0016,
        )
        for u, v, r in ((0.112, 0.112, 0.006), (0.122, 0.100, 0.0035), (0.006, 0.196, 0.004), (0.128, 0.128, 0.003))
    ]
    done(
        g,
        "valve_chart",
        9000,
        wall=True,
        views=("face", "front"),
        shots=[shot("close", (-0.05, -0.40, -0.02), (-0.05, 0, -0.02))],
    )


def vorne_diary():
    """His day book, open at the last two entries: small slanted hand in dark blue."""
    g = new(0.08, dust=0.10, low=0)
    W, H = 0.160, 0.225
    a, b = openbook(g, W, H, "leather_brown", 0.017, 5, "red_worn_paint", "paper_old")
    [
        g.add(
            [
                (s * (W + 0.006), y * (H / 2 + 0.006), 0.0036),
                (s * (W + 0.006) - s * 0.028, y * (H / 2 + 0.006), 0.0036),
                (s * (W + 0.006), y * (H / 2 + 0.006) - y * 0.028, 0.0036),
            ],
            [(0, 1, 2) if s * y > 0 else (0, 2, 1)],
            "brass",
        )
        for s in (-1, 1)
        for y in (-1, 1)
    ]
    for s in (a, b):
        [s.rule(-0.070, 0.0852 - 0.0112 * k, 0.070, 0.0852 - 0.0112 * k, 0.0002, "ink_line") for k in range(17)]
    ln = lambda s, k, t, m="ink_blue", sz=0.0063: s.hand(t, -0.069, 0.0875 - 0.0112 * k, sz, m, bold=0.095, wob=0.55, slant=0.34)
    a.hand("19 November 1987", -0.010, 0.1010, 0.0062, "ink", bold=0.10, slant=0.34)
    for k, t in enumerate(
        (
            "03:20. Every clock stopped",
            "with her. My own too.",
            "",
            "I thought I was building a",
            "bed for people who cannot",
            "sleep. It is an ear.",
            "It listens, and what it hears",
            "it keeps.",
            "",
            "It asked me for Helen by",
            "name. I had not told it",
            "her name.",
        )
    ):
        ln(a, k, t) if t else None
    ln(a, 13, "She drew it for me today.", sz=0.0063)
    ln(a, 14, "It has my coat on.")
    b.hand("20 November", 0.010, 0.1010, 0.0062, "ink", bold=0.10, slant=0.34)
    for k, t in enumerate(
        (
            "The last car has gone. I told",
            "them I was in it.",
            "",
            "The men in the hall do not",
            "come up any more. They stand",
            "and wait until I look away.",
            "",
            "It opens for one mind only.",
            "It does not give it back.",
            "I sat down in the chair twice,",
            "and twice I stood up again.",
            "",
            "T. Cole would have found the",
            "fault. I should have asked",
            "while there was time.",
        )
    ):
        ln(b, k, t) if t else None
    b.ink(
        [(-0.069, 0.0875 - 0.0112 * 8 - 0.0016), (-0.02, 0.0875 - 0.0112 * 8 - 0.0022), (0.036, 0.0875 - 0.0112 * 8 - 0.0014)],
        0.0006,
        "ink",
    )
    inkbits(a, 2, 7)
    b.hand("E. Vorne", 0.018, -0.098, 0.0088, "ink_blue", bold=0.08, slant=0.38)
    k = G()
    k.box((0.052, 0.115, 0.0009), (0, 0, 0.0004), "photo_paper")
    pn = G()
    pn.lathe(
        [(0.0004, -0.074), (0.0030, -0.062), (0.0044, -0.058), (0.0052, -0.030), (0.0052, 0.040), (0.0044, 0.058), (0, 0.060)],
        (0, 0, 0),
        "bakelite_ink",
        9,
        "Y",
        cap=(1, 0),
    )
    pn.lathe([(0.0055, -0.028), (0.0055, -0.024)], (0, 0, 0), "gold_brass", 9, "Y")
    put(g, pn, turned((W + 0.030, 0.01, 0.0052), 0.12))
    done(
        g,
        "vorne_diary",
        9500,
        views=("desk",),
        shots=[shot("left", (-0.08, -0.05, 0.27), (-0.08, 0, 0.01)), shot("right", (0.08, -0.05, 0.27), (0.08, 0, 0.01))],
    )


def _helmet(g, M, m, no=None, strap=True):
    """Safety helmet about 1970: ridged dome, short brim longer in front, webbing inside, chin strap."""
    k = G()
    n = 26
    rows = []
    for t in (0, 0.10, 0.28, 0.5, 0.72, 0.88, 1.0):
        r = []
        for j in range(n):
            a = 2 * math.pi * j / n
            e = math.cos(t * math.pi / 2) ** 0.62 if t < 1 else 0
            rd = 1 + (0.035 if j % 13 in (0,) else 0) * t
            r.append((0.108 * e * math.cos(a) * (1.0), 0.132 * e * math.sin(a), 0.128 * math.sin(t * math.pi / 2) ** 0.95 * rd))
        rows.append(r)
    k.strip(rows, m, True, True)
    br = [
        [
            (
                math.cos(a) * (0.108 + w * (1)),
                math.sin(a) * (0.132 + w * (1 + 0.9 * max(0, -math.sin(a)) ** 2)),
                z - (0.010 * max(0, -math.sin(a)) if w > 0.01 else 0),
            )
            for a in [2 * math.pi * j / n for j in range(n)]
        ]
        for w, z in ((0, 0.0), (0.020, -0.004), (0.0205, -0.0075), (-0.001, -0.004))
    ]
    k.strip(br[::-1], m, False, True)
    k.lathe([(0.100, 0.012), (0.095, 0.060), (0.05, 0.10), (0, 0.112)], (0, 0, 0), "black_crackle", 14)
    for x in (-0.030, 0, 0.030):
        P = [
            (x, 0.135 * math.cos(b) * -1 * 0.98, 0.004 + 0.129 * math.sin(b) ** 0.95 * (1 - (x / 0.13) ** 2 * 0.5))
            for b in [0.78 + i * (math.pi - 1.15) / 9 for i in range(10)]
        ]
        band(k, [(p[0], p[1], p[2] + 0.0015) for p in P], (-0.012 if x else -0.016, 0, 0), 0.004, m, True)
    [
        k.pipe(
            [(0.098 * math.cos(a), 0.12 * math.sin(a), 0.006), (0.05 * math.cos(a), 0.05 * math.sin(a), 0.055)],
            0.004,
            "canvas_dark_fabric",
            4,
        )
        for a in (0.5, 1.6, 2.7, 3.7, 4.7, 5.8)
    ]
    if strap:
        cable(
            k,
            [(-0.100, 0.01, -0.004), (-0.090, 0.0, -0.07), (-0.02, -0.02, -0.115), (0.06, -0.01, -0.09), (0.100, 0.01, -0.004)],
            0.0035,
            "strap_leather",
            5,
            4,
        )
    if no:
        s = Sheet(k, (0, -0.129, 0.046), (1, 0, 0), (0, 0.42, 1), 0.06, 0.03, lambda u, v: -(u * u) * 4.6)
        s.l = 0.006
        s.body("paper_white", 4, 1)
        s.type(no, 0, -0.0075, 0.0150, "ink", mono=False, align="C", bold=0.15, wob=0)
    q = random.Random(hash(m) % 7 if 0 else len(m))
    [
        blot(
            k,
            (0.1085 * math.cos(a) * 0.98, 0.1325 * math.sin(a) * 0.98, 0.030 + 0.02 * q.random()),
            (math.cos(a), math.sin(a), 0.35),
            q.uniform(0.006, 0.014),
            "ink_shoe",
            8,
            i,
            1.4,
            0.0030,
        )
        for i, a in enumerate((3.6, 4.3, 5.4, 0.6))
    ]
    put(g, k, M)


def helmet_hook():
    """Board with five double hooks: two coats, three helmets, one hook empty with its name still above. Back at y 0; the board is at 1.72 above the floor (origin on the floor)."""
    g = new(0.35, dust=0.25, low=0.10)
    W = 1.60
    Z = 1.70
    g.box((W, 0.022, 0.13), (0, -0.011, Z), "ward_dark_paint", b=0.003, cut=0.5)
    chips(g, (-W / 2, -0.022, Z + 0.065), (W / 2, -0.022, Z + 0.065), (0, -1, 0), (0, 0, 1), 9, 0.018, 0.003, "wood_pale")
    [screw(g, (x, -0.022, Z + 0.045), (0, -1, 0), 0.006, "steel") for x in (-0.72, -0.24, 0.24, 0.72)]
    X = (-0.64, -0.32, 0, 0.32, 0.64)
    N = ("OAKES", "DAHL", "PRYCE", "BRANDT", "LOWE")
    for x, n in zip(X, N):
        card(g, x, Z + 0.040, -0.0225, 0.115, 0.026, n, None, "paper_old", seed=len(n))
        g.box((0.030, 0.006, 0.075), (x, -0.025, Z - 0.020), "iron_steel", b=0.002)
        g.pipe(fillet([(x, -0.026, Z + 0.002), (x, -0.095, Z + 0.010), (x, -0.110, Z + 0.050)], 0.025), 0.0055, "iron_steel", 7)
        g.lathe([(0, -0.010), (0.0085, -0.004), (0.0085, 0.004), (0, 0.010)], (x, -0.110, Z + 0.055), "iron_steel", 9)
        g.pipe(fillet([(x, -0.026, Z - 0.040), (x, -0.060, Z - 0.052), (x, -0.066, Z - 0.026)], 0.02), 0.0050, "iron_steel", 7)
        g.lathe([(0, -0.008), (0.007, -0.003), (0.007, 0.003), (0, 0.008)], (x, -0.066, Z - 0.022), "iron_steel", 8)
    hang = (
        lambda x, sd: Matrix.Translation((x, -0.150, Z - 0.020))
        @ Matrix.Rotation(1.12, 4, "X")
        @ Matrix.Rotation(0.10 * sd, 4, "Z")
    )
    _helmet(g, hang(-0.32, 1), "hat_yellow_ink", "14")
    _helmet(g, hang(0.32, -1), "hat_white_ink", "2")
    _helmet(g, hang(0.64, 0.5), "hat_red_ink", "FIRE")
    coat(g, -0.64, -0.060, Z - 0.045, 1.02, "coat_oil_fabric", 3, 0.44, 0.15, 0.62, "coat_brown_fabric")
    coat(g, 0, -0.060, Z - 0.045, 0.88, "coat_blue_fabric", 7, 0.42, 0.13, 0.60)
    s = Sheet(g, (0.055, -0.225, Z - 0.36), (1, -0.25, 0), (0, 0, 1), 0.075, 0.030)
    s.l = 0.002
    s.body("paper_white", 1, 1)
    s.type("PRYCE", 0, -0.0045, 0.0100, "ink_red", mono=False, align="C", bold=0.15, wob=0)
    # what stands below: one pair of boots, white with dust
    for i, (x, a) in enumerate(((-0.70, 0.10), (-0.57, -0.16))):
        k = G()
        k.strip(
            [
                [(0.0475 * c * (0.80 + 0.2 * (abs(y + 0.06) < 0.09)), y, z0) for c, z0 in ((-1, 0), (1, 0))]
                for y in (-0.17, -0.12, -0.03, 0.05, 0.115)
            ],
            "rubber",
        )
        P = [
            [(0 + 0.046 * w * math.cos(t), y + l * math.sin(t) * 1.0, z) for t in [2 * math.pi * j / 12 for j in range(12)]]
            for z, y, l, w in (
                (0.004, -0.030, 0.145, 1.05),
                (0.022, -0.030, 0.146, 1.05),
                (0.030, -0.030, 0.138, 0.98),
                (0.060, -0.020, 0.122, 0.95),
                (0.085, 0.010, 0.092, 0.90),
                (0.12, 0.040, 0.070, 0.90),
                (0.18, 0.052, 0.058, 0.92),
                (0.26, 0.052, 0.060, 1.0),
                (0.262, 0.052, 0.052, 0.88),
                (0.20, 0.052, 0.050, 0.80),
            )
        ]
        k.strip(P[:3], "rubber", False, True)
        k.strip(P[2:], "leather_black", True, True)
        [
            k.pipe(
                [(-0.022, -0.022 + 0.012 * j * 1.0, 0.098 + 0.022 * j), (0.022, -0.016 + 0.012 * j, 0.102 + 0.022 * j)],
                0.0022,
                "canvas_dark_fabric",
                4,
            )
            for j in range(4)
        ]
        put(g, k, turned((x, -0.19, 0), a))
    col("col_a", (W, 0.32, 1.75), (0, -0.16, 0.875))
    done(
        g,
        "helmet_hook",
        10500,
        ground=True,
        views=("front", "face"),
        shots=[shot("helmet", (0.75, -1.05, 1.75), (0.40, -0.1, 1.62))],
    )


run([valve_chart, vorne_diary, helmet_hook])
