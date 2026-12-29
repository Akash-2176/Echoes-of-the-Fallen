"""The Echo: things out of Maren's memory. A kitchen of a small American house about 1960, a family photograph, a clock, and what the Archivist kept.
References (looked at or read only, nothing copied): long-case clocks AM 1974.79 and AM 2375 on commons.wikimedia.org (CC BY 4.0; hood with arched top and pillars, long narrow door, plinth on bracket feet);
from general knowledge: chrome and laminate dinette tables of the 1950s, enamel gas ranges of about 1955 with a back panel and clock, four-drawer steel filing cabinets, American six panel doors, wooden match boxes 53 x 36 x 15 mm."""

import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "wards"))
from _wards import *

add_cols(
    [
        ("range_white_plastic", "D8D5C8", "gloss"),
        ("kettle_ink", "41614F", "gloss"),
        ("formica_dial", "C9C3A8", "gloss"),
        ("formica_edge_dial", "A6584B", "gloss"),
        ("dresser_plastic", "C6C2AC", "gloss"),
        ("door_white_plastic", "D3D0C4", "gloss"),
        ("curtain_a_fabric", "C9A15F", "matte"),
        ("curtain_b_fabric", "B4703F", "matte"),
        ("sky_a_glow", "6E7FA0", "glow"),
        ("sky_b_glow", "B08C9A", "glow"),
        ("sky_c_glow", "E09A78", "glow"),
        ("sky_d_glow", "FFB26A", "glow"),
        ("sky_e_glow", "FFD090", "glow"),
        ("hill_ink", "3A2E33", "matte"),
        ("hill_b_ink", "6A4A46", "matte"),
        ("milk_ink", "E8E4D8", "gloss"),
        ("terra_clay", "9A5638", "matte"),
        ("leaf_a_needle", "4E6B45", "matte"),
        ("leaf_b_needle", "7A7A44", "matte"),
        ("match_red_ink", "A03328", "matte"),
        ("match_box_paper", "C9A860", "matte"),
        ("match_blue_paper", "2F4F74", "matte"),
        ("void_ink", "0C0A09", "matte"),
        ("cab_olive_paint", "6B7060", "gloss"),
        ("cab_tan_paint", "9A8F78", "gloss"),
        ("cab_grey_paint", "7C8584", "gloss"),
    ]
)


# ---------------------------------------------------------------- desk, tower, door, matches
def _loose(g, x, y, z, a, seed, w=0.21, h=0.297, m="paper_white", curl=0.02, lines=8, tilt=0.0):
    """One sheet with typed lines (dashes far down, words on top)."""
    q = random.Random(seed)
    s = Sheet(
        g,
        (x, y, z),
        (math.cos(a), math.sin(a), 0),
        (-math.sin(a) * math.cos(tilt), math.cos(a) * math.cos(tilt), math.sin(tilt)),
        w,
        h,
        corner(w, h, q.choice((-1, 1)), q.choice((-1, 1)), 0.09, curl),
        seed,
        0.5,
    )
    s.body(m, 3, 4)
    for k in range(lines):
        v = h * 0.36 - k * h * 0.085
        s.rule(-w * 0.40, v, -w * 0.40 + w * 0.8 * q.uniform(0.5, 1), v, 0.0016, "ink_soft")
    return s


def archive_desk():
    """Nine drawers, a green top nobody has seen for years: files, boxes, ledgers and loose paper up to the chin of whoever sits behind it (behind = +y)."""
    g = new(0.55, dust=0.22)
    L, D, H = 4.2, 1.4, 0.80
    q = random.Random(21)
    f = (0, -1, 0)
    for s in (-1, 1):  # two pedestals with panels, a modesty board between them
        x = s * (L / 2 - 0.62)
        g.box((1.14, D - 0.16, H - 0.13), (x, 0, 0.08 + (H - 0.13) / 2), "mahogany_wood", cut=0.7)
        g.box((1.18, D - 0.12, 0.08), (x, 0, 0.04), "walnut_wood", b=0.012, cut=0.7)
        for i in (-1, 0, 1):
            g.box((0.34, 0.014, H - 0.26), (x + i * 0.37, -D / 2 + 0.074, 0.40), "mahogany_wood", b=0.006)
            g.box((0.25, 0.012, H - 0.36), (x + i * 0.37, -D / 2 + 0.066, 0.40), "walnut_wood", b=0.004)
        for i in range(3):
            z = 0.20 + 0.20 * i
            g.box((1.02, 0.020, 0.18), (x, D / 2 - 0.076, z), "mahogany_wood", b=0.004)
            [
                g.pipe(
                    fillet(
                        [
                            (x + k * 0.28 - 0.04, D / 2 - 0.066, z),
                            (x + k * 0.28 - 0.04, D / 2 - 0.045, z - 0.004),
                            (x + k * 0.28 + 0.04, D / 2 - 0.045, z - 0.004),
                            (x + k * 0.28 + 0.04, D / 2 - 0.066, z),
                        ],
                        0.01,
                    ),
                    0.004,
                    "brass",
                    5,
                )
                for k in (-1, 1)
            ]
    g.box((L - 2.3, 0.022, H - 0.16), (0, -D / 2 + 0.12, 0.10 + (H - 0.16) / 2), "mahogany_wood", cut=0.7)
    g.box((L, D, 0.045), (0, 0, H - 0.0225), "mahogany_wood", b=0.010, cut=0.7)
    g.box((L - 0.24, D - 0.22, 0.003), (0, 0, H + 0.0012), "leather_green", cut=0.7)
    chips(g, (-L / 2, -D / 2, H), (L / 2, -D / 2, H), f, (0, 0, 1), 9, 0.03, 0.010, "wood_pale", 2)
    # one table of heights so that nothing lies inside something else
    cells = {}
    Z = H + 0.003

    def stack(x, y, n, kind, a=0.0, sd=1, w=0.24, h=0.32):
        r = random.Random(sd)
        z = Z
        for i in range(n):
            if kind == "folder":
                t = r.uniform(0.012, 0.030)
                m = ("folder_card", "paper_brown", "card_grey", "card_green", "folder_card")[r.randrange(5)]
                g.box(
                    (w, h, t * 0.8),
                    (x + r.uniform(-0.014, 0.014) + 0.0025 * i * math.sin(sd), y + r.uniform(-0.014, 0.014), z + t / 2),
                    m,
                    rot=(0, 0, a + r.uniform(-0.10, 0.10)),
                    skip="-z",
                )
                (
                    g.box(
                        (w - 0.012, h - 0.012, t * 0.35),
                        (x, y, z + t * 0.5),
                        "paper_white",
                        rot=(0, 0, a + r.uniform(-0.14, 0.14)),
                        skip="-z+z",
                    )
                    if r.random() < 0.5
                    else None
                )
            elif kind == "book":
                t = r.uniform(0.030, 0.055)
                m = ("leather_brown", "leather_green", "leather_black", "leather_wine", "book_b")[r.randrange(5)]
                k = G()
                k.box((w, h, t), (0, 0, t / 2), m, skip="-z")
                a_, b_ = 0.004, t - 0.004
                e_ = 0.0004
                k.quad(
                    (-w / 2 + 0.006, -h / 2 - e_, a_),
                    (w / 2 - 0.002, -h / 2 - e_, a_),
                    (w / 2 - 0.002, -h / 2 - e_, b_),
                    (-w / 2 + 0.006, -h / 2 - e_, b_),
                    "paper_old",
                )
                k.quad(
                    (w / 2 + e_, -h / 2 + 0.002, a_),
                    (w / 2 + e_, h / 2 - 0.002, a_),
                    (w / 2 + e_, h / 2 - 0.002, b_),
                    (w / 2 + e_, -h / 2 + 0.002, b_),
                    "paper_old",
                )
                put(
                    g,
                    k,
                    turned(
                        (x + r.uniform(-0.010, 0.010), y + r.uniform(-0.010, 0.010), z),
                        a + r.uniform(-0.10, 0.10) + (math.pi / 2 if 0 else 0),
                    ),
                )
            else:
                t = r.uniform(0.004, 0.009)
                g.box(
                    (w * 0.88, h * 0.93, t - 0.0005),
                    (x + r.uniform(-0.012, 0.012), y + r.uniform(-0.012, 0.012), z + t / 2),
                    ("paper_white", "paper_old", "paper_white", "paper_yellow", "paper_blue")[r.randrange(5)],
                    rot=(0, 0, a + r.uniform(-0.12, 0.12)),
                    skip="-z",
                )
            z += t
        return z

    def carton(x, y, z, a, words, sd, W=0.40, D_=0.31, Hh=0.25, lid=True):
        k = G()
        k.box((W, D_, Hh), (0, 0, Hh / 2), "archive_carton", b=0.003, skip="-z" if lid else "-z+z")
        (
            k.box((W + 0.012, D_ + 0.012, 0.05), (0, 0, Hh - 0.020), "archive_lid_carton", b=0.003)
            if lid
            else [
                k.box(
                    (W - 0.03, 0.004, Hh * 0.93),
                    (0, -D_ / 2 + 0.03 + 0.024 * i, Hh * 0.53),
                    ("folder_card", "paper_white", "card_grey")[i % 3],
                    rot=(-0.06, 0, 0),
                )
                for i in range(int(D_ / 0.026))
            ]
        )
        k.box((0.09, 0.002, 0.028), (0, -D_ / 2 - 0.0004, Hh * 0.67), "black_crackle")
        card(k, 0, Hh * 0.36, -D_ / 2 - 0.0008, 0.25, 0.085, words, None, "paper_white", seed=sd, old=0.25)
        put(g, k, turned((x, y, z), a))
        return z + Hh

    # back rows (towards the visitor -y the paper leaves a gap in the middle, where two hands could lie)
    for i, x in enumerate((-1.92, -1.62, -1.32, -1.02, 1.02, 1.32, 1.62, 1.92)):
        n = q.randrange(14, 27)
        (
            stack(
                x,
                -0.46 + q.uniform(-0.03, 0.03),
                n,
                ("folder", "book", "sheet", "folder")[(i * 3) % 4],
                q.uniform(-0.15, 0.15),
                i + 40,
            )
            if i not in (1, 5)
            else None
        )
    zc = carton(-1.60, -0.47, Z, 0.06, "ABEL, RUTH\n1926 -", 3)
    carton(-1.63, -0.46, zc + 0.006, -0.09, "MARSH, HELEN\n1978 -", 4)
    carton(1.33, -0.46, Z, -0.05, "COLE, THOMAS\n1923 - 1987", 5)
    carton(1.98 - 0.05, 0.42, Z, 0.12, "NOT SENT", 6, lid=False)
    for i, (x, y) in enumerate(
        (
            (-1.93, 0.02),
            (-1.62, 0.05),
            (-1.28, 0.08),
            (-0.98, -0.02),
            (-1.85, 0.45),
            (-1.50, 0.46),
            (-1.14, 0.47),
            (-0.80, 0.46),
            (0.98, 0.0),
            (1.30, 0.06),
            (1.62, 0.02),
            (1.93, -0.04),
            (0.84, 0.46),
            (1.18, 0.46),
            (1.52, 0.46),
        )
    ):
        stack(
            x, y, q.randrange(11, 27), ("sheet", "folder", "book", "folder", "sheet")[(i * 2) % 5], q.uniform(-0.2, 0.2), i + 70
        )
    for i, (x, y) in enumerate(((-0.66, -0.50), (0.70, -0.52), (-0.62, 0.10), (0.62, 0.12))):
        stack(x, y, (7, 12, 4, 5)[i], ("book", "folder", "book", "folder")[i], (0.1, -0.18, 0.3, -0.2)[i], i + 90)
    # the middle: the open ledger and what he used last
    k = G()
    a, b = openbook(k, 0.27, 0.37, "leather_black", 0.028, 7, "red_worn_paint", "paper_old")
    for s in (a, b):
        s.rule(-0.122, 0.150, 0.122, 0.150, 0.0009, "ink")
        [s.rule(-0.122, 0.150 - 0.0165 * i, 0.122, 0.150 - 0.0165 * i, 0.0003, "ink_line") for i in range(1, 19)]
        s.rule(-0.050 if s is a else -0.060, 0.150, -0.050 if s is a else -0.060, -0.150, 0.0004, "ink_red")
    a.type("KEPT", 0, 0.158, 0.0125, "ink", mono=False, align="C", bold=0.14)
    b.type("KEPT", 0, 0.158, 0.0125, "ink", mono=False, align="C", bold=0.14)
    for i, (d, t) in enumerate(
        (
            ("19 Oct", "a child's left shoe"),
            ("2 Nov", "the smell of rain"),
            ("2 Nov", "R. Abel, her laugh"),
            ("14 Nov", "the name of a dog"),
            ("14 Nov", "C. Reedish, his hands"),
            ("19 Nov", "03:20"),
            ("19 Nov", "03:20"),
            ("19 Nov", "03:20"),
            ("", "it is always 03:20"),
        )
    ):
        a.hand(d, -0.120, 0.1375 - 0.0165 * i, 0.0078, "ink", bold=0.10, slant=0.3) if d else None
        a.hand(t, -0.044, 0.1375 - 0.0165 * i, 0.0092, "ink", bold=0.10, slant=0.3)
    for i, t in enumerate(("a car with one lamp", "six photographs", "the way up", "a father's chair", "", "and you.")):
        b.hand(t, -0.052, 0.1375 - 0.0165 * i, 0.0092, "ink", bold=0.10, slant=0.3) if t else None
    put(g, k, turned((0.02, -0.22, Z), 0.05))
    k = G()
    k.lathe(
        [(0.034, 0), (0.036, 0.006), (0.032, 0.040), (0.016, 0.046), (0.016, 0.055), (0.012, 0.055), (0.012, 0.030), (0, 0.030)],
        (0, 0, 0),
        "glass_dark_ink",
        12,
        cap=(1, 0),
    )
    k.box((0.13, 0.09, 0.012), (0, 0, -0.006), "oak_dark_wood", b=0.004)
    put(g, k, turned((0.40, -0.05, Z + 0.012), 0.2))
    k = G()
    k.pipe([(0, 0, 0), (0.05, 0.03, 0.09), (0.09, 0.05, 0.20)], 0.0022, "butt_paper", 5)
    k.strip(
        [
            [
                (
                    0.05 + 0.045 * t + 0.014 * math.sin(t * 2.6) * s_,
                    0.03 + 0.02 * t - 0.010 * math.sin(t * 2.6) * s_,
                    0.09 + 0.13 * t,
                )
                for s_ in (-1.4, 0, 0.9)
            ]
            for t in [i / 6 for i in range(7)]
        ],
        "fluff_paper",
    )
    put(g, k, turned((0.40, -0.05, Z + 0.045), 0.6))
    # loose sheets on top, over the edge and on the floor in front
    for i, (x, y, z, a_) in enumerate(
        (
            (-0.42, -0.38, Z + 0.001, 0.3),
            (-0.36, 0.18, Z + 0.001, -0.5),
            (0.42, -0.40, Z + 0.001, -0.3),
            (0.30, 0.30, Z + 0.001, 0.8),
            (-0.10, 0.42, Z + 0.001, 0.1),
            (-0.18, 0.33, Z + 0.003, -0.35),
        )
    ):
        _loose(g, x, y, z, a_, i + 3, curl=0.012)
    for i, (x, a_, m) in enumerate(
        ((-0.95, 0.12, "paper_old"), (0.35, -0.10, "paper_white"), (1.15, 0.2, "paper_white"), (-0.25, 0.05, "paper_yellow"))
    ):  # hang over the front edge
        w, h = 0.21, 0.30
        c, s_ = math.cos(a_), math.sin(a_)
        P = [(-0.17, 0.002), (-0.06, 0.003), (-0.002, 0.0025), (0.010, -0.012), (0.016, -0.06), (0.012 + 0.01 * i, -0.15)]
        g.strip([[(x + c * u - s_ * (-v) * 0.3, -D / 2 - v, Z + z_) for u in (-w / 2, 0, w / 2)] for v, z_ in P][::-1], m)
    for i in range(11):
        x = q.uniform(-1.9, 1.9)
        _loose(
            g,
            x,
            -D / 2 - q.uniform(0.10, 0.55),
            0.004 + 0.0016 * i,
            q.uniform(-1.5, 1.5),
            i + 30,
            m=("paper_white", "paper_old", "paper_blue")[i % 3],
            curl=0.03,
            lines=5,
        )
    crumple(g, 0.72, -D / 2 - 0.32, 0.036, 0.038, 4)
    crumple(g, -1.45, -D / 2 - 0.20, 0.030, 0.032, 5, "paper_yellow")
    k = G()
    k.box((0.62, 0.018, 0.10), (0, 0, 0.05), "oak_dark_wood", b=0.004, rot=(-0.2, 0, 0))
    s = Sheet(k, (0, -0.0095, 0.052), (1, 0, 0), (0, 0.2, 1), 0.58, 0.09)
    s.l = 0.0008
    s.type("NOTHING IS LOST", 0, -0.017, 0.036, "butt_paper", mono=False, align="C", bold=0.13, wob=0)
    k.box((0.62, 0.05, 0.010), (0, 0.012, 0.005), "oak_dark_wood")
    put(g, k, turned((0.0, -0.60, Z), 0.0))
    marker("at_ledger", (0.02, -0.22, Z + 0.05))
    col("col_a", (L, D, 0.95), (0, 0, 0.475))
    done(
        g,
        "archive_desk",
        19000,
        views=("front", "face"),
        shots=[shot("ledger", (0.05, -1.05, 1.75), (0.05, -0.2, 0.85)), shot("left", (-1.4, -1.9, 1.5), (-1.3, -0.3, 0.85))],
    )


def _cabinet(g, M, m, labels, open_=(), sd=1, n=4, W=0.46, D=0.66):
    """Four-drawer steel filing cabinet, open drawers with folders in them."""
    k = G()
    H = 1.34 if n == 4 else 0.72
    q = random.Random(sd)
    dh = (H - 0.07) / n
    k.box((W, D - 0.02, H), (0, 0.01, H / 2), m, b=0.004, cut=0.7)
    k.box((W - 0.03, 0.004, H - 0.05), (0, -D / 2 + 0.018, H / 2 + 0.01), "steel_dark")
    for i in range(n):
        z = 0.045 + dh * (i + 0.5)
        o = dict(open_).get(i, 0.0)
        y = -D / 2 + 0.010 - o
        k.box((W - 0.035, 0.022, dh - 0.016), (0, y, z), m, b=0.004)
        k.box((0.13, 0.018, 0.012), (0, y - 0.020, z - 0.01), "steel_worn", b=0.003)
        [k.box((0.012, 0.014, 0.012), (a * 0.055, y - 0.014, z - 0.01), "steel_worn") for a in (-1, 1)]
        holder(k, 0, y - 0.011, z + 0.055, labels[i % len(labels)], 0.085, 0.034, seed=sd + i)
        (
            k.lathe([(0.007, -0.004), (0.007, 0)], (W * 0.36, y - 0.011, z + dh * 0.32), "brass", 7, "Y", cap=(1, 0))
            if i == n - 1
            else None
        )
        if o:  # the box of the drawer and what is in it
            [k.box((0.004, o, dh * 0.62), (a * (W / 2 - 0.03), y + 0.011 + o / 2, z - 0.03), m) for a in (-1, 1)]
            k.box((W - 0.06, o, 0.004), (0, y + 0.011 + o / 2, z - dh * 0.36), "steel_dark")
            for j in range(int(o / 0.022)):
                h_ = dh * 0.62 * q.uniform(0.86, 1.08)
                k.box(
                    (W - 0.09, 0.003 + 0.004 * q.random(), h_),
                    (q.uniform(-0.006, 0.006), y + 0.024 + 0.022 * j, z - dh * 0.35 + h_ / 2),
                    ("folder_card", "paper_white", "folder_card", "card_grey", "paper_old")[q.randrange(5)],
                    rot=(q.uniform(-0.13, 0.03), 0, 0),
                    skip="-z",
                )
    boxchips(k, (W, D - 0.02, H), (0, 0.01, H / 2), 6, 0.022, 0.004, sd, m="bare_steel")
    q2 = random.Random(sd)
    (
        [
            k.quad(
                *[
                    (x + a, -D / 2 - 0.0019 - dict(open_).get(0, 0) * 0, z + b)
                    for a, b in ((0, 0), (0.10, 0.02), (0.10, 0.024), (0, 0.006))
                ],
                "ink_shoe"
            )
            for x, z in ((q2.uniform(-0.2, 0.05), q2.uniform(0.1, 0.3)),)
        ]
        if not dict(open_).get(0)
        else None
    )
    put(g, k, M)
    return H


def cabinet_tower():
    """Filing cabinets piled up to five metres, each a little further out than the one below; drawers slid open, paper comes down."""
    g = new(0.6, dust=0.18)
    Y_ = (
        ("1924", "1925", "1926", "1927"),
        ("A - C", "D - G", "H - L", "M - P"),
        ("REGRETS", "REASONS", "PROMISES", "ANSWERS"),
        ("1987", "1987", "1987", "1987"),
        ("COLE", "COLE", "COLE", "COLE"),
    )
    z = 0.0
    x = y = 0.0
    tx = ty = 0.0
    S = [
        ((-0.26, 0.0), "cab_olive_paint", Y_[0], [(2, 0.22)], 0.03, 0.0, 4),
        ((0.27, 0.03), "cab_grey_paint", Y_[1], [(3, 0.34)], -0.04, 0.0, 4),
        ((0.02, 0.02), "cab_tan_paint", Y_[3], [(1, 0.40), (3, 0.12)], 0.12, 0.030, 4),
        ((0.09, 0.0), "cab_grey_paint", Y_[2], [(0, 0.18), (2, 0.45)], -0.16, 0.055, 4),
        ((0.17, -0.02), "cab_olive_paint", Y_[4], [(0, 0.30)], 0.22, 0.085, 2),
    ]
    base = 1.34
    h = [0, 0, base, base + 1.35, base + 2.70]
    for i, ((dx, dy), m, lab, op, a, lean, n) in enumerate(S):
        M = (
            Matrix.Translation((dx, dy, h[i] + (0.006 if i > 1 else 0)))
            @ Matrix.Rotation(a, 4, "Z")
            @ Matrix.Rotation(lean, 4, "Y")
            @ Matrix.Rotation(0.010 * i, 4, "X")
        )
        _cabinet(g, M, m, lab, op, i + 3, n)
    g.box((0.56, 0.60, 0.05), (0.10, 0.02, h[2] - 0.0 + 0.0), "oak_dark_wood") if 0 else None
    # books pushed under the low corners so that it does not fall (they are what holds it)
    for x, y, zz, a, n in (
        (0.205, -0.18, h[2] + 0.0, 0.2, 1),
        (0.23, 0.15, h[2], 0.1, 1),
        (0.27, -0.12, h[3] - 0.012, 0.4, 2),
        (0.30, 0.12, h[3] - 0.012, -0.1, 2),
        (0.34, -0.10, h[4] - 0.018, 0.3, 3),
        (0.36, 0.12, h[4] - 0.018, 0.1, 3),
    ):
        for j in range(n):
            g.box(
                (0.15, 0.20, 0.017),
                (x + 0.02 * j, y, zz + 0.010 + 0.0175 * j),
                ("leather_wine", "leather_green", "leather_brown")[(j + n) % 3],
                rot=(0, 0.03 * n, a + 0.2 * j),
                b=0.002,
            )
    zt = h[4] + 0.74
    k = G()
    k.box((0.40, 0.31, 0.24), (0, 0, 0.12), "archive_carton", b=0.003)
    k.box((0.412, 0.322, 0.05), (0, 0, 0.22), "archive_lid_carton", b=0.003)
    card(k, 0, 0.09, -0.1558, 0.20, 0.05, "MAREN, 9", None, "paper_old", seed=2)
    put(g, k, turned((0.20, 0.0, zt), 0.3, -0.0, 0.08))
    [
        g.box(
            (0.22, 0.30, 0.012),
            (0.19 + 0.01 * i, 0.02, zt + 0.262 + 0.0125 * i),
            ("folder_card", "paper_old", "card_grey")[i % 3],
            rot=(0, 0.08, 0.3 + 0.2 * i),
        )
        for i in range(5)
    ]
    q = random.Random(6)
    for x, y, z0, a in (
        (0.10, -0.75, h[3] + 0.70, 0.2),
        (-0.05, -0.66, h[2] + 0.40, -0.3),
        (0.36, -0.50, h[1] + 1.16, 0.1),
        (0.22, -0.52, h[4] + 0.10, 0.4),
    ):  # sheets that hang out of the drawers
        w = 0.20
        c, s_ = math.cos(a), math.sin(a)
        P = [(0.08, 0.03), (0.0, 0.035), (-0.012, 0.02), (-0.018, -0.06), (-0.010, -0.18), (-0.03, -0.26)]
        g.strip(
            [[(x + c * u - s_ * v * 0, y + v + s_ * u, z0 + zz) for u in (-w / 2, 0, w / 2)] for v, zz in P][::-1],
            ("paper_white", "paper_old", "paper_blue")[q.randrange(3)],
        )
    for i in range(12):
        a = q.uniform(0, 6.28)
        r = q.uniform(0.45, 0.95)
        _loose(
            g,
            0.1 + r * math.cos(a) * 0.9,
            -0.30 - abs(r * math.sin(a)) * 0.7,
            0.004 + 0.0015 * i,
            q.uniform(-2, 2),
            i + 8,
            m=("paper_white", "paper_old", "paper_yellow")[i % 3],
            curl=0.04,
            lines=4,
        )
    col("col_a", (1.0, 0.70, 2.7), (0, 0.02, 1.35))
    done(g, "cabinet_tower", 16000, views=("front", "face"), shots=[shot("mid", (0.9, -2.4, 2.2), (0.05, 0, 2.3))])


def door_alone():
    """A house door in its frame, standing by itself: six panels, white paint gone yellow, a brass knob, light behind it."""
    g = new(0.4, dust=0.12, low=0.15)
    W, H, t = 0.93, 2.03, 0.042
    l = G()
    s = 0.105
    joinery(
        l,
        W,
        H,
        t,
        [
            (-W / 2 + s, -0.045, 1.60, H - s, "panel"),
            (0.045, W / 2 - s, 1.60, H - s, "panel"),
            (-W / 2 + s, -0.045, 0.93, 1.51, "panel"),
            (0.045, W / 2 - s, 0.93, 1.51, "panel"),
            (-W / 2 + s, -0.045, 0.20, 0.78, "panel"),
            (0.045, W / 2 - s, 0.20, 0.78, "panel"),
        ],
        "door_white_plastic",
        cut=0.5,
        z0=0.012,
    )
    doorknob(l, W / 2 - 0.062, 0.98, t)
    hinges(l, W, t, (0.25, 1.02, 1.80), "brass")
    [
        chips(
            l,
            (a * W / 2, y * t / 2, 0.1),
            (a * W / 2, y * t / 2, 1.95),
            (0, y, 0),
            (a, 0, 0),
            6,
            0.015,
            0.002,
            "wood_pale",
            a + y + 4,
        )
        for a in (-1, 1)
        for y in (-1, 1)
    ]
    q = random.Random(5)
    [scuffs(l, q, 5, -0.3, 0.2, (0.15, 0.22, 0.86), y * t / 2, y) for y in (-1, 1)]
    # height marks of a growing child, pencil on the white paint
    s_ = hung(l, -W / 2 + 0.052, 1.06, -t / 2 - 0.0004, 0, 0.10, 1.2)
    s_.l = 0.0003
    for z, tx in ((0.96, "4"), (1.03, "5"), (1.09, "6"), (1.155, "7"), (1.21, "8"), (1.265, "9")):
        v = z - 1.06
        s_.ink([(-0.040, v), (0.012, v + 0.001)], 0.0014, "ink_soft")
        s_.hand(tx, 0.020, v - 0.005, 0.0125, "ink_soft", bold=0.10, wob=0.5)
    s_.hand("M.", -0.038, 0.225, 0.0135, "ink_soft", bold=0.10)
    m = "door_white_plastic"
    ow, oh = 0.97, 2.052  # frame: jambs with a stop, architrave, head, threshold
    for a in (-1, 1):
        g.box((0.032, 0.13, oh), (a * (ow / 2 + 0.004), 0, oh / 2), m, cut=0.7)
        g.box((0.014, 0.030, oh - 0.02), (a * (ow / 2 - 0.018), 0.040, oh / 2), m, cut=0.7)
        [
            g.box((0.075, 0.018, oh + 0.06), (a * (ow / 2 + 0.040), y * 0.070, (oh + 0.06) / 2), m, b=0.004, cut=0.7)
            for y in (-1, 1)
        ]
        g.box((0.095, 0.022, 0.16), (a * (ow / 2 + 0.044), -0.072, 0.08), m, b=0.004)
    g.box((ow + 0.07, 0.13, 0.032), (0, 0, oh + 0.014), m)
    g.box((ow - 0.02, 0.030, 0.014), (0, 0.040, oh - 0.008), m)
    [g.box((ow + 0.20, 0.024, 0.10), (0, y * 0.072, oh + 0.075), m, b=0.005) for y in (-1, 1)]
    g.box((ow + 0.24, 0.17, 0.020), (0, 0, oh + 0.134), m, b=0.006)
    g.box((ow + 0.02, 0.14, 0.022), (0, 0, 0.006), "oak_wood", b=0.005)
    aged(
        lambda p, n, su, c: (
            lerp(c, (c[0] * 0.80, c[1] * 0.68, c[2] * 0.46), max(0, min(0.7, 0.35 + nz(p.x * 2, p.z * 2) * 0.6)))
            if su == 19
            else None
        )
    )
    L = G()
    L.quad(
        (-ow / 2 + 0.02, 0.052, 0.017),
        (ow / 2 - 0.02, 0.052, 0.017),
        (ow / 2 - 0.02, 0.052, oh),
        (-ow / 2 + 0.02, 0.052, oh),
        "white_glow",
    )
    part(L, "light", (0, 0.052, oh / 2))
    part(l, "leaf", (-W / 2, 0, 0))
    marker("at_light", (0, 0.3, 1.2))
    col("col_l", (0.12, 0.17, 2.1), (-(ow / 2 + 0.04), 0, 1.05))
    col("col_r", (0.12, 0.17, 2.1), (ow / 2 + 0.04, 0, 1.05))
    done(g, "door_alone", 7000, views=("front", "back"), shots=[shot("marks", (-0.30, -0.80, 1.15), (-0.33, 0, 1.12))])


def matches():
    """Wooden match box, half open; one burnt match beside it."""
    g = new(0.05, low=0, dust=0.12)
    L, W, H, t = 0.053, 0.036, 0.0155, 0.0009
    g.box((L, W, t), (0, 0, t / 2), "match_box_paper")
    g.box((L, W, t), (0, 0, H - t / 2), "match_box_paper")
    [g.box((L, t, H - 2 * t), (0, s * (W / 2 - t / 2), H / 2), "match_box_paper") for s in (-1, 1)]
    [g.box((L - 0.003, 0.0003, H - 0.004), (0, s * (W / 2 + 0.0001), H / 2), "wax_brown_ink") for s in (-1, 1)]
    ox = 0.027
    [
        g.quad(
            (x, -W / 2 - 0.00035, 0.004),
            (x + 0.010, -W / 2 - 0.00035, 0.0055),
            (x + 0.010, -W / 2 - 0.00035, 0.0060),
            (x, -W / 2 - 0.00035, 0.0045),
            "butt_paper",
        )
        for x in (-0.018, -0.004, 0.009)
    ]
    k = 0.0008
    w = W - 2 * t - 0.0008
    h = H - 2 * t - 0.0010
    g.box((L, w, k), (ox, 0, t + k / 2 + 0.0003), "pine_wood")
    [g.box((L, k, h), (ox, s * (w / 2 - k / 2), t + h / 2), "pine_wood") for s in (-1, 1)]
    [g.box((k, w, h), (ox + s * (L / 2 - k / 2), 0, t + h / 2), "pine_wood") for s in (-1, 1)]
    q = random.Random(4)
    for i in range(16):
        y = -w / 2 + 0.0035 + (w - 0.007) * (i % 8) / 7
        z = t + 0.0024 + 0.0028 * (i // 8) + q.uniform(0, 0.0008)
        a = q.uniform(-0.03, 0.03)
        m_ = G()
        m_.box((0.0445, 0.0019, 0.0019), (0, 0, 0), "pine_wood", skip="")
        m_.lathe(
            [(0, 0.0205), (0.0014, 0.0210), (0.0017, 0.0228), (0.0012, 0.0246), (0, 0.0250)], (0, 0, 0), "match_red_ink", 6, "X"
        )
        put(g, m_, turned((ox + q.uniform(-0.0015, 0.0005), y, z), a))
    s = flat(g, 0, 0, H, 0, L, W, None, 3, 0.6)
    s.l = 0.0002
    s.rect(-L / 2 + 0.0015, -W / 2 + 0.0015, L / 2 - 0.0015, W / 2 - 0.0015, "match_blue_paper", 0.0002)
    s.l = 0.0004
    s.frame(-L / 2 + 0.003, -W / 2 + 0.003, L / 2 - 0.003, W / 2 - 0.003, 0.0004, "match_box_paper")
    s.type("SAFETY", -0.0195, 0.0060, 0.0058, "paper_white", mono=False, bold=0.16, wob=0)
    s.type("MATCHES", -0.0195, -0.0025, 0.0058, "paper_white", mono=False, bold=0.16, wob=0)
    s.type("KEEP DRY", -0.0195, -0.0110, 0.0032, "match_box_paper", mono=False, bold=0.15, wob=0)
    s.fill(
        [
            (0.017, -0.011),
            (0.0205, -0.007),
            (0.0195, -0.001),
            (0.0165, 0.008),
            (0.0155, 0.002),
            (0.0135, -0.001),
            (0.0130, -0.007),
        ],
        "sticker_yellow_paint",
        0.0004,
    )
    s.fill([(0.0170, -0.010), (0.0188, -0.007), (0.0168, 0.001), (0.0150, -0.006)], "match_red_ink", 0.0006)
    tape(g, (-L / 2 + 0.0025, -W / 2 + 0.004, H + 0.0008), (1, 0, 0), (0, 1, 0), 0.004, 0.007, "match_box_paper")
    m_ = G()
    m_.box((0.028, 0.0019, 0.0019), (-0.006, 0, 0.001), "pine_wood")
    m_.pipe([(0.008, 0, 0.001), (0.016, 0.0006, 0.0016), (0.024, 0.0002, 0.0028)], 0.0010, "smoke_ink", 5)
    put(g, m_, turned((0.004, -0.034, 0), 0.35))
    done(g, "matches", 1500, ground=True, views=("desk", "front"))


# ---------------------------------------------------------------- the family
def photo_family():
    """Framed colour print 40 x 30, about 1957, gone red with the years: father, mother, a girl of nine before a white house. `girl` looks out of the picture; `girl_turned` is the same girl from behind."""
    g = new(0.10, dust=0.10, low=0)
    W, H, F = 0.40, 0.30, 0.026
    g.box((W - 0.01, 0.010, H - 0.01), (0, -0.006, 0), "walnut_wood")
    for s in (-1, 1):  # moulded frame, mitred
        for a, b in (((-W / 2, s * H / 2), (W / 2, s * H / 2)), ((s * W / 2, -H / 2), (s * W / 2, H / 2))):
            hz = a[1] == b[1]
            o = lambda p, d, y: ((p[0] - math.copysign(d, p[0]), y, p[1] - math.copysign(d, p[1])))
            rows = [
                [o(a, d, y), o(b, d, y)]
                for d, y in (
                    (0, -0.001),
                    (0, -0.014),
                    (0.004, -0.019),
                    (0.012, -0.021),
                    (0.018, -0.016),
                    (F - 0.003, -0.015),
                    (F, -0.011),
                )
            ]
            g.strip(rows if (s < 0) == hz else [r[::-1] for r in rows], "walnut_wood")
            r2 = [[o(a, d, y - 0.0006), o(b, d, y - 0.0006)] for d, y in ((F - 0.0045, -0.015), (F - 0.0005, -0.0125))]
            g.strip(r2 if (s < 0) == hz else [r[::-1] for r in r2], "gold_brass")
    y0 = -0.0112
    m = hung(g, 0, 0, y0, 0, W - 2 * F + 0.004, H - 2 * F + 0.004, None, 3, 0.35)
    m.body("paper_white")
    w, h = 0.306, 0.206
    s = hung(g, 0, 0, y0 - 0.0004, 0, w, h, None, 2, 0.1)
    s.l = 0.0003

    def fade(c, k=1.0):
        lu = 0.30 * c[0] + 0.56 * c[1] + 0.14 * c[2]
        c = [0.62 * a + 0.38 * b for a, b in zip((lu * 1.10, lu * 0.95, lu * 0.72), c)]
        return (
            min(1, (0.045 + c[0] * 0.97) * k),
            (0.034 + c[1] * 0.93) * k,
            (0.024 + c[2] * 0.84) * k,
        )  # an old print: most of the colour is gone, the rest leans to brown

    grain = lambda u, v: 1 + 0.10 * (nz(u * 900, v * 900))
    FX = lambda f: lambda u, v: fade(f(u, v), 1 - 0.35 * (abs(u) / (w / 2)) ** 4 - 0.25 * (abs(v) / (h / 2)) ** 4)

    def bg(u, v):
        hz = -0.012 + 0.004 * math.sin(u * 30)
        if v > hz:
            t = (v - hz) / (h / 2 - hz)
            return (0.50 - 0.16 * t + 0.10 * nz(u * 20, v * 30), 0.60 - 0.10 * t + 0.08 * nz(u * 20, v * 30), 0.70 + 0.02 * t)
        return (0.20 + 0.10 * nz(u * 90, v * 160), 0.30 + 0.12 * nz(u * 70, v * 150), 0.09)

    grid(s, -w / 2, -h / 2, w / 2, h / 2, 16, 12, FX(bg))
    P_ = lambda ps, c, l: poly(s, ps, fade(c), l)
    L = 0.0006
    # the house: clapboard, porch, a window, a door; a tree at the right
    P_([(-w / 2, -0.020), (0.050, -0.020), (0.050, 0.062), (-w / 2, 0.062)], (0.74, 0.73, 0.68), L)
    [
        pline(s, [(-w / 2, -0.014 + 0.0085 * k), (0.050, -0.014 + 0.0085 * k)], 0.0007, fade((0.52, 0.52, 0.50)), L + 0.0002)
        for k in range(9)
    ]
    P_([(-w / 2, 0.060), (0.062, 0.060), (0.030, 0.1025), (-w / 2, 0.1025)], (0.20, 0.13, 0.11), L + 0.0002)
    P_([(-0.135, 0.004), (-0.105, 0.004), (-0.105, 0.046), (-0.135, 0.046)], (0.10, 0.13, 0.16), L + 0.0003)
    [
        pline(s, q_, 0.0016, fade((0.82, 0.81, 0.76)), L + 0.0005)
        for q_ in (
            [(-0.135, 0.004), (-0.105, 0.004), (-0.105, 0.046), (-0.135, 0.046), (-0.135, 0.004)],
            [(-0.12, 0.004), (-0.12, 0.046)],
            [(-0.135, 0.025), (-0.105, 0.025)],
        )
    ]
    P_([(-0.016, -0.020), (0.014, -0.020), (0.014, 0.046), (-0.016, 0.046)], (0.24, 0.09, 0.07), L + 0.0003)
    P_([(0.012, 0.012), (0.0135, 0.012), (0.0135, 0.0145), (0.012, 0.0145)], (0.8, 0.6, 0.2), L + 0.0005)
    P_([(0.105, -0.024), (0.114, -0.024), (0.112, 0.05), (0.107, 0.05)], (0.12, 0.08, 0.05), L)
    [
        blob(
            s,
            [
                (
                    cx + r * math.cos(a) * (1 + 0.16 * nz(a * 3, cx * 90)),
                    cy + r * 0.8 * math.sin(a) * (1 + 0.16 * nz(a * 3, cy * 90)),
                )
                for a in [k * 0.4488 for k in range(14)]
            ],
            FX(lambda u, v: (0.13 + 0.10 * nz(u * 110, v * 110), 0.21 + 0.13 * nz(u * 110, v * 110), 0.07)),
            None,
            2,
            L + 0.0002 + 0.0002 * i,
        )
        for i, (cx, cy, r) in enumerate(((0.110, 0.070, 0.034), (0.134, 0.058, 0.020), (0.088, 0.058, 0.020)))
    ]
    skin = (0.72, 0.50, 0.37)

    def lit(u, cx, sw):
        x = (u - cx) / sw
        return max(0.10, 1.24 - 0.36 * x - 0.62 * max(0, x) ** 2 - 0.55 * max(0, -x - 0.70))  # the sun stands on the left

    def torso(t, cx, top, sw, bot, c, l, fold=0.2, waist=None, hem=1.0):
        a = sw / 0.040
        H = (
            [(0.90 if waist is None else hem, None)]
            + (
                [(0.86, -0.060)]
                if waist is None
                else [(waist + (hem - waist) * 0.55, (bot - top) / a * 0.80), (waist, (bot - top) / a * 0.62)]
            )
            + [(0.90, -0.036), (0.94, -0.022), (0.84, -0.0115), (0.62, -0.0060), (0.40, -0.0025), (0.18, 0.0015)]
        )
        O = [(cx - sw * x, bot if y is None else top + y * a) for x, y in H] + [
            (cx + sw * x, bot if y is None else top + y * a) for x, y in H[::-1]
        ]
        blob(
            t,
            O,
            lambda u, v: fade(
                tuple(
                    x
                    * grain(u, v)
                    * (
                        lit(u, cx, sw)
                        + fold * nz(u * 190, v * 60, cx * 9)
                        - 0.30 * max(0, 1 - (top - v) / 0.010) * (abs(u - cx) < 0.013)
                        - (0.22 * math.exp(-(((v - (top + (bot - top) * 0.62)) / 0.004) ** 2)) if waist else 0)
                    )
                    for x in c
                )
            ),
            (cx, (top + bot) / 2),
            7,
            l,
        )

    def arm(t, cx, top, sw, bot, e, c, l, out=1.20, wide=0.36, cuff=None, skin_=None):
        """Sleeve from the shoulder down, e = side; below `cuff` the bare arm."""
        a = sw / 0.040
        X = lambda v: 0.80 + (out - wide * 0.5 - 0.80) * min(1, max(0, (top - 0.012 * a - v) / (top - 0.012 * a - bot)))
        W_ = lambda v: wide * (1.05 - 0.22 * min(1, max(0, (top - v) / (top - bot))))
        vs = [bot + (top - 0.034 * a - bot) * k / 5 for k in range(6)]

        def sleeve(vs, c, w, cap, l):
            O = (
                [(cx + e * sw * (X(v) + W_(v) * w * 0.5), v) for v in vs]
                + (
                    [
                        (cx + e * sw * 1.08, top - 0.022 * a),
                        (cx + e * sw * 0.99, top - 0.0135 * a),
                        (cx + e * sw * 0.84, top - 0.0085 * a),
                        (cx + e * sw * 0.70, top - 0.0085 * a),
                        (cx + e * sw * 0.62, top - 0.020 * a),
                    ]
                    if cap
                    else []
                )
                + [(cx + e * sw * (X(v) - W_(v) * w * 0.5), v) for v in vs[::-1]]
            )

            def cl(u, v):
                x = (abs(u - cx) / sw - X(v)) / (W_(v) * w * 0.5) * e
                k = 1.10 - 0.34 * x - 0.40 * max(0, x) ** 2 - 0.30 * max(0, -e * x - 0.55) - (0.18 if e > 0 else 0)
                return fade(tuple(q * grain(u, v) * max(0.12, k + 0.16 * nz(u * 200, v * 70, e)) for q in c))

            blob(t, O, cl, None, 4, l)

        if cuff is None:
            sleeve(vs, c, 1.0, True, l)
        else:
            sleeve([bot + (top - cuff - bot) * k / 4 for k in range(5)], skin_, 0.74, False, l)
            sleeve(
                [top - cuff, top - cuff + 0.004, top - 0.034 * a] if cuff > 0.040 * a else [top - cuff], c, 1.12, True, l + 0.0003
            )

    # father: shirt, tie, cardigan
    fx, fy = -0.056, 0.046
    R = 0.0172
    l = L + 0.0012
    fc = fy
    fy += 0.0080
    [arm(s, fx, fy - 0.028, 0.040, -h / 2, e, (0.19, 0.23, 0.20), l - 0.0003 if e < 0 else l + 0.0001) for e in (-1, 1)]
    torso(s, fx, fy - 0.028, 0.040, -h / 2, (0.20, 0.24, 0.21), l)
    P_(
        [(fx - 0.0125, fy - 0.028), (fx + 0.0125, fy - 0.028), (fx + 0.003, fy - 0.080), (fx - 0.003, fy - 0.080)],
        (0.78, 0.77, 0.72),
        l + 0.0002,
    )
    P_(
        [
            (fx - 0.0032, fy - 0.032),
            (fx + 0.0032, fy - 0.032),
            (fx + 0.0042, fy - 0.066),
            (fx, fy - 0.073),
            (fx - 0.0042, fy - 0.066),
        ],
        (0.30, 0.10, 0.09),
        l + 0.0004,
    )
    P_(
        [(fx - 0.0078, fy - 0.034), (fx + 0.0078, fy - 0.034), (fx + 0.0072, fy - 0.012), (fx - 0.0072, fy - 0.012)],
        tuple(x * 0.62 for x in skin),
        l + 0.0005,
    )
    [
        P_(
            [(fx + e * 0.0125, fy - 0.0275), (fx + e * 0.0075, fy - 0.0245), (fx, fy - 0.0335), (fx + e * 0.0062, fy - 0.0405)],
            (0.84, 0.83, 0.78),
            l + 0.0007,
        )
        for e in (-1, 1)
    ]
    [
        P_(
            [
                (fx + 0.0055 * 0 - 0.0030, fy - 0.085 - 0.012 * k),
                (fx - 0.0010, fy - 0.085 - 0.012 * k),
                (fx - 0.0010, fy - 0.083 - 0.012 * k),
                (fx - 0.0030, fy - 0.083 - 0.012 * k),
            ],
            (0.08, 0.06, 0.05),
            l + 0.0004,
        )
        for k in range(4)
    ]
    fy = fc
    s.l = l + 0.0009
    sk = tuple(fade(skin))
    face(s, fx, fy + 0.004, R, sk, fade((0.12, 0.08, 0.055)), "side", 0.30, 0.8, det=1.0, esc=0.80)
    # mother: blue dress, waved hair
    mx, my = 0.060, 0.030
    l = L + 0.0014
    mc = my
    my += 0.0080
    [
        arm(s, mx, my - 0.026, 0.034, -h / 2, e, (0.24, 0.34, 0.48), l + 0.0001, 1.24, 0.32, 0.040, tuple(x * 0.95 for x in skin))
        for e in (-1, 1)
    ]
    torso(s, mx, my - 0.026, 0.034, -h / 2, (0.24, 0.34, 0.48), l, 0.24, 0.66, 1.02)
    P_(
        [(mx - 0.0215, -0.0478), (mx + 0.0215, -0.0478), (mx + 0.0218, -0.0520), (mx - 0.0218, -0.0520)],
        (0.12, 0.15, 0.20),
        l + 0.0002,
    )
    P_(
        [(mx - 0.0068, my - 0.032), (mx + 0.0068, my - 0.032), (mx + 0.0060, my - 0.010), (mx - 0.0060, my - 0.010)],
        tuple(x * 0.66 for x in skin),
        l + 0.0004,
    )
    P_([(mx - 0.0110, my - 0.0262), (mx + 0.0110, my - 0.0262), (mx, my - 0.0420)], tuple(x * 0.92 for x in skin), l + 0.0003)
    [
        P_(
            [(mx + e * 0.0140, my - 0.0255), (mx + e * 0.0085, my - 0.0240), (mx, my - 0.0425), (mx + e * 0.0068, my - 0.0460)],
            (0.80, 0.79, 0.74),
            l + 0.0005,
        )
        for e in (-1, 1)
    ]
    [
        P_(
            [
                (
                    mx + 0.0045 * math.cos(a) * 0.4 + (-0.012 + 0.004 * k),
                    my - 0.0300 - 0.0045 * math.sin(k * 0.52) * 1.6 + 0.0016 * math.sin(a),
                )
                for a in [j * 1.05 for j in range(6)]
            ],
            (0.86, 0.84, 0.78),
            l + 0.0008,
        )
        for k in range(7)
    ]
    my = mc
    s.l = l + 0.0009
    face(s, mx, my + 0.004, 0.0158, fade((0.76, 0.54, 0.42)), fade((0.24, 0.12, 0.06)), "wave", 0.12, 1.0, det=1.0, esc=0.82)
    m.l = 0.0006
    m.type("JULY 1957", w / 2 - 0.002, -h / 2 - 0.0135, 0.0075, "ink_soft", align="R", bold=0.13)
    lh = L + 0.0066
    P_([(-0.041, -0.069), (-0.031, -0.074), (-0.0205, -0.0545), (-0.0285, -0.0495)], (0.17, 0.21, 0.18), lh - 0.0006)
    P_([(-0.0290, -0.0502), (-0.0205, -0.0552), (-0.0185, -0.0520), (-0.0270, -0.0470)], (0.80, 0.79, 0.74), lh - 0.0003)
    blob(
        s,
        smooth_closed(
            [
                (-0.0268, -0.0480),
                (-0.0190, -0.0530),
                (-0.0120, -0.0500),
                (-0.0085, -0.0455),
                (-0.0125, -0.0425),
                (-0.0190, -0.0405),
                (-0.0255, -0.0425),
            ],
            2,
        ),
        lambda u, v: fade(tuple(x * (1.08 + 18 * (u + 0.018) * -1) for x in skin)),
        None,
        2,
        lh,
    )
    [
        pline(
            s,
            [(-0.0175 + 0.0004 * k, -0.0438 - 0.0022 * k), (-0.0092 + 0.0006 * k, -0.0452 - 0.0016 * k)],
            0.0005,
            fade(tuple(x * 0.5 for x in skin)),
            lh + 0.0003,
        )
        for k in range(4)
    ]
    # the girl, two ways; her hand is in her father's
    gx, gy = 0.004, -0.022
    D = (0.62, 0.17, 0.15)
    for nm, back in (("girl", 0), ("girl_turned", 1)):
        n = G()
        t = hung(n, 0, 0, y0 - 0.0004, 0, w, h, None, 2, 0.1)
        l = L + 0.0046
        [
            arm(t, gx, gy - 0.0165, 0.0255, -h / 2, e, D, l + 0.0001, 1.28, 0.34, 0.020, tuple(x * 0.98 for x in skin))
            for e in (-1, 1)
        ]
        torso(t, gx, gy - 0.0165, 0.0255, -h / 2, D, l, 0.22, 0.70, 1.20)
        fd = lambda ps, c, k: poly(t, ps, fade(c), k)
        [
            pline(
                t,
                [
                    (gx - 0.0178, gy - 0.0165 - (0.103 + gy - 0.0165) * 0.62 + k),
                    (gx + 0.0178, gy - 0.0165 - (0.103 + gy - 0.0165) * 0.62 + k),
                ],
                0.0009,
                fade((0.80, 0.74, 0.66)),
                l + 0.0003,
            )
            for k in (0, -0.0035)
        ]
        if not back:
            fd(
                [
                    (gx - 0.0058, gy + 0.0062 - 0.030),
                    (gx + 0.0058, gy + 0.0062 - 0.030),
                    (gx + 0.0050, gy + 0.0062 - 0.010),
                    (gx - 0.0050, gy + 0.0062 - 0.010),
                ],
                tuple(x * 0.62 for x in skin),
                l + 0.0003,
            )
            [
                fd(
                    [
                        (gx + e * 0.0140, gy + 0.0062 - 0.0240),
                        (gx + e * 0.0058, gy + 0.0062 - 0.0205),
                        (gx, gy + 0.0062 - 0.0290),
                        (gx + e * 0.0070, gy + 0.0062 - 0.0345),
                    ],
                    (0.86, 0.84, 0.78),
                    l + 0.0004,
                )
                for e in (-1, 1)
            ]
            t.l = l + 0.0007
            face(
                t,
                gx,
                gy + 0.002,
                0.0150,
                fade((0.80, 0.57, 0.44)),
                fade((0.13, 0.075, 0.045)),
                "bob",
                0.0,
                0.9,
                det=1.0,
                esc=0.82,
            )
            fd(
                [(gx + 0.0085, gy + 0.0195), (gx + 0.0150, gy + 0.0235), (gx + 0.0160, gy + 0.0165), (gx + 0.0095, gy + 0.0175)],
                (0.75, 0.72, 0.66),
                l + 0.0030,
            )
            fd(
                [(gx + 0.0085, gy + 0.0195), (gx + 0.0035, gy + 0.0245), (gx + 0.0015, gy + 0.0185), (gx + 0.0080, gy + 0.0172)],
                (0.75, 0.72, 0.66),
                l + 0.0030,
            )
        else:  # from behind: the parting runs down the back of the head, buttons down the dress, a bow at the waist
            fd(
                [
                    (gx - 0.0058, gy + 0.0062 - 0.030),
                    (gx + 0.0058, gy + 0.0062 - 0.030),
                    (gx + 0.0050, gy + 0.0062 - 0.010),
                    (gx - 0.0050, gy + 0.0062 - 0.010),
                ],
                tuple(x * 0.50 for x in skin),
                l + 0.0003,
            )
            [
                fd(
                    [
                        (gx + e * 0.0150, gy + 0.0062 - 0.0235),
                        (gx + e * 0.0045, gy + 0.0062 - 0.0205),
                        (gx + e * 0.0006, gy + 0.0062 - 0.0235),
                        (gx + e * 0.0008, gy + 0.0062 - 0.0315),
                        (gx + e * 0.0090, gy + 0.0062 - 0.0335),
                    ],
                    (0.84, 0.82, 0.76),
                    l + 0.0004,
                )
                for e in (-1, 1)
            ]
            [
                fd(
                    [
                        (gx + 0.0011 * math.cos(a), gy + 0.0062 - 0.0385 - 0.0085 * k + 0.0011 * math.sin(a))
                        for a in [j * 1.05 for j in range(6)]
                    ],
                    (0.88, 0.86, 0.80),
                    l + 0.0005,
                )
                for k in range(5)
            ]
            R = 0.0150
            F = lambda x, y: (gx + x * R, gy + 0.002 + y * R)
            hc = (0.13, 0.075, 0.045)
            O = smooth_closed(
                [
                    F(*p)
                    for p in (
                        (-1.18, -0.95),
                        (-1.30, 0.1),
                        (-1.18, 1.0),
                        (-0.55, 1.60),
                        (0.55, 1.60),
                        (1.18, 1.0),
                        (1.30, 0.1),
                        (1.18, -0.95),
                        (0.55, -1.12),
                        (-0.55, -1.12),
                    )
                ],
                3,
            )
            blob(
                t,
                O,
                lambda u, v: fade(
                    tuple(
                        x
                        * (
                            0.60
                            + 0.95
                            * max(0, math.exp(-((((u - gx) / R + 0.35) / 0.45) ** 2) - (((v - gy) / R - 0.75) / 0.45) ** 2))
                            + 0.35 * nz((u - gx) * 420, v * 40)
                            - 0.25 * max(0, (u - gx) / R - 0.2)
                        )
                        for x in hc
                    )
                ),
                (gx, gy + 0.006),
                6,
                l + 0.0008,
            )
            [
                pline(
                    t,
                    [F(x * 0.35, 1.45), F(x * 0.85, 0.6), F(x * 1.0, -0.2), F(x * 0.95, -1.02)],
                    0.00045,
                    fade(tuple(q_ * 1.7 for q_ in hc)),
                    l + 0.0012,
                )
                for x in (-0.95, -0.6, -0.28, 0.05, 0.36, 0.68, 0.98)
            ]
            [
                fd(
                    [(gx + e * 0.001, gy - 0.0660), (gx + e * 0.0120, gy - 0.0600), (gx + e * 0.0125, gy - 0.0715)],
                    (0.80, 0.74, 0.66),
                    l + 0.0007,
                )
                for e in (-1, 1)
            ]
            fd(
                [(gx - 0.0022, gy - 0.0635), (gx + 0.0022, gy - 0.0635), (gx + 0.0022, gy - 0.0685), (gx - 0.0022, gy - 0.0685)],
                (0.70, 0.64, 0.56),
                l + 0.0009,
            )
        part(n, nm)
    chips(g, (-W / 2, -0.014, H / 2), (W / 2, -0.014, H / 2), (0, -1, 0), (0, 0, 1), 4, 0.008, 0.002, "wood_pale", 1)
    show_only("girl" if os.environ.get("TURN") else "girl_turned")
    done(g, "photo_family", 9500, wall=True, views=("face", "front"), shots=[shot("close", (0, -0.30, -0.01), (0, 0, -0.01))])


# ---------------------------------------------------------------- the clock
def clock_tall():
    """Long-case clock, 2.0 m: plinth on bracket feet, narrow trunk with a glazed door (pendulum and weights), hood with pillars and an arched top. Hands: rotation 0 is twelve o'clock."""
    g = new(0.35, dust=0.22)
    m = "mahogany_wood"
    md = "walnut_wood"
    q = random.Random(4)
    for x in (-1, 1):  # feet
        g.box((0.10, 0.022, 0.07), (x * 0.185, -0.128, 0.035), m, b=0.006)
        g.box((0.022, 0.09, 0.07), (x * 0.224, -0.09, 0.035), m, b=0.006)
        g.box((0.03, 0.03, 0.07), (x * 0.21, 0.11, 0.035), m)
    g.box((0.48, 0.27, 0.020), (0, 0, 0.080), m, b=0.006)
    g.box((0.45, 0.25, 0.37), (0, 0, 0.275), m, b=0.004, cut=0.5)
    g.box((0.34, 0.010, 0.27), (0, -0.128, 0.275), md, b=0.004)
    [g.box((0.36, 0.014, 0.018), (0, -0.128, 0.275 + s * 0.14), m, b=0.004) for s in (-1, 1)]
    [g.box((0.018, 0.014, 0.28), (s * 0.175, -0.128, 0.275), m, b=0.004) for s in (-1, 1)]
    g.box((0.42, 0.245, 0.022), (0, 0, 0.470), m, b=0.008)
    g.box((0.38, 0.225, 0.018), (0, 0, 0.490), m, b=0.006)
    # trunk: a box open at the front, door frame with glass
    z0, z1 = 0.50, 1.36
    zc, h = (z0 + z1) / 2, z1 - z0
    [g.box((0.018, 0.20, h), (s * 0.151, 0, zc), m, cut=0.6) for s in (-1, 1)]
    g.box((0.30, 0.012, h), (0, 0.094, zc), md, cut=0.6)
    [g.box((0.045, 0.020, h), (s * 0.1375, -0.092, zc), m, b=0.003, cut=0.6) for s in (-1, 1)]
    g.box((0.23, 0.020, 0.07), (0, -0.092, z0 + 0.035), m, b=0.003)
    g.box((0.23, 0.020, 0.06), (0, -0.092, z1 - 0.03), m, b=0.003)
    dz0, dz1 = z0 + 0.075, z1 - 0.065
    [g.box((0.036, 0.018, dz1 - dz0), (s * 0.094, -0.103, (dz0 + dz1) / 2), m, b=0.004, cut=0.6) for s in (-1, 1)]
    [g.box((0.152, 0.018, 0.040), (0, -0.103, z), m, b=0.004) for z in (dz0 + 0.02, dz1 - 0.02)]
    g.lathe([(0.008, -0.004), (0.011, 0)], (0.094, -0.112, 0.98), "brass", 10, "Y", cap=(1, 0))
    g.box((0.003, 0.001, 0.010), (0.094, -0.1165, 0.979), "black_crackle")
    [
        g.lathe([(0.005, z - 0.022), (0.005, z + 0.022)], (-0.114, -0.108, 0), "brass", 7, cap=(1, 1))
        for z in (dz0 + 0.08, dz1 - 0.08)
    ]
    [
        g.lathe(
            [
                (0.013, z0 + 0.06),
                (0.0155, z0 + 0.075),
                (0.0125, z0 + 0.085),
                (0.0125, z1 - 0.085),
                (0.0155, z1 - 0.075),
                (0.013, z1 - 0.06),
            ],
            (s * 0.156, -0.096, 0),
            md,
            9,
            cap=(1, 1),
        )
        for s in (-1, 1)
    ]
    # weights on their lines
    for x, zt in ((-0.052, 0.88), (0.052, 1.02)):
        g.pipe([(x, 0.030, z1), (x, 0.030, zt + 0.13)], 0.0012, "steel_worn", 4)
        g.lathe(
            [
                (0, zt - 0.13),
                (0.021, zt - 0.127),
                (0.0225, zt - 0.12),
                (0.0225, zt + 0.08),
                (0.018, zt + 0.092),
                (0.005, zt + 0.10),
                (0.005, zt + 0.13),
            ],
            (x, 0.030, 0),
            "brass",
            14,
        )
    # hood
    g.box((0.40, 0.235, 0.020), (0, 0, 1.370), m, b=0.007)
    g.box((0.46, 0.26, 0.022), (0, 0, 1.392), m, b=0.008)
    hz0, hz1 = 1.403, 1.815
    hc = (hz0 + hz1) / 2
    hh = hz1 - hz0
    [g.box((0.018, 0.225, hh), (s * 0.196, 0.0, hc), m) for s in (-1, 1)]
    g.box((0.38, 0.012, hh + 0.05), (0, 0.106, hc + 0.02), md)
    fy = -0.108
    cz = 1.600
    R = 0.142
    ar = lambda x: hz1 + 0.055 * math.cos(math.pi * x / 0.42) ** 1 if abs(x) < 0.21 else hz1  # arched front
    X = [-0.200 + 0.40 * i / 20 for i in range(21)]
    # face frame with a round opening
    O = []
    I = []
    for i in range(40):
        a = 2 * math.pi * i / 40 + math.pi / 4
        c, s = math.cos(a), math.sin(a)
        I.append((R * c, fy, cz + R * s))
        k = 1 / max(abs(c), abs(s))
        px, pz = 0.170 * k * c, 0.170 * k * s
        O.append((px, fy, cz + pz))
    g.strip([O + [O[0]], I + [I[0]]], m)
    g.strip(
        [[(x, y + 0.0, z) for x, y, z in I + [I[0]]], [(x * 0.965, y + 0.022, cz + (z - cz) * 0.965) for x, y, z in I + [I[0]]]],
        "gold_brass",
    )
    g.quad((-0.20, fy, hz0), (0.20, fy, hz0), (0.20, fy, cz - 0.170), (-0.20, fy, cz - 0.170), m)
    [
        g.quad(
            (min(s * 0.17, s * 0.2), fy, cz - 0.17),
            (max(s * 0.17, s * 0.2), fy, cz - 0.17),
            (max(s * 0.17, s * 0.2), fy, cz + 0.17),
            (min(s * 0.17, s * 0.2), fy, cz + 0.17),
            m,
        )
        for s in (-1, 1)
    ]
    g.strip([[(x, fy, cz + 0.17) for x in X], [(x, fy, ar(x) + 0.03) for x in X]], m)
    prof = [(-0.012, 0), (-0.012, 0.018), (-0.030, 0.030), (-0.034, 0.050), (-0.020, 0.056), (0.12, 0.056)]
    g.strip([[(x * (0.205 - min(d, 0)) / 0.2, fy + d, ar(x) + 0.02 + z) for x in X] for d, z in prof], md)
    [
        g.strip(
            [
                [(s * (0.205 - d * (1 if d < 0 else 0)), y, hz1 + 0.02 + z) for y in (fy + min(d, 0), 0.112)][::s]
                for d, z in prof[:5]
            ],
            md,
        )
        for s in (-1, 1)
    ]
    g.strip([[(x, 0.112, hz0) for x in X], [(x, 0.112, ar(x) + 0.076) for x in X]][::-1], md)
    g.strip([[(x, fy + 0.118, ar(x) + 0.076) for x in X], [(x, 0.112, ar(x) + 0.076) for x in X]], md)
    [
        g.lathe(
            [
                (0.017, hz0),
                (0.017, hz0 + 0.014),
                (0.0125, hz0 + 0.022),
                (0.0135, hz0 + 0.05),
                (0.0115, hz1 - 0.045),
                (0.0170, hz1 - 0.030),
                (0.0170, hz1 - 0.005),
            ],
            (s * 0.190, fy - 0.018, 0),
            md,
            10,
            cap=(1, 1),
        )
        for s in (-1, 1)
    ]
    g.lathe(
        [(0.010, 0), (0.018, 0.008), (0.024, 0.026), (0.018, 0.044), (0.006, 0.052), (0.004, 0.072), (0, 0.078)],
        (0, -0.09, ar(0) + 0.072),
        "gold_brass",
        11,
        cap=(1, 0),
    )
    [
        g.lathe(
            [(0.008, 0), (0.014, 0.006), (0.019, 0.020), (0.013, 0.034), (0, 0.046)],
            (s * 0.185, -0.09, hz1 + 0.074),
            "gold_brass",
            10,
            cap=(1, 0),
        )
        for s in (-1, 1)
    ]
    # dial
    dy = fy + 0.022
    k = hung(g, 0, cz, dy - 0.0, 0, 0.27, 0.27)
    g.lathe([(0, 0), (0.02, 0), (0.08, 0), (0.139, 0)], (0, dy, cz), "china_dial", 40, "Y")
    k.l = 0.0008
    g.lathe([(R * 0.965, -0.0005), (R * 0.93, -0.0005)][::1], (0, dy, cz), "gold_brass", 40, "Y")

    def arc(r, t, mm):
        k.ink([(r * math.cos(2 * math.pi * j / 48), r * math.sin(2 * math.pi * j / 48)) for j in range(49)], t, mm)

    arc(0.122, 0.0010, "ink")
    arc(0.115, 0.0008, "ink")
    arc(0.078, 0.0009, "ink")
    [
        k.ink(
            [(0.115 * math.cos(a), 0.115 * math.sin(a)), (0.122 * math.cos(a), 0.122 * math.sin(a))],
            0.0011 if j % 5 else 0.0030,
            "ink",
        )
        for j, a in enumerate([j * math.pi / 30 for j in range(60)])
    ]
    for i, t in enumerate("XII I II III IIII V VI VII VIII IX X XI".split()):  # Roman numerals, feet to the middle
        a = math.pi / 2 - i * math.pi / 6
        ux, uy = math.cos(a), math.sin(a)
        tx_, ty = uy, -ux
        wd = {"I": 0.0060, "V": 0.0125, "X": 0.0125}
        tot = sum(wd[c] for c in t)
        u = -tot / 2
        Pt = lambda u_, r: (ux * r + tx_ * u_, uy * r + ty * u_)
        for c in t:
            w = wd[c]
            r0, r1 = 0.083, 0.110
            if c == "I":
                k.ink([Pt(u + w / 2, r0), Pt(u + w / 2, r1)], 0.0026, "ink")
            elif c == "V":
                k.ink([Pt(u + 0.0015, r1), Pt(u + w / 2, r0)], 0.0030, "ink")
                k.ink([Pt(u + w / 2, r0), Pt(u + w - 0.0015, r1)], 0.0014, "ink")
            else:
                k.ink([Pt(u + 0.0015, r1), Pt(u + w - 0.0015, r0)], 0.0030, "ink")
                k.ink([Pt(u + 0.0015, r0), Pt(u + w - 0.0015, r1)], 0.0014, "ink")
            u += w
        k.ink([Pt(-tot / 2, 0.110), Pt(tot / 2, 0.110)], 0.0009, "ink")
        k.ink([Pt(-tot / 2, 0.083), Pt(tot / 2, 0.083)], 0.0009, "ink")
    k.type("T. COLE", 0, -0.048, 0.0085, "ink", mono=False, align="C", bold=0.12, wob=0)
    k.type("MENDED 1962", 0, -0.060, 0.0048, "ink_soft", mono=False, align="C", bold=0.13, wob=0)
    [
        k.ink(
            [(0.009 * j * s, 0.040 + 0.010 * math.sin(j)), (0.009 * (j + 1) * s, 0.040 + 0.010 * math.sin(j + 1))],
            0.0012,
            "china_gold_ink",
        )
        for j in range(5)
        for s in (-1, 1)
    ]
    g.lathe([(0.0035, -0.0010), (0.0028, -0.006)][::-1], (0.050, dy, cz - 0.030), "ink_soft", 8, "Y", cap=(1, 0))
    g.lathe([(0.0035, -0.0010), (0.0028, -0.006)][::-1], (-0.050, dy, cz - 0.030), "ink_soft", 8, "Y", cap=(1, 0))

    def hand_(L_, w, y, nm, spade):
        n = G()
        P = (
            [(-0.0022 * w, -0.018), (0.0022 * w, -0.018), (0.0016 * w, L_ * 0.52)]
            + (
                [(0.0090, L_ * 0.62), (0.0085, L_ * 0.72), (0.0015, L_ * 0.80)]
                if spade
                else [(0.0048, L_ * 0.60), (0.0010, L_ * 0.70)]
            )
            + [(0, L_)]
        )
        P = P + [(-a, b) for a, b in P[-2:1:-1]]
        N = len(P)
        n.add(
            [(a, y, cz + b) for a, b in P] + [(a, y + 0.0014, cz + b) for a, b in P],
            [tuple(range(N)), tuple(range(2 * N - 1, N - 1, -1))] + [(i, i + N, (i + 1) % N + N, (i + 1) % N) for i in range(N)],
            "ink",
        )
        n.lathe([(0.0075, -0.0012), (0.0085, 0.0014)] if 1 else 0, (0, y, cz), "ink", 12, "Y", cap=(1, 0))
        part(n, nm, (0, y, cz))

    hand_(0.072, 1.3, dy - 0.0050, "hand_h", True)
    hand_(0.112, 1.0, dy - 0.0085, "hand_m", False)
    g.lathe([(0.0035, -0.0125), (0.0045, -0.010), (0.0045, 0)], (0, dy, cz), "gold_brass", 9, "Y", cap=(1, 0))
    # pendulum, hangs from inside the hood
    py = -0.045
    pz = 1.46
    n = G()
    n.box((0.010, 0.0015, 0.60), (0, py, pz - 0.30), "oak_wood")
    n.lathe(
        [(0, -0.016), (0.030, -0.0135), (0.050, -0.005), (0.053, 0), (0.050, 0.005), (0.030, 0.0135), (0, 0.016)],
        (0, py, pz - 0.64),
        "brass_bright",
        24,
        "Y",
    )
    n.box((0.012, 0.003, 0.10), (0, py, pz - 0.64), "brass")
    n.lathe([(0.007, pz - 0.715), (0.007, pz - 0.703)], (0, py, 0), "brass", 8, cap=(1, 1))
    part(n, "pendulum", (0, py, pz))
    aged(
        lambda p, nn, su, c: (
            lerp(
                c,
                (c[0] * 1.6, c[1] * 1.4, c[2] * 1.2),
                max(0, min(0.45, 0.7 * math.exp(-(((p.x - 0.094) / 0.05) ** 2) - ((p.z - 0.98) / 0.12) ** 2))),
            )
            if su == 5 and p.y < -0.09
            else None
        )
    )
    chips(g, (-0.225, -0.125, 0.10), (-0.225, -0.125, 0.44), (0, -1, 0), (-1, 0, 0), 5, 0.012, 0.004, "wood_pale", 2)
    [scuffs(g, q, 4, -0.2, 0.1, (0.12, 0.20), -0.125, -1, ("wood_pale", "wood_dark"))]
    marker("at_dial", (0, fy - 0.02, cz))
    col("col_a", (0.48, 0.28, 1.95), (0, 0, 0.975))
    done(
        g,
        "clock_tall",
        11000,
        views=("front", "face"),
        shots=[shot("dial", (0.12, -0.62, 1.68), (0, 0, 1.62)), shot("trunk", (0.15, -0.85, 1.05), (0, 0, 0.95))],
    )


# ---------------------------------------------------------------- the kitchen
def home_table():
    """Chrome and laminate kitchen table of the 1950s, laid for three. The plate at the front is turned over."""
    g = new(0.3, dust=0.06, low=0.05)
    W, D, Z = 1.22, 0.80, 0.755
    m = "chrome_bright"
    O = rloop(W, D, 0.09, Z, k=6)
    g.add(O, [tuple(range(len(O)))], "formica_dial")
    g.strip([[(x, y, z - 0.030) for x, y, z in O], [(x, y, z - 0.024) for x, y, z in O]], "formica_edge_dial", False, True)
    ring = lambda e, z: [(x * (1 + e / (W / 2)), y * (1 + e / (D / 2)), z) for x, y, _ in O]
    g.strip(
        [
            ring(0, Z - 0.034),
            ring(0.004, Z - 0.034),
            ring(0.004, Z - 0.027),
            ring(0.001, Z - 0.025),
            ring(0.004, Z - 0.023),
            ring(0.004, Z - 0.013),
            ring(0.001, Z - 0.011),
            ring(0.004, Z - 0.009),
            ring(0.004, Z - 0.001),
            ring(0, Z + 0.0008),
            ring(-0.004, Z),
        ],
        m,
        False,
        True,
    )
    g.add([(x, y, Z - 0.034) for x, y, z in O], [tuple(range(len(O)))[::-1]], "wood_dark")
    s = flat(g, 0, 0, Z, 0, W - 0.06, D - 0.06)
    s.l = 0.0004
    q = random.Random(6)  # the little broken lines of the pattern
    for _ in range(70):
        u, v, a = q.uniform(-0.55, 0.55), q.uniform(-0.35, 0.35), q.uniform(0, 6.28)
        s.ink(
            [(u, v), (u + 0.022 * math.cos(a), v + 0.022 * math.sin(a))],
            0.0022,
            ("formica_edge_dial", "china_dial", "china_blue_ink")[_ % 3],
        )
    for x in (-1, 1):
        for y in (-1, 1):
            g.pipe(
                fillet(
                    [
                        (x * (W / 2 - 0.14), y * (D / 2 - 0.12), Z - 0.05),
                        (x * (W / 2 - 0.08), y * (D / 2 - 0.07), Z - 0.14),
                        (x * (W / 2 - 0.045), y * (D / 2 - 0.045), 0.02),
                    ],
                    0.06,
                ),
                0.0145,
                m,
                9,
            )
            g.lathe(
                [(0.017, 0), (0.020, 0.004), (0.018, 0.03)],
                (x * (W / 2 - 0.045), y * (D / 2 - 0.045), 0),
                "rubber",
                9,
                cap=(1, 1),
            )
        g.box((0.03, D - 0.30, 0.045), (x * (W / 2 - 0.15), 0, Z - 0.058), "formica_edge_dial")
    [g.box((W - 0.32, 0.022, 0.045), (0, y * (D / 2 - 0.13), Z - 0.058), "formica_edge_dial") for y in (-1, 1)]
    z = Z + 0.0012

    def place(x, y, a, flip=False, cup_=True, sm=1.0):
        k = G()
        k.box((0.40, 0.29, 0.0015), (0, 0, 0.0008), "curtain_a_fabric")
        [k.box((0.40, 0.006, 0.0006), (0, e * 0.125, 0.0018), "cloth_red_fabric") for e in (-1, 1)]
        dish(k, 0, 0.0, 0.0018, 0.118 * sm, rim="china_gold_ink", flip=flip)
        cutlery(k, -0.150, 0, 0.0018, "fork", 0, L=0.18 * sm)
        cutlery(k, 0.145, 0, 0.0018, "knife", 0, L=0.185 * sm)
        cutlery(k, 0.168, 0.0, 0.0018, "spoon", 0, L=0.155 * sm)
        if cup_:
            cup(k, 0.150, 0.175, -0.0, rim="china_gold_ink", a=-0.5, tea="wax_brown_ink" if cup_ == 2 else None, h=0.060)
        else:
            tumbler(k, 0.150, 0.165, 0, 0.030, 0.10)
            k.lathe([(0.0262, 0.012), (0.0272, 0.050), (0, 0.050)], (0.150, 0.165, 0), "milk_ink", 12)
        put(g, k, turned((x, y, z), a))

    place(-0.0, -0.245, 0, True)
    place(-0.03, 0.245, math.pi, cup_=2)
    place(-0.43, 0.0, -math.pi / 2, cup_=False, sm=0.92)
    # the middle of the table: jug, salt and pepper, butter, a bowl with two apples; on the empty side a newspaper with the crossword and a pencil
    g.lathe(
        [
            (0.040, 0),
            (0.043, 0.004),
            (0.052, 0.05),
            (0.045, 0.10),
            (0.036, 0.135),
            (0.041, 0.160),
            (0.038, 0.160),
            (0.033, 0.135),
            (0.042, 0.10),
            (0.048, 0.05),
            (0, 0.012),
        ],
        (0.08, 0.03, z),
        "milk_ink",
        18,
        cap=(1, 0),
    )
    cable(
        g,
        [(0.119, 0.03, z + 0.145), (0.158, 0.03, z + 0.135), (0.158, 0.03, z + 0.075), (0.128, 0.03, z + 0.050)],
        0.0055,
        "milk_ink",
        6,
        4,
    )
    g.lathe([(0.0525, 0.046), (0.0525, 0.052)], (0.08, 0.03, z), "china_blue_ink", 18)
    for x, c in ((-0.03, "S"), (-0.065, "P")):
        g.lathe([(0.017, 0), (0.018, 0.004), (0.013, 0.045), (0.013, 0.050)], (x, 0.055, z), "jar_flint_glass", 10, cap=(1, 1))
        g.lathe([(0.0145, 0.048), (0.0145, 0.058), (0.009, 0.066), (0, 0.067)], (x, 0.055, z), m, 10)
        card(g, x, z + 0.022, 0.055 - 0.0165, 0.012, 0.014, c, 0.007, "paper_white", seed=1)
    k = G()
    k.box((0.16, 0.095, 0.007), (0, 0, 0.0035), "china_dial", b=0.002)
    k.box((0.085, 0.042, 0.028), (-0.012, 0, 0.021), "paper_yellow", b=0.003)
    put(g, k, turned((0.24, -0.055, z), 0.25))
    cutlery(g, 0.305, -0.045, z + 0.008, "knife", 0.35, L=0.16)
    k = G()
    k.box((0.29, 0.20, 0.006), (0, 0, 0.003), "paper_old", b=0.001)
    s = flat(k, 0, 0, 0.0062, 0, 0.29, 0.20, None, 3, 0.7)
    s.l = 0.0003
    s.head("THE VALLEY NEWS", 0.026, 0, 0.080, "ink", 0.012)
    s.rule(-0.138, 0.066, 0.138, 0.066, 0.0010, "ink")
    s.type("SNOW EXPECTED", -0.136, 0.050, 0.0085, "ink", mono=False, bold=0.15, wob=0)
    s.type("STATION WILL OPEN IN SPRING", -0.136, 0.037, 0.0052, "ink", mono=False, bold=0.13, wob=0)
    [
        s.rule(-0.136, 0.026 - 0.006 * i, -0.136 + 0.12 * q.uniform(0.8, 1), 0.026 - 0.006 * i, 0.0014, "print_mid")
        for i in range(18)
    ]
    B = ["11010111", "10011001", "11100111", "01111010", "11011111", "10110011"]
    cs = 0.0165
    for r, row in enumerate(B):
        for c, v in enumerate(row):
            u0, v0 = 0.000 + cs * c, 0.040 - cs * r
            s.rect(u0, v0 - cs, u0 + cs, v0, "paper_white" if v == "1" else "ink", 0.0005)
            s.l = 0.0007
            s.frame(u0, v0 - cs, u0 + cs, v0, 0.0006, "ink")
    s.l = 0.0009
    [
        s.hand(ch, 0.000 + cs * c + 0.0045, 0.040 - cs * 4 - 0.0125, 0.0095, "ink_blue", bold=0.12, slant=0.05)
        for c, ch in enumerate("CL")
    ]
    [
        s.hand(ch, 0.000 + cs * c + 0.0045, 0.040 - cs * 4 - 0.0125, 0.0095, "ink_blue", bold=0.12, slant=0.05)
        for c, ch in ((3, "O"), (4, "C"), (5, "K"))
    ]
    put(g, k, turned((0.435, 0.10, z), -1.25))
    k = G()
    k.pipe([(0, -0.075, 0.0042), (0, 0.070, 0.0042)], 0.0038, "sticker_yellow_paint", 6)
    k.lathe([(0.0036, -0.075), (0.0008, -0.088)], (0, 0, 0.0042), "pine_wood", 6, "Y")
    k.lathe([(0.0040, 0.070), (0.0040, 0.078)], (0, 0, 0.0042), "match_red_ink", 6, "Y", cap=(1, 1))
    put(g, k, turned((0.36, 0.22, z + 0.0065), 0.6))
    marker("at_plate", (0, -0.245, z + 0.03))
    col("col_a", (W, D, Z), (0, 0, Z / 2))
    done(g, "home_table", 13000, views=("front",), shots=[shot("top", (0.05, -1.0, 1.65), (0, 0, 0.76))])


def home_dresser():
    """Painted kitchen dresser 1.2 x 1.95: cupboard with two doors, two drawers, open shelves with plates on edge, cups on hooks."""
    g = new(0.4, dust=0.12)
    W, D = 1.20, 0.46
    m = "dresser_plastic"
    H1 = 0.88
    g.box((W - 0.04, D - 0.06, 0.07), (0, 0.01, 0.035), "wood_dark")
    g.box((W, D, 0.80 - 0.07), (0, 0.005, 0.07 + 0.365), m, cut=0.6)
    g.box((W + 0.04, D + 0.04, 0.032), (0, -0.005, H1 - 0.05), "oak_wood", b=0.006, cut=0.6)
    Z = H1 - 0.034
    f = -D / 2 + 0.005
    for s in (-1, 1):
        k = G()
        joinery(
            k,
            0.55,
            0.60,
            0.020,
            [(-0.275 + 0.065, 0.275 - 0.065, 0.065 + 0.02, 0.60 - 0.065, "panel")],
            m,
            z0=0.02,
            back=False,
            inset=0.008,
        )
        put(g, k, turned((s * 0.285, f - 0.010, 0.075), 0))
        g.lathe(
            [(0.0, -0.030), (0.013, -0.027), (0.015, -0.020), (0.006, -0.012), (0.006, 0)],
            (s * 0.045, f - 0.020, 0.44),
            "brass",
            10,
            "Y",
        )
        hinges_ = [(s * 0.555, z) for z in (0.17, 0.58)]
        [g.lathe([(0.005, z - 0.022), (0.005, z + 0.022)], (x, f - 0.018, 0), "brass", 7, cap=(1, 1)) for x, z in hinges_]
        drawer(g, s * 0.285, f - 0.012, 0.755, 0.55, 0.115, m, "brass")
        chips(
            g,
            (s * 0.285 - 0.27, f - 0.021, 0.813),
            (s * 0.285 + 0.27, f - 0.021, 0.813),
            (0, -1, 0),
            (0, 0, 1),
            4,
            0.012,
            0.004,
            "wood_pale",
            s + 3,
        )
        chips(
            g,
            (s * 0.018, f - 0.020, 0.12),
            (s * 0.018, f - 0.020, 0.64),
            (0, -1, 0),
            (-s, 0, 0),
            5,
            0.012,
            0.002,
            "wood_pale",
            s + 8,
        )
        blot(g, (s * 0.07, f - 0.0202, 0.45), (0, -1, 0), 0.045, "cream_dark_paint", 10, 3 + s, 1.5)
    y1 = 0.225
    sd = 0.25
    ZT = 1.93
    [g.box((0.022, sd, ZT - Z), (s * (W / 2 - 0.011), y1 - sd / 2, (ZT + Z) / 2), m, b=0.003, cut=0.6) for s in (-1, 1)]
    [g.box((W / 7 - 0.004, 0.012, ZT - Z), (-W / 2 + W / 7 * (i + 0.5), y1 - 0.006, (ZT + Z) / 2), m) for i in range(7)]
    g.box((W + 0.05, sd + 0.04, 0.028), (0, y1 - sd / 2 - 0.01, ZT), m, b=0.008)
    g.box((W - 0.04, 0.020, 0.075), (0, y1 - sd + 0.010, ZT - 0.050), m, b=0.004)
    SH = (1.22, 1.55)
    for z in SH:
        g.box((W - 0.044, sd - 0.02, 0.020), (0, y1 - sd / 2 + 0.005, z), m, b=0.003, cut=0.6)
        g.box((W - 0.044, 0.010, 0.012), (0, y1 - 0.085, z + 0.016), m)
    q = random.Random(9)
    for z, r, xs, rim in (
        (SH[0] + 0.010, 0.118, (-0.43, -0.16, 0.11, 0.40), "china_blue_ink"),
        (SH[1] + 0.010, 0.100, (-0.44, -0.22, 0.0, 0.23), "china_blue_ink"),
    ):  # plates lean against the back; one place is empty
        for i, x in enumerate(xs):
            if z > 1.5 and i == 2:
                continue
            k = G()
            dish(k, 0, 0, 0, r, rim=rim, n=20)
            [
                k.add(
                    [(r * 0.50 * math.cos(a + o), r * 0.50 * math.sin(a + o), 0.0063) for o in (-0.12, 0, 0.12)]
                    + [(r * 0.36 * math.cos(a), r * 0.36 * math.sin(a), 0.0063)],
                    [(0, 1, 2, 3)],
                    "china_blue_ink",
                )
                for a in [j * 0.785 for j in range(8)]
            ]
            put(
                g,
                k,
                Matrix.Translation((x, y1 - 0.070, z + r * 0.985))
                @ Matrix.Rotation(math.pi / 2 - 0.20, 4, "X")
                @ Matrix.Rotation(q.random(), 4, "Z"),
            )
    g.lathe(
        [
            (0.034, 0),
            (0.040, 0.006),
            (0.050, 0.045),
            (0.046, 0.085),
            (0.030, 0.105),
            (0.030, 0.112),
            (0.010, 0.118),
            (0.012, 0.128),
            (0, 0.134),
        ],
        (0.45, y1 - 0.13, SH[1] + 0.010),
        "china_dial",
        16,
        cap=(1, 0),
    )
    cable(
        g,
        [(0.495, y1 - 0.13, SH[1] + 0.055), (0.545, y1 - 0.14, SH[1] + 0.075), (0.560, y1 - 0.145, SH[1] + 0.105)],
        0.0075,
        "china_dial",
        7,
        4,
    )
    for i, x in enumerate(
        (-0.44, -0.29, -0.14, 0.01, 0.16, 0.31, 0.46)
    ):  # cups on hooks under the upper shelf; one hook is empty
        g.pipe(
            fillet(
                [
                    (x, y1 - sd + 0.045, SH[1] - 0.010),
                    (x, y1 - sd + 0.045, SH[1] - 0.030),
                    (x, y1 - sd + 0.030, SH[1] - 0.034),
                    (x, y1 - sd + 0.028, SH[1] - 0.020),
                ],
                0.008,
            ),
            0.0018,
            "brass",
            5,
        )
        if i == 4:
            continue
        k = G()
        cup(k, 0, 0, 0, 0.036, 0.058, a=math.pi / 2, saucer=False)
        put(
            g,
            k,
            Matrix.Translation((x, y1 - sd + 0.045 - 0.006, SH[1] - 0.030 - 0.052))
            @ Matrix.Rotation(-1.15 + q.uniform(-0.12, 0.12), 4, "X")
            @ Matrix.Rotation(q.uniform(-0.2, 0.2), 4, "Y")
            @ Matrix.Translation((0, -0.050, -0.030)),
        )
    # on the top: tins, a biscuit jar, a letter behind it, a small radio-shaped bread bin
    for x, r, h, t, mm in (
        (-0.47, 0.052, 0.15, "FLOUR", "cream_dark_paint"),
        (-0.345, 0.046, 0.125, "SUGAR", "cream_dark_paint"),
        (-0.235, 0.040, 0.10, "TEA", "cream_dark_paint"),
    ):
        g.lathe([(r, 0), (r, h * 0.80)], (x, 0.10, Z), mm, 16, cap=(1, 1))
        g.lathe([(r * 1.03, h * 0.78), (r * 1.03, h * 0.95), (r * 0.9, h), (0, h)], (x, 0.10, Z), "red_worn_paint", 16)
        label(g, x, 0.10, Z + h * 0.42, r, r * 1.5, h * 0.26, (t,), 0.017, "paper_white", seed=2)
    k = G()
    s_ = 0.40
    pr = [(-0.12, 0), (0.12, 0), (0.12, 0.10), (0.08, 0.165), (-0.02, 0.185), (-0.09, 0.15), (-0.12, 0.08)]
    V = [(x, y, z) for x in (-s_ / 2, s_ / 2) for y, z in pr]
    n = 7
    k.add(
        V,
        [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)],
        "enamel",
    )
    k.box((0.12, 0.016, 0.016), (0, -0.115, 0.075), "plastic_black", b=0.004)
    s = Sheet(k, (0, -0.1062, 0.115), (1, 0, 0), (0, 0.42, 1), 0.2, 0.05)
    s.l = 0.0008
    s.type("BREAD", 0, -0.011, 0.024, "red_worn_paint", mono=False, align="C", bold=0.15, wob=0)
    put(g, k, turned((0.25, 0.07, Z), 0))
    s = hung(g, 0.02, Z + 0.075, y1 - 0.030, 0.06, 0.105, 0.145, None, 4, 0.5)
    s.body("paper_white")
    s.hand("Back late.\nDo not wait\nfor me.\n      T.", -0.044, 0.040, 0.0125, "ink_blue", gap=1.9)
    streaks(g, -0.5, 0.5, 0.70, f - 0.0006, 3, 0.08, 0.010, "ink_stain", 3)
    col("col_a", (W + 0.04, D + 0.04, 0.88), (0, 0, 0.44))
    col("col_b", (W, 0.27, 1.94), (0, 0.10, 0.97))
    done(g, "home_dresser", 13500, views=("front", "face"), shots=[shot("plates", (0.35, -1.0, 1.55), (0.0, 0, 1.40))])


def home_stove():
    """Enamel gas range about 1955: 0.76 wide, four burners with iron grates, oven and grill door, back panel with a clock that stands at 03:20, a kettle."""
    g = new(0.4, dust=0.12)
    W, D, H = 0.76, 0.64, 0.92
    e = "range_white_plastic"
    q = random.Random(5)
    f = -D / 2
    g.box((W - 0.06, D - 0.08, 0.09), (0, 0.02, 0.045), "steel_dark")
    g.box((W, D - 0.03, H - 0.12), (0, 0.015, 0.09 + (H - 0.12) / 2), e, b=0.006, cut=0.6)
    # top: pressed sheet with a raised rim, black spots where it chipped
    g.box((W + 0.01, D, 0.030), (0, 0, H - 0.015), e, b=0.010)
    for x, y, r in ((-0.19, -0.15, 0.075), (0.19, -0.15, 0.090), (-0.19, 0.13, 0.090), (0.19, 0.13, 0.075)):
        g.lathe([(r * 1.45, 0.0008), (r * 1.32, -0.0005), (0, -0.0005)], (x, y, H + 0.0014), "steel_dark", 20)
        g.lathe(
            [(r * 0.52, 0.002), (r * 0.55, 0.012), (r * 0.50, 0.018), (r * 0.30, 0.020), (0, 0.020)], (x, y, H), "iron_steel", 14
        )
        [
            g.box(
                (0.0040, 0.0030, 0.004),
                (x + r * 0.555 * math.cos(a), y + r * 0.555 * math.sin(a), H + 0.0095),
                "black_crackle",
                rot=(0, 0, a),
            )
            for a in [k * math.pi / 5 for k in range(10)]
        ]
        g.pipe(
            [
                (x + r * 1.38 * math.cos(a), y + r * 1.38 * math.sin(a), H + 0.028)
                for a in [2 * math.pi * k / 16 for k in range(16)]
            ],
            0.0052,
            "iron_steel",
            5,
            closed=True,
        )
        for k in range(4):
            a = k * math.pi / 2 + 0.785
            c, s = math.cos(a), math.sin(a)
            g.box(
                (r * 1.0, 0.008, 0.010), (x + c * r * 0.90, y + s * r * 0.90, H + 0.0285), "iron_steel", rot=(0, 0, a), b=0.0015
            )
            g.box((0.010, 0.010, 0.028), (x + c * r * 1.38, y + s * r * 1.38, H + 0.014), "iron_steel")
    # front panel with five knobs, doors
    g.box((W - 0.01, 0.030, 0.105), (0, f + 0.002, H - 0.085), e, b=0.008)
    K = (-0.30, -0.19, 0, 0.19, 0.30)
    for i, x in enumerate(K):
        r = 0.022 if i != 2 else 0.028
        z = H - 0.085
        g.lathe([(r * 1.25, -0.002), (r * 1.25, 0)], (x, f - 0.013, z), "chrome_bright", 16, "Y", cap=(1, 0))
        g.lathe([(r * 0.72, -0.030), (r, -0.026), (r, -0.003)], (x, f - 0.013, z), "bakelite_ink", 14, "Y", cap=(1, 0))
        g.box((r * 0.42, 0.010, r * 1.9), (x, f - 0.045, z), "bakelite_ink", b=0.002, rot=(0, (0, 0.0, 0.9, 0, 0)[i], 0))
        g.box((0.0022, 0.001, r * 0.6), (x, f - 0.0508, z + r * 0.5), "china_dial")
        s = hung(g, x, z, f - 0.0132, 0, 0.09, 0.1)
        s.type("OFF", 0, r * 1.45, 0.0055, "ink_red", mono=False, align="C", bold=0.15, wob=0)
    z0, z1 = 0.215, 0.755
    zc = (z0 + z1) / 2
    g.box((W - 0.05, 0.040, z1 - z0), (0, f - 0.002, zc), e, b=0.012, cut=0.5)
    g.box((0.40, 0.006, 0.22), (0, f - 0.0225, zc + 0.03), "chrome_bright", b=0.002)
    g.box((0.37, 0.004, 0.19), (0, f - 0.0245, zc + 0.03), "screen_glass")
    [
        g.pipe(
            [(-0.18, f - 0.0270 + 0.0, zc - 0.04 + 0.045 * k), (0.18, f - 0.0270, zc - 0.04 + 0.045 * k)], 0.0015, "steel_worn", 4
        )
        for k in range(4)
    ]
    g.pipe(
        fillet(
            [
                (-0.27, f - 0.020, z1 - 0.052),
                (-0.27, f - 0.062, z1 - 0.052),
                (0.27, f - 0.062, z1 - 0.052),
                (0.27, f - 0.020, z1 - 0.052),
            ],
            0.02,
        ),
        0.010,
        "chrome_bright",
        9,
    )
    g.box((W - 0.05, 0.036, 0.105), (0, f - 0.001, 0.150), e, b=0.010)
    g.pipe(
        fillet([(-0.13, f - 0.018, 0.158), (-0.13, f - 0.044, 0.158), (0.13, f - 0.044, 0.158), (0.13, f - 0.018, 0.158)], 0.015),
        0.007,
        "chrome_bright",
        8,
    )
    [g.box((W - 0.05, 0.004, 0.006), (0, f + 0.014, z), "black_crackle") for z in (0.2075, 0.762)]
    # back panel with clock and two shakers
    g.box((W, 0.070, 0.235), (0, D / 2 - 0.040, H + 0.115), e, b=0.014)
    g.box((W - 0.10, 0.006, 0.10), (0, D / 2 - 0.077, H + 0.135), "chrome_bright", b=0.002)
    g.box((W - 0.13, 0.004, 0.080), (0, D / 2 - 0.0795, H + 0.135), "formica_dial")
    cy = D / 2 - 0.082
    g.lathe([(0.050, -0.004), (0.055, 0)], (0, cy, H + 0.135), "chrome_bright", 22, "Y")
    g.lathe([(0.050, -0.002), (0, -0.002)][::-1], (0, cy, H + 0.135), "china_dial", 22, "Y")
    s = hung(g, 0, H + 0.135, cy - 0.0025, 0, 0.1, 0.1)
    s.l = 0.0002
    [
        s.type(
            str((i - 1) % 12 + 1),
            0.038 * math.sin(i * math.pi / 6) + 0.0006,
            0.038 * math.cos(i * math.pi / 6) - 0.0035,
            0.0068,
            "ink",
            mono=False,
            align="C",
            bold=0.14,
            wob=0,
        )
        for i in range(12)
    ]
    s.l = 0.0006
    for a, L, t in ((math.pi / 2 - (3 + 20 / 60) * math.pi / 6, 0.022, 0.0026), (math.pi / 2 - 20 * math.pi / 30, 0.032, 0.0016)):
        s.ink([(0, 0), (L * math.cos(a), L * math.sin(a))], t, "ink")
    for x, t in ((-0.24, "SALT"), (0.24, "PEPPER")):
        g.lathe(
            [(0.022, 0), (0.024, 0.006), (0.021, 0.060), (0.023, 0.064), (0.019, 0.082), (0, 0.085)],
            (x, D / 2 - 0.045, H + 0.2325),
            "milk_ink",
            12,
            cap=(1, 0),
        )
        label(g, x, D / 2 - 0.045, H + 0.265, 0.0225, 0.034, 0.016, (t,), 0.008, "paper_white", seed=1)
    # kettle on the big burner, a cloth over the oven rail
    kx, ky, kz = 0.19, -0.15, H + 0.034
    g.lathe(
        [
            (0.082, 0),
            (0.094, 0.006),
            (0.098, 0.03),
            (0.088, 0.075),
            (0.060, 0.108),
            (0.036, 0.118),
            (0.036, 0.122),
            (0.030, 0.130),
            (0, 0.133),
        ],
        (kx, ky, kz),
        "kettle_ink",
        22,
        cap=(1, 0),
    )
    g.lathe([(0, 0.155), (0.010, 0.150), (0.011, 0.140), (0.005, 0.132)][::-1], (kx, ky, kz), "bakelite_ink", 9)
    [
        g.pipe(
            [
                (kx + 0.080 * math.cos(2.4), ky + 0.080 * math.sin(2.4), kz + 0.050),
                (kx + 0.125 * math.cos(2.4), ky + 0.125 * math.sin(2.4), kz + 0.085),
                (kx + 0.150 * math.cos(2.4), ky + 0.150 * math.sin(2.4), kz + 0.120),
            ],
            0.015,
            "kettle_ink",
            8,
            r2=0.009,
        )
    ]
    P = [
        (kx + 0.075 * math.cos(2.4) * c, ky + 0.075 * math.sin(2.4) * c, kz + 0.115 + h)
        for c, h in ((1.0, -0.02), (1.05, 0.06), (0.6, 0.115), (-0.6, 0.115), (-1.05, 0.06), (-1.0, -0.02))
    ]
    g.pipe(fillet(P, 0.03), 0.0055, "steel_worn", 6)
    g.pipe(P[2:4], 0.011, "bakelite_ink", 8)
    for a, zz, m_, sg in ((-0.205, 0.0, "cloth_white_fabric", 1),):
        rows = []
        for v, (dy, dz) in enumerate(
            (
                (0.010, -0.20),
                (0.012, -0.10),
                (0.013, -0.01),
                (0.0, 0.0125),
                (-0.0125, 0),
                (-0.016, -0.06),
                (-0.018, -0.16),
                (-0.016, -0.27),
                (-0.018, -0.33),
            )
        ):
            rows.append(
                [
                    (
                        a + 0.075 * (u - 1) * (1 + 0.0 * v) + 0.003 * math.sin(v + u),
                        f - 0.062 + dy + 0.004 * math.sin(u * 2.2 + v * 0.4) * (v not in (2, 3, 4)),
                        z1 - 0.052 + dz,
                    )
                    for u in [i / 3 for i in range(7)]
                ]
            )
        g.strip(rows, m_, True)
        [
            g.strip(
                [
                    [
                        (x, y - 0.0012, z + dz)
                        for x, y, z in [tuple((rows[7][i][j] * (1 - t) + rows[6][i][j] * t) for j in range(3)) for i in range(7)]
                    ]
                    for dz, t in ((0, t0), (0, t0 + 0.10))
                ],
                "cloth_red_fabric",
            )
            for t0 in (0.15, 0.40, 0.65)
        ]
    [
        blot(g, (x, y, H + 0.0002), (0, 0, 1), r, "black_crackle", 8, i, 1.0, 0.0006)
        for i, (x, y, r) in enumerate(((-0.33, -0.29, 0.012), (0.35, 0.02, 0.008), (0.02, -0.25, 0.006)))
    ]
    [drip(g, (x, f - 0.0225, z1 - 0.02), (0, -1, 0), 0.10, 0.010, "ink_coffee", i) for i, x in enumerate((-0.32, 0.31))]
    chips(
        g,
        (-W / 2 + 0.03, f - 0.022, z0 + 0.01),
        (W / 2 - 0.03, f - 0.022, z0 + 0.01),
        (0, -1, 0),
        (0, 0, -1),
        4,
        0.015,
        0.006,
        "steel_dark",
        3,
    )
    col("col_a", (W, D + 0.05, H + 0.03), (0, 0, (H + 0.03) / 2))
    col("col_b", (W, 0.09, 1.18), (0, D / 2 - 0.04, 0.59))
    done(g, "home_stove", 13000, views=("front", "face"), shots=[shot("top", (0.35, -1.0, 1.75), (0, 0, 0.95))])


def home_window():
    """Sash window 1.10 x 1.35 with evening light: frame and sill, thin curtains on a brass rod, a plant that nobody watered. Back at y 0, origin in the middle."""
    g = new(0.25, dust=0.12, low=0)
    W, H = 0.90, 1.10
    m = "door_white_plastic"
    [g.box((0.085, 0.024, H + 0.17), (s * (W / 2 + 0.0425), -0.012, 0), m, b=0.004, cut=0.6) for s in (-1, 1)]
    g.box((W + 0.24, 0.030, 0.105), (0, -0.015, H / 2 + 0.060), m, b=0.005)
    g.box((W + 0.27, 0.050, 0.022), (0, -0.020, H / 2 + 0.122), m, b=0.006)
    g.box((W + 0.26, 0.130, 0.028), (0, -0.065, -H / 2 - 0.004), m, b=0.006)
    g.box((W + 0.16, 0.022, 0.085), (0, -0.011, -H / 2 - 0.060), m, b=0.005)
    [g.box((0.030, 0.022, H), (s * (W / 2 - 0.015), -0.008, 0), m, cut=0.6) for s in (-1, 1)]
    for z0, z1, y in ((0, H / 2, -0.006), (-H / 2 + 0.01, 0.030, -0.014)):
        zc = (z0 + z1) / 2
        h = z1 - z0
        [g.box((0.045, 0.014, h), (s * (W / 2 - 0.050), y, zc), m, b=0.003) for s in (-1, 1)]
        [g.box((W - 0.09, 0.014, 0.042), (0, y, z), m, b=0.003) for z in (z0 + 0.021, z1 - 0.021)]
        g.box((0.020, 0.012, h - 0.06), (0, y, zc), m, b=0.003)
    g.lathe([(0.016, -0.006), (0.018, 0)], (0, -0.021, 0.022), "brass", 12, "Y", cap=(1, 0))
    g.box((0.045, 0.010, 0.010), (0.012, -0.030, 0.024), "brass", b=0.003)
    chips(
        g,
        (-W / 2 - 0.10, -0.13, -H / 2 + 0.010),
        (W / 2 + 0.10, -0.13, -H / 2 + 0.010),
        (0, -1, 0),
        (0, 0, 1),
        8,
        0.018,
        0.006,
        "wood_pale",
        2,
    )
    aged(
        lambda p, n, su, c: (
            lerp(
                c,
                (c[0] * 0.70, c[1] * 0.56, c[2] * 0.36),
                max(0, min(0.7, 0.25 + 0.8 * nz(p.x * 4, p.z * 4) + (0.35 if p.z < -H / 2 + 0.05 else 0))),
            )
            if su == 19
            else None
        )
    )
    # the light outside: a low sun behind hills, seen through old panes
    P = G()
    X0, X1 = -W / 2 + 0.03, W / 2 - 0.03
    B = [
        (-H / 2, "sky_e_glow"),
        (-0.30, "sky_e_glow"),
        (-0.16, "sky_d_glow"),
        (0.02, "sky_c_glow"),
        (0.22, "sky_b_glow"),
        (0.42, "sky_a_glow"),
        (H / 2, None),
    ]
    [P.quad((X0, -0.0010, a), (X1, -0.0010, a), (X1, -0.0010, b), (X0, -0.0010, b), c) for (a, c), (b, _) in zip(B, B[1:])]
    s = hung(P, 0, 0, -0.0012, 0, W, H)
    s.l = 0.0004
    s.fill(
        [(-0.14 + 0.052 * math.cos(a), -0.255 + 0.052 * math.sin(a)) for a in [k * 0.3142 for k in range(20)]], "flame_core_glow"
    )
    s.l = 0.0008
    hl = lambda f, mm, l: s.g.strip(
        [
            [s.P(X0 + (X1 - X0) * i / 24, -H / 2 + 0.01, l) for i in range(25)],
            [s.P(X0 + (X1 - X0) * i / 24, f(i / 24), l) for i in range(25)],
        ],
        mm,
    )
    hl(lambda t: -0.27 + 0.045 * math.sin(t * 5 + 1) + 0.02 * math.sin(t * 13), "hill_b_ink", 0.0008)
    hl(lambda t: -0.36 + 0.05 * math.sin(t * 4 + 4) + 0.012 * math.sin(t * 23), "hill_ink", 0.0012)
    s.l = 0.0015
    [
        s.fill([(x - 0.020 * k, -0.36 + h_), (x + 0.020 * k, -0.36 + h_), (x, -0.36 + h_ + 0.12 * k)], "hill_ink")
        for x, k, h_ in ((0.18, 1.0, 0.00), (0.215, 0.8, 0.0), (0.29, 1.2, -0.01), (-0.33, 0.9, 0.01))
    ]
    s.rect(0.055, -0.385, 0.058, -0.30, "hill_ink")
    s.fill([(0.02, -0.385), (0.09, -0.385), (0.09, -0.350), (0.055, -0.325), (0.02, -0.350)], "hill_ink")
    s.rect(0.040, -0.372, 0.050, -0.358, "flame_core_glow", 0.0019)
    part(P, "pane", (0, 0, 0))
    # curtains, drawn to the sides
    zt = H / 2 + 0.045
    g.pipe([(-W / 2 - 0.14, -0.075, zt), (W / 2 + 0.14, -0.075, zt)], 0.007, "brass", 8)
    [
        g.lathe([(0, -0.020), (0.013, -0.012), (0.013, 0.004), (0.007, 0.010)], (s * (W / 2 + 0.15), -0.075, zt), "brass", 9, "X")
        for s in (-1, 1)
    ]
    [g.pipe([(s * (W / 2 + 0.10), -0.024, zt), (s * (W / 2 + 0.10), -0.075, zt)], 0.005, "brass", 6) for s in (-1, 1)]
    for s in (-1, 1):
        rows = []
        for j in range(12):
            t = j / 11
            z = zt + 0.012 - t * 1.20
            pinch = 1 - 0.52 * math.exp(-(((t - 0.62) / 0.17) ** 2))
            r = []
            for i in range(29):
                u = i / 28
                x = s * (W / 2 + 0.105 - (u * 0.33 * pinch))
                r.append(
                    (
                        x,
                        -0.075
                        - 0.004
                        - (0.017 + 0.010 * t) * math.sin(u * 2 * math.pi * 6.5 + 0.5 * math.sin(t * 3)) * (0.55 + 0.45 * pinch),
                        z + 0.010 * math.sin(u * 9) * (t == 1),
                    )
                )
            rows.append(r)
        g.strip(rows[::-1] if s < 0 else [r[::-1] for r in rows[::-1]], "curtain_a_fabric", True)
        g.strip(
            (
                [[(x, y - 0.0012, z) for x, y, z in rows[-1]], [(x, y - 0.0012, z) for x, y, z in rows[-2]]]
                if s < 0
                else [[(x, y - 0.0012, z) for x, y, z in rows[-1]][::-1], [(x, y - 0.0012, z) for x, y, z in rows[-2]][::-1]]
            ),
            "curtain_b_fabric",
            True,
        )
        zz = zt + 0.012 - 0.62 * 1.2
        band(
            g,
            [
                (s * (W / 2 + 0.125), -0.052, zz + 0.01),
                (s * (W / 2 + 0.115), -0.112, zz - 0.004),
                (s * (W / 2 + 0.02), -0.115, zz - 0.010),
                (s * (W / 2 - 0.075), -0.075, zz + 0.004),
                (s * (W / 2 - 0.06), -0.040, zz + 0.008),
            ][::s],
            (0, 0, 0.030),
            0.003,
            "curtain_b_fabric",
            True,
        )
    # pot on the sill
    px = 0.20
    zz = -H / 2 + 0.010
    g.lathe(
        [(0.030, 0), (0.040, 0.058), (0.045, 0.058), (0.045, 0.072), (0.040, 0.072), (0.037, 0.062), (0, 0.060)],
        (px, -0.085, zz),
        "terra_clay",
        14,
        cap=(1, 0),
    )
    g.lathe([(0.047, 0), (0.052, 0.010), (0.049, 0.010), (0.044, 0.004)], (px, -0.085, zz), "terra_clay", 14, cap=(1, 0))
    g.lathe([(0.0385, 0.0635), (0, 0.0660)], (px, -0.085, zz), "earth", 12)
    q = random.Random(3)
    for i in range(9):
        a = i * 0.70
        L = q.uniform(0.05, 0.10)
        lean = q.uniform(0.5, 1.2)
        c, s_ = math.cos(a), math.sin(a) * 0.55
        P0 = V3((px + c * 0.006, -0.085 + s_ * 0.006, zz + 0.065))
        P1 = P0 + V3((c * L * 0.35 * lean, s_ * L * 0.35 * lean, L * 0.95))
        P2 = P1 + V3((c * L * 0.42 * lean, s_ * L * 0.42 * lean, -L * 0.30 * lean))
        g.pipe([P0, P1, P2], 0.0012, "leaf_b_needle", 4)
        d = (P2 - P1).normalized()
        w = d.cross(V3((0, 0, 1))).normalized() * 0.013
        T = P2 + d * 0.045 + V3((0, 0, -0.018))
        g.add(
            [P2, P2 + (T - P2) * 0.45 + w, T, P2 + (T - P2) * 0.45 - w, P2 + (T - P2) * 0.45 + V3((0, 0, 0.004))],
            [(0, 3, 4), (0, 4, 1), (4, 3, 2), (4, 2, 1)],
            ("leaf_a_needle", "leaf_b_needle")[i % 2],
        )
    [
        g.add(
            [
                (px + 0.09 + 0.05 * i, -0.09 + 0.02 * i, zz + 0.0005),
                (px + 0.105 + 0.05 * i, -0.097 + 0.02 * i, zz + 0.004),
                (px + 0.125 + 0.05 * i, -0.086 + 0.02 * i, zz + 0.0005),
                (px + 0.106 + 0.05 * i, -0.080 + 0.02 * i, zz + 0.002),
            ],
            [(0, 1, 2, 3)],
            "leaf_b_needle",
        )
        for i in range(2)
    ]
    marker("at_light", (0, -0.25, 0.0))
    done(g, "home_window", 8500, wall=True, views=("face", "front"))


run(
    [
        archive_desk,
        cabinet_tower,
        door_alone,
        matches,
        photo_family,
        clock_tall,
        home_table,
        home_dresser,
        home_stove,
        home_window,
    ]
)
