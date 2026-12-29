import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _lab import *


def lab_bench():
    g = new(0.6)
    W = 2.4
    D = 0.75
    H = 0.90
    g.box((W - 0.08, D - 0.14, 0.10), (0, 0.03, 0.05), "plastic_black", skip="-z")
    g.box((W - 0.02, D - 0.08, 0.74), (0, 0.02, 0.47), "cab_grey", cut=0.6, skip="-z+z")
    n = 5
    w = (W - 0.06) / n
    for i in range(n):
        x = -W / 2 + 0.03 + w * (i + 0.5)
        if i in (1, 4):
            [drawer(g, x, -D / 2 + 0.055, 0.80 - k * 0.18, w - 0.02, 0.165, "cab_green") for k in range(4)]
        else:
            drawer(g, x, -D / 2 + 0.055, 0.765, w - 0.02, 0.13, "cab_green")
            g.box((w - 0.02, 0.018, 0.53), (x, -D / 2 + 0.055, 0.415), "cab_green", b=0.004)
            g.box((0.016, 0.014, 0.10), (x + w * 0.36, -D / 2 + 0.032, 0.60), "steel", b=0.003)
    sx = 0.82
    x0, x1, y0, y1 = sx - 0.20, sx + 0.20, -0.19, 0.15  # the top is cut out round the basin
    us = [-W / 2, -W / 2 + 0.008, -0.55, 0, 0.35, x0, x1, W / 2 - 0.008, W / 2]
    vs = [-D / 2, -D / 2 + 0.008, y0, y1, D / 2]
    zt = lambda x, y: H if abs(x) < W / 2 - 0.004 and y > -D / 2 + 0.004 else H - 0.008
    for i in range(len(us) - 1):
        for j in range(len(vs) - 1):
            if us[i] >= x0 and us[i + 1] <= x1 and vs[j] >= y0 and vs[j + 1] <= y1:
                continue
            g.quad(
                *[(x, y, zt(x, y)) for x, y in ((us[i], vs[j]), (us[i + 1], vs[j]), (us[i + 1], vs[j + 1]), (us[i], vs[j + 1]))],
                "top_black"
            )
    for a, b in (
        ((-W / 2, -D / 2), (W / 2, -D / 2)),
        ((W / 2, -D / 2), (W / 2, D / 2)),
        ((W / 2, D / 2), (-W / 2, D / 2)),
        ((-W / 2, D / 2), (-W / 2, -D / 2)),
    ):
        za, zb = zt(*a), zt(*b)
        g.quad((*a, H - 0.036), (*b, H - 0.036), (*b, H - 0.008), (*a, H - 0.008), "top_black")
    g.quad(
        (-W / 2, -D / 2 + 0.08, H - 0.036),
        (W / 2, -D / 2 + 0.08, H - 0.036),
        (W / 2, -D / 2, H - 0.036),
        (-W / 2, -D / 2, H - 0.036),
        "top_black",
    )
    B = [
        rloop(w_, d_, r_, H - z_, sx, -0.02)
        for w_, d_, r_, z_ in (
            (0.402, 0.342, 0.02, 0.0),
            (0.396, 0.336, 0.03, 0.012),
            (0.372, 0.312, 0.04, 0.15),
            (0.32, 0.26, 0.05, 0.17),
            (0.06, 0.06, 0.029, 0.176),
        )
    ]
    g.strip(B, "enamel", True, True)
    g.box((0.44, 0.02, 0.02), (sx, -0.20, H + 0.006), "enamel", b=0.005)
    g.box((0.44, 0.02, 0.02), (sx, 0.16, H + 0.006), "enamel", b=0.005)
    [g.box((0.02, 0.36, 0.02), (sx + s * 0.21, -0.02, H + 0.006), "enamel", b=0.005) for s in (-1, 1)]  # sink
    g.pipe(
        [(sx, 0.22, H), (sx, 0.22, H + 0.30), (sx, 0.19, H + 0.36), (sx, 0.10, H + 0.38), (sx, 0.04, H + 0.33)], 0.012, "brass", 7
    )
    g.box((0.10, 0.012, 0.012), (sx, 0.22, H + 0.16), "brass")
    for x in (-0.75, -0.05):
        g.lathe([(0.022, 0), (0.016, 0.03), (0.012, 0.09)], (x, 0.12, H), "brass", 8, cap=(0, 1))
        [g.pipe([(x, 0.12, H + 0.075), (x + s * 0.06, 0.09, H + 0.085)], 0.006, "brass", 5) for s in (-1, 1)]
        g.box((0.03, 0.008, 0.02), (x, 0.12, H + 0.10), "stripe_yellow_paint")
    for x in (-W / 2 + 0.04, 0, W / 2 - 0.04):
        g.box((0.03, 0.05, 0.62), (x, 0.33, H + 0.31), "steel_worn")
    for z in (H + 0.26, H + 0.58):
        g.box((W, 0.20, 0.022), (0, 0.30, z), "cab_grey", b=0.004, cut=0.8)
        g.box((W, 0.008, 0.03), (0, 0.198, z + 0.024), "steel")
    q = random.Random(8)
    K = ["amber_glass", "amber_glass", "green_glass", "clear_jar", "clear_jar", "enamel"]
    i = 0
    for z in (H + 0.271, H + 0.591):
        x = -W / 2 + 0.12
        while x < W / 2 - 0.1:
            r = q.uniform(0.030, 0.050)
            t = q.random()
            if t < 0.36:
                jar(
                    g,
                    x,
                    0.29 + q.uniform(-0.02, 0.02),
                    z,
                    r,
                    q.uniform(0.16, 0.24),
                    ("amber_glass", "green_glass", "jar_flint_glass")[i % 3],
                    CHEM[(i * 4 + 2) % len(CHEM)],
                    q.uniform(-0.35, 0.35),
                    ("bakelite_plastic", "cream", "red_paint")[i % 3],
                    seed=i + 1,
                    n=9,
                    nu=4,
                )
                i += 1
            elif t < 0.70:
                bottle(g, x, 0.29 + q.uniform(-0.02, 0.03), z, r * 0.9, q.uniform(0.13, 0.22), q.choice(K))
            x += r * 2 + q.uniform(0.02, 0.12)
    # what forty years of work leave behind
    for i in range(n):
        x = -W / 2 + 0.03 + w * (i + 0.5)
        y = -D / 2 + 0.046
        F = ("GLASS", "TUBES", "LABELS", "CLOTHS") if i == 1 else ("KNIVES", "NEEDLES", "RUBBER", "KEYS")
        if i in (1, 4):
            [holder(g, x, y, 0.845 - k * 0.18, F[k], 0.062, 0.022, seed=k + i) for k in range(4)]
            [
                boxchips(g, (w - 0.02, 0.018, 0.165), (x, -D / 2 + 0.055, 0.80 - k * 0.18), 2, 0.010, 0.004, k + i * 7, "tfflfr")
                for k in range(4)
            ]
        else:
            holder(g, x, y, 0.806, ("SAFETY", "", "FILMS", "DISHES")[i] if i < 4 else "", 0.075, 0.022, seed=i)
            d = (x, -D / 2 + 0.055, 0.415)
            boxchips(g, (w - 0.02, 0.018, 0.53), d, 4, 0.014, 0.004, i * 3, "tfflfrbf")
            g.lathe([(0.0085, -0.004), (0.0085, 0)], (x + w * 0.36, -D / 2 + 0.046, 0.695), "brass", 9, "Y", cap=(1, 0))
            g.box((0.0018, 0.001, 0.007), (x + w * 0.36, -D / 2 + 0.0415, 0.695), "black_crackle")
            [
                g.lathe([(0.006, -0.022), (0.006, 0.022)], (x - w / 2 + 0.013, -D / 2 + 0.045, z), "steel_worn", 7, cap=(1, 1))
                for z in (0.22, 0.61)
            ]
    streaks(g, sx - 0.2, sx + 0.2, 0.67, -D / 2 + 0.0455, 5, 0.16, 0.012, "rust_stain", 4)
    chips(g, (-W / 2, -D / 2, H), (W / 2, -D / 2, H), (0, -1, 0), (0, 0, 1), 10, 0.009, 0.008, "plastic_grey", 3)
    for x, y, r, m, k in (
        (-0.32, -0.16, 0.055, "ink_coffee", 1),
        (0.18, 0.02, 0.040, "print_mid", 2),
        (-0.98, -0.20, 0.030, "rust_stain", 3),
        (0.05, -0.24, 0.022, "print_mid", 4),
    ):
        blot(g, (x, y, H), (0, 0, 1), r, m, 13, k, 0.75, 0.0008)
    s = flat(g, 0.36, -0.12, H + 0.0002)
    s.ring(0, 0, 0.044, 0.0035, "print_light", k=20)
    s.ring(0.075, 0.030, 0.044, 0.0030, "print_light", a1=4.0, k=14)
    g.lathe([(0.034, 0.005), (0.028, 0.007), (0.020, 0.004), (0, 0.003)][::-1], (sx, -0.02, H - 0.177), "brass", 12)
    [g.box((0.034, 0.003, 0.002), (sx, -0.02 + k * 0.009, H - 0.171), "black_crackle") for k in (-1, 0, 1)]
    aged(
        lambda p, nn, su, c: (
            lerp(
                c,
                (0.20, 0.085, 0.03),
                max(
                    0,
                    min(
                        0.85,
                        (H - 0.02 - p.z) * 4 * math.exp(-(((p.x - sx) / 0.10) ** 2))
                        + 0.8 * math.exp(-((math.hypot(p.x - sx, p.y + 0.02) / 0.09) ** 2)),
                    ),
                ),
            )
            if abs(p.x - sx) < 0.21 and 0.70 < p.z < H - 0.004 and -0.2 < p.y < 0.16
            else None
        )
    )
    g.lathe([(0.022, H), (0.020, H + 0.012), (0.013, H + 0.016)], (sx, 0.22, 0), "brass", 10)
    for x in (-0.75, -0.05):
        card(g, x, H + 0.10, 0.1155, 0.027, 0.017, "GAS", None, None)
    # a rail of sockets under the shelf with two leads that belong to somebody
    g.box((0.62, 0.045, 0.055), (-0.42, 0.222, H + 0.215), "cab_grey", b=0.004)
    [
        (
            g.box((0.062, 0.004, 0.040), (-0.66 + 0.12 * k, 0.1985, H + 0.215), "bakelite_plastic", b=0.001),
            [
                g.lathe(
                    [(0.0038, -0.0045), (0.0001, -0.0046)][::-1],
                    (-0.66 + 0.12 * k + a * 0.0095, 0.200, H + 0.215),
                    "print_mid",
                    7,
                    "Y",
                )
                for a in (-1, 1)
            ],
        )
        for k in range(5)
        if k != 2
    ]
    plug(g, (-0.42, 0.175, H + 0.215), (0, 1, 0), "black_crackle")
    cable(
        g,
        [
            (-0.42, 0.175, H + 0.215),
            (-0.42, 0.150, H + 0.205),
            (-0.40, 0.13, H + 0.08),
            (-0.36, 0.09, H + 0.005),
            (-0.22, -0.02, H + 0.005),
            (-0.16, -0.16, H + 0.005),
            (-0.20, -0.33, H + 0.005),
            (-0.21, -0.383, H - 0.03),
            (-0.21, -0.392, 0.60),
        ],
        0.0036,
        "rubber",
        5,
        4,
    )
    s = flat(g, -1.0, -0.14, H + 0.0015, 0.18, 0.15, 0.21, corner(0.15, 0.21, 1, -1, 0.05, 0.02), 6, 0.6)
    s.body("paper_yellow")
    s.head("BENCH RULES", 0.0095, 0, 0.082, "ink", 0.013)
    s.type(
        "1. WASH YOUR HANDS.\n2. WRITE EVERY DISH DOWN.\n3. NOTHING RED LEAVES THIS ROOM.\n4. IF A DISH IS EMPTY,\n   LOCK THE DOOR FIRST.",
        -0.066,
        0.062,
        0.0044,
        gap=2.1,
    )
    s.hand("5. then look up", -0.062, -0.012, 0.0085, "ink_red")
    col("col_a", (W, D, 1.0), (0, 0, 0.5))
    col("col_b", (W, 0.24, 0.65), (0, 0.30, 1.2))
    done(
        g,
        "lab_bench",
        12700,
        views=("front", "face"),
        shots=[shot("top", (-0.5, -1.5, 1.55), (-0.55, 0.05, 1.0)), shot("sink", (1.1, -1.2, 1.5), (0.7, 0, 0.85))],
    )


def glassware():
    g = new(0.2, dust=0.12, low=0)
    q = random.Random(2)
    W = "print_white"

    def marks(x, y, r0, z0, r1, z1, n, s=("",), a0=-1.1):  # printed scale on the glass
        for i in range(n):
            t = i / max(1, n - 1)
            r = (r0 + (r1 - r0) * t) * 1.015
            z = z0 + (z1 - z0) * t
            w = 0.42 if i % 2 == 0 else 0.24
            g.strip(
                [
                    [(x + r * math.cos(a0 + w * j / 3), y + r * math.sin(a0 + w * j / 3), z + d) for j in range(4)]
                    for d in (-0.0006, 0.0006)
                ],
                W,
            )

    def flask(x, y, r, liq=None, txt=None, cork=False, n=16):
        if liq:
            g.lathe([(r * 0.95, 0.003), (r * 0.955, 0.009), (r * 0.72, r * 0.8), (0, r * 0.8)], (x, y, 0), liq, n, cap=(1, 0))
        g.lathe(
            [
                (r * 0.93, 0),
                (r, 0.006),
                (r * 0.98, 0.013),
                (r * 0.36, r * 1.72),
                (r * 0.32, r * 1.86),
                (r * 0.32, r * 2.24),
                (r * 0.40, r * 2.30),
                (r * 0.41, r * 2.35),
                (r * 0.36, r * 2.37),
            ],
            (x, y, 0),
            "glass",
            n,
        )
        marks(x, y, r * 0.94, 0.02, r * 0.62, r * 1.05, 6)
        if cork:
            g.lathe([(r * 0.27, r * 2.12), (r * 0.36, r * 2.52), (r * 0.35, r * 2.56)], (x, y, 0), "cork_carton", 10, cap=(0, 1))
        if txt:
            label(g, x, y, r * 0.52, r * 0.80, r * 1.15, r * 0.44, txt, 0.0072, "tape_clear_paper", -0.15, 3)

    flask(-0.28, 0.02, 0.055, "liquid_a", ("MOLD 3",), True)
    flask(-0.14, 0.10, 0.04)
    flask(0.42, -0.06, 0.06, "liquid_b", ("OLD COFFEE", "NOT MINE"))
    for x, y, r, h, l in ((-0.38, -0.10, 0.035, 0.10, 0.45), (-0.05, -0.10, 0.045, 0.12, 0.30), (0.34, 0.12, 0.03, 0.08, 0.0)):
        g.lathe([(r * 0.92, 0), (r, 0.005), (r, h - 0.004), (r * 1.07, h), (r * 1.05, h + 0.0025)], (x, y, 0), "glass", 16)
        marks(x, y, r, h * 0.22, r, h * 0.84, 7)
        if l:
            g.lathe(
                [(r * 0.93, 0.003), (r * 0.95, h * l), (0, h * l)],
                (x, y, 0),
                "liquid_a" if x < -0.2 else "saline_ink",
                14,
                cap=(1, 0),
            )
    g.pipe([(-0.055, -0.095, 0.012), (-0.012, -0.070, 0.20)], 0.0028, "glass", 6)  # stirring rod
    for z in (0.09, 0.02):
        g.box((0.26, 0.06, 0.012), (0.12, 0.02, z), "wood", b=0.002)
    [g.box((0.012, 0.06, 0.105), (0.12 + s * 0.125, 0.02, 0.0525), "wood", b=0.002) for s in (-1, 1)]
    for i in range(6):
        x = 0.02 + i * 0.04
        g.lathe([(0.0115, 0.0965), (0.0085, 0.0967)], (x, 0.02, 0), "wood_dark", 9)
        if i == 3:
            continue
        g.lathe([(0.001, 0.018), (0.006, 0.021), (0.008, 0.027), (0.0085, 0.150), (0.0105, 0.153)], (x, 0.02, 0), "glass", 9)
        g.lathe(
            [(0.001, 0.020), (0.0068, 0.028), (0.0068, 0.05 + 0.012 * (i % 3)), (0, 0.05 + 0.012 * (i % 3))],
            (x, 0.02, 0),
            ("liquid_a", "liquid_b", "flesh_dark")[i % 3],
            7,
        )
        label(g, x, 0.02, 0.122, 0.0085, 0.013, 0.016, (str(i + 1),), 0.0085, "paper_white", 0, i, nu=3)
    # burner: foot, tube with its collar, two air holes, hose pushed over the ribbed inlet
    bx, by = -0.20, -0.12
    g.lathe(
        [(0.046, 0), (0.048, 0.004), (0.044, 0.012), (0.020, 0.018), (0.012, 0.024)], (bx, by, 0), "steel_worn", 16, cap=(1, 0)
    )
    g.lathe(
        [(0.0115, 0.024), (0.0115, 0.034), (0.0088, 0.036), (0.0088, 0.128), (0.0105, 0.131), (0.0105, 0.137), (0.0082, 0.138)],
        (bx, by, 0),
        "brass",
        12,
    )
    g.lathe([(0.0118, 0.040), (0.0122, 0.041), (0.0122, 0.056), (0.0118, 0.057)], (bx, by, 0), "chrome_bright", 12)
    blot(g, (bx + 0.002, by - 0.0123, 0.0485), (0, -1, 0), 0.0042, "black_crackle", 8, 1)
    g.pipe([(bx, by, 0.029), (bx - 0.036, by - 0.014, 0.029)], 0.0042, "brass", 7)
    cable(
        g,
        [
            (bx - 0.022, by - 0.009, 0.029),
            (bx - 0.055, by - 0.025, 0.022),
            (bx - 0.10, by - 0.045, 0.009),
            (bx - 0.16, by - 0.06, 0.008),
        ],
        0.0062,
        "rubber",
        7,
        4,
    )
    s = flat(g, 0.16, -0.14, 0.0022, 0.3, curl=corner(0.21, 0.297, 1, 1, 0.08, 0.022), seed=5, old=0.4)
    s.body()
    s.head("CULTURE 3", 0.0105, -0.092, 0.118, "ink", 0.012, "LEFT")
    s.table(
        -0.092,
        0.103,
        (0.030, 0.060, 0.092),
        (
            ("DAY", "SIZE MM", "SEEN"),
            ("1", "2", "red"),
            ("2", "6", "red, warm"),
            ("3", "19", "leans to window"),
            ("4", "44", "leans to me"),
            ("5", "-", "dish is empty"),
        ),
        0.0125,
        0.0052,
        hand=(0, 1, 2),
    )
    s.hand("where did it go?", -0.05, -0.02, 0.0095, "ink_red", rot=0.08)
    s.ring(0.05, -0.09, 0.034)
    g.pipe([(0.10, -0.16, 0.0065), (0.205, -0.105, 0.0065)], 0.0034, "sticker_yellow_paint", 6)
    g.pipe([(0.205, -0.105, 0.0065), (0.214, -0.1003, 0.0065)], 0.0034, "wood_pale", 6, r2=0.0008)
    g.pipe([(0.100, -0.16, 0.0065), (0.094, -0.1631, 0.0065)], 0.0035, "brass", 6)
    blot(g, (0.33, 0.02, 0.0002), (0, 0, 1), 0.030, "ink_coffee", 12, 3, 0.7)
    done(g, "glassware", 5000, views=("front", "desk"))


def microscope():
    """Black stand of the fifties: horseshoe foot, curved arm, turret with three lenses, stage with clips, mirror."""
    g = new(0.18, dust=0.2, low=0)
    m = "bakelite_plastic"
    c = "chrome_bright"
    foot = [
        (-0.034, -0.118),
        (-0.058, -0.112),
        (-0.066, -0.090),
        (-0.072, 0.040),
        (-0.060, 0.080),
        (-0.030, 0.095),
        (0.030, 0.095),
        (0.060, 0.080),
        (0.072, 0.040),
        (0.066, -0.090),
        (0.058, -0.112),
        (0.034, -0.118),
        (0.026, -0.100),
        (0.026, 0.010),
        (0.012, 0.028),
        (-0.012, 0.028),
        (-0.026, 0.010),
        (-0.026, -0.100),
    ][::-1]
    n = len(foot)
    R = [[(x * k, (y + 0.01) * k - 0.01, z) for x, y in foot] for k, z in ((1.0, 0), (1.02, 0.004), (1.02, 0.017), (0.96, 0.023))]
    g.strip(R, m, True)
    top = R[-1]
    g.add(top, [tuple(range(n))], m, False)
    g.box((0.040, 0.050, 0.050), (0, 0.062, 0.045), m, b=0.008)
    # arm: a flat curved casting
    A = [(0.075, 0.050), (0.098, 0.090), (0.104, 0.150), (0.098, 0.205), (0.078, 0.250), (0.045, 0.280), (0.010, 0.292)]
    B = [(0.040, 0.055), (0.062, 0.095), (0.068, 0.150), (0.062, 0.196), (0.046, 0.228), (0.022, 0.248), (0.000, 0.256)]
    for i in range(6):
        a0, a1, b0, b1 = A[i], A[i + 1], B[i], B[i + 1]
        w = 0.013
        g.add(
            [(s * w, *p) for s in (-1, 1) for p in (a0, a1, b1, b0)],
            [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (3, 2, 6, 7)],
            m,
            False,
        )
    for s in (-1, 1):
        g.lathe(
            [(0.021, -0.007), (0.0235, -0.005), (0.0235, 0.005), (0.021, 0.007)],
            (s * 0.033, 0.082, 0.100),
            c,
            18,
            "X",
            cap=(1, 1),
        )
        g.lathe(
            [(0.0125, -0.006), (0.014, -0.004), (0.014, 0.004), (0.0125, 0.006)],
            (s * 0.029, 0.085, 0.066),
            c,
            14,
            "X",
            cap=(1, 1),
        )
        g.pipe([(0, 0.082, 0.100), (s * 0.033, 0.082, 0.100)], 0.006, "steel_worn", 7)
        g.pipe([(0, 0.085, 0.066), (s * 0.029, 0.085, 0.066)], 0.004, "steel_worn", 7)
        [
            g.box(
                (0.0105, 0.002, 0.0014),
                (s * 0.033, 0.082 + 0.0236 * math.cos(a), 0.100 + 0.0236 * math.sin(a)),
                "steel_dark",
                rot=(a, 0, 0),
            )
            for a in [k * 0.5236 for k in range(12)]
        ]
    # stage
    g.box((0.115, 0.112, 0.009), (0, -0.030, 0.122), m, b=0.002)
    g.box((0.03, 0.07, 0.022), (0, 0.028, 0.112), m, b=0.004)
    g.lathe([(0.0125, 0.1268), (0.0001, 0.1269)][::1], (0, -0.045, 0), "dial_face", 12)
    g.box((0.076, 0.026, 0.0012), (0.006, -0.045, 0.1275), "glass")
    g.box((0.020, 0.0262, 0.0014), (-0.022, -0.045, 0.1276), "paper_white")
    blot(g, (0.004, -0.045, 0.1284), (0, 0, 1), 0.0065, "flesh_a", 9, 2, 0.8, 0.0004)
    for s in (-1, 1):
        cable(
            g,
            [(s * 0.045, 0.004, 0.1275), (s * 0.043, -0.015, 0.1325), (s * 0.034, -0.045, 0.1290), (s * 0.030, -0.052, 0.1310)],
            0.0022,
            c,
            5,
            3,
        )
        g.lathe([(0.005, 0.1265), (0.005, 0.1315), (0.003, 0.133)], (s * 0.045, 0.006, 0), c, 8)
    # body tube, turret, lenses, eyepiece on one leaning axis
    ax = Vector((0, 0.50, 0.866)).normalized()
    o = Vector((0, -0.030, 0.232))
    ex = Vector((1, 0, 0))
    ey = ax.cross(ex)

    def turn(P, o, ax, mm, n=16, e1=ex):
        e2 = ax.cross(e1)
        g.strip(
            [
                [o + ax * t + (e1 * math.cos(2 * math.pi * j / n) + e2 * math.sin(2 * math.pi * j / n)) * r for j in range(n)]
                for t, r in P
            ],
            mm,
            True,
            True,
        )

    g.box((0.044, 0.074, 0.044), (0, -0.013, 0.264), m, b=0.006)
    turn([(-0.010, 0.016), (0.0, 0.021), (0.030, 0.021), (0.034, 0.0175)], o + ax * 0.062, ax, c)
    turn([(0.0, 0.0165), (0.070, 0.0165)], o + ax * 0.094, ax, m)
    turn(
        [
            (0, 0.0185),
            (0.007, 0.0185),
            (0.0071, 0.0150),
            (0.030, 0.0150),
            (0.034, 0.0160),
            (0.043, 0.0160),
            (0.045, 0.013),
            (0.0445, 0.0075),
        ],
        o + ax * 0.160,
        ax,
        c,
    )
    turn([(0.0440, 0.0076), (0.0442, 0.0002)], o + ax * 0.160, ax, "glass_dark_ink")
    t = Vector((0, -0.030, 0.243))
    turn(
        [(0, 0.004), (0, 0.026), (-0.006, 0.028), (-0.013, 0.024), (-0.016, 0.010)][::-1],
        t,
        Vector((0, 0.12, 1)).normalized(),
        c,
        18,
    )
    for dx, dy, L, cc in (
        (0, -0.012, 0.074, "card_red"),
        (0.021, 0.016, 0.055, "sticker_yellow_paint"),
        (-0.021, 0.016, 0.046, "card_blue"),
    ):
        d = Vector((dx * 0.75, -0.004 + dy * 0.55, -0.050)).normalized()
        e1 = d.cross(Vector((0, 1, 0))).normalized()
        p = t + Vector((dx * 0.55, dy * 0.55 - 0.002, -0.012))
        turn(
            [
                (0, 0.0085),
                (L * 0.34, 0.0085),
                (L * 0.36, 0.0098),
                (L * 0.62, 0.0098),
                (L * 0.66, 0.0078),
                (L * 0.86, 0.0072),
                (L * 0.98, 0.0045),
                (L, 0.003),
            ],
            p,
            d,
            c,
            12,
            e1,
        )
        turn([(L * 0.42, 0.0100), (L * 0.50, 0.0100)], p, d, cc, 12, e1)
    # mirror in its fork under the stage
    M = Euler((math.radians(-38), 0, 0)).to_matrix()
    o2 = Vector((0, -0.045, 0.066))
    for z0, mm, rr in ((0.0021, "mirrorface_ink", 0.020), (0, c, 0.0235)):
        (
            turn(
                [(-0.002 if mm == c else z0, 0.0005 if mm != c else 0.0235), (z0, rr)],
                o2,
                M @ Vector((0, -0.2, 1)).normalized(),
                mm,
                16,
            )
            if mm == c
            else turn([(z0, 0.020), (z0, 0.0004)], o2, M @ Vector((0, -0.2, 1)).normalized(), mm, 16)
        )
    g.pipe(
        [(-0.026, -0.045, 0.066), (-0.022, -0.045, 0.050), (0, -0.045, 0.042), (0.022, -0.045, 0.050), (0.026, -0.045, 0.066)],
        0.0028,
        c,
        6,
    )
    g.pipe([(0, -0.045, 0.042), (0, -0.02, 0.040), (0, 0.05, 0.045)], 0.005, c, 7)
    chips(g, (-0.036, -0.113, 0.020), (-0.066, -0.106, 0.020), (-0.2, -1, 0), (0, 0, 1), 3, 0.006, 0.002, "brass_bright", 4)
    chips(g, (-0.057, -0.086, 0.1265), (0.057, -0.086, 0.1265), (0, -1, 0), (0, 0, 1), 5, 0.005, 0.001, "brass_bright", 6)
    done(g, "microscope", 3200, views=("front", "desk"), shots=[shot("close", (0.24, -0.34, 0.30), (0, -0.01, 0.17))])


def centrifuge():
    """Bench centrifuge: cream steel drum on a foot, lid with a latch, speed knob, clock and lamp."""
    g = new(0.25, dust=0.25, low=0.05)
    m = "cream"
    g.lathe([(0.196, 0.006), (0.203, 0.012), (0.205, 0.030), (0.205, 0.176), (0.203, 0.184)], (0, 0, 0.02), m, 28, cap=(1, 0))
    g.lathe([(0.2035, 0.184), (0.2075, 0.186), (0.2075, 0.196), (0.2035, 0.198)], (0, 0, 0.02), "rubber", 28)
    g.lathe([(0.203, 0.198), (0.200, 0.215), (0.188, 0.236), (0.160, 0.254), (0.110, 0.268), (0.060, 0.273)], (0, 0, 0.02), m, 28)
    g.lathe([(0.060, 0.273), (0.056, 0.2765), (0.030, 0.279), (0.0001, 0.280)], (0, 0, 0.02), "chrome_bright", 20)
    g.lathe(
        [(0.014, 0.279), (0.011, 0.290), (0.024, 0.300), (0.027, 0.310), (0.024, 0.320), (0.012, 0.325), (0, 0.326)],
        (0, 0, 0.02),
        "bakelite_plastic",
        14,
    )
    # glass eye in the lid
    ax = Vector((0, -0.32, 1)).normalized()
    o = Vector((0, -0.110, 0.2865))
    ex = Vector((1, 0, 0))
    ey = ax.cross(ex)
    ring = lambda r, h, k=16: [
        o + ax * h + (ex * math.cos(2 * math.pi * j / k) + ey * math.sin(2 * math.pi * j / k)) * r for j in range(k)
    ]
    g.strip([ring(0.030, -0.012), ring(0.030, 0.004), ring(0.023, 0.005), ring(0.022, 0.001)], "chrome_bright", True, True)
    g.strip([ring(0.0225, 0.0015), ring(0.0003, 0.0018)], "glass_dark_ink", True, True)
    # latch and hinge
    for s, y in ((1, -0.206),):
        g.box((0.030, 0.010, 0.050), (0, -0.2075, 0.206), "steel_worn", b=0.002)
        g.box((0.020, 0.016, 0.012), (0, -0.214, 0.222), "chrome_bright", b=0.003)
        [screw(g, (k * 0.009, -0.2125, 0.190), (0, -1, 0), 0.003) for k in (-1, 1)]
    g.box((0.09, 0.018, 0.030), (0, 0.206, 0.208), "steel_worn", b=0.003)
    g.lathe([(0.007, -0.050), (0.007, 0.050)], (0, 0.215, 0.222), "steel_worn", 9, "X", cap=(1, 1))
    # control box
    g.box((0.25, 0.055, 0.112), (0, -0.192, 0.084), m, b=0.007)
    y = -0.2195
    g.box((0.232, 0.003, 0.096), (0, y - 0.0005, 0.084), "grey_hammer_paint", b=0.001)
    [screw(g, (a * 0.109, y - 0.002, 0.084 + b * 0.041), (0, -1, 0), 0.0034) for a in (-1, 1) for b in (-1, 1)]
    s = hung(g, 0, 0.084, y - 0.0021, 0, 0.23, 0.095)
    s.l = 0.0002
    for i in range(11):  # speed scale
        a = math.radians(225 - 27 * i)
        s.ink(
            [
                (-0.055 + 0.0275 * math.cos(a), -0.006 + 0.0275 * math.sin(a)),
                (
                    -0.055 + (0.034 if i % 2 == 0 else 0.031) * math.cos(a),
                    -0.006 + (0.034 if i % 2 == 0 else 0.031) * math.sin(a),
                ),
            ],
            0.0011,
            "sticker_white_paint",
        )
        if i % 2 == 0:
            s.type(
                str(i // 2),
                -0.055 + 0.0395 * math.cos(a),
                -0.006 + 0.0395 * math.sin(a) - 0.0026,
                0.0052,
                "sticker_white_paint",
                mono=False,
                align="C",
                bold=0.16,
                wob=0,
            )
    s.type("SPEED x 1000", -0.055, -0.0425, 0.0048, "sticker_white_paint", mono=False, align="C", bold=0.15, wob=0)
    g.lathe(
        [(0.022, 0), (0.022, -0.004), (0.0175, -0.006), (0.0165, -0.020), (0.0145, -0.022), (0, -0.022)][::-1],
        (-0.055, y - 0.002, 0.078),
        "bakelite_plastic",
        18,
        "Y",
    )
    g.box((0.0018, 0.001, 0.014), (-0.0615, y - 0.0245, 0.0845), "sticker_white_paint", rot=(0, -0.75, 0))
    [
        g.box(
            (0.0018, 0.012, 0.002),
            (-0.055 + 0.0172 * math.cos(a), y - 0.014, 0.078 + 0.0172 * math.sin(a)),
            "bakelite_plastic",
            rot=(0, -a, 0),
        )
        for a in [k * 0.5236 for k in range(12)]
    ]
    g.lathe([(0.024, 0), (0.0245, -0.006), (0.022, -0.008)][::-1], (0.022, y - 0.002, 0.092), "chrome_bright", 20, "Y")
    g.lathe([(0.0222, -0.0055), (0.0002, -0.0056)][::-1], (0.022, y - 0.002, 0.092), "dial_face", 20, "Y")
    t = hung(g, 0.022, 0.092, y - 0.0077, 0, 0.05, 0.05)
    t.l = 0.0002
    for i in range(12):
        a = i * math.pi / 6
        t.ink([(0.0165 * math.cos(a), 0.0165 * math.sin(a)), (0.0200 * math.cos(a), 0.0200 * math.sin(a))], 0.0008, "ink")
    t.type("MIN", 0, -0.0105, 0.0040, align="C", mono=False, wob=0)
    t.ink([(0, 0), (-0.0095, 0.0125)], 0.0014, "ink_red", 0.0005)
    g.lathe([(0.0036, -0.009), (0.0032, -0.010), (0, -0.010)][::-1], (0.022, y - 0.002, 0.092), "brass", 8, "Y")
    g.lathe(
        [(0.0115, 0), (0.0115, -0.004), (0.0085, -0.006), (0.0075, -0.011), (0, -0.013)][::-1],
        (0.080, y - 0.002, 0.100),
        "vinyl_red_leather",
        12,
        "Y",
    )
    s.type("RUN", 0.080, -0.0045, 0.0055, "sticker_white_paint", mono=False, align="C", bold=0.15, wob=0)
    g.box((0.020, 0.004, 0.026), (0.080, y - 0.003, 0.055), "black_crackle", b=0.001)
    g.box((0.010, 0.010, 0.016), (0.080, y - 0.007, 0.058), "print_light", b=0.002, rot=(-0.35, 0, 0))
    s.type("ON", 0.0975, -0.022, 0.0045, "sticker_white_paint", mono=False, align="C", wob=0)
    s.type("OFF", 0.0985, -0.037, 0.0045, "sticker_white_paint", mono=False, align="C", wob=0)
    s.type("4000 RPM MAX", 0.030, -0.0425, 0.0048, "sticker_white_paint", mono=False, align="C", bold=0.15, wob=0)
    label(g, 0, 0, 0.158, 0.2055, 0.105, 0.018, ("CLOSE LID BEFORE START",), 0.0062, "sticker_white_paint", 0.72, 4, 0.5, nu=9)
    l = label(
        g,
        0,
        0,
        0.130,
        0.2058,
        0.075,
        0.028,
        ("squeaks at 3,", "do not worry"),
        0.0098,
        "tape_clear_paper",
        -0.75,
        5,
        0.5,
        tm="ink_blue",
        nu=8,
    )
    [
        g.lathe([(0.024, 0), (0.021, 0.026)], (0.14 * math.cos(a), 0.14 * math.sin(a), 0), "rubber", 10, cap=(1, 0))
        for a in (0.8, 2.35, 3.9, 5.5)
    ]
    cable(
        g,
        [(0.05, 0.19, 0.06), (0.07, 0.215, 0.02), (0.16, 0.23, 0.004), (0.215, 0.13, 0.004), (0.225, 0.02, 0.004)],
        0.0036,
        "rubber",
        6,
        5,
    )
    plug(g, (0.225, 0.02, 0.011), (0, -1, 0))
    q = random.Random(3)
    for i in range(9):
        a = q.uniform(-2.9, -0.25)
        z = q.choice((0.034, 0.200, 0.200, 0.18 + q.random() * 0.03))
        r = 0.2062
        blot(
            g,
            (r * math.cos(a), r * math.sin(a), z),
            (math.cos(a), math.sin(a), 0),
            q.uniform(0.004, 0.010),
            ("bare_steel", "rust_spot")[i % 2],
            8,
            i,
            0.7,
        )
    boxchips(g, (0.25, 0.055, 0.112), (0, -0.192, 0.084), 4, 0.007, 0.007, 5)
    done(g, "centrifuge", 4000, views=("front", "desk"), shots=[shot("panel", (0.10, -0.62, 0.24), (0, -0.2, 0.12))])


def terminal():
    g = new(0.35)
    g.box((0.44, 0.36, 0.05), (0, 0.05, 0.03), "cream", b=0.01)
    V = [
        (-0.21, -0.12, 0.06),
        (0.21, -0.12, 0.06),
        (0.20, 0.20, 0.06),
        (-0.20, 0.20, 0.06),
        (-0.21, -0.09, 0.40),
        (0.21, -0.09, 0.40),
        (0.16, 0.22, 0.34),
        (-0.16, 0.22, 0.34),
    ]
    g.add(V, [(4, 5, 6, 7), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (0, 1, 5, 4)], "cream")
    a = math.atan2(0.03, 0.34)
    P = lambda u, v, w: (u, -0.105 + v * 0.088 - w, 0.23 + v)  # the slanted front
    for u0, u1, v0, v1 in (
        (-0.185, 0.105, 0.125, 0.15),
        (-0.185, 0.105, -0.145, -0.12),
        (-0.185, -0.16, -0.12, 0.125),
        (0.08, 0.105, -0.12, 0.125),
    ):
        g.add(
            [
                P(u0, v0, 0.012),
                P(u1, v0, 0.012),
                P(u1, v1, 0.012),
                P(u0, v1, 0.012),
                P(u0, v0, -0.01),
                P(u1, v0, -0.01),
                P(u1, v1, -0.01),
                P(u0, v1, -0.01),
            ],
            [(0, 1, 2, 3), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)],
            "plastic_black",
        )
    n = 6
    rows = [
        [
            P(
                -0.16 + 0.24 * i / n,
                -0.12 + 0.245 * j / n,
                0.010 * (1 - (2 * i / n - 1) ** 2) * (1 - (2 * j / n - 1) ** 2) + 0.004,
            )
            for i in range(n + 1)
        ]
        for j in range(n + 1)
    ]
    g.strip(rows, "screen_glass", True)
    for k in range(3):
        knob(g, P(0.145, 0.08 - 0.05 * k, 0), "plastic_black", 0.012, 0.02)
    g.box((0.05, 0.006, 0.07), P(0.145, -0.10, 0.002), "plastic_black", rot=(-a, 0, 0))
    g.add(
        [
            (-0.22, -0.36, 0.012),
            (0.22, -0.36, 0.012),
            (0.22, -0.17, 0.012),
            (-0.22, -0.17, 0.012),
            (-0.215, -0.355, 0.03),
            (0.215, -0.355, 0.03),
            (0.215, -0.175, 0.055),
            (-0.215, -0.175, 0.055),
        ],
        [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)],
        "cream",
    )
    for r in range(5):
        for c in range(13):
            x = -0.185 + 0.0295 * c + 0.006 * (r % 3)
            (
                g.box(
                    (0.024, 0.024, 0.012),
                    (x, -0.33 + 0.031 * r, 0.040 + 0.0042 * r),
                    "plastic_grey" if (c in (0, 12) or r == 4) else "plastic_black",
                    rot=(0.13, 0, 0),
                    skip="-z",
                )
                if r
                else (
                    g.box((0.20, 0.022, 0.012), (0, -0.332, 0.038), "plastic_black", rot=(0.13, 0, 0), skip="-z")
                    if c == 6
                    else None
                )
            )
    y = -0.3605
    [
        g.box((0.0022, 0.09, 0.0022), (-0.150 + 0.0125 * k, 0.13, 0.366 - 0.0), "black_crackle", rot=(-0.19, 0, 0))
        for k in range(25)
    ]
    n1 = Vector((0, -0.96, 0.088)).normalized()
    for k, tx in enumerate(("BRIGHT", "FOCUS", "LINE")):
        t = Sheet(g, P(0.145, 0.054 - 0.05 * k, 0.0006), (1, 0, 0), (0, 0.088, 1), 0.05, 0.02)
        t.l = 0.0005
        t.type(tx, 0, 0, 0.0048, "ink", mono=False, align="C", bold=0.16, wob=0)
    t = Sheet(g, P(-0.10, 0.158, 0.0008), (1, 0, 0), (0, 0.088, 1), 0.2, 0.02)
    t.l = 0.0003
    t.type("DATA STATION 2", -0.080, -0.003, 0.0070, "ink", mono=False, bold=0.17, wob=0)
    [screw(g, P(u, v, 0.012), tuple(n1), 0.0034) for u in (-0.173, 0.093) for v in (-0.133, 0.138)]
    t = Sheet(g, P(0.146, -0.098, 0.0060), (1, 0, 0), (0, 0.088, 1), 0.05, 0.07)
    t.l = 0.0004
    t.type("ON", 0, 0.014, 0.0055, "sticker_white_paint", mono=False, align="C", wob=0)
    t.type("OFF", 0, -0.020, 0.0055, "sticker_white_paint", mono=False, align="C", wob=0)
    K = ("", "ASDFGHJKL;:", "QWERTYUIOP@", "1234567890-", "ZXCVBNM,./")
    K = {1: "ZXCVBNM,./", 2: "ASDFGHJKL;:", 3: "QWERTYUIOP@", 4: "1234567890-"}
    for r, row in K.items():
        for c, ch in enumerate(row[:11], 1):
            x = -0.185 + 0.0295 * c + 0.006 * (r % 3)
            t = Sheet(g, (x, -0.33 + 0.031 * r, 0.0463 + 0.0042 * r), (1, 0, 0), (0, 1, 0.13), 0.02, 0.02)
            t.l = 0.0004
            t.type(ch, 0, -0.0035, 0.0078, "ink" if r == 4 else "sticker_white_paint", mono=False, align="C", bold=0.15, wob=0)
    blot(g, (0.13, -0.20, 0.0525), (0, -0.13, 1), 0.016, "ink_coffee", 9, 2, 0.7, 0.0004)
    s = Sheet(g, P(0.02, 0.172, 0.0045), (1, 0, -0.06), (0, 0.088, 1), 0.11, 0.035, None, 4, 0.5)
    s.body("paper_yellow", 2, 1)
    s.hand("do not type its name", -0.050, -0.002, 0.0072, "ink_red")
    boxchips(g, (0.44, 0.36, 0.05), (0, 0.05, 0.03), 4, 0.008, 0.010, 3, "flfr")
    cable(g, [(0.10, -0.175, 0.030), (0.13, -0.15, 0.02), (0.16, -0.135, 0.028)], 0.0045, "rubber", 6, 4)
    cable(g, [(-0.12, 0.215, 0.05), (-0.12, 0.245, 0.03), (-0.08, 0.255, 0.005), (0.06, 0.258, 0.005)], 0.0045, "rubber", 6, 4)
    marker("at_sound", (0, -0.1, 0.25))
    s = G()
    s0 = s
    s = Sheet(s0, P(-0.04, 0.0025, 0.0160), (1, 0, 0), (0, 0.088, 1), 0.24, 0.24)
    s.l = 0.0006
    [
        s.type(l, -0.098, 0.088 - 0.0235 * k, 0.0086, "screen_ink_glow", mono=True, bold=0.13, wob=0)
        for k, l in enumerate(
            ("ASHMOOR SLEEP LAB", "NIGHT 30", "", "SUBJECT 7   ASLEEP", "CHAIRS      8", "CHAIRS      8", "CHAIRS      7")
        )
        if l
    ]
    s.rect(-0.098, -0.092, -0.090, -0.080, "screen_ink_glow")
    s = s0
    [
        s.quad(
            P(-0.145, 0.09 - 0.028 * k, 0.0158),
            P(-0.145 + w, 0.09 - 0.028 * k, 0.0158),
            P(-0.145 + w, 0.099 - 0.028 * k, 0.0158),
            P(-0.145, 0.099 - 0.028 * k, 0.0158),
            "screen_ink_glow",
        )
        for k, w in enumerate(())
    ]
    s.obj("text", (0, 0, 0))
    done(g, "terminal", 4000, views=("front", "desk"), shots=[shot("screen", (0.02, -0.62, 0.36), (-0.02, -0.1, 0.2))])


def tape_recorder():
    g = new(0.3)
    W = 0.46
    D = 0.20
    H = 0.42
    g.box((W, D, H), (0, 0.02, H / 2 + 0.01), "wood_dark", b=0.008, cut=0.3)
    y = -0.085
    g.box((W - 0.03, 0.012, H - 0.03), (0, y, H / 2 + 0.01), "steel_worn", b=0.004)
    g.box((W - 0.03, 0.008, 0.13), (0, y - 0.006, 0.085), "plastic_black")
    for s in (-1, 1):
        g.lathe([(0.022, -0.03), (0.022, 0)], (s * 0.105, y - 0.004, 0.30), "steel_dark", 10, "Y", cap=(1, 0))
    g.box((0.10, 0.03, 0.05), (0, y - 0.02, 0.175), "plastic_black", b=0.006)
    [
        g.lathe([(0.008, -0.035), (0.008, 0)], (x, y - 0.004, z), "steel", 8, "Y", cap=(1, 0))
        for x, z in ((-0.09, 0.185), (0.09, 0.185), (-0.18, 0.20), (0.18, 0.20))
    ]
    g.pipe(
        [
            (-0.18, y - 0.03, 0.23),
            (-0.18, y - 0.03, 0.205),
            (-0.09, y - 0.03, 0.178),
            (0, y - 0.036, 0.150),
            (0.09, y - 0.03, 0.178),
            (0.18, y - 0.03, 0.205),
            (0.18, y - 0.03, 0.23),
        ],
        0.003,
        "book_a",
        4,
    )
    for k in range(5):
        g.box(
            (0.045, 0.016, 0.028),
            (-0.11 + 0.055 * k, y - 0.016, 0.05),
            ("plastic_grey", "plastic_grey", "plastic_grey", "red_paint", "plastic_grey")[k],
            b=0.003,
        )
    for s in (-1, 1):
        gauge(g, (s * 0.165, y - 0.008, 0.095), 0.032, 222)
    for nm, s, full in (("reel_l", -1, 1), ("reel_r", 1, 0.55)):
        r = G()
        c = (s * 0.105, y - 0.028, 0.30)
        r.lathe(
            [(0.03, 0.006), (0.035 + 0.052 * full, 0.006), (0.035 + 0.052 * full, -0.006), (0.03, -0.006)], c, "book_a", 20, "Y"
        )
        for sd in (-0.008, 0.008):
            r.lathe(
                [(0.082, sd - 0.0012), (0.095, sd - 0.0012), (0.095, sd + 0.0012), (0.082, sd + 0.0012), (0.082, sd - 0.0012)],
                c,
                "steel",
                22,
                "Y",
            )
            r.lathe([(0.012, sd - 0.0012), (0.034, sd - 0.0012), (0.034, sd + 0.0012), (0.012, sd + 0.0012)], c, "steel", 14, "Y")
            for k in range(3):
                a = k * 2.094 + 0.3
                r.pipe(
                    [
                        (c[0] + 0.03 * math.cos(a), c[1] + sd, c[2] + 0.03 * math.sin(a)),
                        (c[0] + 0.086 * math.cos(a), c[1] + sd, c[2] + 0.086 * math.sin(a)),
                    ],
                    0.009,
                    "steel",
                    4,
                )
        a = card(
            r, c[0] + 0.010, c[2] + 0.052, c[1] - 0.0070, 0.036, 0.013, ("NO 7", "TAKE UP")[s > 0], None, "paper_white", seed=2
        )
        r.lathe([(0.008, -0.016), (0.0105, -0.014), (0.0105, -0.008)], c, "chrome_bright", 10, "Y", cap=(1, 0))
        r.obj(nm, c)
    p = y - 0.0105
    s = hung(g, 0, 0.085, p, 0, W - 0.03, 0.13)
    s.l = 0.0003
    for k, t in enumerate(("BACK", "STOP", "PLAY", "REC", "ON")):
        s.type(t, -0.11 + 0.055 * k, -0.058, 0.0062, "sticker_white_paint", mono=False, align="C", bold=0.16, wob=0)
    for k, a in (-1, "LEFT EAR"), (1, "RIGHT EAR"):
        s.type(a, k * 0.165, -0.054, 0.0052, "sticker_white_paint", mono=False, align="C", bold=0.15, wob=0)
    g.box((0.062, 0.004, 0.022), (-0.055, p - 0.001, 0.118), "bakelite_plastic", b=0.001)
    c = hung(g, -0.055, 0.118, p - 0.0032, 0, 0.06, 0.02)
    [
        (
            c.rect(-0.026 + 0.0135 * i, -0.008, -0.0145 + 0.0135 * i, 0.008, "dial_face", 0.0002),
            c.type(d, -0.0202 + 0.0135 * i, -0.0052, 0.0105, "ink", mono=False, align="C", bold=0.15, wob=0, l=0.0005),
        )
        for i, d in enumerate("0320")
    ]
    f = y - 0.0062
    s = hung(g, 0, 0.21, f, 0, W, H)
    s.l = 0.0004
    s.type("TWO TRACK RECORDER", 0, 0.183, 0.0078, "ink", mono=False, align="C", bold=0.16, wob=0)
    [screw(g, (a * (W / 2 - 0.028), f, b), (0, -1, 0), 0.0048) for a in (-1, 1) for b in (0.032, 0.405)]
    [screw(g, (a * 0.030, y - 0.0352, 0.175), (0, -1, 0), 0.0030) for a in (-1, 1)]
    n = card(g, 0.004, 0.200, y - 0.0355, 0.088, 0.020, "NIGHT 30", None, "tape_clear_paper", "ink_red", 0.03, True, 3)
    for a in (-1, 1):
        g.box((0.004, 0.030, 0.10), (a * (W / 2 + 0.002), 0.02, 0.30), "steel_worn", b=0.001)
        cable(
            g,
            [
                (a * (W / 2 + 0.004), 0.02, 0.345),
                (a * (W / 2 + 0.020), 0.02, 0.335),
                (a * (W / 2 + 0.022), 0.02, 0.30),
                (a * (W / 2 + 0.020), 0.02, 0.265),
                (a * (W / 2 + 0.004), 0.02, 0.255),
            ],
            0.0062,
            "leather",
            7,
            3,
        )
        [g.box((0.028, 0.030, 0.028), (a * (W / 2 - 0.012), -0.072 + b * 0.184, 0.424), "brass", b=0.004) for b in (0, 1)]
        [
            g.lathe([(0.013, 0), (0.011, 0.012)], (a * (W / 2 - 0.04), b * 0.07 + 0.02, 0), "rubber", 8, cap=(1, 0))
            for b in (-1, 1)
        ]
    chips(g, (-W / 2, -0.08, 0.425), (W / 2, -0.08, 0.425), (0, -1, 0), (0, 0, 1), 7, 0.012, 0.008, "wood_pale", 2)
    cable(
        g,
        [(0.10, 0.12, 0.06), (0.12, 0.145, 0.02), (0.08, 0.155, 0.005), (-0.02, 0.150, 0.005), (-0.10, 0.158, 0.005)],
        0.0036,
        "rubber",
        6,
        5,
    )
    plug(g, (-0.10, 0.158, 0.012), (-1, 0.05, 0))
    marker("at_sound", (0, y, 0.2))
    l = G()
    l.lathe([(0.007, -0.012), (0.007, 0)], (0.0, y - 0.012, 0.115), "lamp_red_glow", 8, "Y", cap=(1, 0))
    l.obj("lamp", (0, y - 0.012, 0.115))
    done(g, "tape_recorder", 5200, views=("front", "face"), shots=[shot("panel", (0.12, -0.62, 0.22), (0, -0.08, 0.13))])


def desk():
    g = new(0.6)
    W = 1.6
    D = 0.78
    g.box((W, D, 0.045), (0, 0, 0.735), "top_black", b=0.012, cut=0.55)
    g.box((W + 0.01, D + 0.01, 0.012), (0, 0, 0.708), "steel_worn", cut=0.8)
    for s in (-1, 1):
        g.box((0.42, D - 0.08, 0.60), (s * (W / 2 - 0.24), 0.01, 0.40), "cab_grey", b=0.01, cut=0.4)
        [drawer(g, s * (W / 2 - 0.24), -D / 2 + 0.045, 0.62 - k * 0.185, 0.38, 0.17, "cab_grey") for k in range(3)]
        [
            g.box((0.04, 0.04, 0.10), (s * (W / 2 - 0.24) + a * 0.16, 0.01 + b * 0.28, 0.05), "steel_dark")
            for a in (-1, 1)
            for b in (-1, 1)
        ]
    g.box((W - 0.9, 0.02, 0.42), (0, D / 2 - 0.10, 0.48), "cab_grey")
    g.box((W - 0.92, D - 0.14, 0.07), (0, 0, 0.67), "cab_grey")
    g.box((0.46, 0.33, 0.004), (0.02, -0.17, 0.7600), "book_d", b=0.001)
    [
        g.add(
            [
                (0.02 + a * 0.231, -0.17 + b * 0.166, 0.7625),
                (0.02 + a * 0.231 - a * 0.07, -0.17 + b * 0.166, 0.7625),
                (0.02 + a * 0.231, -0.17 + b * 0.166 - b * 0.07, 0.7625),
            ][:: (1 if a * b < 0 else -1)],
            [(0, 1, 2)],
            "leather",
        )
        for a in (-1, 1)
        for b in (-1, 1)
    ]
    s = flat(g, 0.03, -0.165, 0.7628, -0.05, curl=corner(0.21, 0.297, 1, -1, 0.07, 0.012), seed=3, old=0.35)
    s.body()
    s.head("NIGHT ROUND", 0.0115, -0.088, 0.120, "ink", 0.012, "LEFT")
    s.table(
        -0.090,
        0.105,
        (0.026, 0.082, 0.072),
        (
            ("TIME", "ROOM", "SEEN"),
            ("22:00", "sleep lab", "all asleep"),
            ("23:30", "prep lab", "lamp is off"),
            ("01:00", "night room", "8 chairs"),
            ("01:30", "night room", "8 chairs"),
            ("02:00", "night room", "7 chairs"),
            ("03:20", "", ""),
        ),
        0.0125,
        0.0056,
        hand=(0, 1, 2),
    )
    s.hand("who is sitting?", -0.02, -0.010, 0.0100, "ink_red", rot=0.06)
    s.rule(-0.09, -0.125, 0.02, -0.125, 0.0005)
    s.type("SIGNED", -0.09, -0.133, 0.0036)
    s = flat(g, -0.285, -0.03, 0.7594, 0.12, seed=4, old=0.5)
    s.body("paper_old")
    s.head("LAMP SUPPLY", 0.0100, 0, 0.122, "ink", 0.012)
    s.type(
        "RED LAMPS      12 IN STOCK\nWHITE TUBES     4 IN STOCK\nLANTERN OIL     2 CANS\n\nKEEP ONE LAMP LIT IN EACH ROOM.\nTHE DARK ROOMS DO NOT STAY EMPTY.",
        -0.088,
        0.098,
        0.0046,
        gap=2.1,
    )
    s.ring(0.03, -0.07, 0.036)
    g.lathe([(0.034, 0), (0.038, 0.09)], (-0.62, 0.18, 0.758), "enamel", 12, cap=(1, 0))
    g.lathe([(0.031, 0.07), (0.0, 0.07)], (-0.62, 0.18, 0.758), "liquid_b", 12)
    [
        g.pipe(
            [(-0.44 + 0.012 * i, 0.24, 0.80), (-0.45 + 0.02 * i, 0.25 + 0.01 * i, 0.92)],
            0.0035,
            ("stripe_yellow_paint", "red_paint", "ink")[i],
            5,
        )
        for i in range(3)
    ]
    g.lathe([(0.035, 0), (0.035, 0.10)], (-0.43, 0.245, 0.758), "plastic_black", 10, cap=(1, 0))
    for s, L in ((-1, ("REPORTS", "LAMPS", "PRIVATE")), (1, ("FORMS", "STAMPS", "KEYS"))):
        x = s * (W / 2 - 0.24)
        F = -D / 2 + 0.036
        [holder(g, x, F, 0.675 - k * 0.185, L[k], 0.085, 0.024, seed=k) for k in range(3)]
        [
            boxchips(g, (0.38, 0.018, 0.17), (x, -D / 2 + 0.045, 0.62 - k * 0.185), 4, 0.012, 0.004, k * 5 + s, "tfflfrbf")
            for k in range(3)
        ]
        g.lathe([(0.008, -0.003), (0.008, 0)], (x + 0.155, F, 0.675), "brass", 9, "Y", cap=(1, 0))
        g.box((0.0018, 0.001, 0.007), (x + 0.155, F - 0.0035, 0.675), "black_crackle")
        streaks(g, x - 0.19, x + 0.19, 0.16, F - 0.0012, 3, 0.05, 0.008, seed=4 + s)
        chips(
            g,
            (x - s * 0.21, -D / 2 + 0.05, 0.12),
            (x - s * 0.21, -D / 2 + 0.05, 0.70),
            (-s, 0, 0),
            (0, -1, 0),
            6,
            0.014,
            0.010,
            seed=s + 3,
        )
    chips(g, (-W / 2, -D / 2, 0.757), (W / 2, -D / 2, 0.757), (0, -1, 0), (0, 0, 1), 9, 0.010, 0.012, "plastic_grey", 3)
    s = flat(g, 0.42, -0.05, 0.7583)
    s.ring(0, 0, 0.040, 0.0035, "ink_coffee", k=22)
    s.ring(-0.05, 0.045, 0.040, 0.0025, "ink_coffee", a1=3.5, k=14)
    [
        blot(g, (x, y, 0.7578), (0, 0, 1), r, m, 11, k, 0.6)
        for k, (x, y, r, m) in enumerate(
            ((0.55, -0.20, 0.05, "print_mid"), (-0.45, -0.30, 0.04, "print_mid"), (0.66, 0.12, 0.03, "rust_stain"))
        )
    ]
    [
        g.box((0.16, 0.002, 0.020), (-0.68 + 0.01 * i, -0.1862 - 0.001 * i, 0.775 + 0.031 * i), "paper_old", rot=(0, 0, 0.1 * i))
        for i in (0, 2)
    ]
    [
        card(g, -0.68 + 0.01 * i, 0.775 + 0.031 * i, -0.1865 - 0.001 * i, 0.12, 0.016, t, None, None, "dial_face", 0)
        for i, t in ((1, "SLEEP AND LIGHT"), (3, "LAMP CARE"))
    ]
    for i in range(4):
        g.box(
            (0.24 - 0.01 * i, 0.17, 0.03),
            (-0.68 + 0.0, -0.10, 0.775 + 0.031 * i),
            ("book_a", "book_b", "book_c", "book_d")[i],
            rot=(0, 0, 0.1 * i),
            b=0.003,
        )
    col("col_a", (W, D, 0.76), (0, 0, 0.38))
    done(g, "desk_steel", 7000, views=("front", "face"), shots=[shot("top", (0.1, -1.05, 1.45), (-0.1, -0.05, 0.75))])


def chair():
    g = new(0.4)
    for k in range(5):
        a = k * 1.2566 + 0.3
        c, s = math.cos(a), math.sin(a)
        g.pipe([(0.03 * c, 0.03 * s, 0.11), (0.29 * c, 0.29 * s, 0.065)], 0.018, "steel_worn", 6)
        g.lathe(
            [(0.026, -0.013), (0.026, 0.013)], (0.29 * c, 0.29 * s, 0.028), "rubber", 9, "X" if abs(s) > 0.7 else "Y", cap=(1, 1)
        )
    g.lathe([(0.035, 0.08), (0.03, 0.14), (0.022, 0.15), (0.022, 0.42)], (0, 0, 0), "steel_dark", 10)
    g.box((0.22, 0.22, 0.025), (0, 0, 0.425), "steel_dark")

    def pad(cx, cy, cz, w, d, t, rx, m, sd):
        R = Euler((rx, 0, 0)).to_matrix()
        rows = []
        n = 8
        for j, (f, z) in enumerate(((0.90, 0), (1, 0.2), (1.0, 0.62), (0.94, 0.88), (0.78, 1.0), (0.4, 1.03))):
            rows.append(
                [
                    Vector((cx, cy, cz))
                    + R
                    @ Vector(
                        (
                            w
                            / 2
                            * f
                            * math.copysign(abs(math.cos(2 * math.pi * i / 24)) ** 0.45, math.cos(2 * math.pi * i / 24)),
                            d
                            / 2
                            * f
                            * math.copysign(abs(math.sin(2 * math.pi * i / 24)) ** 0.45, math.sin(2 * math.pi * i / 24)),
                            t * z + 0.004 * nz(i * 0.7 + sd, j * 2.0 + sd),
                        )
                    )
                    for i in range(24)
                ]
            )
        g.strip(rows, m, True, True)
        g.add(rows[-1], [tuple(range(24))], m, True)
        g.add(rows[0], [tuple(range(24))[::-1]], "plastic_black")

    pad(0, 0, 0.44, 0.46, 0.44, 0.07, 0, "vinyl_red_leather", 1)
    g.pipe([(0, 0.10, 0.425), (0, 0.27, 0.43), (0, 0.30, 0.50), (0, 0.27, 0.70)], 0.016, "steel_worn", 6)
    pad(0, 0.255, 0.80, 0.40, 0.30, 0.06, math.pi / 2 - 0.12 + 0, "vinyl_red_leather", 5)
    g.add(
        [(0.06, -0.10, 0.513), (0.12, -0.05, 0.514), (0.10, 0.02, 0.514), (0.05, -0.02, 0.514)], [(0, 1, 2, 3)], "mattress_fabric"
    )  # a tear shows the filling
    for k in range(5):
        a = k * 1.2566 + 0.3
        c, s = math.cos(a), math.sin(a)
        g.lathe([(0.009, 0.02), (0.011, 0.062)], (0.29 * c, 0.29 * s, 0), "steel_worn", 7, cap=(1, 1))
        [
            g.box(
                (0.038, 0.003, 0.034),
                (
                    0.29 * c - e * s * 0.0175 if abs(s) <= 0.7 else 0.29 * c + e * 0.0175,
                    0.29 * s + e * 0.0175 if abs(s) <= 0.7 else 0.29 * s,
                    0.036,
                ),
                "steel_worn",
                rot=(0, 0, 0 if abs(s) <= 0.7 else math.pi / 2),
            )
            for e in (-1, 1)
        ]
    P = [
        (
            0.232 * math.copysign(abs(math.cos(t)) ** 0.45, math.cos(t)),
            0.222 * math.copysign(abs(math.sin(t)) ** 0.45, math.sin(t)),
            0.456,
        )
        for t in [2 * math.pi * i / 28 for i in range(28)]
    ]
    g.pipe(P, 0.0042, "vinyl_red_leather", 5, closed=True)
    [
        g.lathe([(0.008, 0.5125), (0.006, 0.5165), (0, 0.5175)], (x, y, -0.0035), "vinyl_red_leather", 8)
        for x in (-0.09, 0.09)
        for y in (-0.07, 0.09)
        if (x, y) != (0.09, -0.07)
    ]
    tape(g, (-0.13, -0.12, 0.5145), (0.8, 0.6, 0), (-0.6, 0.8, 0), 0.10, 0.030, "print_mid")
    [
        g.pipe(
            [
                (0.075 + 0.012 * i, -0.055 + 0.01 * i, 0.5135),
                (0.082 + 0.011 * i, -0.048 + 0.013 * i, 0.524),
                (0.092 + 0.010 * i, -0.052 + 0.012 * i, 0.518),
            ],
            0.0010,
            "mattress_fabric",
            3,
            cap=False,
        )
        for i in range(4)
    ]
    g.pipe([(0.08, -0.02, 0.418), (0.20, -0.05, 0.410), (0.235, -0.055, 0.402)], 0.005, "steel_worn", 6)
    g.lathe([(0, -0.012), (0.010, -0.006), (0.010, 0.006), (0, 0.012)], (0.242, -0.056, 0.400), "bakelite_plastic", 8, "X")
    [screw(g, (x, 0.288, z), (0, 1, 0), 0.006, "steel_worn") for x in (-0.05, 0.05) for z in (0.76, 0.83)]
    g.box((0.14, 0.006, 0.12), (0, 0.286, 0.795), "steel_worn", b=0.002)
    chips(g, (0, 0.314, 0.45), (0, 0.314, 0.62), (0, 1, 0), (1, 0, 0), 3, 0.012, 0.004, "rust_spot", 2)
    col("col_a", (0.46, 0.50, 1.0), (0, 0.05, 0.5))
    done(g, "chair_lab", 3400, views=("front", "back"))


def stool():
    g = new(0.35)
    for k in range(4):
        a = k * math.pi / 2 + 0.785
        c, s = math.cos(a), math.sin(a)
        g.pipe([(0.10 * c, 0.10 * s, 0.60), (0.23 * c, 0.23 * s, 0.02)], 0.014, "steel_worn", 6)
        g.lathe([(0.020, 0), (0.018, 0.03)], (0.23 * c, 0.23 * s, 0), "rubber", 7, cap=(1, 0))
    for z, r in ((0.22, 0.185), (0.44, 0.137)):
        g.pipe(
            [(r * math.cos(k * math.pi / 8), r * math.sin(k * math.pi / 8), z) for k in range(16)],
            0.008,
            "steel_worn",
            5,
            closed=True,
        )
    g.lathe([(0.02, 0.45), (0.02, 0.62)], (0, 0, 0), "steel_dark", 8)
    g.lathe(
        [(0.0, 0.605), (0.165, 0.608), (0.175, 0.62), (0.175, 0.635), (0.165, 0.645), (0.10, 0.638), (0, 0.634)],
        (0, 0, 0),
        "wood",
        20,
    )
    [
        g.lathe(
            [(0.0202, 0.455 + 0.0135 * k), (0.0232, 0.459 + 0.0135 * k), (0.0202, 0.463 + 0.0135 * k)], (0, 0, 0), "steel_worn", 9
        )
        for k in range(10)
    ]
    g.lathe([(0.034, 0.425), (0.034, 0.452), (0.022, 0.456)], (0, 0, 0), "steel_worn", 10, cap=(1, 0))
    g.pipe([(0.03, 0, 0.44), (0.062, 0, 0.44)], 0.005, "steel_worn", 6)
    g.box((0.006, 0.022, 0.012), (0.064, 0, 0.44), "steel_worn", b=0.002)
    [screw(g, (0.11 * math.cos(a), 0.11 * math.sin(a), 0.6375), (0, 0, 1), 0.0055, "steel_worn") for a in (0.4, 2.5, 4.6)]
    for k in range(4):
        a = k * math.pi / 2 + 0.785
        c, s = math.cos(a), math.sin(a)
        [
            g.lathe(
                [(0.017, -0.007), (0.017, 0.007)],
                ((0.10 + 0.13 * (0.60 - z) / 0.58) * c, (0.10 + 0.13 * (0.60 - z) / 0.58) * s, z),
                "rust_spot",
                7,
            )
            for z in (0.22, 0.44)
        ]
    q = random.Random(5)
    [
        g.add(
            [
                (x, y, 0.6405),
                (x + L * math.cos(a), y + L * math.sin(a), 0.6402),
                (x + L * math.cos(a) - 0.0012, y + L * math.sin(a) + 0.0016, 0.6402),
            ],
            [(0, 1, 2)],
            "wood_pale",
        )
        for x, y, a, L in [
            (q.uniform(-0.08, 0.08), q.uniform(-0.08, 0.08), q.random() * 3.1, q.uniform(0.02, 0.06)) for _ in range(9)
        ]
    ]
    s = flat(g, -0.05, 0.04, 0.6396)
    s.ring(0, 0, 0.036, 0.003, "ink_coffee", k=18)
    aged(
        lambda p, nn, su, c: (
            lerp(c, (0.42, 0.27, 0.15), max(0, min(0.55, (math.hypot(p.x, p.y) - 0.13) * 9 * (0.5 + nz(p.x * 9, p.y * 9)))))
            if p.z > 0.606 and su not in (10,)
            else None
        )
    )
    for a, b in ((0.3, 0.9), (2.2, 2.9), (4.3, 4.8)):
        chips(
            g,
            (0.193 * math.cos(a), 0.193 * math.sin(a), 0.226),
            (0.193 * math.cos(b), 0.193 * math.sin(b), 0.226),
            (0, 0, 1),
            (math.cos((a + b) / 2), math.sin((a + b) / 2), 0),
            2,
            0.012,
            0.002,
            "bare_steel",
            int(a * 9),
        )
    col("col_a", (0.40, 0.40, 0.66), (0, 0, 0.33))
    done(g, "stool_lab", 2200, views=("front", "desk"))


def gas_bottle():
    g = new(0.4)
    g.lathe(
        [(0.105, 0), (0.115, 0.015), (0.115, 1.18), (0.108, 1.25), (0.085, 1.31), (0.045, 1.345), (0.036, 1.36), (0.036, 1.40)],
        (0, 0, 0),
        "cab_grey",
        18,
        cap=(1, 1),
    )
    g.lathe([(0.116, 1.0), (0.116, 1.17), (0.109, 1.25), (0.086, 1.31)], (0, 0, 0.0005), "red_worn_paint", 18)
    g.lathe([(0.034, 1.38), (0.034, 1.40), (0.018, 1.41), (0.018, 1.47)], (0, 0, 0), "brass", 10, cap=(0, 1))
    g.pipe([(0, 0, 1.44), (0, -0.07, 1.44)], 0.013, "brass", 7)
    g.lathe([(0.034, 1.475), (0.038, 1.485), (0.034, 1.495)], (0, 0, 0), "steel_worn", 10, cap=(1, 1))
    gauge(g, (-0.05, -0.075, 1.50), 0.03, 100)
    gauge(g, (0.045, -0.075, 1.47), 0.024, 215)
    cable(
        g,
        [
            (0, -0.10, 1.44),
            (0.02, -0.135, 1.405),
            (0.09, -0.145, 1.24),
            (0.135, -0.075, 1.0),
            (0.140, -0.02, 0.78),
            (0.125, -0.055, 0.60),
        ],
        0.0075,
        "rubber",
        7,
        4,
    )
    label(g, 0, 0, 0.80, 0.1155, 0.125, 0.060, ("ARGON",), 0.030, "paper_white", 0.0, 3, 0.7, nu=8)
    label(
        g,
        0,
        0,
        0.705,
        0.1155,
        0.125,
        0.110,
        ("PRESSED GAS", "KEEP CHAINED", "NEVER OIL THE VALVE"),
        0.0100,
        "paper_white",
        0,
        4,
        0.7,
        nu=8,
    )
    label(
        g, 0, 0, 0.985, 0.1158, 0.085, 0.055, ("TESTED", "MARCH 1986"), 0.0095, "card_green", 0.55, 5, 0.6, tm="dial_face", nu=6
    )
    s = Sheet(
        g, (0, -0.1152, 1.10), (1, 0, 0), (0, 0, 1), 0.2, 0.1, lambda u, v: -(0.1175 - math.sqrt(max(1e-8, 0.1175**2 - u * u)))
    )
    s.l = 0.0016
    s.type("ASHMOOR  44", 0, -0.005, 0.018, "sticker_white_paint", mono=False, align="C", bold=0.14, wob=0)
    [
        g.lathe([(0.1175, z), (0.1190, z + 0.004), (0.1190, z + 0.030), (0.1175, z + 0.034)], (0, 0, 0), "steel_worn", 18)
        for z in (0.45,)
    ]
    g.box((0.030, 0.012, 0.050), (0.0, -0.123, 0.467), "steel_worn", b=0.003)
    cable(
        g,
        [(0.118 * math.cos(-0.4), 0.118 * math.sin(-0.4), 0.466), (0.16, 0.0, 0.44), (0.15, 0.10, 0.46)],
        0.0045,
        "steel_worn",
        5,
        3,
    )
    [
        g.pipe([(0, 0, 1.487), (0.034 * math.cos(a), 0.034 * math.sin(a), 1.487)], 0.0045, "steel_worn", 5)
        for a in [k * 1.2566 for k in range(5)]
    ]
    [
        g.box((0.003, 0.006, 0.02), (0.036 * math.cos(a), 0.036 * math.sin(a), 1.485), "steel_worn", rot=(0, 0, a))
        for a in [k * 0.6283 for k in range(10)]
    ]
    g.lathe([(0.022, -0.012), (0.022, 0.012)], (0, -0.045, 1.44), "brass_bright", 6, "Y", cap=(1, 1))
    g.lathe([(0.016, -0.03), (0.018, -0.012), (0.018, 0.012)], (0, -0.09, 1.44), "brass", 10, "Y", cap=(1, 0))
    g.lathe([(0.0115, -0.028), (0.0125, -0.026), (0.0125, 0)], (0, -0.105, 1.44), "black_crackle", 8, "Y", cap=(1, 0))
    g.pipe([(-0.05, -0.06, 1.47), (-0.03, -0.05, 1.45), (0, -0.05, 1.44)], 0.006, "brass", 6)
    g.pipe([(0.045, -0.06, 1.445), (0.02, -0.05, 1.44)], 0.006, "brass", 6)
    g.lathe([(0.0105, -0.018), (0.0105, 0.018)], (0.125, -0.055, 0.595), "brass", 7, "Z", cap=(1, 1))
    q = random.Random(7)
    for i in range(22):
        a = q.uniform(-2.9, 0.1)
        z = q.choice((0.02, 0.03, 0.05, q.uniform(0.1, 1.1), 1.17, 1.0))
        r = 0.1168
        blot(
            g,
            (r * math.cos(a), r * math.sin(a), z),
            (math.cos(a), math.sin(a), 0),
            q.uniform(0.005, 0.013),
            ("bare_steel", "rust_spot", "rust_spot")[i % 3],
            8,
            i,
            q.uniform(0.5, 1.4),
            0.0009,
        )
    [
        drip(g, (0.1172 * math.cos(a), 0.1172 * math.sin(a), z), (math.cos(a), math.sin(a), 0), L, 0.010, "rust_stain", i, 0.0012)
        for i, (a, z, L) in enumerate(((-1.95, 1.0, 0.16), (-1.1, 0.45, 0.10), (-2.4, 0.45, 0.14), (-0.75, 1.0, 0.10)))
    ]
    col("col_a", (0.24, 0.24, 1.45), (0, 0, 0.72))
    done(g, "gas_bottle", 3400, views=("front", "face"), shots=[shot("valve", (0.25, -0.62, 1.55), (0, 0, 1.36))])


def trolley():
    g = new(0.45)
    W, D = 0.72, 0.45
    for x in (-1, 1):
        for y in (-1, 1):
            g.pipe([(x * W / 2, y * D / 2, 0.09), (x * W / 2, y * D / 2, 0.90)], 0.012, "steel", 7)
            g.lathe([(0.045, -0.012), (0.045, 0.012)], (x * W / 2, y * D / 2, 0.045), "rubber", 10, "X", cap=(1, 1))
            g.box((0.03, 0.05, 0.05), (x * W / 2, y * D / 2, 0.075), "steel_dark")
        g.pipe(
            [
                (x * W / 2, -D / 2, 0.90),
                (x * W / 2 + x * 0.05, -D / 2, 0.93),
                (x * W / 2 + x * 0.05, D / 2, 0.93),
                (x * W / 2, D / 2, 0.90),
            ],
            0.012,
            "steel",
            7,
        )
    for z in (0.24, 0.80):
        g.box((W, D, 0.014), (0, 0, z), "steel_worn", cut=0.3)
        [g.box((W, 0.008, 0.04), (0, s * D / 2, z + 0.018), "steel") for s in (-1, 1)]
        [g.box((0.008, D, 0.04), (s * W / 2, 0, z + 0.018), "steel") for s in (-1, 1)]
    g.box((0.26, 0.15, 0.05), (-0.17, 0.05, 0.832), "enamel", b=0.012)
    g.box((0.30, 0.26, 0.09), (0.14, 0.0, 0.295), "linen_fabric", b=0.03)
    bottle(g, 0.18, 0.12, 0.808, 0.035, 0.16, "amber_glass")
    bottle(g, 0.28, 0.08, 0.808, 0.028, 0.13, "clear_jar")
    g.lathe([(0.05, 0), (0.075, 0.05), (0.08, 0.052)], (0.12, -0.08, 0.808), "steel", 14, cap=(1, 0))
    g.pipe([(-0.05, -0.12, 0.814), (-0.22, -0.10, 0.814)], 0.004, "steel", 5)
    g.pipe([(-0.05, -0.15, 0.814), (-0.20, -0.17, 0.814)], 0.004, "steel", 5)
    for x in (-1, 1):
        for y in (-1, 1):
            X, Y = x * W / 2, y * D / 2
            [g.box((0.003, 0.034, 0.052), (X + e * 0.0165, Y, 0.052), "steel_worn") for e in (-1, 1)]
            g.lathe([(0.014, -0.018), (0.014, 0.018)], (X, Y, 0.045), "steel_worn", 8, "X", cap=(1, 1))
            g.lathe([(0.016, 0.098), (0.016, 0.116)], (X, Y, 0), "steel_worn", 8, cap=(1, 1))
            [g.lathe([(0.0165, z - 0.012), (0.0165, z + 0.016)], (X, Y, 0), "steel_worn", 8) for z in (0.24, 0.80)]
            (
                drip(g, (X - x * 0.004, -D / 2 - 0.0045, 0.775 if y > 0 else 0.215), (0, -1, 0), 0.05, 0.008, seed=int(x + y * 3))
                if y
                else None
            )
        cable(g, [(x * (W / 2 + 0.05), -0.14, 0.93), (x * (W / 2 + 0.05), 0.14, 0.93)], 0.0165, "rubber", 8, 1)
    Z = 0.8076
    g.box((0.22, 0.13, 0.002), (-0.17, 0.05, 0.8585), "linen_fabric", b=0.0)
    [
        g.lathe(
            [(0.017, 0), (0.018, 0.045), (0.013, 0.052), (0.013, 0.060)],
            (-0.24 + 0.045 * k, 0.06, 0.859),
            ("amber_glass", "jar_flint_glass")[k % 2],
            9,
        )
        for k in range(3)
    ]
    [g.lathe([(0.0145, 0.058), (0.0145, 0.069)], (-0.24 + 0.045 * k, 0.06, 0.859), "steel", 9, cap=(0, 1)) for k in range(3)]
    # tray with instruments: scissors, forceps, a syringe of the old kind
    g.box((0.23, 0.12, 0.003), (-0.13, -0.135, Z + 0.0015), "chrome_bright")
    [g.box((0.23, 0.003, 0.012), (-0.13, -0.135 + s * 0.060, Z + 0.006), "chrome_bright") for s in (-1, 1)]
    [g.box((0.003, 0.12, 0.012), (-0.13 + s * 0.115, -0.135, Z + 0.006), "chrome_bright") for s in (-1, 1)]
    z = Z + 0.006
    for s in (-1, 1):
        g.pipe(
            [(-0.215, -0.115 + s * 0.010, z), (-0.150, -0.112 - s * 0.004, z), (-0.075, -0.110 - s * 0.008, z)],
            0.0024,
            "steel",
            5,
        )
        c = (-0.226, -0.115 + s * 0.013, z)
        g.pipe(
            [(c[0] + 0.0115 * math.cos(t), c[1] + 0.0095 * math.sin(t), z) for t in [k * 0.785 for k in range(8)]],
            0.0020,
            "steel",
            4,
            closed=True,
        )
        g.pipe([(-0.21, -0.153, z), (-0.15, -0.153 + s * 0.006, z), (-0.09, -0.153 + s * 0.0015, z)], 0.0020, "steel", 4)
    g.lathe([(0.0075, -0.035), (0.0075, 0.030)], (-0.13, -0.180, z + 0.003), "glass", 9, "X", cap=(1, 1))
    g.pipe([(-0.165, -0.180, z + 0.003), (-0.192, -0.180, z + 0.003)], 0.002, "steel", 5)
    g.lathe([(0.009, -0.002), (0.009, 0.002)], (-0.193, -0.180, z + 0.003), "steel", 9, "X", cap=(1, 1))
    g.pipe([(-0.10, -0.180, z + 0.003), (-0.060, -0.180, z + 0.003)], 0.0007, "steel", 4)
    [
        g.box((0.302 - 0.004 * k, 0.262 - 0.004 * k, 0.004), (0.14, 0, 0.262 + 0.024 * k), "coat_fabric_dark", b=0.001)
        for k in range(1, 4)
    ]
    card(g, 0, 0.818, -D / 2 - 0.0045, 0.17, 0.022, "SLEEP LAB  2", None, "tape_clear_paper", seed=2)
    s = flat(g, 0.29, -0.11, Z + 0.0004, -0.2, 0.105, 0.148, corner(0.105, 0.148, 1, 1, 0.04, 0.012), 2, 0.4)
    s.body()
    s.type("SUBJECT 7", -0.044, 0.056, 0.0068, bold=0.15)
    s.hand("no needle tonight.\nasks for the lamp\nto stay on.", -0.044, 0.036, 0.0078)
    blot(g, (0.03, 0.14, Z), (0, 0, 1), 0.024, "ink_coffee", 11, 5, 0.7)
    col("col_a", (W + 0.1, D + 0.04, 0.95), (0, 0, 0.475))
    done(g, "trolley", 5400, views=("front",), shots=[shot("top", (0.05, -0.95, 1.35), (0, -0.02, 0.82))])


def cabinet():
    g = new(0.45)
    W, D, H = 0.47, 0.62, 1.32
    g.box((W, D, H), (0, 0, H / 2 + 0.02), "cab_green", b=0.008, cut=0.35)
    g.box((W - 0.04, D - 0.04, 0.02), (0, 0, 0.01), "plastic_black")
    for k in range(4):
        z = 0.185 + k * 0.32
        o = 0.0 if k != 2 else 0.05
        g.box((W - 0.03, 0.02 + o, 0.30), (0, -D / 2 - 0.008 - o / 2, z), "cab_green", b=0.004)
        g.box((0.11, 0.016, 0.022), (0, -D / 2 - 0.030 - o, z + 0.04), "steel_worn", b=0.004)
        g.box((0.09, 0.006, 0.045), (0, -D / 2 - 0.021 - o, z + 0.10), "steel")
        holder(g, 0, -D / 2 - 0.024 - o, z + 0.10, ("SUBJECTS 1 - 6", "SUBJECT 7", "STAFF", "LAMPS")[3 - k], 0.078, 0.028, seed=k)
        g.lathe(
            [(0.007, -0.010), (0.0085, -0.008), (0.0085, 0)],
            (0.075, -D / 2 - 0.018 - o, z + 0.04),
            "chrome_bright",
            8,
            "Y",
            cap=(1, 0),
        )
        boxchips(g, (W - 0.03, 0.02 + o, 0.30), (0, -D / 2 - 0.008 - o / 2, z), 5, 0.014, 0.004, k * 3 + 1, "tfflfrbf")
        (
            [drip(g, (x, -D / 2 - 0.0305 - o, z + 0.028), (0, -1, 0), 0.07, 0.007, seed=k + int(x * 99)) for x in (-0.05, 0.05)]
            if k in (1, 3)
            else None
        )
    g.lathe([(0.012, -0.01), (0.012, 0)], (W / 2 - 0.05, -D / 2 - 0.018, H - 0.03), "brass", 8, "Y", cap=(1, 0))
    g.box((0.33, 0.26, 0.09), (-0.02, 0.05, H + 0.065), "archive_carton", rot=(0, 0, 0.2), b=0.003, cut=0.12)
    g.box((0.34, 0.27, 0.022), (-0.02, 0.05, H + 0.103), "archive_lid_carton", rot=(0, 0, 0.2), b=0.003, cut=0.14)
    s = Sheet(
        g,
        (-0.02 + 0.2 * 0 + 0.0259, 0.05 - 0.1274 - 0.0012, H + 0.055),
        (math.cos(0.2), math.sin(0.2), 0),
        (0, 0, 1),
        0.14,
        0.045,
        None,
        3,
        0.6,
    )
    s.body("paper_white", 2, 1)
    s.hand("old films", -0.062, 0.005, 0.0130, "ink")
    s.hand("do not play", -0.062, -0.0165, 0.0130, "ink_red")
    g.box((0.24, 0.17, 0.03), (0.02, 0.02, H + 0.129), "book_b", rot=(0, 0, -0.2), b=0.003)
    g.box((0.236, 0.166, 0.022), (0.022, 0.0185, H + 0.129), "paper_old", rot=(0, 0, -0.2))
    chips(g, (-W / 2, -D / 2, H + 0.02), (W / 2, -D / 2, H + 0.02), (0, -1, 0), (0, 0, 1), 6, 0.014, 0.008, seed=9)
    [
        chips(g, (s * W / 2, -D / 2, 0.05), (s * W / 2, -D / 2, H), (0, -1, 0), (s, 0, 0), 9, 0.014, 0.008, seed=4 + s)
        for s in (-1, 1)
    ]
    col("col_a", (W, D + 0.06, H + 0.1), (0, 0, (H + 0.1) / 2))
    done(g, "cabinet_file", 3400, views=("front", "face"))


run([lab_bench, glassware, microscope, centrifuge, terminal, tape_recorder, desk, chair, stool, gas_bottle, trolley, cabinet])
