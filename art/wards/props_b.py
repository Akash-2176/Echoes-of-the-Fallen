"""The Wards, second part: Helen's room, the chapel, the treatment rooms, the big things along the walls.
References (looked at or read only, nothing copied; no brands): electroplexy machines of the 1950s to 70s and cast-iron radiators and pews on commons.wikimedia.org;
continuous baths with canvas covers: photographs of American state hospitals described by the National Library of Medicine; folding ward screens, linen hampers, iron cots: general knowledge of hospital catalogues 1930 to 1970."""

import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _wards import *

add_cols(
    [
        ("doll_skin_fabric", "C9B296", "matte"),
        ("doll_hair_wool", "4A3122", "matte"),
        ("doll_dress_fabric", "6F8576", "matte"),
        ("doll_apron_fabric", "CFC8B6", "matte"),
        ("doll_shoe_fabric", "2C2826", "matte"),
        ("thread_ink", "2A2522", "matte"),
        ("stuffing_wool", "D8D0BC", "matte"),
        ("screen_cloth_fabric", "A9BBAE", "matte"),
        ("hymn_red_leather", "5E2420", "gloss"),
        ("hymn_blue_leather", "2B3A4C", "gloss"),
        ("dry_flower_needle", "8A7350", "matte"),
        ("case_leather", "2A2725", "gloss"),
        ("panel_cream_ink", "EDE4C8", "gloss"),
        ("rubber_red_plastic", "7C3B30", "matte"),
        ("gauze_fabric", "D9D4C4", "matte"),
        ("radiator_paint", "C9C5B4", "gloss"),
        ("hamper_fabric", "9FA08E", "matte"),
        ("gown_fabric", "A8B6BC", "matte"),
        ("lid_card", "D9D2BC", "matte"),
        ("neon_off_glass", "7E3F28", "gloss"),
    ]
)
fN = (0, -1, 0)


# ---------------------------------------------------------------- Helen's room
def bed_child():
    """Iron cot 1.60 x 0.78 with a patchwork quilt, the sheet turned down, a name card with stars drawn on it."""
    g = new(0.55, dust=0.16)
    L, W = 1.62, 0.78
    hw, y0, y1 = iron_bed(g, L, W, 0.92, 0.70, "cream_paint", bars=6, wheels=False)
    q = random.Random(8)
    dent = lambda x, y: -0.020 * math.exp(-((x / 0.15) ** 2) - ((y - 0.10) / 0.40) ** 2)
    T = mattress(g, hw, y0, y1, 0.42, lambda x, y: 0.525 + dent(x, y), stripes=False)
    pillow(g, 0.0, y1 - 0.20, 0.56, 0.32, 0.530, 0.11, dent=0.035)
    # sheet at the head end, folded back over the quilt
    top = lambda x, y: 0.531 + dent(x, y)
    yt = y1 - 0.40

    def over(x, y, z0):
        d = abs(x) - hw
        s = 1 if x > 0 else -1
        return (
            (x, y, top(x, y) + z0)
            if d <= 0
            else (
                s * (hw + 0.012 + 0.036 * min(1, d / 0.05) + 0.009 * math.sin(y * 17 + s) * min(1, d / 0.05) + 0.02 * d),
                y,
                top(hw, y) + z0 - d,
            )
        )

    xs = (
        [-hw - 0.20, -hw - 0.10, -hw - 0.03, -hw]
        + [-hw + 2 * hw * i / 8 for i in range(1, 8)]
        + [hw, hw + 0.03, hw + 0.10, hw + 0.20]
    )
    g.strip(
        [
            [over(x, y, z) for x in xs]
            for y, z in (
                (yt - 0.15, 0.010),
                (yt - 0.148, 0.019),
                (yt - 0.07, 0.022),
                (yt + 0.01, 0.018),
                (yt + 0.06, 0.004),
                (yt + 0.20, 0.002),
            )
        ],
        "linen_white_fabric",
        True,
    )
    # the quilt: 9 x 10 patches, each stuffed a little; the near corner (x > 0, foot) lies folded over
    M = ("quilt_a_fabric", "quilt_d_fabric", "quilt_b_fabric", "quilt_c_fabric", "quilt_d_fabric", "quilt_e_fabric")
    D = 0.27
    U = [-hw - D + (2 * hw + 2 * D) * i / 9 for i in range(10)]
    ya, yb = y0 - 0.02, yt - 0.02
    V = [ya + (yb - ya) * j / 9 for j in range(10)]

    def pt(u, v, h):
        x, y, z = over(u, v, 0.006 + h)
        d = max(0, abs(u) - hw)
        return (x + (1 if u > 0 else -1) * (h * 0.9 if d > 0 else 0), y, z - (h * 0.9 if d > 0 else 0) + 0.006 * nz(u * 7, v * 7))

    for i in range(9):
        for j in range(9):
            m = M[(i * 2 + j * 3 + (i * j) % 2 + (1 if q.random() < 0.15 else 0)) % 6]
            u0, u1, v0, v1 = U[i], U[i + 1], V[j], V[j + 1]
            rows = [
                [
                    pt(
                        u0 + (u1 - u0) * a,
                        v0 + (v1 - v0) * b,
                        (0.013 * math.sin(math.pi * a) ** 0.6 * math.sin(math.pi * b) ** 0.6 if 0 < a < 1 and 0 < b < 1 else 0),
                    )
                    for a in (0, 0.25, 0.5, 0.75, 1)
                ]
                for b in (0, 0.25, 0.5, 0.75, 1)
            ]
            g.strip(rows, m, True)
            if (i + j) % 4 == 0:
                c = V3(rows[2][2])
                n = (V3(rows[2][3]) - c).cross(V3(rows[3][2]) - c).normalized()
                [
                    g.pipe([c + n * 0.001, c + n * 0.012 + V3((0.006 * k, 0.004 * k, -0.004))], 0.0011, "cloth_red_fabric", 3)
                    for k in (-1, 1)
                ]
    for u in (-hw - D, hw + D):
        e = [pt(u, ya + (yb - ya) * k / 14, 0) for k in range(15)]
        g.pipe(e, 0.006, "quilt_a_fabric", 5)
    g.pipe([pt(U[0] + (U[-1] - U[0]) * k / 16, ya, 0) for k in range(17)], 0.006, "quilt_a_fabric", 5)
    aged(
        lambda p, n, su, c: lerp(c, [0.30 * c[0] + 0.55 * c[1] + 0.15 * c[2] + 0.02] * 3, 0.34) if su == 11 else None
    )  # washed a hundred times
    stain(0.0, y0 + 0.35, 0.14, 0.20, 0.5)
    # foot board: name card, scratched stars
    y = -L / 2 + 0.02
    g.box((0.26, 0.004, 0.12), (0, y - 0.018, 0.60), "cream_paint", b=0.001)
    [g.pipe([(s * 0.10, y - 0.020, 0.655), (s * 0.10, y - 0.018, 0.695)], 0.0035, "steel_worn", 5) for s in (-1, 1)]
    k = card(g, 0, 0.60, y - 0.0202, 0.235, 0.095, "", None, "paper_old", seed=4)
    k.l = 0.0008
    k.hand("Helen", -0.10, -0.004, 0.032, "wax_blue_ink", bold=0.12, wob=0.9, slant=0.05)
    k.type("MARSH  AGE 9", -0.10, -0.034, 0.0085, "ink", mono=False, bold=0.13)
    for u, v, r in ((0.055, 0.020, 0.012), (0.085, -0.010, 0.009), (0.088, 0.030, 0.006)):
        k.ink(
            [
                (u + r * math.cos(math.pi / 2 + a * 4 * math.pi / 5), v + r * math.sin(math.pi / 2 + a * 4 * math.pi / 5))
                for a in range(6)
            ],
            0.0016,
            "wax_yellow_ink",
        )
    marker("at_chart", (0, y - 0.03, 0.60))
    col("col_a", (W + 0.04, L, 0.62), (0, 0, 0.31))
    done(g, "bed_child", 9500, views=("front", "left"), shots=[shot("foot", (0.35, -1.7, 1.15), (0, -0.5, 0.58))])


def doll():
    """A cloth doll, 0.25 high as it sits (0.40 long): calico body, wool plaits, one button eye gone and only the thread left, mended knee."""
    g = new(0.35, dust=0.14, low=0.03)
    sk = "doll_skin_fabric"
    q = random.Random(2)
    # legs forward, feet falling outwards; one knee is patched
    for s in (-1, 1):
        P = [
            (s * 0.030, 0.0, 0.026),
            (s * 0.036, -0.045, 0.031),
            (s * 0.043, -0.085, 0.026),
            (s * 0.050, -0.092, 0.027),
            (s * 0.056, -0.150, 0.022),
        ]
        [g.pipe(p, 0.021, sk, 9, r2=0.018) for p in (P[:3],)]
        g.pipe(P[2:], 0.0175, sk, 9, r2=0.0155)
        f = V3(P[-1])
        g.pipe([f + V3((0, 0.020, 0.0)), f], 0.0185, "doll_apron_fabric", 9)
        ball(g, f + V3((s * 0.007, -0.014, 0.014)), 0.021, "doll_shoe_fabric", 10, 6, (0.85, 1.0, 1.45))
        g.pipe(
            [f + V3((-s * 0.012, -0.004, 0.017)), f + V3((0, -0.010, 0.023)), f + V3((s * 0.014, -0.004, 0.017))],
            0.0022,
            "doll_shoe_fabric",
            4,
        )
    g.quad((0.034, -0.074, 0.0475), (0.050, -0.076, 0.0475), (0.049, -0.060, 0.0500), (0.035, -0.058, 0.0500), "quilt_a_fabric")
    for k in range(5):
        g.pipe([(0.033 + 0.0038 * k, -0.077, 0.0482), (0.034 + 0.0038 * k, -0.072, 0.0490)], 0.0006, "thread_ink", 3)
    ball(g, (0, 0.012, 0.075), 0.050, "doll_dress_fabric", 12, 7, (0.92, 0.72, 1.35), 0.10)
    # dress: skirt spread over the thighs
    rows = []
    for t, (r, z) in enumerate(((0.036, 0.116), (0.046, 0.098), (0.060, 0.074), (0.078, 0.050), (0.094, 0.020))):
        rows.append(
            [
                (
                    (
                        r * math.cos(a) * (1.02 if t < 4 else 1.08) * (1 + 0.05 * math.sin(a * 9) * (t > 1)),
                        0.010
                        + r * math.sin(a) * (1.10 if math.sin(a) < 0 else 0.62) * (1 + 0.05 * math.sin(a * 9 + 1) * (t > 1)),
                        max(
                            0.004,
                            z
                            + (
                                0.028
                                * max(0, -math.sin(a)) ** 1.5
                                * (t - 1)
                                * 0.34
                                * (0.55 + 0.45 * abs(math.cos(a * 1.0 + 0.0)))
                                if t > 1
                                else 0
                            )
                            + 0.003 * math.sin(a * 9) * (t > 2),
                        ),
                    )
                )
                for a in [2 * math.pi * j / 36 for j in range(36)]
            ]
        )
    g.strip(rows[::-1], "doll_dress_fabric", True, True)
    g.pipe([V3(p) + V3((0, 0, 0.001)) for p in rows[-1]], 0.0022, "doll_apron_fabric", 4, closed=True)
    # apron with an H stitched on it
    ap = [
        [
            (
                x * (0.030 + 0.012 * t),
                0.010 - (0.0505, 0.066, 0.086)[t] * 1.0 - 0.0035,
                (0.100, 0.080, 0.0635)[t] + 0.0045 - 0.004 * abs(x),
            )
            for x in (-1, -0.5, 0, 0.5, 1)
        ]
        for t in range(3)
    ]
    g.strip(ap[::-1], "doll_apron_fabric", True)
    g.pipe(
        [(0.038 * math.cos(a), 0.010 + 0.030 * math.sin(a) - 0.003, 0.113) for a in [2 * math.pi * j / 16 for j in range(16)]],
        0.0035,
        "doll_apron_fabric",
        5,
        closed=True,
    )
    H_ = lambda x, z: (x, 0.010 - 0.0505 - 0.0045 - (0.105 - z) * 0.72, z + 0.0025)
    [
        g.pipe([H_(*a), H_(*b)], 0.0011, "cloth_red_fabric", 4)
        for a, b in (((-0.008, 0.097), (-0.008, 0.082)), ((0.008, 0.097), (0.008, 0.082)), ((-0.008, 0.0895), (0.008, 0.0895)))
    ]
    # arms hang down, mitten hands
    for s in (-1, 1):
        P = [(s * 0.034, 0.012, 0.130), (s * 0.052, 0.006, 0.108), (s * 0.066, -0.010, 0.080), (s * 0.068, -0.036, 0.056)]
        g.pipe(P[:2], 0.0185, "doll_dress_fabric", 9, r2=0.021)
        g.pipe(P[1:], 0.0135, sk, 8, r2=0.0115)
        ball(g, V3(P[-1]) + V3((0, -0.009, -0.006)), 0.0145, sk, 8, 5, (0.9, 1.15, 0.8))
    # head, leaning; hair of wool; face stitched with thread
    c = V3((0.006, -0.002, 0.196))
    R = Euler((0.16, 0.10, 0.10)).to_matrix()
    hp = lambda x, y, z: c + R @ V3((x, y, z))
    g.pipe([(0, 0.006, 0.132), hp(0, 0.004, -0.040)], 0.017, sk, 9)
    ball(g, c, 0.050, sk, 16, 10, (0.92, 0.88, 1.06), 0.03, 3, R)
    on = lambda x, z, l=0.0012: hp(x, -((max(1e-6, 1 - (x / 0.046) ** 2 - (z / 0.053) ** 2)) ** 0.5) * 0.044 - l, z)
    [
        g.pipe([on(-0.018 + 0.006 * a * k, 0.006 + 0.006 * b * k, 0.001) for k in (-1, 0, 1)], 0.0010, "thread_ink", 4)
        for a, b in ((1, 1), (1, -1))
    ]
    g.pipe([on(-0.018, 0.004), on(-0.019, -0.006, 0.003), on(-0.0165, -0.016, 0.002)], 0.0007, "thread_ink", 3)
    e = on(0.018, 0.006, 0.001)
    d = (e - c).normalized()
    ex, ey, _ = basis(d)
    g.add(
        [e + (ex * math.cos(a) + ey * math.sin(a)) * 0.0082 for a in [k * 0.5236 for k in range(12)]]
        + [e + d * 0.0026 + (ex * math.cos(a) + ey * math.sin(a)) * 0.0072 for a in [k * 0.5236 for k in range(12)]],
        [(k, (k + 1) % 12, (k + 1) % 12 + 12, k + 12) for k in range(12)] + [tuple(range(12, 24))],
        "bakelite_ink",
    )
    [
        g.pipe(
            [e + d * 0.0028 + (ex * a + ey * b) * 0.0022, e + d * 0.0028 - (ex * a + ey * b) * 0.0022],
            0.0007,
            "doll_apron_fabric",
            3,
        )
        for a, b in ((1, 1), (1, -1))
    ]
    g.pipe([on(-0.013, -0.019), on(-0.006, -0.0235), on(0.003, -0.0240), on(0.012, -0.0195)], 0.0011, "cloth_red_fabric", 4)
    [g.pipe([on(x, -0.0265 - 0.0), on(x + 0.0005, -0.0195)], 0.0006, "thread_ink", 3) for x in (-0.009, -0.003, 0.003, 0.009)]
    [
        blot(g, on(s * 0.027, -0.010, 0.0006), (on(s * 0.027, -0.010) - c), 0.0075, "quilt_a_fabric", 9, 3 + s, 1.0, 0.0006)
        for s in (-1, 1)
    ]
    for j in range(26):  # wool from the parting down over both sides
        t = j / 25
        y = -0.040 + 0.086 * t
        s = 1 if j % 2 else -1
        z = 0.053 * max(0.0, 1 - (y / 0.050) ** 2) ** 0.5
        P = [hp(0, y * 0.93, z + 0.004)] + [
            hp(s * 0.0520 * math.sin(a), y * (0.95 + 0.05 * a), z * math.cos(a) + 0.0035 + (-0.002 if a > 1.2 else 0))
            for a in (0.45, 0.9, 1.35, 1.75)
        ]
        g.pipe(P, 0.0044, "doll_hair_wool", 5)
    ball(g, c + R @ V3((0, 0.012, 0.004)), 0.0505, "doll_hair_wool", 14, 8, (0.95, 0.80, 1.05), 0.05, 9, R)
    for s in (-1, 1):
        P = [
            hp(s * 0.049, 0.012, -0.010),
            hp(s * 0.060, 0.004, -0.030) + V3((0, 0, -0.004)),
            V3((s * 0.062, -0.012, 0.135)),
            V3((s * 0.057, -0.026, 0.108)),
        ]
        [
            g.pipe(
                [p + V3((0.004 * math.cos(k * 2.1 + i * 1.5), 0.004 * math.sin(k * 2.1 + i * 1.5), 0)) for i, p in enumerate(P)],
                0.0052,
                "doll_hair_wool",
                5,
                r2=0.0044,
            )
            for k in range(3)
        ]
        e = P[-1]
        ball(g, e, 0.0072, "cloth_red_fabric", 7, 4, (1, 1, 0.55))
        [g.pipe([e, e + V3((0.004 * k, -0.003, -0.016))], 0.0032, "doll_hair_wool", 4, r2=0.001) for k in (-1, 0, 1)]
    ball(g, (-0.052, 0.020, 0.122), 0.0085, "stuffing_wool", 7, 5, (1.2, 1, 0.8), 0.4)
    done(g, "doll", 5200, views=("front", "face"), shots=[shot("head", (0.10, -0.36, 0.27), (0, 0, 0.17))])


# ---------------------------------------------------------------- screen, linen
def ward_screen():
    """Folding ward screen: three frames of steel tube on small wheels, gathered cloth laced between two rods; one cloth is torn, all are brown at the hem."""
    g = new(0.4, dust=0.12)
    H = 1.70
    q = random.Random(5)
    A = ((-0.33, 0.0, math.radians(180 + 24)), (-0.33, 0.0, 0), (0.33, 0.0, math.radians(-28)))
    PW = 0.66
    ends = []
    for i, (x0, y0, a) in enumerate(A):
        k = G()
        w = 0.64
        c, s_ = math.cos(a), math.sin(a)
        X = lambda u, y, z: (x0 + c * u - s_ * y, y0 + s_ * u + c * y, z)
        k.pipe(
            fillet([(0.015, 0, 0.10), (0.015, 0, H), (w - 0.0, 0, H), (w - 0.0, 0, 0.10)], 0.07, 5),
            0.0115,
            "steel_worn" if 0 else "cream_paint",
            8,
        )
        k.pipe([(0.015, 0, 0.145), (w, 0, 0.145)], 0.008, "cream_paint", 7)
        for z in (H - 0.10, 0.215):
            k.pipe([(0.015, 0, z), (w, 0, z)], 0.0045, "steel_worn", 6)
        [
            chips(
                k, (u, -0.0115, 0.3), (u, -0.0115, 1.5), (0, -1, 0), (1, 0, 0), 4, 0.016, 0.001, "rust_spot", i * 3 + int(u * 9)
            )
            for u in (0.015, w)
        ]
        [
            blot(k, (u, -0.0112, z), (0, -1, 0), 0.008, "rust_spot", 7, i + int(z * 9), 1.6)
            for u in (0.015, w)
            for z in (0.20, 0.42, 1.35)
        ]
        # gathered cloth between the rods, front and back seen
        n = 43
        Z = [0.190, 0.215, 0.235, 0.42, 0.68, 0.95, 1.22, 1.46, 1.58, 1.60, 1.625]
        rows = []
        for z in Z:
            f = (z - 0.215) / 1.385
            amp = 0.006 + 0.011 * max(0, math.sin(math.pi * max(0, min(1, f)))) ** 0.5
            gg = 0.5 if 0.21 < z < 0.22 or 1.595 < z < 1.605 else 1
            rows.append(
                [
                    (
                        0.035 + (w - 0.055) * u,
                        amp * gg * math.sin(u * 2 * math.pi * (11 + i) + 0.9 * math.sin(f * 2 + i) + q.uniform(-0.05, 0.05)),
                        z + 0.004 * math.sin(u * 40) * (z < 0.2),
                    )
                    for u in [j / (n - 1) for j in range(n)]
                ]
            )

        def cloth(R):
            k.strip(R, "screen_cloth_fabric", True)
            k.strip([[(x, y + 0.0012, z) for x, y, z in r][::-1] for r in R], "screen_cloth_fabric", True)

        if i != 2:
            cloth(rows)
        else:  # torn from top to bottom beside a seam: the two edges stand apart
            j0 = 17
            op = [0, 0, 0.006, 0.026, 0.040, 0.026, 0.009, 0, 0, 0, 0]
            Lf = [
                [
                    (x - o * math.exp(-(j0 - j) * 0.9), y - o * 0.9 * math.exp(-(j0 - j) * 0.8), z)
                    for j, (x, y, z) in enumerate(rw[: j0 + 1])
                ]
                for rw, o in zip(rows, op)
            ]
            Rt = [
                [(x + o * 0.7 * math.exp(-j * 0.9), y + o * 0.5 * math.exp(-j * 0.8), z) for j, (x, y, z) in enumerate(rw[j0:])]
                for rw, o in zip(rows, op)
            ]
            cloth(Lf)
            cloth(Rt)
            [
                k.pipe([Lf[a][-1], V3(Lf[a][-1]) + V3((0.012, -0.012, -0.05 - 0.02 * (a % 2)))], 0.0011, "screen_cloth_fabric", 3)
                for a in (3, 4, 5)
            ]
        M = Matrix.Translation((x0, y0, 0)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((0.0, 0, 0))
        put(g, k, M)
        for u in (w,) if i != 1 else (0.015, w):
            p = X(u, 0, 0)
            castor(g, p[0], p[1], 0.10, 0.032, q.uniform(-1.5, 1.5), w=0.018)
        [
            g.lathe([(0.016, z - 0.02), (0.016, z + 0.02)], (x0 + (0 if i != 1 else 0), y0, 0), "steel_worn", 8, cap=(1, 1))
            for z in (0.35, 1.35)
        ]
        col("col_" + "abc"[i], (abs(c) * w + 0.05, abs(s_) * w + 0.06, H), (*X(w / 2, 0, H / 2),))
    # damp climbed the hems, hands made the edges grey
    aged(
        lambda p, n, s, c: (
            lerp(
                c,
                (c[0] * 0.52, c[1] * 0.42, c[2] * 0.30),
                max(
                    0,
                    min(
                        0.85,
                        1.25 * max(0, 1 - (p.z - 0.17) / (0.24 + 0.16 * nz(p.x * 4, p.y * 4 + 3))) + 0.20 * nz(p.x * 3, p.z * 4),
                    ),
                ),
            )
            if s == 11
            else None
        )
    )
    pl = G()
    pl.box((0.10, 0.0015, 0.045), (0, 0, 0), "brass")
    card(pl, 0, 0, -0.0009, 0.09, 0.036, "WARD 2", 0.013, None, "ink")
    put(g, pl, turned((0, -0.0125, H - 0.0), 0))
    done(g, "ward_screen", 9500, views=("front", "face"), shots=[shot("low", (0.9, -1.3, 1.0), (0.45, 0, 0.75))])


def linen_cart():
    """Linen hamper: canvas bag hung in a tube frame on castors, full of sheets and gowns that nobody washed."""
    g = new(0.55, dust=0.18)
    W, D, H = 0.92, 0.58, 0.86
    m = "steel_worn"
    q = random.Random(7)
    lp = rloop(W, D, 0.07, H, k=4)
    g.pipe(lp, 0.0125, m, 8, closed=True)
    lp = rloop(W - 0.02, D - 0.02, 0.07, 0.155, k=4)
    g.pipe(lp, 0.0115, m, 8, closed=True)
    for x in (-1, 1):
        for y in (-1, 1):
            X, Y = x * (W / 2 - 0.018), y * (D / 2 - 0.018)
            g.pipe([(X, Y, 0.13), (X, Y, H)], 0.0115, m, 8)
            castor(g, X, Y, 0.135, 0.05, q.uniform(-2, 2))
        g.pipe(
            fillet(
                [
                    (x * W / 2, -0.16, H - 0.01),
                    (x * (W / 2 + 0.075), -0.16, H + 0.03),
                    (x * (W / 2 + 0.075), 0.16, H + 0.03),
                    (x * W / 2, 0.16, H - 0.01),
                ],
                0.03,
            ),
            0.010,
            m,
            8,
        )
    g.box((W - 0.08, D - 0.08, 0.012), (0, 0, 0.155), "mesh_steel")
    rows = []
    n = 44  # the bag: belly out between the posts, seams at the corners
    for z, b in (
        (0.170, 0.0),
        (0.175, 0.022),
        (0.24, 0.034),
        (0.36, 0.044),
        (0.52, 0.040),
        (0.68, 0.028),
        (0.80, 0.010),
        (0.858, 0.004),
    ):
        R = resample(rloop(W - 0.05, D - 0.05, 0.08, z, k=4), n)
        rows.append(
            [
                (
                    p.x * (1 + b * 2 / W * (1 - (2 * abs(p.x) / W) ** 8) * (abs(p.y) < 0.9 * D / 2 or 1))
                    + 0.004 * nz(p.x * 9, z * 9),
                    p.y * (1 + (b * 2 / D + 0.02 * math.sin(p.x * 21 + z * 4) * (b > 0.02))),
                    z,
                )
                for p in R
            ]
        )
    g.strip(rows, "hamper_fabric", True, True)
    g.strip(
        [
            [(p.x, p.y, H + 0.0145) for p in resample(rloop(W + 0.028, D + 0.028, 0.08, 0, k=4), n)],
            [
                (p.x, p.y, H - 0.085 + 0.006 * math.sin(i * 1.3))
                for i, p in enumerate(resample(rloop(W + 0.040, D + 0.040, 0.08, 0, k=4), n))
            ],
        ][::-1],
        "hamper_fabric",
        True,
        True,
    )
    g.strip(
        [
            [(p.x, p.y, H + 0.0145) for p in resample(rloop(W + 0.028, D + 0.028, 0.08, 0, k=4), n)],
            [(p.x, p.y, H - 0.03) for p in resample(rloop(W - 0.045, D - 0.045, 0.07, 0, k=4), n)],
        ],
        "hamper_fabric",
        True,
        True,
    )
    # stencil on the front
    bul = lambda z: (lambda k: k)(
        0.034 + (0.044 - 0.034) * max(0, min(1, (z - 0.24) / 0.12))
        if z < 0.36
        else 0.044 - 0.004 * (z - 0.36) / 0.16 if z < 0.52 else 0.040 - 0.012 * (z - 0.52) / 0.16
    )
    s = hung(g, 0, 0.47, -D / 2, 0, 0.6, 0.3)
    s.curl = lambda u, v: (D / 2 - 0.025) * (1 + bul(0.47 + v) * 2 / D + 0.02 * math.sin(u * 21 + (0.47 + v) * 4)) - D / 2
    s.l = 0.0045
    s.type("WARD 2", 0, 0.030, 0.075, "ink_soft", mono=False, align="C", bold=0.17, wob=0.05)
    s.type("SOILED LINEN", 0, -0.055, 0.040, "ink_soft", mono=False, align="C", bold=0.16, wob=0.05)
    # heap: lumps of cloth, folds as rolled edges
    nx, ny = 22, 15
    top = (
        lambda x, y: 0.80
        + 0.17 * math.exp(-(((x + 0.06) / 0.30) ** 2) - (y / 0.20) ** 2)
        + 0.055 * nz(x * 7, y * 7, 2)
        + 0.030 * math.sin(x * 23 + y * 9) * math.cos(y * 19 - x * 6)
    )
    for m_, (xa, xb), lift in (("linen_fabric", (-1, 0.18), 0), ("gown_fabric", (0.02, 1), 0.012)):
        g.strip(
            [
                [
                    (
                        (W / 2 - 0.05) * (xa + (xb - xa) * i / nx),
                        (D / 2 - 0.05) * (2 * j / ny - 1),
                        min(
                            1.03,
                            top((W / 2 - 0.05) * (xa + (xb - xa) * i / nx), (D / 2 - 0.05) * (2 * j / ny - 1))
                            + lift
                            - 0.05 * (abs(2 * j / ny - 1) > 0.99),
                        ),
                    )
                    for i in range(nx + 1)
                ]
                for j in range(ny + 1)
            ],
            m_,
            True,
        )
    for x0, mm, sd in ((-0.31, "linen_white_fabric", 1), (0.33, "gown_fabric", 2)):  # pieces that hang over the edge
        rr = random.Random(sd)
        P = [
            (0.12, 0.985),
            (0.02, 0.965),
            (-0.10, 0.945),
            (-0.20, 0.93),
            (-D / 2 + 0.0, 0.895),
            (-D / 2 - 0.035, 0.865),
            (-D / 2 - 0.050, 0.80),
            (-D / 2 - 0.052, 0.74),
            (-D / 2 - 0.056, 0.70 - 0.03 * sd),
        ]
        g.strip(
            [
                [
                    (
                        x0 + (0.10 + 0.012 * k) * (u * 2 - 1) + 0.01 * math.sin(k + u * 3),
                        y - 0.012 * abs(math.sin(u * 7 + k * 0.3 + sd)) * (k > 3),
                        z + 0.012 * math.sin(u * 9 + sd) * (k < 5) + (0.03 * math.sin(u * 5 + sd) if k == 8 else 0),
                    )
                    for u in [i / 12 for i in range(13)]
                ]
                for k, (y, z) in enumerate(P)
            ][::-1],
            mm,
            True,
        )
    [
        g.pipe(
            [
                (0.33 + 0.05 * a, -D / 2 - 0.060, 0.66),
                (0.33 + 0.060 * a, -D / 2 - 0.064, 0.58),
                (0.33 + 0.055 * a, -D / 2 - 0.060, 0.50 + 0.03 * a),
            ],
            0.0035,
            "gown_fabric",
            4,
        )
        for a in (-1, 1)
    ]
    aged(
        lambda p, n, s, c: (
            lerp(
                c,
                (c[0] * 0.55, c[1] * 0.44, c[2] * 0.30),
                max(0, min(0.75, 0.9 * (nz(p.x * 4, p.y * 4, p.z * 4 + 5) - 0.1) + 0.6 * max(0, 1 - (p.z - 0.17) / 0.16))),
            )
            if s == 11
            else None
        )
    )
    col("col_a", (W + 0.04, D + 0.08, 0.95), (0, 0, 0.475))
    done(g, "linen_cart", 7500, views=("front", "top"), shots=[shot("stencil", (0.25, -1.25, 0.95), (0, -0.2, 0.6))])


# ---------------------------------------------------------------- chapel
def pew():
    """Oak bench of 2.2 m: shaped ends, a plank seat worn hollow in three places, a book rail behind the back with hymn books, a number."""
    g = new(0.45, dust=0.26, low=0.10)
    L = 2.20
    m = "oak_wood"
    E = [
        (-0.21, 0),
        (0.24, 0),
        (0.24, 0.06),
        (0.225, 0.10),
        (0.245, 0.50),
        (0.285, 0.86),
        (0.283, 0.93),
        (0.255, 0.965),
        (0.225, 0.945),
        (0.205, 0.88),
        (0.180, 0.70),
        (0.130, 0.615),
        (-0.02, 0.600),
        (-0.13, 0.605),
        (-0.185, 0.585),
        (-0.205, 0.545),
        (-0.195, 0.10),
        (-0.21, 0.06),
    ]
    n = len(E)
    for s in (-1, 1):  # y forward is -y: seat faces -y
        x0, x1 = s * L / 2, s * (L / 2 - 0.045)
        V = [(x0, y, z) for y, z in E] + [(x1, y, z) for y, z in E]
        f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
        f = f if s > 0 else [k[::-1] for k in f]
        g.add(
            V,
            f
            + [((i + 1) % n, i, i + n, (i + 1) % n + n) if s > 0 else (i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)],
            m,
        )
        cx = s * (L / 2 + 0.0008)
        g.lathe(
            (
                [(0.075, -0.0), (0.070, 0.006), (0.058, 0.006), (0.054, 0.001)]
                if s > 0
                else [(0.054, -0.001), (0.058, -0.006), (0.070, -0.006), (0.075, 0)]
            ),
            (cx, 0.03, 0.36),
            m,
            18,
            "X",
        )
        [
            g.box((0.006, 0.016, 0.085), (cx, 0.03, 0.36), "oak_dark_wood", b=0.002),
            g.box((0.006, 0.060, 0.016), (cx, 0.03, 0.372), "oak_dark_wood", b=0.002),
        ]
    W = L - 0.09
    X = [-W / 2 + W * i / 22 for i in range(23)]
    Yy = [-0.200, -0.190, -0.10, 0.0, 0.10, 0.185]
    hol = lambda x, y: 0.014 * sum(math.exp(-(((x - c) / 0.17) ** 2) - ((y + 0.02) / 0.12) ** 2) for c in (-0.68, 0.02, 0.66))
    g.strip([[(x, y, 0.450 - hol(x, y) - (0.008 if y < -0.195 else 0) + 0.12 * max(0, y - 0.1)) for x in X] for y in Yy], m, True)
    g.box((W, 0.385, 0.030), (0, -0.0075, 0.427), m, skip="+z", cut=0.6)
    g.box((W, 0.022, 0.075), (0, -0.165, 0.385), m, b=0.003, cut=0.7)
    g.box((W, 0.03, 0.04), (0, 0.10, 0.10), "oak_dark_wood")
    for z, h in ((0.555, 0.155), (0.725, 0.160), (0.875, 0.115)):
        g.box((W, 0.022, h - 0.004), (0, 0.205 + (z - 0.55) * 0.115, z), m, rot=(-0.115, 0, 0), b=0.003, cut=0.6)
    g.box((W + 0.0, 0.055, 0.028), (0, 0.258, 0.952), m, b=0.009, cut=0.6)
    # book rail behind
    g.box((W, 0.105, 0.016), (0, 0.300, 0.700), m, b=0.002, cut=0.7)
    g.box((W, 0.014, 0.060), (0, 0.349, 0.735), m, b=0.003, cut=0.7)
    [g.box((0.016, 0.10, 0.05), (x, 0.297, 0.672), m) for x in (-0.7, 0, 0.7)]
    for x, mm, a in (
        (-0.62, "hymn_red_leather", 0.10),
        (-0.55, "hymn_blue_leather", -0.12),
        (0.18, "hymn_red_leather", 0.28),
        (0.83, "hymn_blue_leather", 0.0),
    ):
        k = G()
        k.box((0.026, 0.095, 0.145), (0, 0, 0.0725), mm, b=0.002)
        k.box((0.020, 0.003, 0.136), (0, 0.0466, 0.0725), "paper_old")
        k.box((0.020, 0.090, 0.002), (0, 0, 0.1450), "paper_old")
        [k.box((0.0268, 0.0965, 0.002), (0, -0.0006, z), "gold_brass") for z in (0.03, 0.115)]
        put(g, k, Matrix.Translation((x, 0.302, 0.709)) @ Matrix.Rotation(a, 4, "Y") @ Matrix.Rotation(math.pi, 4, "Z"))
    k = G()
    a_, b_ = openbook(k, 0.095, 0.145, "hymn_blue_leather", 0.012, 3, None, "paper_old")  # one lies open on the seat
    for s_, nm, ls in (
        (a_, "41", ("Abide with me", "fast falls the", "eventide.", "The darkness", "deepens. Lord,", "with me abide.")),
        (b_, "42", ("Lead, kindly", "light, amid the", "encircling gloom", "Lead thou me on.", "The night is", "dark.")),
    ):
        s_.type(nm, 0, 0.052, 0.0090, "ink", mono=False, align="C", bold=0.13)
        [s_.type(t, -0.038, 0.034 - 0.0105 * i, 0.0052, "ink", mono=False, bold=0.12) for i, t in enumerate(ls)]
        [s_.rule(-0.038, -0.034 - 0.007 * i, 0.030 - 0.006 * (i % 2), -0.034 - 0.007 * i, 0.0008, "ink_soft") for i in range(3)]
    put(g, k, turned((0.42, -0.06, 0.452), 0.22))
    (
        g.lathe(
            [(0.017, -0.001), (0.017, 0.0015)][::-1] if 0 else [(0.017, -0.0015), (0.017, 0.001)],
            (-L / 2 + 0.0225 + 0, -0.0, 0) if 0 else (L / 2 - 0.022, 0.200, 0.90),
            "brass",
            1 if 0 else 12,
            "Y",
            cap=(1, 0),
        )
        if 0
        else None
    )
    q = random.Random(3)
    aged(
        lambda p, nn, s, c: (
            lerp(c, (c[0] * 1.45, c[1] * 1.32, c[2] * 1.12), min(0.6, hol(p.x, p.y) * 55))
            if s == 5 and 0.42 < p.z < 0.46 and nn.z > 0.8
            else (
                lerp(c, (c[0] * 0.45, c[1] * 0.40, c[2] * 0.34), max(0, min(0.6, 0.35 + nz(p.x * 6, p.z * 3))))
                if s == 5 and p.z > 0.93
                else None
            )
        )
    )
    chips(g, (-W / 2, -0.200, 0.442), (W / 2, -0.200, 0.442), fN, (0, 0, 1), 8, 0.022, 0.002, "wood_pale", 4)
    [
        chips(g, (s * L / 2, -0.205, 0.12), (s * L / 2, -0.200, 0.5), fN, (s, 0, 0), 4, 0.02, 0.002, "wood_pale", s + 3)
        for s in (-1, 1)
    ]
    for x, r in ((-0.30, 0.018), (-0.27, 0.011), (0.72, 0.014)):
        g.lathe([(r, 0), (r * 0.9, 0.0016), (0, 0.002)], (x, -0.09, 0.4505), "candle_ink", 10)
    col("col_a", (L, 0.50, 0.62), (0, 0.02, 0.31))
    col("col_b", (L, 0.14, 0.97), (0, 0.24, 0.485))
    done(g, "pew", 5200, views=("front", "back"), shots=[shot("seat", (0.75, -0.75, 1.05), (0.35, 0, 0.45))])


def altar():
    """The hospital's own altar: a plain table 1.6 x 0.7 with a white cloth and a narrow runner, a wooden cross made in the workshop, an open service book, dead flowers in a medicine glass."""
    g = new(0.45, dust=0.24)
    W, D, H = 1.55, 0.66, 0.93
    m = "pine_wood"
    for x in (-1, 1):
        for y in (-1, 1):
            g.lathe(
                [(0.030, 0), (0.034, 0.05), (0.026, 0.10), (0.032, 0.45), (0.036, 0.72), (0.040, 0.76)],
                (x * (W / 2 - 0.09), y * (D / 2 - 0.08), 0),
                m,
                10,
                cap=(1, 0),
            )
            g.box((0.085, 0.085, 0.16), (x * (W / 2 - 0.09), y * (D / 2 - 0.08), 0.81), m, b=0.004)
    [g.box((W - 0.24, 0.026, 0.11), (0, y * (D / 2 - 0.08), 0.83), m, cut=0.7) for y in (-1, 1)]
    [g.box((0.026, D - 0.22, 0.11), (x * (W / 2 - 0.09), 0, 0.83), m) for x in (-1, 1)]
    g.box((W - 0.20, 0.05, 0.035), (0, 0, 0.20), m, b=0.004, cut=0.7)
    [g.box((0.05, D - 0.18, 0.035), (x * (W / 2 - 0.09), 0, 0.165), m, b=0.004) for x in (-1, 1)]
    g.box((W, D, 0.034), (0, 0, H - 0.018), m, b=0.004, cut=0.6)
    tablecloth(g, W + 0.012, D + 0.012, H, 0.30, "cloth_white_fabric", 26, 20, seed=2, wave=0.012, k=9)
    # runner with a hem and a small cross stitched on the front end
    P = [
        (D / 2 + 0.045, H - 0.22),
        (D / 2 + 0.028, H - 0.02),
        (D / 2 - 0.02, H + 0.0060),
        (0, H + 0.0065),
        (-D / 2 + 0.03, H + 0.0070),
        (-D / 2 - 0.012, H + 0.0055),
        (-D / 2 - 0.040, H - 0.02),
        (-D / 2 - 0.060, H - 0.20),
        (-D / 2 - 0.070, H - 0.40),
    ]
    w = 0.17
    g.strip(
        [[(x * w, y, z + 0.0008 * math.sin(x * 5)) for x in (-1, -0.5, 0, 0.5, 1)] for y, z in P][::-1], "cloth_red_fabric", True
    )
    [
        g.strip(
            [[(x * w, y - 0.0016 if y < 0 else y, z + 0.0016) for x in b] for y, z in P][::-1],
            "gold_brass" if 0 else "quilt_c_fabric",
        )
        for b in ((-0.93, -0.86), (0.86, 0.93))
    ]
    tl = V3((0, -0.0099, -0.2)).normalized()
    s = Sheet(g, (0, -D / 2 - 0.0645, H - 0.285), (1, 0, 0), (0, 0.05, 1), 0.3, 0.2)
    s.l = 0.004
    s.rect(-0.012, -0.075, 0.012, 0.065, "quilt_c_fabric")
    s.rect(-0.045, 0.010, 0.045, 0.032, "quilt_c_fabric", 0.0042)
    [s.rect(-w + 0.008, z, w - 0.008, z + 0.008, "quilt_c_fabric") for z in (-0.100,)]
    z = H + 0.0075  # cross on a stepped foot
    g.box((0.17, 0.12, 0.022), (0, 0.16, z + 0.011), "oak_dark_wood", b=0.003)
    g.box((0.12, 0.085, 0.020), (0, 0.16, z + 0.032), "oak_dark_wood", b=0.003)
    g.box((0.036, 0.026, 0.46), (0, 0.16, z + 0.272), "oak_dark_wood", b=0.004)
    g.box((0.25, 0.022, 0.036), (0, 0.160, z + 0.375), "oak_dark_wood", b=0.004)
    [screw(g, (a, 0.1465, z + 0.375 + b), fN, 0.0035, "brass") for a, b in ((-0.008, 0.008), (0.008, -0.008))]
    k = G()
    a_, b_ = openbook(k, 0.15, 0.215, "leather_black", 0.026, 5, "red_worn_paint", "paper_old")
    a_.type("EVENING PRAYER", 0, 0.082, 0.0078, "ink_red", mono=False, align="C", bold=0.14)
    for i, t in enumerate(
        (
            "Lighten our darkness,",
            "we beseech thee, O Lord;",
            "and by thy great mercy",
            "defend us from all perils",
            "and dangers of this night.",
        )
    ):
        a_.type(t, -0.062, 0.060 - 0.0145 * i, 0.0063, "ink", mono=False, bold=0.12)
    b_.type("FOR THE SICK", 0, 0.082, 0.0078, "ink_red", mono=False, align="C", bold=0.14)
    [b_.rule(-0.060, 0.062 - 0.0115 * i, 0.058 - 0.010 * (i % 3), 0.062 - 0.0115 * i, 0.0011, "ink_soft") for i in range(9)]
    b_.hand("R. Abel   H. Marsh\nC. Reedish", -0.060, -0.062, 0.0085, "ink_blue")
    put(g, k, turned((-0.40, -0.10, z), 0.14))
    # medicine glass with dry stalks, wax where candles stood
    gx, gy = 0.44, 0.08
    g.lathe([(0.030, 0), (0.032, 0.004), (0.034, 0.10), (0.031, 0.10), (0.028, 0.008), (0, 0.008)], (gx, gy, z), "glass", 12)
    q = random.Random(6)
    for i in range(7):
        a = i * 0.95
        r = 0.05 + 0.035 * q.random()
        h = q.uniform(0.22, 0.33)
        e = V3((gx + r * math.cos(a), gy + r * math.sin(a) * 0.8, z + h))
        g.pipe(
            [
                (gx - 0.010 * math.cos(a), gy - 0.010 * math.sin(a), z + 0.012),
                (gx + 0.02 * math.cos(a), gy + 0.02 * math.sin(a), z + 0.10),
                e,
                e + V3((0.022 * math.cos(a), 0.022 * math.sin(a), -0.020)),
            ],
            0.0014,
            "dry_flower_needle",
            4,
        )
        ball(
            g,
            e + V3((0.026 * math.cos(a), 0.026 * math.sin(a), -0.026)),
            0.013,
            "crust_paper" if i % 2 else "dry_flower_needle",
            7,
            4,
            (1, 1, 0.8),
            0.35,
            i,
        )
    [
        g.add(
            [
                (gx + x, gy + y, z + 0.0012),
                (gx + x + 0.010, gy + y - 0.005, z + 0.003),
                (gx + x + 0.020, gy + y + 0.002, z + 0.0012),
                (gx + x + 0.010, gy + y + 0.006, z + 0.002),
            ],
            [(0, 1, 2, 3)],
            "dry_flower_needle",
        )
        for x, y in ((0.05, -0.03), (-0.07, -0.05), (0.02, -0.07), (0.09, 0.03))
    ]
    [
        g.lathe(
            [(r, 0), (r * 0.92, 0.002), (r * 0.4, 0.0035), (0, 0.002)], (x, y, z - 0.001), "candle_ink", 11, wave=lambda j, k_: 0
        )
        for x, y, r in ((-0.62, 0.12, 0.026), (0.63, 0.10, 0.030), (0.66, 0.06, 0.012))
    ]
    aged(
        lambda p, nn, s, c: (
            lerp(
                c,
                (c[0] * 0.62, c[1] * 0.50, c[2] * 0.34),
                max(
                    0,
                    min(
                        0.7,
                        1.2 * math.exp(-(((p.x - 0.55) / 0.10) ** 2) - ((p.y + 0.10) / 0.09) ** 2) * (p.z > 0.9)
                        + 0.8 * max(0, 1 - (p.z - 0.62) / 0.10) * (p.z < 0.75),
                    ),
                ),
            )
            if s == 11
            else None
        )
    )
    marker("at_top", (0, -0.05, z))
    col("col_a", (W + 0.06, D + 0.10, H), (0, 0, H / 2))
    done(g, "altar", 7500, views=("front", "face"), shots=[shot("top", (0.25, -0.95, 1.65), (0, 0, 0.98))])


# ---------------------------------------------------------------- treatment
def bathtub_ward():
    """Tub for baths that lasted a day: cast iron with a rolled rim, over it a laced canvas with a hole for the neck, straps that meet under the tub, mixing taps and a dial thermometer at the foot. Head at +y."""
    g = new(0.6, dust=0.20, low=0.14)
    W, L, H = 0.76, 1.78, 0.62
    e = "enamel"
    n = 52
    ring = lambda w, l, r, z, dy=0.0: resample(rloop(w, l, r, z, 0, dy, k=7), n)
    R = [
        ring(W * k, L * j, 0.30 * k, z)
        for k, j, z in (
            (0.52, 0.70, 0.10),
            (0.66, 0.80, 0.125),
            (0.80, 0.90, 0.20),
            (0.90, 0.955, 0.34),
            (0.955, 0.985, 0.50),
            (0.965, 0.990, 0.578),
        )
    ]
    g.strip(R, e, True, True)
    g.add(R[0], [tuple(range(n))[::-1]], e)
    rim = ring(W + 0.015, L + 0.015, 0.33, H - 0.020)
    g.pipe(rim, 0.019, e, 8, closed=True)
    ins = [
        ring(W - 0.02, L - 0.02, 0.31, H - 0.02),
        ring(W * 0.88, L * 0.94, 0.27, 0.40),
        ring(W * 0.74, L * 0.86, 0.22, 0.22),
        ring(W * 0.50, L * 0.66, 0.14, 0.165),
    ]
    g.strip(ins[::-1] if 0 else [r[::-1] for r in ins[::-1]], e, True, True)
    g.add(ins[-1], [tuple(range(n))], e)
    for x in (-1, 1):
        for y in (-1, 1):  # claw feet
            X, Y = x * W * 0.33, y * L * 0.36
            g.pipe(
                [(X * 0.92, Y, 0.19), (X * 1.12, Y * 1.03, 0.12), (X * 1.16, Y * 1.05, 0.055), (X * 1.22, Y * 1.07, 0.018)],
                0.030,
                "iron_steel",
                7,
                r2=0.026,
            )
            [
                ball(g, (X * 1.22 + x * 0.020 + 0.0, Y * 1.07 + d, 0.013), 0.016, "iron_steel", 6, 4, (1.3, 0.8, 0.8))
                for d in (-0.022, 0, 0.022)
            ]
    # canvas cover, from the neck hole to beyond the rim
    hc = V3((0, 0.545, 0))
    er = ring(W + 0.055, L + 0.055, 0.35, H + 0.010)
    hr = 0.098
    rows = []
    q = random.Random(4)

    def pnt(p, f):
        d = V3((p.x, p.y, 0)) - hc
        a = math.atan2(d.y, d.x)
        h = hc + V3((hr * 1.12 * math.cos(a), hr * math.sin(a), 0))
        b = h + (V3((p.x, p.y, 0)) - h) * f
        ln = (V3((p.x, p.y, 0)) - h).length
        sag = (
            -0.055 * 4 * f * (1 - f) * min(1, ln / 0.9)
            + 0.007 * math.sin(a * 13) * f * (1 - f) * 4 * min(1, ln / 0.5)
            + (0.010 + 0.022 * (1 - f) ** 6)
            + 0.004 * nz(b.x * 9, b.y * 9)
        )
        return (b.x, b.y, H + 0.002 + sag)

    for f in (1.0, 0.90, 0.74, 0.56, 0.38, 0.22, 0.10, 0.03, 0):
        rows.append([pnt(p, f) for p in er])
    sk = [(p.x * 1.012, p.y * 1.006, H - 0.050 - 0.010 * math.sin(i * 1.7)) for i, p in enumerate(er)]
    g.strip([sk, [(p.x * 1.010, p.y * 1.005, H - 0.005) for p in er]] + rows, "canvas_fabric", True, True)
    g.pipe([V3(p) + V3((0, 0, 0.002)) for p in rows[-1]][::2], 0.0095, "leather_brown", 7, closed=True)
    g.strip(
        [[(p[0] * 0.97, p[1] * 0.997 + 0.0016, p[2] - 0.010) for p in rows[-1]], rows[-1]][::1], "canvas_dark_fabric", True, True
    )
    # a slit from the hole to the head end, laced
    zt = lambda y: H + 0.018
    y0 = hc.y + hr
    y1 = L / 2 + 0.020
    for i in range(7):
        y = y0 + 0.020 + (y1 - y0 - 0.035) * i / 6
        [
            g.lathe(
                (
                    [(0.0045, 0), (0.0070, 0.0015), (0.0070, 0.0), (0.0, 0.0004)]
                    if 0
                    else [(0.0072, 0.0), (0.0060, 0.0022), (0.0036, 0.0022)]
                ),
                (s * 0.022, y, zt(y) - 0.001),
                "brass",
                8,
            )
            for s in (-1, 1)
        ]
        g.pipe(
            [(-0.022, y, zt(y) + 0.003), (0.022, y + (y1 - y0 - 0.035) / 6 * 0.8 * (i < 6), zt(y) + 0.004)],
            0.0021,
            "linen_fabric",
            5,
        )
        g.pipe(
            [(0.022, y, zt(y) + 0.003), (-0.022, y + (y1 - y0 - 0.035) / 6 * 0.8 * (i < 6), zt(y) + 0.006)],
            0.0021,
            "linen_fabric",
            5,
        )
    g.strip([[(-0.0022, y, zt(y) + 0.0002), (0.0022, y, zt(y) + 0.0002)] for y in (y0, y1)], "black_crackle")
    cable(
        g,
        [
            (0.022, y1 - 0.02, zt(0) + 0.004),
            (0.05, y1 + 0.012, H - 0.01),
            (0.045, y1 + 0.018, H - 0.10),
            (0.07, y1 + 0.020, H - 0.17),
        ],
        0.0021,
        "linen_fabric",
        5,
        4,
    )

    # straps round the whole tub
    def cz(x, y):
        d = V3((x, y, 0)) - hc
        a = math.atan2(d.y, d.x)
        h = hc + V3((hr * 1.12 * math.cos(a), hr * math.sin(a), 0))
        p = min(er, key=lambda p: abs((math.atan2(p.y - hc.y, p.x - hc.x) - a + math.pi) % (2 * math.pi) - math.pi))
        t = (V3((p.x, p.y, 0)) - h).length
        return pnt(p, max(0, min(1, (V3((x, y, 0)) - h).length / t)))[2]

    for i, y in enumerate((0.28, -0.06, -0.40, -0.70)):
        w = (W + 0.055) / 2 * (1 if y > -0.6 else 0.985) + 0.004
        sg = lambda x, y=y: cz(x, y) + 0.012
        P = (
            [
                (-w * 0.50, y, 0.095),
                (-w * 0.78, y, 0.16),
                (-w * 0.98, y, 0.40),
                (-w - 0.006, y, H - 0.02),
                (-w * 0.96, y, H + 0.016),
            ]
            + [(x * w, y, sg(x * w)) for x in (-0.85, -0.7, -0.55, -0.4, -0.25, -0.12, 0, 0.12, 0.25, 0.4, 0.55, 0.7, 0.85)]
            + [(w * 0.96, y, H + 0.016), (w + 0.006, y, H - 0.02), (w * 0.98, y, 0.40), (w * 0.78, y, 0.16), (w * 0.50, y, 0.095)]
        )
        band(g, P, (0, -0.05, 0), 0.004, "leather_brown", True)
        band(g, [(w * 0.5, y, 0.095), (0, y, 0.088), (-w * 0.5, y, 0.095)], (0, -0.05, 0), 0.004, "leather_brown")
        x = (0.16, -0.14, 0.12, -0.16)[i]
        buckle(g, (x, y, sg(x) + 0.0075), (1, 0, 0), (0, 1, 0), 0.055, 0.036)
        band(
            g,
            [(x + 0.02, y, sg(x) + 0.0085), (x + 0.10, y, sg(x + 0.1) + 0.0105), (x + 0.17, y + 0.004, sg(x + 0.17) + 0.016)],
            (0, -0.042, 0),
            0.003,
            "leather_brown",
            True,
        )
        [
            g.lathe(
                [(0.0028, 0), (0.0028, 0.0006)], (x + 0.05 + 0.024 * j, y, sg(x + 0.06) + 0.0125), "black_crackle", 6, cap=(0, 1)
            )
            for j in range(3)
        ]
    # taps at the foot
    fy = -L / 2 - 0.105
    for x, t in ((-0.10, "HOT"), (0.10, "COLD")):
        g.pipe([(x, fy, 0), (x, fy, 0.74)], 0.0125, "steel_worn", 9)
        g.lathe([(0.034, 0), (0.030, 0.006), (0.014, 0.010)], (x, fy, 0), "steel_worn", 12)
        g.lathe(
            [(0.019, 0.70), (0.021, 0.72), (0.021, 0.76), (0.015, 0.775), (0.008, 0.785), (0.008, 0.815)],
            (x, fy, 0),
            "brass",
            10,
            cap=(1, 1),
        )
        [
            g.pipe(
                [
                    (x - 0.034 * math.cos(a), fy - 0.034 * math.sin(a), 0.82),
                    (x + 0.034 * math.cos(a), fy + 0.034 * math.sin(a), 0.82),
                ],
                0.0055,
                "steel_worn",
                6,
            )
            for a in (0.4, 0.4 + math.pi / 2)
        ]
        g.lathe([(0.014, 0.812), (0.014, 0.827), (0.010, 0.830)], (x, fy, 0), "china_dial", 10, cap=(1, 1))
        plaque(g, (x, fy - 0.0225, 0.735), 0.046, 0.020, t, 0.011, "sticker_white_paint", "ink", 0)
    g.pipe([(-0.10, fy, 0.735), (0.10, fy, 0.735)], 0.012, "brass", 9)
    g.pipe(fillet([(0, fy, 0.735), (0, fy, 0.80), (0, fy + 0.13, 0.80), (0, fy + 0.13, 0.70)], 0.04, 5), 0.0125, "steel_worn", 9)
    g.lathe([(0.0165, 0.690), (0.0165, 0.712)], (0, fy + 0.13, 0), "steel_worn", 10)
    g.pipe([(0, fy, 0.735), (0, fy - 0.030, 0.735)], 0.008, "brass", 7)
    g.lathe([(0.048, -0.018), (0.050, -0.014), (0.050, 0)], (0, fy - 0.030, 0.735), "brass", 20, "Y", cap=(0, 0))
    g.lathe([(0, -0.016), (0.02, -0.016), (0.047, -0.016)], (0, fy - 0.030, 0.735), "china_dial", 20, "Y")
    s = hung(g, 0, 0.735, fy - 0.0465, 0, 0.1, 0.1)
    s.l = 0.0003
    for i, t in enumerate(("60", "", "80", "", "100", "", "120")):
        a = math.radians(220 - i * 43)
        s.ink([(0.034 * math.cos(a), 0.034 * math.sin(a)), (0.042 * math.cos(a), 0.042 * math.sin(a))], 0.0014, "ink")
        (
            s.type(t, 0.026 * math.cos(a), 0.026 * math.sin(a) - 0.003, 0.0072, "ink", mono=False, align="C", bold=0.14, wob=0)
            if t
            else None
        )
    s.type("BATH F", 0, -0.030, 0.0048, "ink", mono=False, align="C", bold=0.13, wob=0)
    a = math.radians(212)
    s.ink([(-0.008 * math.cos(a), -0.008 * math.sin(a)), (0.033 * math.cos(a), 0.033 * math.sin(a))], 0.0018, "ink_red", 0.0007)
    # drain pipe, rust, old water marks on the canvas
    g.pipe(
        fillet([(0, -L * 0.30, 0.10), (0, -L * 0.30, 0.04), (0, fy + 0.02, 0.04), (0, fy + 0.02, 0)], 0.03),
        0.018,
        "steel_worn",
        8,
    )
    aged(
        lambda p, nn, su, c: (
            lerp(
                c,
                (c[0] * 0.60, c[1] * 0.46, c[2] * 0.28),
                max(
                    0,
                    min(
                        0.8,
                        1.5 * abs(math.sin(5.5 * nz(p.x * 1.6 + 4, p.y * 1.6))) ** 6 * 0.6
                        + 1.0 * math.exp(-((p.x / 0.16) ** 2) - ((p.y - 0.25) / 0.30) ** 2) * (0.5 + nz(p.x * 8, p.y * 8))
                        + 0.5 * max(0, 1 - abs(p.z - (H - 0.05)) / 0.03),
                    ),
                ),
            )
            if su == 11 and p.z > H - 0.08
            else None
        )
    )
    aged(
        lambda p, nn, su, c: (
            lerp(
                c,
                (0.16, 0.075, 0.035),
                max(
                    0,
                    min(
                        0.8,
                        1.2 * math.exp(-((p.x / 0.10) ** 2) - ((p.y + 0.3) / 0.4) ** 2) * (nn.z > 0.4)
                        + 0.7 * math.exp(-(((p.z - 0.33) / 0.025) ** 2)),
                    ),
                ),
            )
            if su == 8
            and p.z < 0.5
            and abs(p.x) < W * 0.46
            and nn.z > -0.1
            and p.z > 0.15
            and (abs(p.x) < W * 0.40 and abs(p.y) < L * 0.42)
            else None
        )
    )
    aged(
        lambda p, nn, su, c: (
            [q_ * 0.34 for q_ in c]
            if su == 8
            and p.z < 0.45
            and p.z > 0.15
            and abs(p.x) < W * 0.445
            and abs(p.y) < L * 0.47
            and nn.x * p.x + nn.y * p.y <= 0.001
            and nn.z > -0.05
            else None
        )
    )  # no light gets in under the canvas
    [
        drip(g, (x, y, z), nn, 0.16, 0.012, "rust_stain", i)
        for i, (x, y, z, nn) in enumerate(
            ((-0.352, 0.3, 0.40, (-1, 0, 0.25)), (0.352, -0.2, 0.42, (1, 0, 0.25)), (0.05, -L * 0.478, 0.44, (0, -1, 0.2)))
        )
    ]
    col("col_a", (W + 0.06, L + 0.06, 0.66), (0, 0, 0.33))
    col("col_b", (0.30, 0.16, 0.85), (0, fy, 0.425))
    done(
        g,
        "bathtub_ward",
        10500,
        views=("front", "left"),
        shots=[shot("neck", (0.55, 0.0, 1.35), (0, 0.45, 0.62)), shot("taps", (0.45, -1.75, 1.15), (0, -0.95, 0.7))],
    )


def ect_unit():
    """Treatment machine of about 1955 on a steel trolley: leatherette case with metal corners, cream front with two meters, knobs, a dial like a telephone for the number of pulses, a neon lamp, a red button; electrodes with cloth pads."""
    g = new(0.45, dust=0.16)
    TW, TD, TZ = 0.66, 0.46, 0.78
    m = "steel_worn"
    q = random.Random(3)
    for x in (-1, 1):
        for y in (-1, 1):
            X, Y = x * (TW / 2 - 0.02), y * (TD / 2 - 0.02)
            g.pipe([(X, Y, 0.11), (X, Y, TZ + 0.03)], 0.0115, m, 8)
            castor(g, X, Y, 0.115, 0.042, q.uniform(-2, 2))
    for z in (TZ, 0.30):
        g.box((TW - 0.03, TD - 0.03, 0.012), (0, 0, z - 0.006), "enamel", b=0.003)
        [g.box((TW - 0.03, 0.006, 0.030), (0, y * (TD / 2 - 0.016), z + 0.003), "enamel", b=0.002) for y in (-1, 1)]
        [g.box((0.006, TD - 0.03, 0.030), (x * (TW / 2 - 0.016), 0, z + 0.003), "enamel", b=0.002) for x in (-1, 1)]
    g.pipe(
        fillet(
            [
                (TW / 2 - 0.01, -TD / 2 + 0.02, TZ + 0.01),
                (TW / 2 + 0.06, -TD / 2 + 0.02, TZ + 0.05),
                (TW / 2 + 0.06, TD / 2 - 0.02, TZ + 0.05),
                (TW / 2 - 0.01, TD / 2 - 0.02, TZ + 0.01),
            ],
            0.03,
        ),
        0.010,
        m,
        8,
    )
    # case
    W, D, H = 0.50, 0.27, 0.33
    z0 = TZ + 0.012
    zc = z0 + H / 2
    cy = 0.045
    yf = cy - D / 2
    g.box((W, D, H), (0, cy, zc), "case_leather", b=0.006, cut=0.4, skip="-y")
    [
        g.box(sz, at, "case_leather", b=0.003)
        for sz, at in (
            ((W, 0.016, 0.018), (0, yf + 0.006, z0 + 0.009)),
            ((W, 0.016, 0.018), (0, yf + 0.006, z0 + H - 0.009)),
            ((0.018, 0.016, H), (-W / 2 + 0.009, yf + 0.006, zc)),
            ((0.018, 0.016, H), (W / 2 - 0.009, yf + 0.006, zc)),
        )
    ]
    for x in (-1, 1):
        for z in (-1, 1):
            X, Z = x * (W / 2 - 0.012), zc + z * (H / 2 - 0.012)
            g.box((0.030, 0.030, 0.030), (X, yf + 0.012, Z), m, b=0.006)
            screw(g, (X, yf - 0.003, Z), fN, 0.0028, "steel")
    g.pipe(
        fillet([(-0.09, cy, z0 + H), (-0.085, cy, z0 + H + 0.030), (0.085, cy, z0 + H + 0.030), (0.09, cy, z0 + H)], 0.02),
        0.0075,
        "leather_black",
        8,
    )
    [g.box((0.030, 0.026, 0.008), (x * 0.09, cy, z0 + H + 0.003), m, b=0.002) for x in (-1, 1)]
    PW, PH = W - 0.036, H - 0.036
    y = yf + 0.012
    g.box((PW, 0.004, PH), (0, y + 0.002, zc), "panel_cream_ink")
    y -= 0.0004
    [screw(g, (a * (PW / 2 - 0.010), y, zc + b * (PH / 2 - 0.010)), fN, 0.0034, "steel") for a in (-1, 1) for b in (-1, 1)]
    s = hung(g, 0, zc, y, 0, PW, PH)
    s.l = 0.0003
    s.frame(-PW / 2 + 0.020, -PH / 2 + 0.018, PW / 2 - 0.020, PH / 2 - 0.018, 0.0008, "ink")
    s.type("ELECTROPLEXY UNIT", -PW / 2 + 0.030, PH / 2 - 0.040, 0.0115, "ink", mono=False, bold=0.14, wob=0)
    s.type("TYPE 4   TO BE USED BY A DOCTOR ONLY", -PW / 2 + 0.030, PH / 2 - 0.053, 0.0048, "ink", mono=False, bold=0.13, wob=0)

    # meters
    def meter(x, z, w, h, unit, marks, a):
        g.box((w, 0.014, h), (x, y - 0.007, z), "bakelite_ink", b=0.003)
        t = hung(g, x, z + 0.004, y - 0.0143, 0, w - 0.014, h - 0.020, None, 3, 0.3)
        t.body("paper_old", 3, 2)
        t.l = 0.0004
        o = -h / 2 + 0.016
        Rr = h * 0.62
        [
            t.ink(
                [
                    (Rr * math.cos(b), o + Rr * math.sin(b)),
                    (
                        (Rr + 0.005 * (1.5 if i % 2 == 0 else 1)) * math.cos(b),
                        o + (Rr + 0.005 * (1.5 if i % 2 == 0 else 1)) * math.sin(b),
                    ),
                ],
                0.0009,
                "ink",
            )
            for i, b in enumerate([math.radians(140 - 10 * k) for k in range(11)])
        ]
        t.ink(
            [(Rr * math.cos(math.radians(140 - 5 * k)), o + Rr * math.sin(math.radians(140 - 5 * k))) for k in range(21)],
            0.0007,
            "ink",
        )
        [
            t.type(
                mk,
                (Rr - 0.009) * math.cos(math.radians(140 - 100 * i / (len(marks) - 1))),
                o + (Rr - 0.009) * math.sin(math.radians(140 - 100 * i / (len(marks) - 1))) - 0.002,
                0.0055,
                "ink",
                mono=False,
                align="C",
                bold=0.14,
                wob=0,
            )
            for i, mk in enumerate(marks)
        ]
        t.type(unit, 0, o + 0.012, 0.0052, "ink", mono=False, align="C", bold=0.13, wob=0)
        return (x, y - 0.0165, z + 0.004 + o, Rr, a)

    mt = [
        meter(-0.135, zc + 0.035, 0.130, 0.105, "VOLTS", ("0", "50", "100", "150"), 140),
        meter(0.0, zc + 0.035, 0.130, 0.105, "MILLIAMPERES", ("0", "400", "800", "1200"), 140),
    ]
    for i, (x, yy, z, Rr, a) in enumerate(mt):
        k = G()
        b = math.radians(a)
        c_, s_ = math.cos(b), math.sin(b)
        k.add(
            [
                (x - s_ * 0.0011, yy, z + c_ * 0.0011),
                (x + s_ * 0.0011, yy, z - c_ * 0.0011),
                (x + c_ * Rr * 1.02, yy, z + s_ * Rr * 1.02),
            ],
            [(0, 1, 2), (2, 1, 0)],
            "ink_red",
        )
        k.lathe([(0, -0.0022), (0.0055, -0.0018), (0.0060, 0)], (x, yy, z), "bakelite_ink", 9, "Y")
        if i:
            part(k, "needle", (x, yy, z))
        else:
            put(g, k, Matrix.Identity(4))
    # telephone dial for the pulses
    dx, dz = 0.150, zc + 0.030
    g.lathe([(0.054, 0), (0.054, -0.006), (0.050, -0.009)][::-1], (dx, y, dz), "bakelite_ink", 24, "Y")
    g.lathe([(0, -0.0092), (0.02, -0.0092), (0.050, -0.0092)], (dx, y, dz), "china_dial", 24, "Y")
    t = hung(g, dx, dz, y - 0.0094, 0, 0.11, 0.11)
    t.l = 0.0002
    fr = lambda i: math.radians(62 + 27 * i)
    [
        t.type(
            str((i + 1) % 10),
            0.0385 * math.cos(fr(i)),
            0.0385 * math.sin(fr(i)) - 0.0035,
            0.0072,
            "ink",
            mono=False,
            align="C",
            bold=0.15,
            wob=0,
        )
        for i in range(10)
    ]
    n = 60
    O = [
        (0.0465 * math.cos(2 * math.pi * j / n), 0.0465 * math.sin(2 * math.pi * j / n)) for j in range(n)
    ]  # finger wheel: ring segments between the holes
    yw = y - 0.0145
    for rr0, rr1 in ((0.0, 0.0275), (0.0465, 0.0500)):
        g.lathe([(rr1, 0.0025), (rr1, 0), (rr0, 0)][::-1], (dx, yw, dz), "bakelite_ink", 30, "Y")
    for i in range(10):
        a = fr(i) + math.radians(13.5)
        c_, s_ = math.cos(a), math.sin(a)
        w = 0.0052
        g.quad(
            *[
                (dx + c_ * r - s_ * k, yw, dz + s_ * r + c_ * k)
                for r, k in ((0.026, -w * 0.55), (0.048, -w * 1.0), (0.048, w * 1.0), (0.026, w * 0.55))
            ],
            "bakelite_ink"
        )
    a = fr(9) + math.radians(13.5) * 3
    [
        g.quad(
            *[(dx + math.cos(b) * r, yw, dz + math.sin(b) * r) for b, r in ((a0, 0.026), (a0, 0.048), (a1, 0.048), (a1, 0.026))],
            "bakelite_ink"
        )
        for a0, a1 in [
            (fr(9) + math.radians(18) + k * math.radians(9.5), fr(9) + math.radians(18) + (k + 1) * math.radians(9.5))
            for k in range(7)
        ]
    ]
    g.lathe([(0, -0.0008), (0.018, -0.0008)], (dx, yw, dz), "paper_old", 18, "Y")
    u = hung(g, dx, dz, yw - 0.0010, 0, 0.04, 0.04)
    u.l = 0.0002
    u.type("PULSES", 0, -0.0025, 0.0055, "ink", mono=False, align="C", bold=0.14, wob=0)
    g.pipe([(dx + 0.030, yw - 0.002, dz - 0.044), (dx + 0.044, yw - 0.003, dz - 0.032)], 0.0022, m, 5)
    # lower row: knobs, neon lamp, button, switch, sockets
    zk = zc - 0.080

    def kn(x, nm, marks, p, r=0.017):
        s.type(nm, x, zk - zc - 0.038, 0.0052, "ink", mono=False, align="C", bold=0.14, wob=0)
        for i, mk in enumerate(marks):
            a = math.radians(215 - 250 * i / (len(marks) - 1))
            s.ink(
                [
                    (x + 0.0205 * math.cos(a), zk - zc + 0.0205 * math.sin(a)),
                    (x + 0.0245 * math.cos(a), zk - zc + 0.0245 * math.sin(a)),
                ],
                0.0009,
                "ink",
            )
            s.type(
                mk,
                x + 0.0300 * math.cos(a),
                zk - zc + 0.0290 * math.sin(a) - 0.002,
                0.0044,
                "ink",
                mono=False,
                align="C",
                bold=0.14,
                wob=0,
            )
        g.lathe(
            [(r, -0.002), (r, -0.006), (r * 0.80, -0.010), (r * 0.74, -0.022), (r * 0.60, -0.024), (0, -0.024)][::-1],
            (x, y, zk),
            "bakelite_ink",
            14,
            "Y",
        )
        a = math.radians(p)
        g.quad(
            *[
                (x + math.cos(a) * u_ - math.sin(a) * v_, y - 0.0245, zk + math.sin(a) * u_ + math.cos(a) * v_)
                for u_, v_ in ((0.001, -0.0010), (0.0115, -0.0010), (0.0115, 0.0010), (0.001, 0.0010))
            ],
            "china_dial"
        )

    kn(-0.170, "VOLTAGE", ("70", "90", "110", "130", "150"), 90 - 0)
    kn(-0.075, "SECONDS", ("0.1", "0.3", "0.5", "0.7", "1.0"), 90)
    g.lathe([(0.011, 0), (0.011, -0.004), (0.008, -0.006)][::-1], (-0.005, y, zk + 0.012), m, 12, "Y")
    ball(g, (-0.005, y - 0.007, zk + 0.012), 0.0075, "neon_off_glass", 9, 5)
    s.type("MAINS", -0.005, zk - zc - 0.008, 0.0046, "ink", mono=False, align="C", bold=0.14, wob=0)
    g.box((0.018, 0.004, 0.030), (-0.005, y - 0.002, zk - 0.026), m)
    g.box((0.009, 0.012, 0.014), (-0.005, y - 0.008, zk - 0.021), "bakelite_ink", b=0.002, rot=(0.4, 0, 0))
    s.type("ON", 0.015, zk - zc - 0.018, 0.0044, "ink", mono=False, align="C", bold=0.14, wob=0)
    s.type("OFF", 0.016, zk - zc - 0.036, 0.0044, "ink", mono=False, align="C", bold=0.14, wob=0)
    g.lathe([(0.017, 0), (0.017, -0.006), (0.0145, -0.008)][::-1], (0.075, y, zk), m, 16, "Y")
    g.lathe([(0, -0.017), (0.010, -0.0165), (0.0120, -0.014), (0.0120, -0.007)], (0.075, y, zk), "tag_red_ink", 14, "Y")
    s.type("TREAT", 0.075, zk - zc - 0.038, 0.0060, "ink_red", mono=False, align="C", bold=0.15, wob=0)
    for i, x in enumerate((0.135, 0.175)):
        g.lathe([(0.0045, -0.004), (0.0105, -0.004), (0.0105, 0)], (x, y, zk), "bakelite_ink", 10, "Y")
        g.lathe([(0, -0.030), (0.0065, -0.029), (0.0070, -0.004)], (x, y, zk), ("bakelite_ink", "tag_red_ink")[0], 8, "Y")
    s.type("ELECTRODES", 0.155, zk - zc - 0.038, 0.0052, "ink", mono=False, align="C", bold=0.14, wob=0)
    # the electrodes lie on the case: two discs with cloth pads on a rubber band
    zt = z0 + H + 0.002
    ex = 0.155
    for i, (x, yy, tilt) in enumerate(((0.165, 0.0, 0.10), (0.215, 0.095, -0.14))):
        M = Matrix.Translation((x, yy, zt + 0.006)) @ Matrix.Rotation(tilt, 4, "Y")
        k = G()
        k.lathe(
            [(0.026, 0), (0.028, 0.004), (0.028, 0.009), (0.022, 0.012), (0, 0.013)], (0, 0, 0), "gauze_fabric", 14, cap=(1, 0)
        )
        k.lathe([(0.0225, 0.012), (0.0225, 0.016), (0.012, 0.018), (0, 0.018)], (0, 0, 0), m, 14)
        k.lathe([(0.008, 0.018), (0.008, 0.030), (0, 0.032)], (0, 0, 0), "bakelite_ink", 9)
        put(g, k, M)
    band(
        g,
        [
            (0.165, 0.018, zt + 0.024),
            (0.12, 0.055, zt + 0.010),
            (0.085, 0.10, zt + 0.008),
            (0.10, 0.135, zt + 0.010),
            (0.155, 0.14, zt + 0.012),
            (0.205, 0.115, zt + 0.024),
        ],
        (0, 0, 0.026),
        0.0025,
        "rubber_red_plastic",
        True,
    )
    for i, (x, yy, x2) in enumerate(((0.165, 0.0, 0.135), (0.215, 0.095, 0.175))):
        cable(
            g,
            [
                (x, yy, zt + 0.032),
                (x + 0.035, yy - 0.03, zt + 0.050),
                (0.262, -0.02 - 0.02 * i, zt + 0.012),
                (0.274, -0.10, z0 + H - 0.05),
                (0.268, -0.165, z0 + 0.13 + 0.02 * i),
                (x2 + 0.03, yf - 0.075, zk + 0.0 - 0.02),
                (x2, yf - 0.045, zk),
                (x2, y - 0.027, zk),
            ],
            0.0036,
            ("rubber", "rubber_red_plastic")[i],
            6,
            4,
        )
    cable(
        g,
        [
            (-0.10, cy + D / 2 - 0.005, z0 + 0.05),
            (-0.13, cy + D / 2 + 0.05, z0 + 0.02),
            (-0.26, 0.20, TZ + 0.02),
            (-0.345, 0.16, 0.62),
            (-0.35, 0.10, 0.36),
            (-0.27, 0.06, 0.330),
            (-0.14, 0.12, 0.325),
            (-0.10, 0.05, 0.322),
        ],
        0.0042,
        "rubber",
        6,
        4,
    )
    plug(g, (-0.10, 0.05, 0.322), (0.2, -1, 0))
    # lid against the lower shelf, record, bowl with gauze, rubber bite block
    k = G()
    k.box((W, 0.035, H), (0, 0, H / 2), "case_leather", b=0.006)
    k.box((W - 0.03, 0.002, H - 0.03), (0, -0.0185, H / 2), "lid_card")
    t = hung(k, 0, H / 2, -0.0197, 0, W - 0.04, H - 0.04)
    t.l = 0.0003
    t.type("BEFORE USE", -0.215, 0.115, 0.0125, "ink", mono=False, bold=0.14, wob=0)
    for i, ln in enumerate(
        (
            "1. MOUTHPIECE BETWEEN THE TEETH",
            "2. PADS WET WITH SALT WATER",
            "3. FOUR HANDS ON THE PATIENT",
            "4. SET VOLTS AND SECONDS",
            "5. LAMP MUST GLOW",
            "6. DO NOT TOUCH. PRESS TREAT",
        )
    ):
        t.type(ln, -0.215, 0.085 - 0.0205 * i, 0.0085, "ink", mono=False, bold=0.13, wob=0)
    t.hand("Mr Reedish: 6 times. No more. L.P.", -0.215, -0.065, 0.0125, "ink_red", bold=0.11)
    put(g, k, Matrix.Translation((0.02, -0.075, 0.303)) @ Matrix.Rotation(-0.42, 4, "X"))
    g.lathe(
        [(0.050, 0), (0.054, 0.004), (0.078, 0.045), (0.082, 0.047), (0.078, 0.048), (0.052, 0.008), (0, 0.008)],
        (-0.20, -0.07, TZ + 0.001),
        "enamel",
        18,
    )
    [
        ball(
            g,
            (-0.20 + 0.022 * math.cos(a), -0.07 + 0.022 * math.sin(a), TZ + 0.030),
            0.022,
            "gauze_fabric",
            8,
            5,
            (1.2, 1, 0.7),
            0.3,
            int(a * 3),
        )
        for a in (0.3, 2.4, 4.6)
    ]
    k = G()
    k.box((0.062, 0.030, 0.018), (0, 0, 0.009), "rubber_red_plastic", b=0.006)
    k.box((0.012, 0.040, 0.010), (0.034, 0, 0.009), "rubber_red_plastic", b=0.003)
    put(g, k, turned((-0.245, -0.175, TZ + 0.001), 0.6))
    [
        g.box((0.0016, 0.026, 0.0012), (-0.245 + 0.012 * k, -0.175 + 0.008 * k, TZ + 0.0190), "black_crackle", rot=(0, 0, 0.6))
        for k in (-1, 0, 1)
    ]
    s = flat(g, 0.20, -0.165, TZ + 0.0008, 0.12, 0.17, 0.10, corner(0.17, 0.10, 1, 1, 0.03, 0.008), 4, 0.5)
    s.body("paper_old", 4, 3)
    s.type("SUBJECT 12   REEDISH", -0.078, 0.034, 0.0062, "ink", mono=False, bold=0.13)
    s.rule(-0.078, 0.029, 0.078, 0.029)
    [
        s.hand(t, -0.078, 0.016 - 0.0118 * i, 0.0066, "ink_blue")
        for i, t in enumerate(("9 Nov   110 V  0.5 s", "11 Nov  120 V  0.5 s", "13 Nov  130 V  0.7 s", "14 Nov  asleep."))
    ]
    marker("at_lamp", (-0.005, y - 0.014, zk + 0.012))
    col("col_a", (TW + 0.04, TD + 0.02, 1.12), (0, 0, 0.56))
    done(
        g,
        "ect_unit",
        13500,
        views=("front", "face"),
        shots=[
            shot("panel", (0.0, -0.78, 1.06), (0, 0, 0.95)),
            shot("top", (0.35, -0.75, 1.55), (0.05, 0, 0.98)),
            shot("lid", (0.05, -1.0, 0.85), (0, 0, 0.45)),
        ],
    )


def couch_treat():
    """Treatment couch 1.95 x 0.68: buttoned dark leather on a steel frame, head end raised, a roll for the neck, straps open on both sides, one lying on the floor. Head at +y."""
    g = new(0.55, dust=0.18)
    L, W = 1.95, 0.68
    m = "steel_worn"
    hw = W / 2 - 0.01
    q = random.Random(2)
    fz = 0.46
    for x in (-1, 1):
        g.box((0.030, L - 0.10, 0.050), (x * (W / 2 - 0.035), 0, fz), "cell_dark_paint", b=0.004, cut=0.7)
        for y in (-1, 1):
            X, Y = x * (W / 2 - 0.04), y * (L / 2 - 0.16)
            g.pipe([(X, Y, 0.02), (X, Y, fz)], 0.019, "cell_dark_paint", 9)
            g.lathe([(0.026, 0), (0.024, 0.035)], (X, Y, 0), "rubber", 10, cap=(1, 1))
            chips(g, (X, Y - 0.019, 0.06), (X, Y - 0.019, 0.4), fN, (1, 0, 0), 3, 0.016, 0.001, "bare_steel", int(x + y + 5))
    for y in (-1, 1):
        g.box((W - 0.10, 0.030, 0.050), (0, y * (L / 2 - 0.065), fz), "cell_dark_paint", b=0.004)
        g.pipe([(-W / 2 + 0.04, y * (L / 2 - 0.16), 0.16), (W / 2 - 0.04, y * (L / 2 - 0.16), 0.16)], 0.010, "cell_dark_paint", 7)
    # upholstery: pads with deep buttons; the head part is tilted up from y=.45
    hinge = 0.45
    up = lambda y: max(0, (y - hinge)) * 0.42
    B = [(x, y) for y in (-0.80, -0.56, -0.32, -0.08, 0.16, 0.62, 0.82) for x in (-0.18, 0.0, 0.18)]

    def top(x, y):
        z = 0.600 + up(y)
        e = max(0, 1 - (hw - abs(x)) / 0.07)
        f = max(0, 1 - min(y + L / 2 - 0.02, L / 2 - 0.02 - y) / 0.07)
        z -= 0.030 * min(1, e * e + f * f)
        z -= 0.020 * sum(math.exp(-(((x - a) / 0.026) ** 2) - ((y - b) / 0.026) ** 2) for a, b in B)
        z -= 0.012 * math.exp(-((x / 0.17) ** 2)) * (1 if y < 0.4 else 0.5) + 0.018 * math.exp(-(((y - 0.35) / 0.018) ** 2)) * 0
        z -= 0.022 * math.exp(-(((y - hinge) / 0.014) ** 2))
        return z

    ys = sorted(
        set(
            [round(-L / 2 + 0.02, 4), round(-L / 2 + 0.032, 4), round(-L / 2 + 0.055, 4)]
            + [round(b + d, 4) for _, b in B[::3] for d in (-0.045, -0.018, 0, 0.018, 0.045)]
            + [hinge - 0.02, hinge - 0.008, hinge + 0.008, hinge + 0.02]
            + [-0.44, -0.20, 0.04, 0.30, 0.36, 0.52, 0.72]
            + [round(L / 2 - 0.055, 4), round(L / 2 - 0.032, 4), round(L / 2 - 0.02, 4)]
        )
    )
    xs = [
        -hw,
        -hw + 0.015,
        -hw + 0.045,
        -0.225,
        -0.198,
        -0.18,
        -0.162,
        -0.10,
        -0.045,
        -0.018,
        0,
        0.018,
        0.045,
        0.10,
        0.162,
        0.18,
        0.198,
        0.225,
        hw - 0.045,
        hw - 0.015,
        hw,
    ]
    g.strip([[(x, y, top(x, y)) for x in xs] for y in ys], "leather_wine", True)
    zb = lambda y: 0.492 + up(y)
    for s in (-1, 1):
        g.strip(
            [
                [(s * (hw + 0.005 * k), y, zb(y) + (top(hw, y) - zb(y)) * t) for y in ys][::-s]
                for k, t in ((0, 0), (1.6, 0.5), (0, 1))
            ],
            "leather_wine",
            True,
        )
        g.strip(
            [[(s * (hw + 0.006), y, zb(y) + 0.010) for y in ys][::-s], [(s * (hw + 0.006), y, zb(y) + 0.016) for y in ys][::-s]],
            "leather_wine_dark",
        )
        [
            g.lathe(
                [(0.0045, -0.002), (0.0, 0.0035)][::1] if s > 0 else [(0, -0.0035), (0.0045, 0.002)],
                (s * (hw + 0.007), y, zb(y) + 0.013),
                "brass",
                6,
                "X",
            )
            for y in [-0.93 + 0.075 * i for i in range(26)]
            if y < L / 2 - 0.03
        ]
    for yy, sg in ((ys[0], -1), (ys[-1], 1)):
        g.strip([[(x, yy, zb(yy) + (top(x, yy) - zb(yy)) * t) for x in xs][::-sg] for t in (0, 1)], "leather_wine", True)
    g.add(
        [(-hw, -L / 2 + 0.02, 0.492), (hw, -L / 2 + 0.02, 0.492), (hw, hinge, 0.492), (-hw, hinge, 0.492)],
        [(3, 2, 1, 0)],
        "leather_wine_dark",
    )
    g.add(
        [(-hw, hinge, 0.492), (hw, hinge, 0.492), (hw, L / 2 - 0.02, zb(L / 2 - 0.02)), (-hw, L / 2 - 0.02, zb(L / 2 - 0.02))],
        [(3, 2, 1, 0)],
        "leather_wine_dark",
    )
    [ball(g, (x, y, top(x, y) + 0.003), 0.010, "leather_wine_dark", 8, 4, (1, 1, 0.5)) for x, y in B]
    [
        g.pipe([(x * (W / 2 - 0.06), L / 2 - 0.12, fz + 0.02), (x * (W / 2 - 0.06), L / 2 - 0.12, zb(L / 2 - 0.12))], 0.008, m, 6)
        for x in (-1, 1)
    ]
    # neck roll
    k = G()
    k.lathe(
        [
            (0, -0.17),
            (0.030, -0.168),
            (0.045, -0.158),
            (0.048, -0.12),
            (0.044, 0),
            (0.048, 0.12),
            (0.045, 0.158),
            (0.030, 0.168),
            (0, 0.17),
        ],
        (0, 0, 0),
        "leather_wine",
        12,
        "X",
    )
    put(g, k, turned((0, 0.575, top(0.1, 0.575) + 0.036)))
    # two cracks in the leather with stuffing, wear where bodies lay
    for x, y, l, a, sd in ((0.10, -0.44, 0.10, 0.4, 1), (-0.25, 0.05, 0.07, 1.9, 2)):
        c, s_ = math.cos(a), math.sin(a)
        P = [(-0.5, 0), (-0.25, 0.0045), (0, 0.007), (0.25, 0.004), (0.5, 0), (0.2, -0.005), (0, -0.006), (-0.25, -0.004)]
        g.add(
            [(x + l * (u * c) - v * s_, y + l * u * s_ + v * c, top(x + l * u * c, y + l * u * s_) + 0.0012) for u, v in P],
            [tuple(range(8))[::-1]],
            "canvas_dark_fabric",
        )
    aged(
        lambda p, nn, s, c: (
            lerp(
                c,
                (0.115, 0.060, 0.050),
                max(
                    0,
                    min(
                        0.5,
                        0.55 * math.exp(-((p.x / 0.16) ** 2)) * (0.35 + nz(p.x * 8, p.y * 5))
                        + 0.25 * max(0, nz(p.x * 40, p.y * 40)),
                    ),
                ),
            )
            if s == 13 and nn.z > 0.5 and p.z > 0.55
            else None
        )
    )
    T = lambda x, y: top(x, y)
    strapset(g, hw, -0.62, T, True, 1, side=1)
    strapset(g, hw, -0.22, T, True, 2, side=-1)
    strapset(g, hw, 0.22, T, False, 3)
    # wrist cuffs of leather on short chains of strap, head band over the end
    for s in (-1, 1):
        x, y = s * (hw - 0.075), -0.02
        band(
            g,
            [
                (s * (hw + 0.032), y, 0.47),
                (s * (hw + 0.012), y, top(hw, y) - 0.02),
                (s * (hw - 0.03), y, top(hw - 0.03, y) + 0.006),
                (x, y, top(x, y) + 0.006),
            ],
            (0, -0.03 * s, 0),
            0.0035,
            "strap_leather",
            True,
        )
        rc = [
            (x - s * 0.035 + 0.040 * math.cos(a), y, top(x - s * 0.035, y) + 0.046 + 0.036 * math.sin(a))
            for a in [-math.pi / 2 + 2 * math.pi * k_ / 14 * 0.90 for k_ in range(15)]
        ]
        band(g, rc, (0, 0.062, 0), 0.005, "leather_brown", True)
        band(g, [(p_[0] * 1.0, p_[1], p_[2]) for p_ in rc], (0, 0.05, 0), -0.003, "gauze_fabric", True)
        buckle(g, (x - s * 0.035, y, top(x - s * 0.035, y) + 0.088), (1, 0, 0), (0, 1, 0), 0.034, 0.026)
    y = 0.80
    band(
        g,
        [
            (-hw - 0.03, y, 0.52),
            (-hw - 0.012, y, top(hw, y) - 0.02),
            (-hw + 0.03, y, top(hw - 0.03, y) + 0.007),
            (-0.10, y - 0.02, top(0.1, y) + 0.010),
            (-0.02, y - 0.06, top(0.02, y - 0.05) + 0.012),
            (0.05, y - 0.12, top(0.05, y - 0.12) + 0.008),
        ],
        (0, -0.05, 0),
        0.004,
        "leather_brown",
        True,
    )
    buckle(g, (0.045, y - 0.115, top(0.05, y - 0.11) + 0.014), (0.6, -0.6, 0), (0.6, 0.6, 0), 0.05, 0.034)
    # a pan of wadding pushed under it, a slipper-worn strip on the floor is left to the room
    k = G()
    k.lathe(
        [(0.12, 0), (0.13, 0.004), (0.165, 0.075), (0.172, 0.077), (0.165, 0.079), (0.127, 0.010), (0, 0.010)],
        (0, 0, 0),
        "enamel",
        20,
    )
    put(g, k, turned((-0.05, 0.45, 0), 0))
    marker("at_body", (0, -0.05, 0.60))
    col("col_a", (W + 0.04, L, 0.66), (0, 0, 0.33))
    done(
        g,
        "couch_treat",
        11500,
        views=("front", "left"),
        shots=[shot("head", (0.75, 0.05, 1.35), (0, 0.45, 0.65)), shot("cuff", (-0.75, -0.75, 1.15), (-0.15, -0.1, 0.6))],
    )


def radiator_old():
    """Cast-iron radiator, ten sections, 0.78 high, valve and pipe on the right; paint in thick layers coming off, a dry leak under the valve. Back towards +y."""
    g = new(0.55, dust=0.24, low=0.12)
    n = 10
    p_ = 0.062
    m = "radiator_paint"
    H = 0.78
    Y = (-0.070, 0, 0.070)
    q = random.Random(4)
    X0 = -(n - 1) * p_ / 2
    for i in range(n):
        x = X0 + i * p_
        ft = i in (0, n - 1)
        Z = [0.115, 0.165, 0.24, 0.44, 0.64, 0.715]
        for y in Y:
            g.lathe([(0.0245 if z in (0.115, 0.165, 0.64, 0.715) else 0.0205, z) for z in Z], (x, y, 0), m, 8)
        for z, s in ((0.115, -1), (0.715, 1)):  # rounded head and foot of the section
            prof = [
                (-0.0945, 0),
                (-0.088, 0.022 * s),
                (-0.065, 0.040 * s),
                (0, 0.048 * s),
                (0.065, 0.040 * s),
                (0.088, 0.022 * s),
                (0.0945, 0),
                (0.088, -0.018 * s),
                (0, -0.024 * s),
                (-0.088, -0.018 * s),
            ]
            k = len(prof)
            V = [(x + a, y, z + h) for a, sc in ((-0.025, 1), (0.025, 1)) for y, h in prof]
            f = [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [
                (j, j + k, (j + 1) % k + k, (j + 1) % k) for j in range(k)
            ]
            f = f if s < 0 else [t[::-1] for t in f]
            f = [t[::-1] for t in f]
            g.add(V, f, m, True)
        if ft:
            [
                g.pipe([(x, y * 1.05, 0.10), (x, y * 1.15, 0.05), (x, y * 1.25, 0.0)], 0.021, m, 8, r2=0.026)
                for y in (-0.075, 0.075)
            ]
        (
            [g.lathe([(0.026, -p_ / 2), (0.026, p_ / 2)], (x + p_ / 2, 0, z), m, 10, "X") for z in (0.125, 0.705)]
            if i < n - 1
            else None
        )
        [
            blot(
                g,
                (x + q.uniform(-0.008, 0.008), -0.070 - 0.0205, q.uniform(0.22, 0.66)),
                fN,
                q.uniform(0.008, 0.016),
                ("rust_spot", "cream_dark_paint", "rust_spot")[k],
                8,
                i * 3 + k,
                q.uniform(1.2, 2.6),
                0.0012,
            )
            for k in range(2 if i % 3 else 3)
        ]
    xr = X0 + (n - 1) * p_
    [
        g.lathe(
            [(0.027, 0), (0.027, 0.012), (0.018, 0.016)] if s > 0 else [(0.018, -0.016), (0.027, -0.012), (0.027, 0)],
            (x + s * 0.027, 0, z),
            m,
            10,
            "X",
            cap=(1, 1),
        )
        for x, s, zz in ((X0, -1, 0), (xr, 1, 0))
        for z in (0.125, 0.705)
    ]
    xv = xr + 0.105
    g.pipe([(xr + 0.03, 0, 0.125), (xv, 0, 0.125)], 0.014, "brass", 9)
    g.lathe(
        [
            (0.017, 0),
            (0.017, 0.10),
            (0.024, 0.105),
            (0.024, 0.145),
            (0.017, 0.152),
            (0.014, 0.17),
            (0.007, 0.175),
            (0.007, 0.205),
        ],
        (xv, 0, 0),
        "brass",
        10,
    )
    g.lathe(
        [(0.010, 0.200), (0.030, 0.204), (0.036, 0.212), (0.030, 0.220), (0, 0.222)], (xv, 0, 0), "bakelite_ink", 12, cap=(1, 0)
    )
    g.lathe([(0.034, 0), (0.030, 0.006), (0.016, 0.008)], (xv, 0, 0), "steel_worn", 12)
    g.pipe([(X0 - 0.03, 0, 0.705), (X0 - 0.055, 0, 0.705)], 0.006, "brass", 6)
    g.box((0.004, 0.012, 0.012), (X0 - 0.058, 0, 0.705), "brass")
    # cast letters, drip pan, streaks
    s = hung(g, 0, 0.715, -0.0965, 0, 0.4, 0.05)
    [drip(g, (xr + q.uniform(-0.02, 0.02), -0.0915, 0.60 - 0.1 * k), fN, 0.16, 0.010, "rust_spot", k, 0.0014) for k in range(3)]
    g.lathe(
        [(0.055, 0), (0.058, 0.022), (0.055, 0.022), (0.052, 0.003), (0, 0.003)],
        (xv - 0.045, -0.0, 0) if 0 else (xv + 0.02, -0.10, 0),
        "tin_steel",
        16,
    )
    g.lathe([(0.050, 0.0035), (0, 0.0035)], (xv + 0.02, -0.10, 0), "rust_stain", 14)
    aged(
        lambda p, nn, su, c: (
            lerp(
                c,
                (c[0] * 0.55, c[1] * 0.42, c[2] * 0.28),
                max(
                    0,
                    min(
                        0.7, 0.9 * (nz(p.x * 7, p.y * 9, p.z * 3) - 0.15) + 0.7 * max(0, 1 - abs(p.x - xr) / 0.10) * (p.z < 0.35)
                    ),
                ),
            )
            if su == 8
            else None
        )
    )
    col("col_a", (n * p_ + 0.16, 0.22, 0.80), (0.03, 0, 0.40))
    done(g, "radiator_old", 5000, views=("front", "face"), shots=[shot("valve", (0.75, -0.75, 0.55), (0.28, 0, 0.22))])


run([bed_child, doll, ward_screen, linen_cart, pew, altar, bathtub_ward, ect_unit, couch_treat, radiator_old])
