"""The Wards, third part: the day room and the small things that were left lying.
References (looked at or read only, nothing copied; no brands): wooden-cased portable televisions of about 1970 with two channel knobs and a grille on the right, ward armchairs with flat beech arms and vinyl cushions, welded walking frames with rubber feet, enamelled medicine cabinets with a glass door: general knowledge of hospital furniture 1955 to 1985."""

import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _wards import *

add_cols(
    [
        ("tv_wood", "5A3B25", "gloss"),
        ("tv_grille_ink", "2A2521", "matte"),
        ("tv_silver_ink", "A9A79E", "gloss"),
        ("snow_glow", "FFFFFF", "glow"),
        ("vinyl_sage_leather", "5F7564", "gloss"),
        ("vinyl_sage_dark_leather", "3E5044", "gloss"),
        ("table_top_plastic", "A98F6A", "gloss"),
        ("table_edge_ink", "3B332C", "gloss"),
        ("draught_red_ink", "7E2C24", "gloss"),
        ("draught_cream_ink", "CDBF9C", "gloss"),
        ("felt_fabric", "574840", "matte"),
        ("felt_in_wool", "B7A489", "matte"),
        ("felt_sole_ink", "2E2A27", "matte"),
        ("alu_steel", "A3A8A8", "metal"),
        ("pill_white_ink", "DDD9CC", "gloss"),
        ("pill_blue_ink", "5C7893", "gloss"),
        ("pill_pink_ink", "B98A86", "gloss"),
        ("cup_paper", "DAD5C6", "matte"),
        ("tray_enamel_ink", "C6C8BE", "gloss"),
        ("book_green_leather", "39493C", "matte"),
        ("book_grey_leather", "5B5E62", "matte"),
        ("book_tan_leather", "8A6B45", "matte"),
        ("frame_gold_ink", "6E5A38", "gloss"),
        ("mat_paper", "D4CAB0", "matte"),
    ]
)
fN = (0, -1, 0)


def tv_stand():
    """Television of about 1970 in a wooden case on a tube stand with castors: bulging grey tube, silver front panel with two channel knobs, cloth grille, bent aerial. `screen` is the lit picture (snow); hidden, the dead glass behind it shows."""
    g = new(0.45, dust=0.26)
    q = random.Random(4)
    SH = 0.60
    m = "steel_worn"
    for x in (-1, 1):  # stand
        g.pipe(
            fillet(
                [(x * 0.27, -0.19, 0.10), (x * 0.25, -0.17, SH - 0.02), (x * 0.25, 0.17, SH - 0.02), (x * 0.27, 0.19, 0.10)],
                0.06,
                5,
            ),
            0.0125,
            "black_crackle",
            8,
        )
        [castor(g, x * 0.27, y * 0.19, 0.105, 0.035, q.uniform(-2, 2), w=0.018) for y in (-1, 1)]
    g.box((0.56, 0.40, 0.018), (0, 0, SH), "laminate_brown_wood", b=0.003)
    g.box((0.50, 0.33, 0.016), (0, 0, 0.24), "laminate_brown_wood", b=0.003)
    [g.pipe([(-0.262, y, 0.24), (0.262, y, 0.24)], 0.008, "black_crackle", 7) for y in (-0.12, 0.12)]
    W, H, D = 0.64, 0.45, 0.36
    z0 = SH + 0.022
    zc = z0 + H / 2
    yf = -D / 2 + 0.02
    t = 0.018  # case: a sleeve of veneer
    [g.box((W, D, t), (0, 0.02, z), "tv_wood", b=0.004) for z in (z0 + t / 2, z0 + H - t / 2)]
    [g.box((t, D, H - 2 * t), (x * (W / 2 - t / 2), 0.02, zc), "tv_wood") for x in (-1, 1)]
    [g.box((0.03, 0.03, 0.012), (x * 0.25, y, z0 - 0.007), "rubber") for x in (-1, 1) for y in (-0.10, 0.14)]
    # back: a swelling of black hardboard with slots, mains lead
    B = [
        [(x * a, 0.02 + D / 2 + y, zc + z * b) for x, z in ((-0.30, -0.205), (0.30, -0.205), (0.30, 0.205), (-0.30, 0.205))]
        for y, a, b in ((-0.004, 1, 1), (0.035, 0.86, 0.84), (0.095, 0.52, 0.55))
    ]
    g.strip([r[::-1] for r in B], "card_black", False, True)
    g.add(B[-1], [(3, 2, 1, 0)], "card_black")
    [
        (
            g.quad(
                (x + 0.012, 0.02 + D / 2 + 0.0555 - 0.0, zc + 0.03 + 0.0),
                (x, 0.02 + D / 2 + 0.0555, zc + 0.03),
                (x, 0.02 + D / 2 + 0.0555, zc + 0.10),
                (x + 0.012, 0.02 + D / 2 + 0.0555, zc + 0.10),
                "ink",
            )
            if 0
            else None
        )
        for x in (-0.1, 0, 0.1)
    ]
    cable(
        g,
        [
            (-0.12, 0.02 + D / 2 + 0.06, zc - 0.13),
            (-0.15, 0.36, zc - 0.22),
            (-0.24, 0.31, 0.50),
            (-0.30, 0.24, 0.26),
            (-0.27, 0.12, 0.250),
            (-0.10, 0.06, 0.254),
            (0.08, 0.10, 0.254),
        ],
        0.0042,
        "rubber",
        6,
        4,
    )
    plug(g, (0.08, 0.10, 0.256), (1, -0.15, 0))
    # front: frame round the tube on the left, panel on the right
    fx = -0.075
    TW, TH = 0.42, 0.345
    y = yf + 0.012
    O = [(-W / 2 + t, z0 + t), (0.170, z0 + t), (0.170, z0 + H - t), (-W / 2 + t, z0 + H - t)]
    N_ = 8

    def rr(w, h, r, yy):
        return [(fx + px, yy, zc + py) for px, py, _ in rloop(w, h, r, 0, k=N_)]

    inner = rr(TW, TH, 0.055, y)
    outer = [
        (max(O[0][0], min(0.170, fx + (a - fx) * 1.6)), y, max(O[0][1], min(O[2][1], zc + (c - zc) * 1.6))) for a, _, c in inner
    ]
    g.strip([outer, inner], "bakelite_ink", False, True)
    g.strip([inner, rr(TW - 0.018, TH - 0.018, 0.050, y + 0.018)], "tv_silver_ink", False, True)
    g.strip([rr(TW + 0.010, TH + 0.010, 0.06, y - 0.0008), rr(TW, TH, 0.055, y - 0.003)], "tv_silver_ink", False, True)
    bul = lambda u, v: -0.030 * (1 - (u / (TW / 2)) ** 2 * 0.55 - (v / (TH / 2)) ** 2 * 0.45)

    def tube(mm, o, nu, nv, k=None, G_=None):
        rows = []
        hw, hh, r = TW / 2 - 0.008, TH / 2 - 0.008, 0.05
        for j in range(nv + 1):
            row = []
            for i in range(nu + 1):
                u, v = hw * (2 * i / nu - 1), hh * (2 * j / nv - 1)
                du, dv = max(0, abs(u) - hw + r), max(0, abs(v) - hh + r)
                d = math.hypot(du, dv)
                if d > r:
                    u -= math.copysign(du * (1 - r / d), u)
                    v -= math.copysign(dv * (1 - r / d), v)
                p = (fx + u, y + 0.018 + bul(u, v) - o, zc + v)
                k and tint(p, k(u, v, i, j))
                row.append(p)
            rows.append(row)
        G_.strip(rows, mm, True)

    tube("screen_glass", 0, 10, 8, None, g)

    def snow(u, v, i, j):  # a picture that did not hold: snow, a bright band that rolls, darker corners, something like a doorway
        b = 0.05 + 0.26 * q.random() ** 1.7
        b *= 1.35 if 0.05 < v < 0.085 else 1
        b *= 0.75 if j % 2 else 1.05
        b *= 1 - 0.55 * ((u / (TW / 2)) ** 4 + (v / (TH / 2)) ** 4) * 0.7
        dr = (abs(u) < 0.040) * (v < 0.085) * (v > -0.12)
        b = b * 0.45 + 0.20 * dr if dr else b
        fg = math.exp(-((u / 0.013) ** 4)) * (-0.12 < v < 0.018) + math.exp(-((u / 0.010) ** 2) - ((v - 0.030) / 0.012) ** 2)
        b *= 1 - 0.85 * min(1, fg)
        # a lit door, somebody in it
        return (b * 0.78, b * 0.90, b)

    k = G()
    tube("snow_glow", 0.0012, 34, 26, snow, k)
    part(k, "screen", (fx, y, zc))
    px = 0.243
    g.box((0.142, 0.010, H - 2 * t), (px - 0.004 + 0.002, y + 0.005, zc), "tv_silver_ink", b=0.002)
    for z, n, mk in ((zc + 0.150, 12, "VHF"), (zc + 0.055, 14, "UHF")):
        g.lathe([(0.036, -0.002), (0.036, 0)], (px, y, z), "bakelite_ink", 24, "Y", cap=(1, 0))
        g.lathe(
            [(0, -0.026), (0.016, -0.026), (0.019, -0.022), (0.022, -0.004), (0.026, -0.002)], (px, y, z), "bakelite_ink", 16, "Y"
        )
        g.box((0.0065, 0.010, 0.036), (px, y - 0.027, z), "tv_silver_ink", b=0.002, rot=(0, 0.5 if n == 12 else -0.9, 0))
        s = hung(g, px, z, y - 0.0021, 0, 0.1, 0.1)
        s.l = 0.0004
        [
            s.type(
                str(i + 2) if n == 12 else str(14 + 5 * i),
                0.031 * math.cos(math.radians(110 - 360 * i / n)),
                0.031 * math.sin(math.radians(110 - 360 * i / n)) - 0.002,
                0.0046,
                "china_dial",
                mono=False,
                align="C",
                bold=0.15,
                wob=0,
            )
            for i in range(n)
            if n == 12 or i % 2 == 0
        ]
        s = hung(g, px - 0.050, z + 0.038, y - 0.0002, 0, 0.03, 0.01)
        s.l = 0.0004
        s.type(mk, 0, 0, 0.006, "ink", mono=False, align="C", bold=0.15, wob=0)
    for i, (x, t_) in enumerate(((-0.040, "ON"), (0, "LIGHT"), (0.040, "SOUND"))):
        g.lathe([(0, -0.016), (0.008, -0.016), (0.0095, -0.013), (0.0095, 0)], (px + x, y, zc - 0.022), "bakelite_ink", 12, "Y")
        s = hung(g, px + x, zc - 0.041, y - 0.0002, 0, 0.03, 0.01)
        s.l = 0.0004
        s.type(t_, 0, -0.002, 0.0050, "ink", mono=False, align="C", bold=0.15, wob=0)
    g.box((0.118, 0.004, 0.135), (px - 0.002, y - 0.001, zc - 0.125), "tv_grille_ink")
    [g.box((0.118, 0.004, 0.0035), (px - 0.002, y - 0.004, zc - 0.186 + 0.0135 * i), "tv_silver_ink") for i in range(10)]
    # aerial, one arm bent and wrapped in foil
    g.lathe([(0.055, 0), (0.052, 0.012), (0.030, 0.030), (0, 0.034)], (0.05, 0.06, z0 + H), "bakelite_ink", 14)
    az = z0 + H + 0.026
    g.pipe([(0.035, 0.06, az), (-0.17, 0.08, az + 0.36)], 0.0024, "chrome_bright", 5, r2=0.0014)
    ball(g, (-0.171, 0.08, az + 0.363), 0.004, "chrome_bright", 6, 4)
    P = [(0.065, 0.06, az), (0.15, 0.05, az + 0.17), (0.27, 0.03, az + 0.24)]
    g.pipe(P, 0.0024, "chrome_bright", 5, r2=0.0014)
    crumple(g, 0.262, 0.032, az + 0.235, 0.020, 5, "tin_steel", 7, 5)
    c = card(
        g,
        -0.02,
        z0 + H - 0.0091,
        -D / 2 + 0.0195,
        0.11,
        0.013,
        "OFF AT NINE",
        0.0068,
        "sticker_white_paint",
        "ink_red",
        a=0.02,
        seed=3,
    )
    [
        chips(
            g,
            (x * W / 2, yf - 0.02 + 0.0, z0 + 0.02),
            (x * W / 2, yf - 0.02, z0 + H - 0.02),
            fN,
            (x, 0, 0),
            4,
            0.012,
            0.001,
            "wood_pale",
            x + 3,
        )
        for x in (-1, 1)
    ]
    g.lathe([(0.045, 0.0005), (0.041, 0.0008), (0.040, 0.0005)], (-0.18, 0.02, z0 + H), "ink_coffee", 18)  # ring of a wet cup
    # a programme paper on the lower shelf
    s = flat(g, -0.02, -0.06, 0.2485, 0.3, 0.21, 0.28, corner(0.21, 0.28, 1, -1, 0.07, 0.03), 3, 0.8)
    s.body("paper_old")
    s.type("TELEVISION", -0.09, 0.105, 0.016, "ink", mono=False, bold=0.14, wob=0)
    s.type("WEEK OF 15 NOVEMBER 1987", -0.09, 0.088, 0.0065, "ink", mono=False, bold=0.13, wob=0)
    [
        s.type(t_, -0.09, 0.066 - 0.017 * i, 0.0075, "ink", mono=False, bold=0.12, wob=0)
        for i, t_ in enumerate(
            (
                "6.00  NEWS AND WEATHER",
                "6.30  THE GARDEN HOUR",
                "7.15  FILM: LATE TRAIN",
                "9.00  LAST NEWS",
                "9.10  END OF PROGRAMMES",
            )
        )
    ]
    s.ring(-0.02, 0.024, 0.050, 0.0016, "ink_blue", 0.3, 6.4, 22)
    marker("at_light", (fx, y - 0.10, zc))
    col("col_a", (0.66, 0.46, 1.10), (0, 0.02, 0.55))
    done(
        g,
        "tv_stand",
        8500,
        views=("front", "face"),
        shots=[shot("panel", (0.35, -0.75, 0.98), (0.12, 0, 0.86)), shot("back", (-0.8, 1.0, 1.0), (0, 0.1, 0.7))],
    )


def armchair_ward():
    """Day room armchair about 1960: beech frame with flat arms, sage vinyl seat and back, split on the front edge, arms bare where hands lay."""
    g = new(0.55, dust=0.24)
    m = "beech_wood"
    v = "vinyl_sage_leather"
    W = 0.66
    q = random.Random(6)
    for x in (-1, 1):
        X = x * (W / 2 - 0.022)
        g.pipe([(X, -0.300, 0), (X, -0.285, 0.30), (X, -0.280, 0.600)], 0.0205, m, 9, r2=0.018)
        g.pipe([(X, 0.330, 0), (X, 0.262, 0.30), (X, 0.258, 0.44), (X, 0.300, 0.70), (X, 0.365, 0.965)], 0.0200, m, 9, r2=0.016)
        g.box((0.030, 0.54, 0.055), (X, -0.005, 0.335), m, b=0.004)
        g.lathe([(0.022, 0), (0.021, 0.012)], (X, -0.300, 0), "rubber", 9)
        g.lathe([(0.022, 0), (0.021, 0.012)], (X, 0.330, 0), "rubber", 9)
        # arm: flat, wide in front, bent
        P = [(-0.345, 0.606, 0.038), (-0.30, 0.622, 0.042), (-0.10, 0.628, 0.040), (0.12, 0.610, 0.034), (0.300, 0.580, 0.026)]
        R_ = [
            [
                (X + x * 0.006 + a * w, y, z + h)
                for a, h in ((-1, -0.012), (1, -0.012), (1, 0.008), (0.7, 0.012), (-0.7, 0.012), (-1, 0.008))
            ]
            for y, z, w in P
        ]
        g.strip([r[::-1] for r in R_], m, True, True) if 0 else g.strip(R_[::-1], m, True, True)
        g.add(R_[0], [(0, 1, 2, 3, 4, 5)], m)
        g.add(R_[-1], [(5, 4, 3, 2, 1, 0)], m)
    g.box((W - 0.06, 0.026, 0.055), (0, -0.268, 0.335), m, b=0.004)
    g.box((W - 0.06, 0.026, 0.055), (0, 0.240, 0.335), m, b=0.004)
    g.box((W - 0.05, 0.030, 0.040), (0, 0.362, 0.945), m, b=0.006)
    g.pipe([(-W / 2 + 0.03, 0.02, 0.14), (W / 2 - 0.03, 0.02, 0.14)], 0.012, m, 8)
    [g.pipe([(x * (W / 2 - 0.022), -0.290, 0.14), (x * (W / 2 - 0.022), 0.285, 0.14)], 0.012, m, 8) for x in (-1, 1)]

    def cushion(M, w, d, h, sag, seed, split=False):
        k = G()
        nx, ny = 14, 12
        f = lambda a: (1 - abs(a) ** 5)
        z = lambda i, j: h / 2 * (f(2 * i / nx - 1) * f(2 * j / ny - 1)) ** 0.35
        dent = lambda a, b: sag * math.exp(-((a / 0.55) ** 2) - ((b + 0.05) / 0.6) ** 2)
        xs = [w / 2 * math.sin(math.pi / 2 * (2 * i / nx - 1)) for i in range(nx + 1)]
        ys = [d / 2 * math.sin(math.pi / 2 * (2 * j / ny - 1)) for j in range(ny + 1)]
        up = (
            lambda x, y: h / 2
            + (-0.030 * max(0, (abs(x) - w / 2 + 0.05) / 0.05) ** 2 - 0.030 * max(0, (abs(y) - d / 2 + 0.05) / 0.05) ** 2)
            - dent(2 * x / w, 2 * y / d)
            + 0.003 * nz(x * 9, y * 9, seed)
        )
        k.strip([[(x, y, up(x, y)) for x in xs] for y in ys], v, True)
        lo = lambda x, y: -h / 2 + 0.012
        for s in (-1, 1):
            k.strip(
                [
                    [(s * (w / 2 + 0.010 * b), y, lo(0, 0) + (up(w / 2, y) - lo(0, 0)) * t) for y in ys][::-s]
                    for t, b in ((0, 0), (0.5, 1), (1, 0))
                ],
                v,
                True,
            )
            k.strip(
                [
                    [(x, s * (d / 2 + 0.010 * b), lo(0, 0) + (up(x, d / 2) - lo(0, 0)) * t) for x in xs][::s]
                    for t, b in ((0, 0), (0.5, 1), (1, 0))
                ],
                v,
                True,
            )
        k.add(
            [(-w / 2, -d / 2, lo(0, 0)), (w / 2, -d / 2, lo(0, 0)), (w / 2, d / 2, lo(0, 0)), (-w / 2, d / 2, lo(0, 0))],
            [(3, 2, 1, 0)],
            "vinyl_sage_dark_leather",
        )
        E = [(x, y) for x, y, _ in rloop(w - 0.004, d - 0.004, 0.02, 0, k=2)]
        k.pipe(
            [
                (x, y, up(max(-w / 2, min(w / 2, x)), max(-d / 2, min(d / 2, y))) + 0.002)
                for x, y in [tuple(p)[:2] for p in resample([(a, b, 0) for a, b in E], 40)]
            ],
            0.0045,
            "vinyl_sage_dark_leather",
            5,
            closed=True,
        )
        for a, b in ((-0.12, -0.08), (0.12, -0.08), (-0.12, 0.10), (0.12, 0.10)):
            (ball(k, (a, b, up(a, b) - 0.001), 0.009, "vinyl_sage_dark_leather", 8, 4, (1, 1, 0.5)) if not split else None)
        if split:  # the front edge has opened, foam and a strip of tape
            zz = up(0, -d / 2)
            S = [
                (-0.15, 0.0),
                (-0.10, 0.010),
                (-0.03, 0.015),
                (0.05, 0.012),
                (0.10, 0.0),
                (0.04, -0.007),
                (-0.04, -0.010),
                (-0.11, -0.006),
            ]
            k.add([(x, -d / 2 - 0.0135 + 0.004 * abs(b) * 0, b + 0.004) for x, b in S], [tuple(range(8))[::-1]], "crumb_paper")
            [
                ball(k, (x, -d / 2 - 0.010, 0.005), r_, "crumb_paper", 7, 4, (1.6, 0.6, 0.8), 0.5, i)
                for i, (x, r_) in enumerate(((-0.07, 0.009), (0.0, 0.012), (0.055, 0.008)))
            ]
            k.box((0.075, 0.0012, 0.040), (0.145, -d / 2 - 0.0115, 0.004), "black_crackle", rot=(0, 0.15, 0))
            k.box((0.06, 0.0012, 0.040), (0.12, -d / 2 - 0.0125, 0.006), "black_crackle", rot=(0, -0.2, 0))
        put(g, k, M)

    cushion(Matrix.Translation((0, -0.020, 0.415)) @ Matrix.Rotation(-0.07, 4, "X"), W - 0.085, 0.55, 0.115, 0.030, 1, True)
    cushion(
        (
            Matrix.Translation((0, 0.262, 0.700)) @ Matrix.Rotation(1.80, 4, "X") @ Matrix.Rotation(math.pi, 4, "Z")
            if 0
            else Matrix.Translation((0, 0.262, 0.700)) @ Matrix.Rotation(math.pi / 2 - 0.21, 4, "X")
        ),
        W - 0.085,
        0.50,
        0.095,
        0.014,
        2,
    )
    aged(
        lambda p, nn, s, c: (
            lerp(
                c,
                (c[0] * 1.45, c[1] * 1.35, c[2] * 1.15),
                max(0, min(0.75, 1.1 * math.exp(-(((p.y + 0.24) / 0.12) ** 2)) * (nn.z > 0.3))),
            )
            if s == 5 and 0.59 < p.z < 0.66
            else (
                lerp(
                    c,
                    (c[0] * 0.55, c[1] * 0.50, c[2] * 0.42),
                    max(
                        0,
                        min(
                            0.6,
                            0.75 * (nz(p.x * 6, p.y * 6, p.z * 6) - 0.05)
                            + 0.45 * math.exp(-((p.x / 0.13) ** 2) - ((p.z - 0.86) / 0.08) ** 2),
                        ),
                    ),
                )
                if s == 13
                else None
            )
        )
    )
    card(g, 0, 0.945, 0.3465, 0.12, 0.022, "WARD 2", 0.012, "sticker_white_paint", "ink", seed=2)
    col("col_a", (W + 0.04, 0.74, 0.62), (0, 0, 0.31))
    col("col_b", (W, 0.16, 0.97), (0, 0.30, 0.485))
    done(g, "armchair_ward", 6000, views=("front", "back"), shots=[shot("seat", (0.55, -1.0, 1.05), (0, 0, 0.5))])


def table_games():
    """Square day room table 0.90 with a draughts game that stopped in the middle, the taken men, a tin with more games, a score sheet."""
    g = new(0.4, dust=0.26)
    W, Z = 0.90, 0.735
    q = random.Random(9)
    O = rloop(W, W, 0.05, Z, k=4)
    g.add(O, [tuple(range(len(O)))], "table_top_plastic")
    g.strip(
        [
            [(x, y, Z - 0.030) for x, y, _ in O],
            [(x * 1.003, y * 1.003, Z - 0.028) for x, y, _ in O],
            [(x * 1.003, y * 1.003, Z - 0.002) for x, y, _ in O],
            [(x, y, Z) for x, y, _ in O],
        ],
        "table_edge_ink",
        False,
        True,
    )
    g.add([(x, y, Z - 0.030) for x, y, _ in O], [tuple(range(len(O)))[::-1]], "wood_dark")
    for x in (-1, 1):
        for y in (-1, 1):
            g.pipe([(x * 0.37, y * 0.37, Z - 0.03), (x * 0.41, y * 0.41, 0.03)], 0.0145, "steel_worn", 9, r2=0.0125)
            g.lathe([(0.017, 0), (0.019, 0.004), (0.016, 0.034)], (x * 0.411, y * 0.411, 0), "rubber", 9, cap=(1, 1))
            g.box((0.07, 0.07, 0.004), (x * 0.37, y * 0.37, Z - 0.032), "steel_worn")
        g.box((0.02, 0.70, 0.04), (x * 0.37, 0, Z - 0.05), "table_edge_ink")
        g.box((0.70, 0.02, 0.04), (0, x * 0.37, Z - 0.05), "table_edge_ink")
    # board: 8 x 8, men on the dark squares, red moves down
    sq = 0.042
    a = 0.10
    k = G()
    B = 8 * sq
    k.box((B + 0.036, B + 0.036, 0.012), (0, 0, 0.006), "walnut_wood", b=0.002)
    s = flat(k, 0, 0, 0.0122, 0, B, B)
    [
        s.rect(
            -B / 2 + i * sq,
            -B / 2 + j * sq,
            -B / 2 + (i + 1) * sq,
            -B / 2 + (j + 1) * sq,
            "oak_dark_wood" if (i + j) % 2 == 0 else "pine_wood",
            0.0002,
        )
        for i in range(8)
        for j in range(8)
    ]
    k.box((0.0014, B + 0.036, 0.0006), (0, 0, 0.0124), "black_crackle")

    def man(kk, x, y, z, mm, king=False, rot=0.0):
        for lv in range(2 if king else 1):
            zz = z + 0.0085 * lv
            kk.lathe(
                [
                    (0.0150, 0),
                    (0.0162, 0.001),
                    (0.0162, 0.0068),
                    (0.0150, 0.0080),
                    (0.0118, 0.0080),
                    (0.0112, 0.0068),
                    (0.0066, 0.0068),
                    (0.0060, 0.0080),
                    (0, 0.0080),
                ],
                (x + 0.0008 * lv, y, zz),
                mm,
                14,
            )

    pos = lambda c: (-B / 2 + ("abcdefgh".index(c[0]) + 0.5) * sq, -B / 2 + (int(c[1]) - 0.5) * sq)
    for c in "a1 c1 g1 b2 d2 h2 e3 c5".split():
        x, y = pos(c)
        man(k, x + q.uniform(-0.003, 0.003), y + q.uniform(-0.003, 0.003), 0.0126, "draught_cream_ink", c == "g1")
    for c in "b8 f8 h8 a7 e7 g7 d6 h6 g5".split():
        x, y = pos(c)
        man(k, x + q.uniform(-0.003, 0.003), y + q.uniform(-0.003, 0.003), 0.0126, "draught_red_ink")
    put(g, k, turned((-0.05, 0.02, Z), a))
    z = Z + 0.0004
    for i, (x, y, mm) in enumerate(
        (
            (0.24, -0.20, "draught_red_ink"),
            (0.285, -0.215, "draught_red_ink"),
            (0.262, -0.250, "draught_red_ink"),
            (-0.33, 0.22, "draught_cream_ink"),
            (-0.335, 0.262, "draught_cream_ink"),
            (-0.29, 0.30, "draught_cream_ink"),
        )
    ):
        man(g, x, y, z, mm)
    man(g, -0.332, 0.24, z + 0.0084, "draught_cream_ink")
    # tin of dominoes, some out of it
    k = G()
    k.box((0.17, 0.095, 0.052), (0, 0, 0.026), "tin_steel", b=0.004, skip="+z")
    k.box((0.160, 0.085, 0.002), (0, 0, 0.030), "steel_dark")
    s = Sheet(k, (0, -0.0480, 0.026), (1, 0, 0), (0, 0, 1), 0.16, 0.045)
    s.l = 0.0006
    s.rect(-0.078, -0.020, 0.078, 0.020, "card_green")
    s.l = 0.0010
    s.type("DOMINOES", 0, -0.006, 0.0145, "paper_old", mono=False, align="C", bold=0.15, wob=0)

    def dom(kk, M, a_, b_):
        d = G()
        d.box((0.024, 0.048, 0.008), (0, 0, 0.004), "black_crackle", b=0.0012)
        t = flat(d, 0, 0, 0.0081, 0, 0.024, 0.048)
        t.l = 0.0002
        t.rule(-0.009, 0, 0.009, 0, 0.0008, "china_dial")
        P = {
            0: (),
            1: ((0, 0),),
            2: ((-1, 1), (1, -1)),
            3: ((-1, 1), (0, 0), (1, -1)),
            4: ((-1, 1), (1, 1), (-1, -1), (1, -1)),
            5: ((-1, 1), (1, 1), (0, 0), (-1, -1), (1, -1)),
            6: ((-1, 1), (1, 1), (-1, 0), (1, 0), (-1, -1), (1, -1)),
        }
        for n_, o in ((a_, 0.012), (b_, -0.012)):
            [
                t.fill(
                    [
                        (u * 0.0062 + 0.0017 * math.cos(h * 1.0472), o + w * 0.0062 + 0.0017 * math.sin(h * 1.0472))
                        for h in range(6)
                    ],
                    "china_dial",
                    0.0003,
                )
                for u, w in P[n_]
            ]
        put(kk, d, M)

    [
        dom(
            k,
            turned((-0.055 + 0.028 * i, 0.012 * (i % 2), 0.031 + 0.0085 * (i % 2)), q.uniform(-0.3, 0.3)),
            q.randrange(7),
            q.randrange(7),
        )
        for i in range(5)
    ]
    put(g, k, turned((0.29, 0.24, z), -0.25))
    [
        dom(g, turned((x, y, z), a_), n_, m_)
        for x, y, a_, n_, m_ in ((0.16, 0.33, 0.7, 6, 3), (0.20, 0.375, -0.3, 3, 1), (0.34, 0.10, 1.2, 5, 5))
    ]
    # score sheet, pencil stub, an ash tray, a cup
    s = flat(g, 0.33, -0.05, z, -0.35, 0.105, 0.15, corner(0.105, 0.15, 1, 1, 0.04, 0.012), 4, 0.7)
    s.body("paper_white", 4, 5)
    s.hand("Carl  Sam", -0.046, 0.056, 0.0098, "ink_blue")
    s.rule(-0.046, 0.049, 0.046, 0.049, 0.0006, "ink_blue")
    s.rule(0.000, 0.066, 0.000, -0.050, 0.0005, "ink_blue")
    for u, n_ in ((-0.044, 17), (0.006, 4)):
        for i in range(n_):
            r_ = i // 5
            x = u + 0.0065 * (i % 5) + 0
            y = 0.036 - 0.018 * r_
            (
                s.ink([(x, y), (x + 0.001, y + 0.012)], 0.0009, "ink_blue")
                if i % 5 < 4
                else s.ink([(x - 0.0285, y + 0.002), (x - 0.003, y + 0.010)], 0.0009, "ink_blue")
            )
    k = G()
    k.pipe([(0, -0.030, 0.0036), (0, 0.028, 0.0036)], 0.0034, "wax_green_ink", 6)
    k.lathe([(0.0033, -0.030), (0.0006, -0.041)][::-1], (0, 0, 0.0036), "pine_wood", 6, "Y")
    put(g, k, turned((0.40, 0.0, z), 0.5))
    g.lathe(
        [(0.040, 0), (0.046, 0.004), (0.050, 0.026), (0.046, 0.026), (0.040, 0.008), (0, 0.007)],
        (-0.34, -0.20, z),
        "amber_glass",
        16,
        cap=(1, 0),
    )
    [
        g.pipe(
            [
                (-0.34 + 0.03 * math.cos(t), -0.20 + 0.03 * math.sin(t), z + 0.012),
                (-0.34 + 0.055 * math.cos(t), -0.20 + 0.055 * math.sin(t), z + 0.030),
            ],
            0.0036,
            "butt_paper",
            6,
        )
        for t in (0.6, 2.4)
    ]
    g.lathe([(0.030, 0.010), (0, 0.013)], (-0.34, -0.20, z), "ash_ink", 10)
    cup(g, 0.12, -0.34, z, 0.036, 0.066, a=0.6, m="china_dial", rim="china_blue_ink", tea="water_plain_ink", saucer=False)
    [
        g.lathe([(r, 0.0003), (r - 0.0035, 0.0004)], (x, y, Z), "ink_coffee_thin", 20)
        for x, y, r in ((0.02, -0.36, 0.036), (-0.22, 0.36, 0.034))
    ]
    [
        g.quad(
            (x, -W / 2 - 0.0022, Z - 0.026),
            (x + 0.05, -W / 2 - 0.0022, Z - 0.026),
            (x + 0.05, -W / 2 - 0.0022, Z - 0.004),
            (x + 0.01, -W / 2 - 0.0022, Z - 0.004),
            "crumb_paper",
        )
        for x in (0.26,)
    ]
    col("col_a", (W, W, Z + 0.02), (0, 0, (Z + 0.02) / 2))
    done(g, "table_games", 8500, views=("front", "face"), shots=[shot("top", (0.15, -0.85, 1.45), (0, -0.02, 0.74))])


def medicine_cabinet():
    """Enamelled steel wall cabinet 0.50 x 0.62 with a glass door that stands open a little; bottles left inside. Back at y 0, origin in the middle."""
    g = new(0.35, dust=0.20, low=0)
    W, H, D = 0.50, 0.62, 0.17
    m = "enamel"
    g.box((W, 0.004, H), (0, -0.003, 0), m)
    [g.box((W, D, 0.012), (0, -D / 2, z * (H / 2 - 0.006)), m, b=0.002) for z in (-1, 1)]
    [g.box((0.012, D, H - 0.024), (x * (W / 2 - 0.006), -D / 2, 0), m) for x in (-1, 1)]
    [
        g.box((x_, 0.004, h_), (a, -D + 0.002, b), m)
        for x_, h_, a, b in (
            (0.022, H - 0.02, -W / 2 + 0.017, 0),
            (0.022, H - 0.02, W / 2 - 0.017, 0),
            (W - 0.03, 0.022, 0, H / 2 - 0.017),
            (W - 0.03, 0.022, 0, -H / 2 + 0.017),
        )
    ]
    S = (-H / 2 + 0.014, -0.105, 0.095)
    [g.box((W - 0.03, D - 0.03, 0.005), (0, -D / 2 + 0.005, z), "glass") for z in S[1:]]
    [g.box((W - 0.03, 0.004, 0.010), (0, -D + 0.022, z), m) for z in S[1:]]
    q = random.Random(5)
    B = [
        (
            S[0],
            (-0.18, "amber_glass", 0.026, 0.12, ("IODINE",)),
            (-0.105, "green_glass", 0.028, 0.14, ("POISON",)),
            (-0.01, "jar_flint_glass", 0.036, 0.115, ("SALTS",)),
            (0.095, "amber_glass", 0.025, 0.11, ("ETHER",)),
            (0.175, "amber_glass", 0.022, 0.085, ("DROPS",)),
        ),
        (
            S[1],
            (-0.17, "jar_flint_glass", 0.032, 0.105, ("SWABS",)),
            (-0.07, "amber_glass", 0.022, 0.10, ("SYRUP",)),
            (0.12, "amber_glass", 0.027, 0.13, ("SLEEPING", "DRAUGHT")),
        ),
        (S[2], (-0.12, "amber_glass", 0.020, 0.08, ("BROMIDE",)), (0.03, "jar_flint_glass", 0.030, 0.10, ("LINT",))),
    ]
    for z, *L in B:
        [
            jar(
                g,
                x,
                -0.085 + q.uniform(-0.015, 0.012),
                z + 0.0025 if z != S[0] else z,
                r,
                h,
                mm,
                t_,
                q.uniform(-0.3, 0.3),
                seed=i + int(z * 9),
            )
            for i, (x, mm, r, h, t_) in enumerate(L)
        ]
    k = G()
    k.lathe([(0.019, -0.045), (0.019, 0.045)], (0, 0, 0), "amber_glass", 10, "X", cap=(1, 1))
    k.lathe([(0.011, 0.045), (0.011, 0.055)], (0, 0, 0), "plastic_black", 8, "X", cap=(1, 1))
    put(g, k, turned((0.17, -0.09, S[2] + 0.0215), 0.4))
    [
        g.lathe(
            [(0, 0.0), (0.0045, 0.0008), (0.0045, 0.0022), (0, 0.003)],
            (0.09 + 0.013 * i, -0.07 - 0.013 * (i * 7 % 4), S[2] + 0.0026),
            ("pill_white_ink", "pill_blue_ink")[i % 2],
            8,
        )
        for i in range(6)
    ]
    for i in range(3):
        r_ = 0.019
        g.lathe(
            [(r_, -0.030), (r_, 0.030)],
            (0.02 + 0.042 * i - 0.05 * (i == 2) + 0.0, -0.085 + 0.004 * i, S[1] + 0.0225 + (0.033 if i == 2 else 0)),
            "gauze_fabric" if 0 else "cloth_white_fabric",
            12,
            "Y",
            cap=(1, 1),
        )
    # door, open 38 degrees, hinged on the left
    l = G()
    dw, dh = W - 0.004, H - 0.004
    [l.box((0.045, 0.014, dh), (x, 0, 0), m, b=0.003) for x in (0.0225, dw - 0.0225)]
    [l.box((dw - 0.09, 0.014, 0.045), (dw / 2, 0, z * (dh / 2 - 0.0225)), m, b=0.003) for z in (-1, 1)]
    l.box((dw - 0.088, 0.003, dh - 0.088), (dw / 2, 0.001, 0), "glass")
    s = hung(l, dw / 2, 0.17, -0.0014, 0, 0.36, 0.1)
    s.l = 0.0006
    s.type("MEDICINES", 0, 0, 0.032, "exit_green_paint", mono=False, align="C", bold=0.15, wob=0)
    s.type("NURSE ONLY", 0, -0.030, 0.013, "exit_green_paint", mono=False, align="C", bold=0.15, wob=0)
    l.lathe(
        [(0.007, -0.022), (0.012, -0.020), (0.012, -0.016), (0.006, -0.010), (0.006, 0)],
        (dw - 0.022, -0.007, -0.02),
        "chrome_bright",
        11,
        "Y",
        cap=(1, 0),
    )
    l.lathe([(0.006, -0.001), (0.006, 0)], (dw - 0.022, -0.007, -0.06), "chrome_bright", 9, "Y", cap=(1, 0))
    l.box((0.0018, 0.001, 0.007), (dw - 0.022, -0.0084, -0.06), "black_crackle")
    chips(l, (dw, -0.007, -dh / 2), (dw, -0.007, dh / 2), fN, (1, 0, 0), 7, 0.008, 0.003, "rust_spot", 3)
    chips(l, (0, -0.007, -dh / 2), (dw, -0.007, -dh / 2), fN, (0, 0, -1), 6, 0.008, 0.003, "rust_spot", 4)
    [
        (
            l.ink
            if 0
            else l.quad(
                (x0, -0.0012, z0), (x1, -0.0012, z1), (x1 + 0.0018, -0.0012, z1), (x0 + 0.0018, -0.0012, z0), "print_white"
            )
        )
        for x0, z0, x1, z1 in (
            (0.08, -0.25, 0.14, -0.12),
            (0.14, -0.12, 0.11, -0.02),
            (0.14, -0.12, 0.26, -0.09),
            (0.26, -0.09, 0.31, -0.255),
        )
    ]
    c = Sheet(l, (0.23, 0.0035, -0.02), (-1, 0, 0), (0, 0, 1), 0.13, 0.17, None, 4, 0.6)
    c.l = 0.0
    c.body("paper_old")
    c.l = 0.0005
    c.type("TAKEN OUT", -0.056, 0.066, 0.0075, "ink", mono=False, bold=0.14)
    [
        c.hand(t_, -0.056, 0.046 - 0.0155 * i, 0.0078, "ink_blue")
        for i, t_ in enumerate(("16 Nov  4  L.P.", "17 Nov  9  L.P.", "18 Nov  12 L.P.", "19 Nov  all of it"))
    ]
    put(g, l, Matrix.Translation((-W / 2 + 0.002, -D - 0.008, 0)) @ Matrix.Rotation(-math.radians(38), 4, "Z"))
    [
        g.lathe([(0.005, z - 0.025), (0.005, z + 0.025)], (-W / 2 + 0.001, -D - 0.004, 0), "steel_worn", 8, cap=(1, 1))
        for z in (-0.2, 0.2)
    ]
    streaks(g, -0.2, 0.2, -H / 2 + 0.02, -D - 0.0004, 3, 0.02, 0.006, "rust_spot", 2)
    done(
        g,
        "medicine_cabinet",
        7000,
        wall=True,
        views=("front", "face"),
        shots=[shot("in", (0.30, -0.75, 0.10), (0.02, -0.05, -0.02))],
    )


def slippers():
    """A pair of brown felt slippers, trodden down at the heel, one turned away as if somebody had stepped out of them asleep."""
    g = new(0.25, dust=0.22, low=0.02)

    def one(M, s, seed):
        k = G()
        L = 0.268
        W = lambda t: (0.030 + 0.018 * math.sin(min(1, t * 1.15) * math.pi * 0.92 + 0.35) ** 1.0) * (1 if t < 0.97 else 0.7)
        n = 17  # t 0 heel (+y) .. 1 toe (-y)

        def loop(z, o, zf=None):
            out = []
            for j in range(26):
                a = 2 * math.pi * j / 26
                y = -math.cos(a)
                x = math.sin(a)
                t = (1 + y * -1) / 2 if 0 else (1 - math.cos(a)) / 2
                w = (0.0345 + 0.0125 * math.sin(math.pi * min(1, t * 1.02) ** 1.5)) * (abs(x) ** 0.48) * (1 if x > 0 else -1)
                out.append(
                    (
                        w * (1 + o) + 0.006 * s * math.sin(math.pi * t),
                        L * (0.5 - t) * (1 + o * 0.35),
                        z if zf is None else zf(t, abs(x)),
                    )
                )
            return out

        r0, r1 = loop(0, 0), loop(0.010, 0.03)
        k.strip([r0, r1], "felt_sole_ink", False, True)
        k.add(r0, [tuple(range(26))[::-1]], "felt_sole_ink")
        k.add(loop(0.011, -0.10), [tuple(range(26))], "felt_in_wool")
        # upper: over the toes a vault, round the heel a low trodden edge
        he = lambda t, x: (0.024 + 0.010 * math.sin(t * 9 + seed) if t < 0.18 else 0.046 + 0.014 * min(1, (t - 0.18) / 0.3))
        T = [0.36, 0.42, 0.52, 0.64, 0.76, 0.86, 0.94, 0.980, 0.997]
        rows = []
        for t in T:
            w = (
                (0.0345 + 0.0125 * math.sin(math.pi * min(1, t * 1.02) ** 1.5))
                * (2 * math.sqrt(max(1e-4, t * (1 - t)))) ** 0.48
                * 1.0
            )
            h = (
                0.060 if t < 0.6 else 0.060 - 0.030 * ((t - 0.6) / 0.4) ** 1.6 if t < 0.95 else 0.027 if t < 0.99 else 0.0125
            ) + 0.0025 * math.sin(t * 40)
            rows.append(
                [
                    (
                        -w * math.cos(b) * 1.02 + 0.006 * s * math.sin(math.pi * t),
                        L * (0.5 - t),
                        0.009 + (h - 0.009) * math.sin(b) ** 0.75,
                    )
                    for b in [math.pi * i / 12 for i in range(13)]
                ]
            )
        k.strip([r for r in rows[::-1]], "felt_fabric", True)
        k.strip([[(x * 0.93, y, max(0.0095, z * 0.955 - 0.001)) for x, y, z in r] for r in rows[:4]], "felt_in_wool", True)
        k.pipe(rows[0], 0.0034, "cloth_red_fabric", 5)
        A = [j for j in range(27) if 1]
        edge = loop(0, 0.03)
        wall = []  # heel part from one side round the back to the other
        idx = [j % 26 for j in range(-6, 7)]
        e0 = [edge[j] for j in idx]
        tt = [(1 - math.cos(2 * math.pi * j / 26)) / 2 for j in range(-6, 7)]
        hh = [min(0.054, 0.020 + 0.10 * max(0, t - 0.10) ** 1.1 + 0.004 * math.sin(j * 1.7 + seed)) for j, t in enumerate(tt)]
        o0 = [(x, y, 0.009) for x, y, _ in e0]
        o1 = [(x * 1.0, y * 1.0 + (0.006 if t < 0.1 else 0), h * 0.6) for (x, y, _), h, t in zip(e0, hh, tt)]
        o2 = [(x * 0.95, y - (0.012 if t < 0.1 else 0), h) for (x, y, _), h, t in zip(e0, hh, tt)]
        k.strip([o0, o1, o2], "felt_fabric", True)
        k.strip([[(x * 0.93, y * 0.985, z) for x, y, z in r][::-1] for r in (o0, o1, o2)], "felt_in_wool", True)
        k.pipe(o2, 0.0030, "cloth_red_fabric", 5)
        [
            ball(
                k, (0.006 * s + a * 0.008, -0.012 - 0.010 * (abs(a)), 0.0625), 0.0062, "felt_in_wool", 7, 4, (1.1, 1, 0.6), 0.3, i
            )
            for i, a in enumerate((-1, 0, 1))
        ]
        put(g, k, M)

    one(turned((-0.062, 0.0, 0), 0.06), 1, 1)
    one(turned((0.075, -0.035, 0), -0.42), -1, 2)
    aged(
        lambda p, nn, s, c: (
            lerp(c, (c[0] * 1.25, c[1] * 1.22, c[2] * 1.15), max(0, min(0.55, 0.9 * (nz(p.x * 30, p.y * 30) - 0.1))))
            if s == 11
            else None
        )
    )
    done(g, "slippers", 2200, views=("front", "top"), shots=[shot("near", (0.18, -0.42, 0.30), (0, 0, 0.02))])


def walking_frame():
    """Welded walking frame of light metal, 0.84 high: grips worn, four rubber feet, a name on a strip of plaster, a cloth bag tied to the front."""
    g = new(0.3, dust=0.14)
    m = "alu_steel"
    W, H = 0.56, 0.84
    q = random.Random(3)
    SX = {}
    for x in (-1, 1):  # each side is one bent tube: front leg, hand rail, back leg
        g.pipe(
            fillet(
                [
                    (x * (W / 2 - 0.0), -0.235, 0.02),
                    (x * (W / 2 - 0.035), -0.150, H),
                    (x * (W / 2 - 0.035), 0.150, H),
                    (x * (W / 2), 0.235, 0.02),
                ],
                0.075,
                6,
            ),
            0.0125,
            m,
            9,
        )
        g.pipe([(x * (W / 2 - 0.035), -0.085, H), (x * (W / 2 - 0.035), 0.095, H)], 0.0175, "bakelite_ink", 10)
        [
            g.lathe([(0.0195, y), (0.0195, y + 0.003)], (x * (W / 2 - 0.035), 0, H), "bakelite_ink", 10, "Y", cap=(1, 1))
            for y in (-0.085, -0.045, -0.005, 0.035, 0.075, 0.095)
        ]
        g.pipe([(x * (W / 2 - 0.016), -0.198, 0.40), (x * (W / 2 - 0.016), 0.198, 0.40)], 0.0095, m, 8)
        for y in (-1, 1):
            X, Y = x * (W / 2), y * 0.236
            g.lathe([(0.0245, 0), (0.0250, 0.006), (0.0170, 0.022), (0.0160, 0.055)], (X, Y, 0), "rubber", 11, cap=(1, 1))
            [
                g.lathe(
                    [(0.0045, -0.0145), (0.0045, 0.0145)],
                    (x * (W / 2 - 0.0052 * (z / 0.13)), y * (0.236 - 0.014 * (z / 0.13)), z + 0.01),
                    "steel",
                    7,
                    "X",
                    cap=(1, 1),
                )
                for z in (0.13,)
            ]
    for z in (0.40, 0.70):
        Y = -0.236 + 0.0858 * (z / 0.82)
        X = W / 2 - 0.035 * (z / 0.82)
        g.pipe([(-X, Y, z), (X, Y, z)], 0.0105, m, 8)
        [g.lathe([(0.0165, -0.010), (0.0145, 0.012)], (x * X, Y, z), m, 9, "X") for x in (-1, 1)]
    # plaster with the name round the front bar
    zb = 0.70
    yb = -0.236 + 0.0858 * (zb / 0.82)
    s = Sheet(
        g,
        (0.10, yb - 0.0112, zb),
        (1, 0, 0),
        (0, 0, 1),
        0.095,
        0.018,
        lambda u, v: -(0.0112 - math.sqrt(max(1e-9, 0.0112**2 - min(v * v, 0.0112**2 * 0.98)))),
        3,
        0.8,
    )
    s.body("paper_old", 3, 4)
    s.l = 0.0008
    s.hand("E. Moss", -0.040, -0.0045, 0.0100, "ink_blue", bold=0.12)
    g.lathe([(0.0110, 0.052), (0.0110, 0.148)], (0, yb, zb), "paper_old", 10, "X")
    # bag of flowered cloth on the front bar with knitting needles in it
    rows = []
    for i, (z, w, d) in enumerate(
        (
            (0.69, 0.118, 0.016),
            (0.655, 0.120, 0.026),
            (0.58, 0.130, 0.042),
            (0.50, 0.138, 0.050),
            (0.455, 0.125, 0.040),
            (0.440, 0.090, 0.012),
        )
    ):
        rows.append(
            [
                (
                    -0.085 + w * math.cos(a) * (1 + 0.04 * math.sin(a * 7 + i)),
                    yb - 0.016 - d * 0.6 - d * math.sin(a) * (1 + 0.10 * math.sin(a * 5 + i)) * -1 * -1,
                    z,
                )
                for a in [2 * math.pi * j / 22 for j in range(22)]
            ]
        )
    g.strip(rows[::-1], "quilt_b_fabric", True, True)
    g.add(rows[-1], [tuple(range(22))[::-1]], "quilt_b_fabric")
    g.add([(x, y, z - 0.012) for x, y, z in rows[0]], [tuple(range(22))], "black_crackle")
    g.pipe([V3(p) for p in rows[0]], 0.0042, "quilt_a_fabric", 5, closed=True)
    for x in (-0.175, 0.005):
        g.pipe(
            [
                (x + a_, yb + b_, z)
                for a_, b_, z in (
                    (0, -0.018, 0.690),
                    (0, -0.013, 0.708),
                    (0, 0.004, 0.7135),
                    (0, 0.013, 0.700),
                    (0, 0.004, 0.687),
                    (0, -0.012, 0.690),
                )
            ],
            0.0032,
            "quilt_a_fabric",
            5,
        )
        [
            g.pipe(
                [(x, yb - 0.018, 0.695), (x + 0.020 * s_, yb - 0.026, 0.668), (x + 0.026 * s_, yb - 0.024, 0.640)],
                0.0030,
                "quilt_a_fabric",
                4,
            )
            for s_ in (-1, 1)
        ]
    [
        (
            g.pipe([(-0.10 + 0.03 * i, yb - 0.030, 0.60), (-0.06 + 0.05 * i, yb - 0.032, 0.80)], 0.0022, "silver_steel", 5),
            ball(g, (-0.06 + 0.05 * i, yb - 0.032, 0.802), 0.0055, "cloth_red_fabric", 7, 4),
        )
        for i in (0, 1)
    ]
    ball(g, (-0.13, yb - 0.026, 0.685), 0.030, "cloth_red_fabric", 10, 6, (1.1, 0.8, 1), 0.10)
    done(g, "walking_frame", 4600, views=("front", "back"), shots=[shot("bag", (0.25, -0.95, 0.95), (-0.02, -0.15, 0.62))])


def pill_cups():
    """The evening round: a tray with paper cups on name cards; most were never emptied. The names agree with the ward board."""
    g = new(0.25, dust=0.16, low=0)
    W, D = 0.40, 0.28
    q = random.Random(8)
    R = [
        rloop(w, d, r, z, k=4)
        for w, d, r, z in (
            (W - 0.03, D - 0.03, 0.03, 0),
            (W - 0.004, D - 0.004, 0.038, 0.014),
            (W, D, 0.04, 0.016),
            (W - 0.008, D - 0.008, 0.036, 0.0155),
            (W - 0.034, D - 0.034, 0.028, 0.0025),
        )
    ]
    g.strip(R, "tray_enamel_ink", False, True)
    g.add(R[-1], [tuple(range(len(R[-1])))], "tray_enamel_ink")
    g.add(R[0], [tuple(range(len(R[0])))[::-1]], "tray_enamel_ink")
    N = (
        "1 FINCH",
        "2 LIND",
        "3 ABEL",
        "4 CRANE",
        "5 MOSS",
        "6 PIKE",
        "7 MARSH",
        "8 TULL",
        "9 VOSS",
        "10 DUNN",
        "11 QUILL",
        "12 REEDISH",
    )
    z = 0.0027
    for i, nm in enumerate(N):
        x = -0.135 + 0.090 * (i % 4)
        y = 0.085 - 0.082 * (i // 4)
        flatcard(g, x, y - 0.031, z, 0.076, 0.017, nm, 0.0082, q.uniform(-0.05, 0.05), "paper_white", "ink", False, i + 1, 0.6)
        sub = i in (2, 6, 11)
        if i == 9:
            g_ = G()
            g_.lathe(
                [(0.0135, 0), (0.0190, 0.030), (0.0203, 0.0305), (0.0180, 0.0295), (0.0128, 0.0012), (0, 0.0012)],
                (0, 0, 0),
                "cup_paper",
                14,
            )
            put(
                g,
                g_,
                Matrix.Translation((x + 0.012, y, z + 0.0165))
                @ Matrix.Rotation(1.9, 4, "Z")
                @ Matrix.Rotation(math.pi / 2 - 0.16, 4, "X"),
            )
            continue
        g.lathe(
            [(0.0135, 0), (0.0190, 0.030), (0.0203, 0.0305), (0.0180, 0.0295), (0.0128, 0.0012), (0, 0.0012)],
            (x, y, z),
            "cup_paper",
            11,
        )
        if not sub:
            [
                g.lathe(
                    [(0, 0), (0.0042, 0.0006), (0.0042, 0.0022), (0, 0.0028)],
                    (x + 0.0062 * math.cos(a), y + 0.0062 * math.sin(a), z + 0.0016 + 0.0024 * (j == 2)),
                    ("pill_white_ink", "pill_blue_ink", "pill_pink_ink")[(i + j) % 3],
                    6,
                )
                for j, a in enumerate((q.random() * 6, q.random() * 6 + 2, 1.0))
            ]
        else:
            (
                g.lathe([(0, 0), (0.0042, 0.0006), (0.0042, 0.0022), (0, 0.0028)], (x, y, z + 0.0016), "black_crackle", 8)
                if 0
                else None
            )
    [
        g.lathe([(0, 0), (0.0042, 0.0006), (0.0042, 0.0022), (0, 0.0028)], (x, y, z), mm, 8)
        for x, y, mm in ((0.075, -0.095, "pill_blue_ink"), (0.100, -0.088, "pill_white_ink"), (0.17, -0.115, "pill_pink_ink"))
    ]
    tumbler(g, 0.165, 0.105, z, 0.026, 0.080)
    s = flat(g, -0.255, -0.02, 0.0, 0.16, 0.11, 0.15, corner(0.11, 0.15, -1, 1, 0.04, 0.012), 6, 0.6)
    s.body("paper_yellow")
    s.type("EVENING  19 NOV", -0.047, 0.058, 0.0062, "ink", mono=False, bold=0.14)
    s.rule(-0.047, 0.052, 0.047, 0.052)
    [
        s.hand(t_, -0.047, 0.038 - 0.0160 * i, 0.0083, "ink_blue")
        for i, t_ in enumerate(
            ("3, 7, 12: none.", "They sleep.", "The others would", "not wake up to", "take theirs.", "          L.P.")
        )
    ]
    done(g, "pill_cups", 4600, ground=True, views=("desk", "front"), shots=[shot("near", (0.0, -0.38, 0.36), (-0.02, 0, 0))])


def books_pile():
    """Seven books from the day room, stacked by somebody who had time; the top one lies open on its face, glasses beside it."""
    g = new(0.45, dust=0.26, low=0)
    q = random.Random(12)
    z = 0
    T = (
        ("THE HUMAN BRAIN", "book_green_leather", 0.17, 0.245, 0.042, "butt_paper"),
        ("DISEASES OF SLEEP", "leather_wine", 0.16, 0.235, 0.036, "butt_paper"),
        ("A HISTORY OF THE VALLEY", "book_tan_leather", 0.155, 0.230, 0.030, "ink"),
        ("CHESS FOR ALL", "book_grey_leather", 0.145, 0.215, 0.026, "paper_white"),
        ("BIRDS OF THE SNOW LINE", "book_b", 0.140, 0.205, 0.030, "butt_paper"),
        ("CLOCKS AND WATCHES", "leather_brown", 0.135, 0.200, 0.024, "butt_paper"),
    )
    for i, (t, m, w, h, th, tm) in enumerate(T):  # spines face -y: the book's height runs along x
        k = G()
        c = 0.0028
        k.box((h, w, c), (0, 0, c / 2), m, b=0.0008)
        k.box((h, w, c), (0, 0, th - c / 2), m, b=0.0008)
        n = 6
        k.strip(
            [
                [
                    (x, -w / 2 + 0.004 - 0.006 * math.sin(math.pi * j / n), c * 0.4 + (th - c * 0.8) * j / n)
                    for x in (-h / 2, 0, h / 2)
                ]
                for j in range(n + 1)
            ],
            m,
            True,
        )
        k.box((h - 0.008, w - 0.010, th - 2 * c), (0, 0.002, th / 2), "paper_old")
        [k.box((h - 0.0082, 0.0004, 0.0007), (0, w / 2 - 0.0028, th * f), "paper_dark") for f in (0.25, 0.42, 0.6, 0.78)]
        [
            k.strip(
                [
                    [
                        (x + d, -w / 2 + 0.0032 - 0.0062 * math.sin(math.pi * j / n), c * 0.4 + (th - c * 0.8) * j / n)
                        for d in (0, 0.0022)
                    ]
                    for j in range(1, n)
                ],
                tm,
            )
            for x in (-h / 2 + 0.018, -h / 2 + 0.024, h / 2 - 0.026, h / 2 - 0.020)
        ]
        s = Sheet(k, (0, -w / 2 - 0.0021, th / 2), (1, 0, 0), (0, 0, 1), h, th)
        s.l = 0.0005
        sz = min(0.0125, (h - 0.075) / (len(t) * 0.80 * 0.92))
        s.type(t, 0, -sz / 2, sz, tm, mono=False, align="C", bold=0.15, wob=0)
        [
            (
                k.quad(
                    *[
                        (a * h / 2 - a * u, b_ * w / 2 - b_ * v + 0 * (b_), th + 0.0004)
                        for u, v in ((0, 0), (0.016, 0), (0, 0.014), (0, 0.014))
                    ][:: (1 if a * b_ > 0 else -1)][:4],
                    "paper_dark"
                )
                if 0
                else None
            )
            for a in (-1, 1)
            for b_ in (-1, 1)
        ]
        put(g, k, turned((q.uniform(-0.010, 0.010), q.uniform(-0.008, 0.008), z), q.uniform(-0.13, 0.13)))
        z += th + 0.0003
    # the last one face down like a roof
    k = G()
    w, h = 0.125, 0.185
    for s_ in (-1, 1):
        P = [(0, 0.034), (s_ * 0.018, 0.033), (s_ * 0.06, 0.022), (s_ * w, 0.004)]
        k.strip(
            [[(x, y, zz) for x, zz in P] for y in (-h / 2, h / 2)][:: 1 if s_ > 0 else -1],
            "cloth_red_fabric" if 0 else "leather_green",
            True,
        )
        k.strip(
            [
                [(x * 0.97, y, zz - 0.0035 - 0.004 * (j == 1)) for j, (x, zz) in enumerate(P)]
                for y in (-h / 2 + 0.003, h / 2 - 0.003)
            ][:: -1 if s_ > 0 else 1],
            "paper_old",
            True,
        )
        [
            k.strip(
                [[(x * 0.97, y, zz - 0.0032) for x, zz in P], [(x * 0.97, y, max(0.0, zz - 0.012)) for x, zz in P]][
                    :: 1 if (y * s_) > 0 else -1
                ],
                "paper_old",
            )
            for y in (-h / 2 + 0.003, h / 2 - 0.003)
        ]
    put(g, k, turned((-0.012, 0.0, z), 1.35))
    k = G()  # reading glasses on the floor in front
    for s_ in (-1, 1):
        k.pipe(
            [
                (s_ * 0.032 + 0.021 * math.cos(a), 0, 0.020 + 0.0175 * math.sin(a))
                for a in [2 * math.pi * j / 14 for j in range(14)]
            ],
            0.0017,
            "bakelite_ink",
            5,
            closed=True,
        )
        k.lathe([(0, 0.0), (0.0205, 0)], (s_ * 0.032, 0, 0.020), "glass", 14, "Y")
        k.pipe(
            [(s_ * 0.053, 0, 0.027), (s_ * 0.056, 0.02, 0.026), (s_ * 0.052, 0.095, 0.012), (s_ * 0.050, 0.120, 0.0022)],
            0.0016,
            "bakelite_ink",
            5,
        )
    k.pipe([(-0.012, 0, 0.024), (0, -0.002, 0.028), (0.012, 0, 0.024)], 0.0017, "bakelite_ink", 5)
    put(g, k, Matrix.Translation((0.045, -0.165, 0.0014)) @ Matrix.Rotation(0.35, 4, "Z"))
    done(g, "books_pile", 3600, views=("front", "face"), shots=[shot("spines", (0.05, -0.62, 0.22), (0, 0, 0.09))])


def picture_frame_wall():
    """Colour print of a mountain lake in a worn gilt frame 0.62 x 0.46, hanging crooked; the glass is cracked, damp came in from below. Back at y 0, origin in the middle."""
    g = new(0.12, dust=0.16, low=0)
    W, H, F = 0.62, 0.46, 0.040
    k = G()
    k.box((W - 0.02, 0.010, H - 0.02), (0, -0.006, 0), "card_grey")
    for s in (-1, 1):
        for a, b in (((-W / 2, s * H / 2), (W / 2, s * H / 2)), ((s * W / 2, -H / 2), (s * W / 2, H / 2))):
            hz = a[1] == b[1]
            o = lambda p, d, y: ((p[0] - math.copysign(d, p[0]), y, p[1] - math.copysign(d, p[1])))
            fl = (s < 0) == hz
            for pr, mm in (
                (((0, -0.001), (0, -0.018), (0.005, -0.026), (0.013, -0.028), (0.021, -0.022)), "frame_gold_ink"),
                (((0.021, -0.022), (0.024, -0.019), (0.030, -0.020), (0.034, -0.018), (F, -0.012)), "gold_brass"),
            ):
                rows = [[o(a, d, y), o(b, d, y)] for d, y in pr]
                k.strip(rows if fl else [r[::-1] for r in rows], mm)
            [
                k.pipe(
                    [V3(o(a, 0.0215, -0.0215)) * (1 - t) + V3(o(b, 0.0215, -0.0215)) * t for t in (0, 1)],
                    0.0022,
                    "frame_gold_ink",
                    5,
                )
            ]
    y0 = -0.0112
    m = hung(k, 0, 0, y0, 0, W - 2 * F + 0.004, H - 2 * F + 0.004, None, 3, 0.35)
    m.body("mat_paper", 8, 6)
    w, h = 0.43, 0.285
    s = hung(k, 0, 0.012, y0 - 0.0003, 0, w, h, None, 2, 0.1)
    s.l = 0.0002
    vg = lambda c, u, v: tuple(
        x * (1 - 0.25 * (abs(u) / (w / 2)) ** 4 - 0.2 * (abs(v) / (h / 2)) ** 4) * (1 + 0.05 * nz(u * 300, v * 300)) for x in c
    )
    hz = -0.030
    ridge = lambda u, b, a, f, p: b + a * (nz(u * f + p, p) + 0.5 * nz(u * f * 2.7 + p, 3) + 0.22 * nz(u * f * 7 + p, 9))
    m1 = lambda u: ridge(u, 0.040, 0.060, 9, 2.0) + 0.040 * math.exp(-(((u + 0.05) / 0.05) ** 2))
    m2 = lambda u: ridge(u, 0.010, 0.030, 11, 5.0)
    sky = lambda v: (
        0.36 + 0.36 * max(0, 1 - (v - hz) / 0.13),
        0.46 + 0.20 * max(0, 1 - (v - hz) / 0.13),
        0.56 + 0.0 * max(0, 1 - (v - hz) / 0.13),
    )

    def mount(u, v):
        t = (v - hz) / max(0.02, m1(u) - hz)
        sn = max(0, min(1, (t - 0.62 + 0.25 * nz(u * 60, v * 60)) * 5))
        r = (0.20 + 0.10 * nz(u * 50, v * 25), 0.25 + 0.10 * nz(u * 50, v * 25), 0.33 + 0.08 * nz(u * 50, v * 25))
        lit_ = 0.85 + 0.45 * max(0, nz(u * 38 + v * 20, 2))
        return tuple((a * (1 - sn) + b * sn) * lit_ for a, b in zip(r, (0.86, 0.86, 0.87)))

    grid(s, -w / 2, hz, w / 2, h / 2, 10, 8, lambda u, v: vg(sky(v), u, v))
    n = 44
    U = [-w / 2 + w * i / n for i in range(n + 1)]

    def land(f, c, l, nv, base=hz):
        rows = []
        for j in range(nv + 1):
            r = []
            for u in U:
                v = base + (f(u) - base) * j / nv
                p = s.P(u, v, l)
                tint(tuple(p), tuple(max(0.01, min(1, x)) for x in vg(c(u, v), u, v)))
                r.append(p)
            rows.append(r)
        k.strip(rows, "photo_paper")

    land(m1, mount, 0.0006, 7)
    land(m2, lambda u, v: (0.20 + 0.07 * nz(u * 70, v * 50), 0.27 + 0.08 * nz(u * 70, v * 50), 0.22), 0.0010, 3)
    grid(
        s,
        -w / 2,
        -h / 2,
        w / 2,
        hz,
        22,
        14,
        lambda u, v: vg(
            tuple(
                a * (0.80 + 0.16 * math.sin(v * 420 + 3 * nz(u * 20, v * 60)))
                for a in ((0.42, 0.48, 0.50) if abs(u + 0.05) > 0.05 + 0.25 * (hz - v) else (0.64, 0.66, 0.66))
            ),
            u,
            v,
        ),
        0.0010,
    )
    for x, hh in (
        (-0.205, 0.150),
        (-0.185, 0.115),
        (-0.160, 0.135),
        (0.150, 0.10),
        (0.172, 0.165),
        (0.200, 0.140),
    ):  # firs on both shores
        b = -0.060 - 0.05 * (abs(x) > 0.17)
        [
            poly(
                s,
                [
                    (x - 0.020 * (1 - t) * hh / 0.13 - 0.003, b + hh * t),
                    (x + 0.020 * (1 - t) * hh / 0.13 + 0.003, b + hh * t),
                    (x, b + hh * (t + 0.32)),
                ],
                vg((0.09 + 0.03 * t, 0.14 + 0.05 * t, 0.10 + 0.02 * t), x, b),
                0.0014 + 0.0001 * i,
            )
            for i, t in enumerate((0.10, 0.28, 0.46, 0.64))
        ]
        poly(
            s,
            [(x - 0.002, b - 0.004), (x + 0.002, b - 0.004), (x + 0.002, b + hh * 0.12), (x - 0.002, b + hh * 0.12)],
            (0.10, 0.07, 0.05),
            0.0013,
        )
    blob(
        s,
        [(-w / 2, -h / 2), (-0.10, -h / 2), (-0.125, -0.105), (-0.16, -0.082), (-w / 2, -0.055)],
        lambda u, v: vg((0.20 + 0.09 * nz(u * 90, v * 90), 0.24 + 0.09 * nz(u * 90, v * 90), 0.13), u, v),
        None,
        3,
        0.0012,
    )
    blob(
        s,
        [(w / 2, -h / 2), (w / 2, -0.062), (0.17, -0.075), (0.13, -0.10), (0.08, -h / 2)],
        lambda u, v: vg((0.18 + 0.09 * nz(u * 90, v * 90), 0.22 + 0.09 * nz(u * 90, v * 90), 0.12), u, v),
        None,
        3,
        0.0012,
    )
    poly(
        s,
        [(0.010, -0.075), (0.022, -0.082), (0.052, -0.082), (0.066, -0.073), (0.050, -0.076), (0.024, -0.076)],
        (0.24, 0.13, 0.09),
        0.0016,
    )
    poly(s, [(0.012, -0.0835), (0.064, -0.0835), (0.058, -0.089), (0.020, -0.089)], (0.24, 0.27, 0.27), 0.0014)
    poly(
        s, [(0.034, -0.076), (0.042, -0.076), (0.041, -0.060), (0.0375, -0.056), (0.034, -0.061)], (0.16, 0.13, 0.14), 0.0018
    )  # a boat with one person, seen from behind
    s.l = 0.0004
    m.l = 0.0006
    m.type("MORNING ON THE LAKE", 0, -h / 2 - 0.012, 0.0085, "ink_soft", mono=False, align="C", bold=0.12, wob=0)
    # damp, cracks, a wire and a nail
    aged(
        lambda p, nn, su, c: (
            lerp(
                c,
                (c[0] * 0.62 + 0.05, c[1] * 0.50 + 0.03, c[2] * 0.30),
                max(0, min(0.85, 1.7 * max(0, 1 - (p.z + H / 2 - 0.03) / (0.085 + 0.05 * nz(p.x * 9, 2))))),
            )
            if su in (15, 0) and p.y > -0.016 and p.y < -0.010
            else None
        )
    )
    G2 = hung(k, 0, 0, -0.0160, 0, W - 2 * F, H - 2 * F)
    G2.l = 0.0
    c0 = (0.115, 0.060)
    q = random.Random(4)
    for a in (0.2, 0.9, 1.7, 2.35, 3.05, 3.9, 4.7, 5.5):
        L = q.uniform(0.10, 0.30)
        P = [c0]
        a_ = a
        for i in range(4):
            a_ += q.uniform(-0.22, 0.22)
            x = max(-W / 2 + F, min(W / 2 - F, P[-1][0] + L / 4 * math.cos(a_)))
            z = max(-H / 2 + F, min(H / 2 - F, P[-1][1] + L / 4 * math.sin(a_)))
            P.append((x, z))
        G2.ink(P, 0.0006, "print_white")
    G2.ink(
        [
            (c0[0] + 0.024 * math.cos(a) * (1 + 0.2 * math.sin(a * 3)), c0[1] + 0.020 * math.sin(a))
            for a in [0.5 * i for i in range(9)]
        ],
        0.0005,
        "print_white",
    )
    chips(k, (-W / 2, -0.018, -H / 2), (W / 2, -0.018, -H / 2), fN, (0, 0, -1), 7, 0.016, 0.004, "china_dial", 2)
    chips(k, (W / 2, -0.018, -H / 2), (W / 2, -0.018, H / 2), fN, (1, 0, 0), 4, 0.016, 0.004, "china_dial", 5)
    put(g, k, Matrix.Rotation(0.045, 4, "Y"))
    g.pipe([(-0.16, -0.004, H / 2 - 0.03), (0, -0.006, H / 2 + 0.055), (0.16, -0.004, H / 2 - 0.03)], 0.0011, "steel_worn", 4)
    g.lathe(
        [(0.004, -0.022), (0.004, -0.020), (0.0018, -0.019), (0.0018, 0)], (0, 0, H / 2 + 0.057), "steel_worn", 8, "Y", cap=(1, 0)
    )
    done(
        g,
        "picture_frame_wall",
        7500,
        wall=True,
        views=("face", "front"),
        shots=[shot("near", (0.06, -0.42, 0.02), (0.05, 0, 0.0))],
    )


run([tv_stand, armchair_ward, table_games, medicine_cabinet, slippers, walking_frame, pill_cups, books_pile, picture_frame_wall])
