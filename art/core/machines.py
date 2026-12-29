# The big things of Area 4, The Core. ONLY=name[,name] sh art/build.sh core/machines
# Front is -Y (+Z in the game), origin on the floor in the middle. Moving parts are own nodes with their turning point as origin; rotation 0 is what the model shows.
import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "deep"))
from _deepkit import *
from _deepkit import _lab
from mathutils import Matrix, Euler, Vector

MORE = (
    ("amber_tube_glow", "FF9A3C", "glow"),
    ("amber_core_glow", "FFB45E", "glow"),
    ("lamp_red_off", "5A1F1A", "gloss"),
    ("mach_paint", "5E6A66", "gloss"),
    ("mach_dark_paint", "3A4345", "gloss"),
    ("mach_blue_paint", "47596A", "gloss"),
    ("tape_brown_ink", "2E1C12", "gloss"),
    ("band_red_paint", "8E2F26", "gloss"),
    ("band_blue_paint", "35597C", "gloss"),
    ("band_yellow_paint", "B08A35", "gloss"),
    ("insul_porcelain", "4A2A20", "gloss"),
    ("fabric_rag", "6E5B4A", "matte"),
    ("fabric_overall", "3F4F5E", "matte"),
    ("leather_boot", "2A211B", "gloss"),
    ("ceramic_porcelain", "C6BEA9", "gloss"),
    ("copper_bar", "8A5A3C", "metal"),
    ("growth_a_ink", "6E3C14", "gloss"),
    ("growth_b_ink", "8C5118", "gloss"),
    ("growth_tip_ink", "C98A48", "gloss"),
    ("conc_plaster", "C9C5B8", "matte"),
    ("conc_mould", "A9A498", "matte"),
    ("wood_reel", "7A6248", "matte"),
    ("wood_reel_b", "6A5440", "matte"),
    ("rust_deep", "4A3022", "matte"),
    ("locker_paint", "5C7078", "gloss"),
    ("locker_b_paint", "566A62", "gloss"),
    ("cart_red_paint", "6E2C26", "gloss"),
)


def N_(ao=0.6, dust=0.35, low=0.15):
    g = new(ao, dust, low)
    [mat(*k) for k in MATS + MORE]
    return g


def cir(r, n, z=0, c=(0, 0), a0=0.0):
    return [(c[0] + r * math.cos(a0 + 2 * math.pi * i / n), c[1] + r * math.sin(a0 + 2 * math.pi * i / n), z) for i in range(n)]


def ringx(g, at, R, r, m, n=20, k=6, ax="Y"):  # hoop with its axis along ax
    x, y, z = at
    P = []
    for i in range(n):
        t = 2 * math.pi * i / n
        a, b = R * math.cos(t), R * math.sin(t)
        P.append((x + a, y, z + b) if ax == "Y" else (x + a, y + b, z) if ax == "Z" else (x, y + a, z + b))
    g.pipe(P, r, m, k, closed=True)


def bolts(g, at, R, k, ax="Y", s=-1, r=0.012, m="steel_worn", a0=0.3):
    for i in range(k):
        t = a0 + 2 * math.pi * i / k
        a, b = R * math.cos(t), R * math.sin(t)
        n = {"X": (s, 0, 0), "Y": (0, s, 0), "Z": (0, 0, s)}[ax]
        x, y, z = at
        p = (x + a, y, z + b) if ax == "Y" else (x + a, y + b, z) if ax == "Z" else (x, y + a, z + b)
        g.lathe(
            [(r, 0), (r * 0.9, s * r * 0.8)] if s > 0 else [(r * 0.9, -r * 0.8), (r, 0)],
            p,
            m,
            6,
            ax,
            cap=(s < 0, s > 0),
            smooth=False,
        )


def disc(g, at, n, r, m, k=14):
    n = Vector(n).normalized()
    t = n.cross(Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))).normalized()
    b = n.cross(t)
    at = Vector(at)
    g.add(
        [at + t * r * math.cos(2 * math.pi * i / k) + b * r * math.sin(2 * math.pi * i / k) for i in range(k)],
        [tuple(range(k))],
        m,
    )


def tube(g, P, R, m, k=7, lump=0.0, q=None):  # pipe that gets thinner; closed at both ends
    P = [Vector(p) for p in P]
    rows = []
    a = None
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        a = (
            (a - d * a.dot(d)).normalized()
            if a
            else d.cross(Vector((0.3, 0.2, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))).normalized()
        )
        b = d.cross(a)
        rows.append(
            [
                p + (a * math.cos(t) + b * math.sin(t)) * R[i] * (1 + (q.uniform(-lump, lump) if q else 0))
                for t in [2 * math.pi * j / k for j in range(k)]
            ]
        )
    g.strip([r + [r[0]] for r in rows], m, True)
    g.add(rows[0][::-1], [tuple(range(k))], m)
    g.add(rows[-1], [tuple(range(k))], m)


def flange(g, at, r, ax="Z", m="steel_dark", t=0.03, k=8):
    g.lathe([(r * 1.7, -t), (r * 1.7, t)], at, m, 16, ax, cap=(1, 1))
    x, y, z = at
    d = {"X": (t, 0, 0), "Y": (0, t, 0), "Z": (0, 0, t)}[ax]
    [bolts(g, tuple(a + s * b for a, b in zip(at, d)), r * 1.38, k, ax, s, min(0.016, r * 0.16)) for s in (-1, 1)]


def dial(g, at, R, rim="steel_dark", tilt=0.0, unit=None, size=1.0):
    """Round scale 0 to 6 facing -Y (leaning back by tilt): number 0 low left, 3 on top, 0.6 rad apart."""
    M = Euler((-tilt, 0, 0)).to_matrix()
    o = Vector(at)
    P = lambda u, v, w=0: o + M @ Vector((u, -w, v))
    k = 24
    A = [2 * math.pi * i / k for i in range(k)]
    g.strip(
        [
            [P(R * 1.10 * math.cos(t), R * 1.10 * math.sin(t), -0.06) for t in A],
            [P(R * 1.10 * math.cos(t), R * 1.10 * math.sin(t), 0.022) for t in A],
            [P(R * 1.0 * math.cos(t), R * 1.0 * math.sin(t), 0.022) for t in A],
            [P(R * 0.98 * math.cos(t), R * 0.98 * math.sin(t), 0.004) for t in A],
        ],
        rim,
        True,
        True,
    )
    g.add([P(R * 0.99 * math.cos(t), R * 0.99 * math.sin(t), 0.004) for t in A], [tuple(range(k))], "dial_face")
    S = Sheet(g, P(0, 0, 0.0048), M @ Vector((1, 0, 0)), M @ Vector((0, 0, 1)), 2 * R, 2 * R)
    S.l = 0.0003
    for i in range(31):
        t = math.pi / 2 + 1.8 - 0.12 * i
        big = i % 5 == 0
        r0, r1 = R * (0.72 if big else 0.80), R * 0.90
        w = R * (0.018 if big else 0.008)
        c, s = math.cos(t), math.sin(t)
        S.fill(
            [
                (r0 * c + s * w, r0 * s - c * w),
                (r1 * c + s * w, r1 * s - c * w),
                (r1 * c - s * w, r1 * s + c * w),
                (r0 * c - s * w, r0 * s + c * w),
            ],
            "ink",
        )
        if big:
            S.type(str(i // 5), R * 0.54 * c, R * 0.54 * s - R * 0.09, R * 0.19, "ink", mono=False, align="C", bold=0.17, wob=0)
    if unit:
        S.type(unit, 0, -R * 0.62, R * 0.11, "ink_soft", mono=False, align="C", bold=0.15, wob=0)
    return P, M


def dial_needle(name, at, R, tilt=0.0, m="ink_red"):
    q = G()
    t = math.pi / 2 + 1.8
    c, s = math.cos(t), math.sin(t)
    f = lambda u, v, w: (u * c - v * s, -w, u * s + v * c)
    q.add(
        [
            f(-R * 0.20, -R * 0.045, 0.013),
            f(-R * 0.20, R * 0.045, 0.013),
            f(R * 0.80, R * 0.012, 0.013),
            f(R * 0.80, -R * 0.012, 0.013),
        ][::-1],
        [(0, 1, 2, 3)],
        m,
    )
    q.lathe([(0, -0.019), (R * 0.07, -0.018), (R * 0.09, -0.006)], (0, 0, 0), "black_crackle", 8, "Y")
    o = q.obj(name, (0, 0, 0))
    o.location = at
    o.rotation_euler = (-tilt, 0, 0)
    return o


def plinth(g, w, d, h, m="conc_c", z=0):
    g.box((w, d, h), (0, 0, z + h / 2), m, b=0.02, cut=0.5)


def rustspots(g, pts, seed=1, m="rust_spot"):
    q = random.Random(seed)
    for p, n in pts:
        blot(g, p, n, q.uniform(0.012, 0.045), m, 8, int(q.random() * 999), q.uniform(0.6, 1.5), 0.0015)


def facespots(g, x0, x1, z0, z1, y, k, seed=1, m="rust_spot"):
    q = random.Random(seed)
    rustspots(g, [((q.uniform(x0, x1), y, q.uniform(z0, z1)), (0, -1, 0)) for _ in range(k)], seed, m)


def core_heart():
    g = N_(1.2, 0.30, 0.2)
    q = random.Random(5)
    W = 1.2
    # base: a round machine room of its own, panels and doors all round
    g.lathe(
        [(1.20, 0), (1.20, 0.10), (1.12, 0.14), (1.12, 0.92), (1.18, 0.96), (1.18, 1.04), (0.95, 1.10), (0.78, 1.12)],
        (0, 0, 0),
        "mach_dark_paint",
        24,
    )
    for i in range(12):
        a = 2 * math.pi * i / 12 - math.pi / 2
        u = Vector((math.cos(a), math.sin(a), 0))
        t = Vector((-u.y, u.x, 0))
        R_ = (0, 0, a + math.pi / 2)
        c = u * 1.105
        g.box(
            (0.50, 0.04, 0.66), tuple(c + Vector((0, 0, 0.53))), ("mach_paint", "cab_grey", "mach_paint")[i % 3], rot=R_, b=0.012
        )
        if i % 3 == 0:
            for k in range(5):
                g.box((0.36, 0.012, 0.018), tuple(u * 1.128 + Vector((0, 0, 0.34 + 0.07 * k))), "ink_dark", rot=R_)
        elif i % 3 == 1:
            for k in range(3):
                p = u * 1.13 + t * (-0.14 + 0.14 * k) + Vector((0, 0, 0.68))
                g.pipe([p, p + u * 0.03], 0.045, "steel_dark", 10)
                disc(g, p + u * 0.031, u, 0.040, "dial_face")
                g.pipe([p + u * 0.032, p + u * 0.032 + t * 0.02 * (k - 1) + Vector((0, 0, 0.03))], 0.003, "ink_red", 3)
            for k in range(6):
                p = u * 1.128 + t * (-0.17 + 0.068 * k) + Vector((0, 0, 0.42))
                g.pipe([p, p + u * 0.035], 0.014, "bakelite_plastic", 6)
        else:
            for s in (-1, 1):
                p = u * 1.128 + t * s * 0.19
                g.box((0.02, 0.02, 0.08), tuple(p + Vector((0, 0, 0.53))), "steel_worn", rot=R_)
            blot(g, u * 1.127 + t * 0.05 + Vector((0, 0, 0.5)), u, 0.05, "rust_spot", 9, i, 1.3, 0.001)
        for s in (-1, 1):
            for zz in (0.24, 0.82):
                screw(g, u * 1.126 + t * s * 0.225 + Vector((0, 0, zz)), u, 0.010, "steel_worn")

    # the spine at the back, the breastbone in front, ribs between them: a chest three metres high
    def prof(z):
        f = max(0, min(1, (z - 1.1) / 5.4))
        return 0.72 + 0.46 * math.sin(math.pi * min(1, f * 1.12 + 0.06)) ** 0.8

    for z0, z1 in ((1.1, 6.75),):
        g.box((0.34, 0.26, z1 - z0), (0, 1.0, (z0 + z1) / 2), "mach_dark_paint", b=0.03, cut=1.1)
        [g.box((0.46, 0.34, 0.10), (0, 1.0, 1.35 + 0.40 * k), "steel_worn", b=0.02) for k in range(14)]
        g.pipe(
            [
                (0, -prof(1.7) * 1.0, 1.50),
                (0, -prof(2.0) * 1.0, 1.95),
                (0, -prof(3.0) * 1.02, 3.0),
                (0, -prof(4) * 1.02, 4.0),
                (0, -prof(5) * 0.98, 5.0),
            ],
            0.075,
            "steel_dark",
            8,
        )
    for i in range(9):
        zf = 1.95 + 0.40 * i
        r = prof(zf)
        for s in (-1, 1):
            P = []
            for k in range(11):
                t = k / 10
                a = math.pi / 2 - math.pi * t
                x = s * math.cos(a) * r * 1.0
                y = math.sin(a) * (r * 1.0 if t > 0.5 else 1.0 - (1 - r) * t * 2)
                P.append((x, y, zf + 0.42 * math.cos(math.pi * t * 0.5) - 0.42 * t * 0.35))
            g.pipe(P, 0.052 - 0.0015 * i, "steel_worn", 7)
            p = Vector(P[4])
            g.pipe([p - Vector((0, 0, 0.07)), p + Vector((0, 0, 0.07))], 0.066, "steel_dark", 7)
            if i in (1, 4, 7):
                cable(
                    g,
                    [
                        Vector(P[2]) * 1.03,
                        Vector(P[3]) * 1.10 + Vector((0, 0, -0.35)),
                        Vector(P[2]) * 1.08 + Vector((0, 0, -0.9)),
                        Vector(P[1]) * 1.05 + Vector((0, 0, -1.3)),
                    ],
                    0.022,
                    "rubber",
                    5,
                    3,
                )
    # the glass column with the light in it
    for z in (1.12, 3.02, 4.92, 6.72):
        g.lathe(
            [(0.60, -0.06), (0.66, -0.05), (0.66, 0.05), (0.60, 0.06), (0.50, 0.06), (0.50, -0.06)], (0, 0, z), "steel_dark", 20
        )
    for z0, z1 in ((1.18, 2.96), (3.08, 4.86), (4.98, 6.66)):
        g.lathe([(0.52, 0), (0.52, z1 - z0)], (0, 0, z0), "glass", 20)
        [
            g.pipe(
                [(0.60 * math.cos(a), 0.60 * math.sin(a), z0 - 0.06), (0.60 * math.cos(a), 0.60 * math.sin(a), z1 + 0.06)],
                0.014,
                "brass",
                6,
            )
            for a in (0.6, 1.65, 2.7, 3.75, 4.8, 5.85)
        ]
    # head: collar, insulators, cable ends reaching for the ceiling
    g.lathe(
        [(0.66, 6.78), (0.95, 6.86), (1.0, 6.95), (1.0, 7.10), (0.80, 7.20), (0.50, 7.24), (0.50, 7.36), (0.0, 7.38)][::1],
        (0, 0, 0),
        "mach_dark_paint",
        20,
    )
    for i in range(8):
        a = 2 * math.pi * (i + 0.5) / 8
        x, y = 0.74 * math.cos(a), 0.74 * math.sin(a)
        g.lathe(
            [(0.06, 7.18), (0.075, 7.21), (0.05, 7.235), (0.07, 7.265), (0.045, 7.29), (0.062, 7.32), (0.035, 7.35)],
            (x, y, 0),
            "ceramic_porcelain",
            8,
        )
        g.pipe([(x, y, 7.34), (x * 1.02, y * 1.02, 7.5)], 0.030, "rubber", 6)
    # magnetic drums: three rings that turn, tape shining on them, heads that touch it stand still
    for i, (z, r, h) in enumerate(((1.36, 0.86, 0.26), (5.62, 0.90, 0.30), (6.36, 0.84, 0.22))):
        w = G()
        w.lathe(
            [
                (r - 0.16, -h / 2),
                (r - 0.02, -h / 2),
                (r, -h / 2 + 0.02),
                (r, -h / 2 + 0.035),
                (r - 0.022, -h / 2 + 0.045),
                (r - 0.022, h / 2 - 0.045),
                (r, h / 2 - 0.035),
                (r, h / 2 - 0.02),
                (r - 0.02, h / 2),
                (r - 0.16, h / 2),
                (r - 0.16, -h / 2),
            ],
            (0, 0, 0),
            "steel_worn",
            32,
        )
        w.lathe([(r - 0.019, -h / 2 + 0.05), (r - 0.019, h / 2 - 0.05)], (0, 0, 0), "tape_brown_ink", 32)
        for k in range(12):
            a = 2 * math.pi * k / 12
            u = Vector((math.cos(a), math.sin(a), 0))
            w.pipe(
                [u * (r - 0.09) + Vector((0, 0, h / 2)), u * (r - 0.09) + Vector((0, 0, h / 2 + 0.012))],
                0.028,
                "ink_dark" if k % 3 else "brass",
                7,
            )
            w.box((0.012, 0.018, h - 0.10), tuple(u * (r - 0.012)), "brass" if k % 6 == 0 else "steel_dark", rot=(0, 0, a))
        for k in range(5):
            a = 2 * math.pi * k / 5 + 0.3 * i
            w.box((r * 0.20, 0.05, 0.035), (math.cos(a) * (r - 0.24), math.sin(a) * (r - 0.24), 0), "steel_dark", rot=(0, 0, a))
        w.obj(f"ring_{i+1}", (0, 0, 0)).location = (0, 0, z)
        for a in (-2.2, -0.9, 0.45, 2.4):
            u = Vector((math.cos(a), math.sin(a), 0))
            g.box((0.07, 0.09, h * 0.7), tuple(u * (r + 0.050) + Vector((0, 0, z))), "bakelite_plastic", rot=(0, 0, a), b=0.01)
            g.pipe(
                [
                    u * (r + 0.08) + Vector((0, 0, z)),
                    u * (r + 0.12) + Vector((0, 0, z - 0.05)),
                    u * (r + 0.10) + Vector((0, 0, z - h * 0.8 - 0.08)) if i else u * (r + 0.06) + Vector((0, 0, z - 0.28)),
                ],
                0.014,
                "rubber",
                5,
            )
    # light: a string of glowing bodies on a thin stem
    l = G()
    l.lathe([(0.035, 1.2), (0.035, 6.64)], (0, 0, 0), "amber_core_glow", 8)
    for i in range(17):
        z = 1.42 + 0.32 * i
        r = (0.20 + 0.13 * math.sin(math.pi * (i + 0.5) / 17)) * (1 if i % 2 else 0.82)
        l.lathe(
            [(0, -0.10), (r * 0.55, -0.085), (r * 0.95, -0.03), (r, 0.0), (r * 0.95, 0.03), (r * 0.55, 0.085), (0, 0.10)],
            (0, 0, z),
            "amber_core_glow" if i % 2 else "amber_tube_glow",
            14,
        )
    for k in range(5):
        a = 1.257 * k
        l.pipe(
            [(0.36 * math.cos(a + 0.25 * j), 0.36 * math.sin(a + 0.25 * j), 1.25 + 0.54 * j) for j in range(11)],
            0.010,
            "amber_tube_glow",
            4,
        )
    l.obj("glow_core")
    for i in range(7):
        a = 0.35 + math.pi * i / 6.4
        p = Vector((1.15 * math.cos(a), 1.15 * math.sin(a), 0.25))
        u = Vector((math.cos(a), math.sin(a), 0))
        cable(
            g,
            [
                p - u * 0.05,
                p + u * 0.10 + Vector((0, 0, -0.05)),
                p + u * 0.16 + Vector((0.05, 0, -0.20)),
                p + u * (0.10) + Vector((0.30 * math.cos(i), 0.12, -0.225)),
            ],
            0.035,
            "rubber",
            6,
            4,
        )
    plaque(g, (0, -1.182, 1.0), 0.40, 0.055, "CONDUIT  DO NOT TOUCH", None, "brass_bright", "ink_dark", 2)
    col("body", (1.75, 2.3, 7.4), (0, 0, 3.7))
    col("body2", (2.35, 1.45, 7.4), (0, 0, 3.7))
    marker("at_light", (0, -0.2, 3.6))
    done(
        g,
        "core_heart",
        25000,
        views=("front", "back"),
        shots=[
            shot("up", (0.9, -3.2, 1.6), (0, 0, 3.6), 22),
            shot("base", (1.5, -2.8, 1.5), (0, 0, 0.9), 35),
            shot("ribs", (-1.4, -2.9, 3.6), (0, 0, 4.6), 35),
        ],
    )


def valve_station():
    g = N_(0.5)
    g.box((0.62, 0.46, 0.05), (0, 0.02, 0.025), "steel_dark", b=0.008)
    bolts(g, (0, 0.02, 0.05), 0.0, 0)
    [
        g.lathe([(0.020, 0), (0.018, 0.018)], (x, y + 0.02, 0.05), "steel_worn", 6, cap=(0, 1), smooth=False)
        for x in (-0.27, 0.27)
        for y in (-0.19, 0.19)
    ]
    # the pipe comes out of the floor, passes the valve and goes back into the floor behind
    g.pipe([(0, 0, 0.05), (0, 0, 1.02)], 0.095, "mach_paint", 14)
    flange(g, (0, 0, 0.16), 0.095)
    flange(g, (0, 0, 0.88), 0.095)
    g.lathe(
        [(0.10, 0.90), (0.17, 0.98), (0.20, 1.08), (0.20, 1.22), (0.17, 1.32), (0.10, 1.38)],
        (0, 0, 0),
        "mach_dark_paint",
        14,
        cap=(1, 1),
    )
    g.pipe([(0, 0.05, 1.15), (0, 0.24, 1.15), (0, 0.32, 1.08), (0, 0.34, 0.95), (0, 0.34, 0.0)], 0.075, "mach_paint", 12)
    flange(g, (0, 0.21, 1.15), 0.075, "Y")
    flange(g, (0, 0.34, 0.30), 0.075)
    g.box((0.30, 0.22, 0.03), (0, 0.34, 0.012), "steel_dark")
    g.lathe(
        [(0.055, -0.30), (0.055, -0.24), (0.085, -0.23), (0.085, -0.19), (0.13, -0.18), (0.13, -0.12)],
        (0, 0, 1.15),
        "steel_dark",
        14,
        "Y",
        cap=(1, 0),
    )
    bolts(g, (0, -0.18, 1.15), 0.108, 6, "Y", -1, 0.011)
    for s in (-1, 1):
        g.pipe([(s * 0.20, -0.02, 1.02), (s * 0.25, -0.02, 0.85), (s * 0.25, -0.02, 0.05)], 0.022, "steel_worn", 6)
    # dial on a bent pipe above the wheel
    g.pipe([(0, 0, 1.36), (0, 0, 1.46), (0, -0.06, 1.52), (0, -0.10, 1.52)], 0.020, "brass", 8)
    g.lathe([(0.125, -0.17), (0.125, -0.10), (0.06, -0.08)], (0, 0, 1.53), "steel_dark", 20, "Y", cap=(1, 1))
    dial(g, (0, -0.176, 1.53), 0.115, "steel_worn", 0, "BAR")
    w = G()
    R = 0.25
    ringx(w, (0, 0, 0), R - 0.018, 0.018, "red_worn_paint", 28, 8)
    w.lathe([(0.045, -0.03), (0.050, -0.02), (0.050, 0.035), (0.035, 0.05)], (0, 0, 0), "red_worn_paint", 12, "Y", cap=(1, 1))
    w.lathe([(0.018, -0.055), (0.022, -0.03)], (0, 0, 0), "brass", 6, "Y", cap=(1, 0), smooth=False)
    for k in range(5):
        a = math.pi / 2 + 2 * math.pi * k / 5
        c, s = math.cos(a), math.sin(a)
        w.pipe(
            [(c * 0.04, 0, s * 0.04), (c * 0.13, 0.012, s * 0.13), (c * (R - 0.02), 0, s * (R - 0.02))],
            0.0125,
            "red_worn_paint",
            6,
        )
    for a0_, a1_ in ((0.5, 1.15), (2.1, 2.5), (3.6, 3.75)):
        w.pipe(
            [
                ((R - 0.018) * math.cos(a0_ + (a1_ - a0_) * j / 5), -0.0014, (R - 0.018) * math.sin(a0_ + (a1_ - a0_) * j / 5))
                for j in range(6)
            ],
            0.0172,
            "steel_worn",
            8,
        )
    w.obj("wheel", (0, 0, 0)).location = (0, -0.33, 1.15)
    dial_needle("needle", (0, -0.176, 1.53), 0.115)
    for nme, m in (("red", "band_red_paint"), ("blue", "band_blue_paint"), ("yellow", "band_yellow_paint")):
        b = G()
        b.lathe([(0.0975, 0.46), (0.0975, 0.66)], (0, 0, 0), m, 16)
        b.lathe([(0.0775, 0.52), (0.0775, 0.72)], (0, 0.34, 0), m, 14)
        b.lathe([(0.1275, -0.150), (0.1275, -0.125)], (0, 0, 1.53), m, 20, "Y")
        b.box((0.15, 0.004, 0.075), (0, -0.215, 0.98), m)
        q = random.Random(3)
        for k in range(5):
            a = -math.pi / 2 + q.uniform(-1.4, 1.4)
            blot(
                b,
                (0.0977 * math.cos(a), 0.0977 * math.sin(a), q.uniform(0.48, 0.64)),
                (math.cos(a), math.sin(a), 0),
                q.uniform(0.010, 0.020),
                "mach_paint",
                7,
                k,
                1.2,
                0.0008,
            )
        b.obj("band_" + nme)
    g.box((0.16, 0.012, 0.085), (0, -0.207, 0.98), "steel_worn")
    g.box((0.03, 0.10, 0.03), (0, -0.155, 0.98), "steel_dark")
    drip(g, (0.03, -0.0965, 0.86), (0, -1, 0), 0.18, 0.03, "rust_stain", 2, 0.002)
    col("valve", (0.62, 0.74, 1.62), (0, 0.06, 0.81))
    done(g, "valve_station", 6000, views=("front", "back"), shots=[shot("hand", (0.05, -1.0, 1.62), (0, 0, 1.33), 45)])


def core_bridge():
    g = N_(0.6, 0.3, 0)
    L = 3.9
    W = 1.8
    for s in (-1, 1):  # the bearings stay on the edge
        g.box((0.16, 0.26, 0.18), (s * 1.00, -0.13, 0.09), "mach_dark_paint", b=0.015)
        g.lathe([(0.075, -0.09), (0.075, 0.09)], (s * 1.00, 0, 0.02), "steel_worn", 12, "X", cap=(1, 1))
        [
            g.lathe([(0.016, 0), (0.014, 0.014)], (s * 1.0 + a * 0.05, -0.21, 0.18), "steel_worn", 6, cap=(0, 1), smooth=False)
            for a in (-1, 1)
        ]
    p = G()
    p.lathe([(0.045, -0.93), (0.045, 0.93)], (0, 0, -0.0), "steel_dark", 10, "X", cap=(1, 1))
    for s in (-1, 1):
        p.box((0.10, 3.60, 0.24), (s * 0.84, 1.84, -0.115), "mach_dark_paint", b=0.012, cut=0.9)
        p.box((0.16, 3.60, 0.02), (s * 0.84, 1.84, -0.235), "mach_dark_paint", cut=0.9)
        [p.box((0.02, 0.05, 0.20), (s * 0.785, 0.35 + 0.6 * k, -0.115), "steel_dark") for k in range(6)]
    for k in range(7):
        p.box((1.6, 0.07, 0.12), (0, 0.12 + 0.59 * k if k < 6 else 3.60, -0.07), "steel_dark")
    for k in range(6):
        a, b = 0.12 + 0.59 * k, 0.12 + 0.59 * (k + 1) if k < 5 else 3.60
        p.wire((-0.79, a, -0.13), (0.79, b, -0.13), 0.014, "steel_dark")
    p.box((W, L - 0.02, 0.012), (0, L / 2 + 0.0, 0.008), "steel_plate_b", cut=0.45)
    q = random.Random(4)
    for i in range(6):
        p.box((W - 0.24, 0.006, 0.004), (0, 0.65 * i + 0.02, 0.015), "ink_seam")
    for i in range(38):  # raised tread
        for j in range(9):
            if q.random() < 0.12:
                continue
            x, y = -0.72 + 0.18 * j + (0.09 if i % 2 else 0), 0.10 + 0.099 * i
            s = 1 if (i + j) % 2 else -1
            if x > 0.80:
                continue
            c, d = 0.030 * 0.7, 0.030 * 0.7 * s
            p.add(
                [
                    (x - c - 0.005 * s, y - d + 0.005, 0.0148),
                    (x - c + 0.005 * s, y - d - 0.005, 0.0148),
                    (x + c + 0.005 * s, y + d - 0.005, 0.0148),
                    (x + c - 0.005 * s, y + d + 0.005, 0.0148),
                ],
                [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)],
                "steel_worn",
            )
    for s in (-1, 1):  # rails, kick plate, worn hand rail
        p.pipe(
            [
                (s * 0.86, 0.10, 0.0),
                (s * 0.86, 0.10, 1.0),
                (s * 0.86, 0.16, 1.05),
                (s * 0.86, L - 0.30, 1.05),
                (s * 0.86, L - 0.24, 1.0),
                (s * 0.86, L - 0.24, 0.0),
            ],
            0.024,
            "steel_rail",
            8,
        )
        [p.pipe([(s * 0.86, 0.10, h), (s * 0.86, L - 0.24, h)], 0.013, "steel_rail", 6) for h in (0.38, 0.71)]
        [p.pipe([(s * 0.86, y, 0.0), (s * 0.86, y, 1.05)], 0.019, "steel_rail", 6) for y in (0.98, 1.86, 2.74)]
        p.box((0.008, L - 0.36, 0.11), (s * 0.875, L / 2 - 0.07, 0.07), "steel_plate_a", cut=0.9)
        [
            p.pipe([(s * 0.86, a_, 1.0505), (s * 0.86, b_, 1.0505)], 0.0243, "steel_edge", 8)
            for a_, b_ in ((0.55, 1.15), (1.6, 1.82), (2.3, 2.65))
        ]
        for k in range(12):
            x0 = s * 0.79
            y = 0.16 + 0.30 * k
            (
                p.add(
                    [
                        (x0 - 0.045, y, 0.0156),
                        (x0 + 0.045, y + 0.06, 0.0156),
                        (x0 + 0.045, y + 0.17, 0.0156),
                        (x0 - 0.045, y + 0.11, 0.0156),
                    ],
                    [(0, 1, 2, 3)],
                    "paint_line_yellow",
                )
                if q.random() > 0.15
                else None
            )
    p.box((1.5, 0.14, 0.03), (0, L - 0.09, -0.013), "steel_worn", b=0.006)
    for i in range(12):
        blot(
            p,
            (q.uniform(-0.7, 0.7), q.uniform(0.2, 3.7), 0.0146),
            (0, 0, 1),
            q.uniform(0.02, 0.055),
            "rust_deep",
            11,
            i,
            0.7,
            0.0004,
        )
    p.obj("span", (0, 0, 0))
    col("deck", (1.8, 3.9, 0.2), (0, 1.95, -0.09))
    col("rail_l", (0.08, 3.62, 1.05), (-0.87, 1.88, 0.54))
    col("rail_r", (0.08, 3.62, 1.05), (0.87, 1.88, 0.54))
    done(g, "core_bridge", 12000, ground=False, views=("front", "back"), shots=[shot("walk", (0, -1.0, 1.6), (0, 2.6, 0.1), 24)])


def cabin_desk():
    g = N_(0.5, 0.10, 0.12)
    W, D = 3.6, 0.9
    q = random.Random(8)
    for x in (-1.2, 0, 1.2):  # three pedestals, open knee space between
        w = 0.52 if x else 0.46
        g.box((w, 0.68, 0.70), (x, 0.06, 0.41), "cab_green", b=0.01, cut=0.35)
        g.box((w - 0.04, 0.62, 0.07), (x, 0.08, 0.035), "steel_dark")
        for k in range(2):
            g.box((w - 0.05, 0.012, 0.30), (x, -0.286, 0.24 + 0.33 * k), "cab_green", b=0.004)
            g.box((0.12, 0.018, 0.016), (x, -0.30, 0.33 + 0.33 * k), "steel_worn", b=0.003)
        boxchips(g, (w, 0.68, 0.70), (x, 0.06, 0.41), 4, 0.012, 0.006, int(x * 3) + 4, "flfr")
        facespots(g, x - 0.2, x + 0.2, 0.1, 0.7, -0.293, 3, int(x * 5) + 9)
    g.box((W, 0.40, 0.045), (0, -0.25, 0.775), "top_black", b=0.008, cut=0.6)  # writing edge
    T = math.radians(24)
    c, s = math.cos(T), math.sin(T)
    H = 0.50  # sloping board
    P = lambda u, v, w=0.0: Vector((u, -0.045 + v * c + w * s * -1, 0.80 + v * s + w * c))
    PV = Vector((0, -s, c))
    V = [P(-W / 2, 0), P(W / 2, 0), P(W / 2, H), P(-W / 2, H)]
    back = 0.45
    nx = 12
    for i in range(nx):
        a, b = -W / 2 + W * i / nx, -W / 2 + W * (i + 1) / nx
        g.add([P(a, 0), P(b, 0), P(b, H), P(a, H)], [(0, 1, 2, 3)], "cab_grey")
        zt = P(0, H).z
        g.add([(b, back, 0.755), (a, back, 0.755), (a, back, zt), (b, back, zt)], [(0, 1, 2, 3)], "cab_green")
        g.add([P(a, H), P(b, H), (b, back, zt), (a, back, zt)], [(0, 1, 2, 3)], "cab_grey")
    for sd in (-1, 1):
        x = sd * W / 2
        f = [(x, -0.045, 0.755), (x, back, 0.755), (x, back, P(0, H).z), tuple(P(x, H)), tuple(P(x, 0))]
        g.add(f if sd > 0 else f[::-1], [tuple(range(5))], "cab_green")
    g.box((W, 0.49, 0.02), (0, 0.20, 0.765), "cab_green")
    for u in (-0.62, 0.62):
        a, b = P(u, 0, 0.001), P(u, H, 0.001)
        g.add(
            [P(u - 0.003, 0, 0.001), P(u + 0.003, 0, 0.001), P(u + 0.003, H, 0.001), P(u - 0.003, H, 0.001)],
            [(0, 1, 2, 3)],
            "ink_dark",
        )

    def onboard(u, v, w=0.0012):
        return P(u, v, w)

    # the picture that matters: three pressures in their colours, each with its lamp
    tilt = math.pi / 2 - T
    for i, (u, m) in enumerate(((-0.40, "band_red_paint"), (0, "band_blue_paint"), (0.40, "band_yellow_paint"))):
        o = P(u, 0.27, 0.030)
        g.pipe([P(u, 0.27, 0), P(u, 0.27, 0.03)], 0.128, "steel_dark", 20)
        dial(g, o, 0.115, m, tilt, "BAR")
        n_ = dial_needle(f"needle_{i}", o, 0.115, tilt)
        S = Sheet(g, P(u, 0.27, 0.001), (1, 0, 0), P(0, 1) - P(0, 0), 0.3, 0.5)
        S.l = 0.0006
        S.rect(-0.10, -0.200, 0.10, -0.160, m)
        S.type(
            ("RED", "BLUE", "YELLOW")[i],
            0,
            -0.190,
            0.020,
            "sticker_white_paint",
            mono=False,
            align="C",
            bold=0.17,
            wob=0,
            l=0.0012,
        )
        g.pipe([P(u, 0.450, 0), P(u, 0.450, 0.014)], 0.026, "steel_worn", 12)
        k = G()
        a = P(u, 0.450, 0.014)
        k.lathe([(0, 0.020), (0.012, 0.018), (0.019, 0.008), (0.020, 0)][::-1], (0, 0, 0), "lamp_green_glow", 10)
        o_ = k.obj(f"lamp_{i}")
        o_.location = a
        o_.rotation_euler = (T, 0, 0)
    # left board: switches, small meters; right board: the lever for the bridge
    for i in range(5):
        for j in range(2):
            u, v = -1.58 + 0.20 * i, 0.13 + 0.13 * j
            g.pipe([P(u, v, 0), P(u, v, 0.008)], 0.022, "steel_worn", 10)
            d = 0.5 * (1 if q.random() < 0.6 else -1)
            g.pipe([P(u, v, 0.006), P(u, v + d * 0.022, 0.036)], 0.006, "bakelite_plastic", 6)
    for i in range(3):
        u = -1.50 + 0.30 * i
        g.pipe([P(u, 0.40, 0), P(u, 0.40, 0.018)], 0.058, "steel_dark", 16)
        disc(g, P(u, 0.40, 0.0188), PV, 0.053, "dial_face", 16)
        e = P(u + 0.030 * math.cos(2.2 - i), 0.40 + 0.030 * math.sin(2.2 - i), 0.0200)
        f = P(u, 0.40, 0.0200)
        g.pipe([f, e], 0.002, "ink_red", 3)
    S = Sheet(g, P(-1.18, 0.02, 0.001), (1, 0, 0), P(0, 1) - P(0, 0), 1, 0.06)
    S.l = 0.0006
    S.type("LIGHT   HORN   FANS   PUMPS   PHONE", 0, 0.022, 0.017, "ink", mono=False, align="C", bold=0.15, wob=0)
    u = 1.12
    S = Sheet(g, P(u, 0.25, 0.001), (1, 0, 0), P(0, 1) - P(0, 0), 0.8, 0.5)
    S.l = 0.0006
    [
        S.rect(*k_, "dial_face", 0.0002)
        for k_ in (
            (-0.35, 0.145, -0.11, 0.235),
            (-0.36, -0.025, -0.10, 0.065),
            (0.115, 0.155, 0.215, 0.20),
            (0.115, -0.21, 0.255, -0.165),
        )
    ]
    S.type("BRIDGE", -0.23, 0.175, 0.040, "ink", mono=False, align="C", bold=0.18, wob=0)
    S.type("UP", 0.145, 0.165, 0.024, "ink", mono=False, bold=0.17, wob=0)
    S.type("DOWN", 0.145, -0.20, 0.024, "ink", mono=False, bold=0.17, wob=0)
    S.type("SET ALL THREE\nPRESSURES FIRST", -0.23, 0.03, 0.018, "ink", mono=False, align="C", bold=0.15, wob=0)
    pv = P(u, 0.235, 0.02)
    g.box((0.13, 0.40, 0.05), tuple(P(u, 0.235, 0.012)), "steel_dark", rot=(T, 0, 0), b=0.008)
    g.add(
        [P(u - 0.016, 0.05, 0.0385), P(u + 0.016, 0.05, 0.0385), P(u + 0.016, 0.42, 0.0385), P(u - 0.016, 0.42, 0.0385)],
        [(0, 1, 2, 3)],
        "void",
    )
    l = G()
    d = Vector((0, math.sin(math.radians(18)), math.cos(math.radians(18))))
    l.lathe([(0.045, -0.018), (0.045, 0.018)], (0, 0, 0), "steel_worn", 12, "X", cap=(1, 1))
    l.pipe([d * 0.0, d * 0.33], 0.0135, "steel_worn", 8)
    l.pipe([d * 0.30 + Vector((-0.07, 0, 0)), d * 0.30 + Vector((0.07, 0, 0))], 0.022, "red_worn_paint", 10)
    l.pipe([d * 0.30 - d * 0.03, d * 0.30 + d * 0.03], 0.022, "red_worn_paint", 8)
    l.obj("bridge_lever", (0, 0, 0)).location = pv
    marker("at_lever", tuple(pv + d * 0.30))
    # what lay there on the last night
    S = flat(g, -0.75, -0.26, 0.7985, 0.06, 0.30, 0.21, None, 3, 0.6)
    S.body("paper_old", 3, 2)
    S.type("SHIFT LOG", -0.13, 0.075, 0.012, "ink", mono=False, bold=0.17, wob=0)
    S.hand(
        "02:10  all three steady\n02:50  it beats faster\n03:05  someone is on the bridge\n03:20",
        -0.13,
        0.045,
        0.0095,
        "ink_blue",
        gap=1.9,
    )
    S = flat(g, 0.62, -0.27, 0.7985, -0.2, 0.21, 0.297, None, 5, 0.6)
    S.body("paper_white", 2, 3)
    S.type("PRESSURE  1987", -0.085, 0.12, 0.011, "ink", mono=False, bold=0.17, wob=0)
    [S.rect(-0.085, 0.09 - 0.022 * k, 0.02 + 0.05 * ((k * 3) % 2), 0.094 - 0.022 * k, "ink_soft") for k in range(8)]
    S.ring(0.03, -0.05, 0.038)
    g.lathe(
        [(0.032, 0), (0.036, 0.005), (0.036, 0.09), (0.033, 0.09), (0.031, 0.01), (0, 0.01)], (0.30, -0.33, 0.798), "enamel", 14
    )
    g.pipe([(-0.60, -0.33, 0.803), (-0.46, -0.30, 0.803)], 0.004, "wood_panel_a", 6)
    [
        chips(
            g,
            (-W / 2 + 0.6 * k, -0.45, 0.7965),
            (-W / 2 + 0.6 * (k + 1), -0.45, 0.7965),
            (0, 0, 1),
            (0, -1, 0),
            2,
            0.012,
            0.004,
            "conc_b",
            k,
        )
        for k in range(6)
    ]
    col("desk", (3.6, 0.92, 1.02), (0, 0, 0.51))
    done(
        g,
        "cabin_desk",
        12000,
        views=("front", "back"),
        shots=[shot("sit", (0, -0.95, 1.55), (0, 0.15, 0.92), 26), shot("lever", (0.95, -0.8, 1.5), (1.1, 0.1, 0.95), 35)],
    )


def conduit_chair():
    g = N_(0.5, 0.35, 0.15)
    q = random.Random(6)
    g.lathe([(0.62, 0), (0.62, 0.05), (0.58, 0.07), (0, 0.07)], (0, 0.10, 0), "steel_plate_b", 24)
    bolts(g, (0, 0.10, 0.07), 0.56, 12, "Z", 1, 0.014)
    g.lathe([(0.20, 0.07), (0.16, 0.10), (0.13, 0.30), (0.17, 0.36)], (0, 0.05, 0), "mach_dark_paint", 14)
    g.box((0.60, 0.58, 0.05), (0, 0.04, 0.375), "steel_dark", b=0.01)

    # cushions of old leather, cracked, seat height 0.48
    def cushion(w, d, t, at, rot, m="vinyl_black_leather", nx=6, ny=6):
        R_ = Euler(rot).to_matrix()
        rows = []
        for j in range(ny + 1):
            r = []
            for i in range(nx + 1):
                u, v = i / nx * 2 - 1, j / ny * 2 - 1
                e = max(0, (1 - abs(u) ** 4) * (1 - abs(v) ** 4)) ** 0.5
                h = t * (0.35 + 0.65 * e) - 0.012 * math.exp(-((u * 1.2) ** 2 + (v + 0.1) ** 2) * 3)
                r.append(Vector(at) + R_ @ Vector((u * w / 2, v * d / 2, h)))
            rows.append(r)
        g.strip(rows, m, True)
        lo = [
            [Vector(at) + R_ @ Vector(((i / nx * 2 - 1) * w / 2, (j / ny * 2 - 1) * d / 2, 0)) for i in range(nx + 1)]
            for j in range(ny + 1)
        ]
        E = [
            (rows[0], lo[0]),
            ([r[-1] for r in rows], [r[-1] for r in lo]),
            (rows[-1][::-1], lo[-1][::-1]),
            ([r[0] for r in rows][::-1], [r[0] for r in lo][::-1]),
        ]
        [g.strip([b, a], m) for a, b in E]
        return R_

    cushion(0.54, 0.52, 0.085, (0, 0.01, 0.400), (0, 0, 0))
    tl = math.radians(8)
    B = lambda u, v, w=0.0: Vector(
        (u, 0.30 + v * math.sin(tl) - w * math.cos(tl), 0.46 + v * math.cos(tl) + w * math.sin(tl) * 0)
    )
    g.box((0.56, 0.05, 0.98), tuple(B(0, 0.46, -0.025)), "steel_dark", rot=(-tl, 0, 0), b=0.012)
    cushion(0.48, 0.56, 0.075, tuple(B(0, 0.30, 0.0)), (math.pi / 2 - tl, 0, 0))
    cushion(0.30, 0.24, 0.085, tuple(B(0, 0.79, 0.0)), (math.pi / 2 - tl, 0, 0), nx=4, ny=4)
    for i in range(9):
        blot(
            g,
            (q.uniform(-0.2, 0.2), q.uniform(-0.2, 0.2), 0.478),
            (0, 0, 1),
            q.uniform(0.012, 0.03),
            "strap_leather",
            7,
            i,
            2.2,
            0.005,
            q.random() * 3,
        )
    for s in (-1, 1):
        g.pipe(
            [(s * 0.34, 0.28, 0.38), (s * 0.34, 0.28, 0.70), (s * 0.34, -0.20, 0.70), (s * 0.34, -0.20, 0.38)],
            0.026,
            "steel_worn",
            8,
        )
        g.box((0.11, 0.46, 0.04), (s * 0.34, 0.02, 0.735), "vinyl_black_leather", b=0.014)
        for y in (-0.10, 0.12):
            x = s * 0.34
            P_ = [(x + 0.075 * math.cos(t), y, 0.735 + 0.075 * math.sin(t)) for t in [math.pi * k / 7 for k in range(8)]]
            [
                g.strip(
                    [[(p[0], p[1] - 0.024, p[2]) for p in P_], [(p[0], p[1] + 0.024, p[2]) for p in P_]][::k_],
                    "strap_leather",
                    True,
                )
                for k_ in (1, -1)
            ]
            g.box((0.045, 0.056, 0.006), (x, y, 0.812), "brass", b=0.001)
        for y in (-0.10, 0.12):
            [g.box((0.008, 0.048, 0.07), (s * 0.34 + e * 0.074, y, 0.715), "strap_leather") for e in (-1, 1)]
        g.pipe([(s * 0.16, -0.24, 0.36), (s * 0.17, -0.40, 0.20), (s * 0.17, -0.46, 0.12)], 0.020, "steel_worn", 7)
        P_ = [
            (s * 0.17 + 0.065 * math.cos(t), -0.36 + 0.065 * math.sin(t) * 0.6, 0.27 + 0.02 * math.sin(t))
            for t in [2 * math.pi * k / 10 for k in range(10)]
        ]
        g.pipe([(p[0], p[1] - 0.05, p[2]) for p in P_], 0.012, "strap_leather", 5, closed=True)
    g.box((0.46, 0.22, 0.03), (0, -0.47, 0.10), "steel_plate_a", rot=(math.radians(20), 0, 0), b=0.008)
    [
        g.box((0.42, 0.012, 0.006), (0, -0.53 + 0.04 * k, 0.0955 + 0.0148 * k), "rubber", rot=(math.radians(20), 0, 0))
        for k in range(4)
    ]
    b_ = G()
    P_ = [(-0.29, 0.10, 0.52), (-0.22, -0.02, 0.60), (0, -0.08, 0.63), (0.12, -0.06, 0.62)]
    [
        b_.strip(
            [[(p[0], p[1] - 0.025, p[2]) for p in P_], [(p[0], p[1] + 0.025, p[2]) for p in P_]][::k_], "strap_leather", True
        )
        for k_ in (1, -1)
    ]
    b_.box((0.05, 0.06, 0.008), (0.12, -0.06, 0.625), "brass")
    P_ = [(0.29, 0.10, 0.52), (0.33, 0.0, 0.44), (0.34, -0.05, 0.30), (0.33, -0.06, 0.16)]
    [
        b_.strip(
            [[(p[0], p[1] - 0.025, p[2]) for p in P_], [(p[0], p[1] + 0.025, p[2]) for p in P_]][::k_], "strap_leather", True
        )
        for k_ in (1, -1)
    ]
    b_.obj("strap_lap")
    # mast behind the back; the ring runs on it
    for s in (-1, 1):
        g.pipe([(s * 0.11, 0.56, 0.07), (s * 0.11, 0.56, 2.12)], 0.022, "steel_worn", 8)
    g.box((0.32, 0.12, 0.10), (0, 0.56, 2.13), "mach_dark_paint", b=0.015)
    g.box((0.36, 0.14, 0.42), (0, 0.60, 0.62), "mach_paint", b=0.02)
    [g.pipe([(-0.10 + 0.10 * k, 0.53, 0.74), (-0.10 + 0.10 * k, 0.52, 0.74)], 0.03, "dial_face", 10) for k in range(3)]
    g.box((0.30, 0.10, 0.05), (0, 0.53, 1.15), "steel_dark")
    g.pipe([(0, 0.44, 1.15), (0, 0.52, 1.15)], 0.03, "steel_dark", 6)
    b = G()
    R_ = 0.155
    z = 0
    b.box((0.30, 0.09, 0.12), (0, 0.56, 0.03), "mach_dark_paint", b=0.012)
    [b.lathe([(0.034, -0.07), (0.034, 0.07)], (s * 0.11, 0.56, 0.03), "brass", 10) for s in (-1, 1)]
    b.pipe([(0, 0.52, 0.05), (0, 0.36, 0.09), (0, 0.29, 0.05)], 0.024, "steel_worn", 8)
    ringx(b, (0, 0.13, 0), R_, 0.020, "steel_worn", 24, 8, "Z")
    b.lathe([(R_ - 0.012, -0.03), (R_ - 0.012, 0.03)][::-1], (0, 0.13, 0), "vinyl_black_leather", 24)
    b.pipe(
        [(0, 0.13 + R_ * math.cos(t), 0.14 * math.sin(t)) for t in [math.pi * k / 10 for k in range(11)]], 0.013, "steel_worn", 6
    )
    b.pipe([(R_ * math.cos(t), 0.13, 0.14 * math.sin(t)) for t in [math.pi * k / 10 for k in range(11)]], 0.013, "steel_worn", 6)
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8
        u = Vector((math.cos(a), math.sin(a), 0))
        p = Vector((0, 0.13, 0))
        b.pipe([p + u * (R_ + 0.035), p + u * (R_ - 0.045)], 0.010, "brass", 6)
        b.pipe([p + u * (R_ - 0.045), p + u * (R_ - 0.052)], 0.017, "black_crackle", 8)
        cable(
            b,
            [
                p + u * (R_ + 0.035),
                p + u * (R_ + 0.07) + Vector((0, 0, 0.05)),
                Vector((u.x * 0.08, 0.42, 0.13)),
                Vector((u.x * 0.04, 0.54, 0.10)),
            ],
            0.005,
            "rubber",
            4,
            3,
        )
    b.obj("band", (0, 0, 0)).location = (0, 0, 1.62)
    for s in (-1, 1):
        cable(
            g,
            [(s * 0.10, 0.66, 0.50), (s * 0.22, 0.82, 0.30), (s * 0.30, 0.80, 0.06), (s * 0.52, 0.62, 0.09)],
            0.030,
            "rubber",
            6,
            5,
        )
    cable(g, [(0, 0.60, 2.18), (0, 0.72, 2.24), (0.05, 0.80, 1.9), (0.10, 0.72, 1.0), (0.08, 0.67, 0.80)], 0.016, "rubber", 6, 5)
    marker("at_seat", (0, 0.02, 0.48))
    col("chair", (0.86, 1.15, 1.2), (0, 0.10, 0.6))
    col("mast", (0.36, 0.2, 2.15), (0, 0.58, 1.08))
    done(g, "conduit_chair", 14000, views=("front", "back"), shots=[shot("near", (0.5, -1.5, 1.65), (0, 0.1, 1.0), 35)])


def main_switch():
    g = N_(0.5, 0.35, 0.15)
    W, H, D = 1.2, 1.9, 0.42
    y0 = -D / 2
    # open cabinet: back, sides, top; the doors stand open flat against the sides
    g.box((W, 0.03, H - 0.1), (0, D / 2 - 0.015, 0.1 + (H - 0.1) / 2), "mach_dark_paint", cut=0.6)
    [g.box((0.03, D, H - 0.1), (s * (W / 2 - 0.015), 0, 0.1 + (H - 0.1) / 2), "mach_paint", b=0.005, cut=0.6) for s in (-1, 1)]
    g.box((W + 0.06, D + 0.06, 0.04), (0, 0, H + 0.0), "mach_paint", b=0.01, cut=0.5)
    g.box((W, D, 0.03), (0, 0, 0.115), "mach_paint")
    g.box((W - 0.06, D - 0.06, 0.10), (0, 0, 0.05), "steel_dark")
    for s in (-1, 1):
        g.box(
            (0.025, 0.56, H - 0.24),
            (s * (W / 2 + 0.030), -D / 2 - 0.25, 0.1 + (H - 0.2) / 2 + 0.03),
            "mach_paint",
            b=0.005,
            cut=0.6,
        )
        [
            g.pipe(
                [(s * (W / 2 + 0.012), -D / 2 - 0.005, z - 0.05), (s * (W / 2 + 0.012), -D / 2 - 0.005, z + 0.05)],
                0.012,
                "steel_worn",
                6,
            )
            for z in (0.4, 1.0, 1.6)
        ]
        [
            blot(g, (s * (W / 2 + 0.0435), -D / 2 - 0.25 + a, z), (s, 0, 0), r, "rust_spot", 9, int(z * 9), 1.3, 0.001)
            for a, z, r in ((0.1, 0.5, 0.03), (-0.12, 1.4, 0.05), (0.05, 1.1, 0.02))
        ]
    S = Sheet(g, (W / 2 + 0.0165, -D / 2 - 0.27, 1.35), (0, 1, 0) if False else (0, -1, 0), (0, 0, 1), 0.4, 0.3)
    S.body("sticker_yellow_paint", 1, 1)
    S.l = 0.001
    S.type("DANGER", 0, 0.075, 0.045, "ink", mono=False, align="C", bold=0.18, wob=0)
    S.type("MAIN SWITCH\nNEVER OPEN\nUNDER LOAD", 0, 0.01, 0.026, "ink", mono=False, align="C", bold=0.16, wob=0)
    g.box((1.02, 0.04, 1.36), (0, 0.10, 1.10), "conc_vest_a", b=0.008, cut=0.4)
    yb = 0.08  # slate board
    for k, x in enumerate((-0.30, 0, 0.30)):
        for z, tw in ((1.52, 1), (0.98, 0)):
            g.box((0.10, 0.05, 0.13), (x, yb - 0.025, z), "ceramic_porcelain", b=0.01)
            g.box((0.075, 0.05, 0.09), (x, yb - 0.075, z), "copper_bar", b=0.006)
            [g.box((0.012, 0.075, 0.09), (x + s * 0.020, yb - 0.135, z), "copper_bar") for s in (-1, 1)]
            if not tw:
                g.lathe([(0.016, -0.045), (0.016, 0.045)], (x, yb - 0.14, z), "steel_worn", 8, "X", cap=(1, 1))
            e = 1 if tw else -1
            g.box((0.05, 0.03, 0.14), (x, yb - 0.02, z + e * 0.13), "copper_bar")
        for z, e in ((1.71, 1), (0.79, -1)):
            g.pipe([(x, yb - 0.03, z), (x, yb - 0.03, z + e * 0.05)], 0.038, "copper_bar", 10)
        cable(
            g,
            [
                (x, yb - 0.03, 1.75),
                (x, yb - 0.02, 1.83),
                (x * 1.05, yb + 0.0, 1.98),
                (x * 1.08, yb + 0.05, 2.10),
                (x * 1.1, yb + 0.17, 2.15),
            ],
            0.042,
            "rubber",
            9,
            4,
        )
        cable(
            g,
            [
                (x, yb - 0.03, 0.75),
                (x, yb - 0.05, 0.55),
                (x * 1.05 + 0.05 * (k - 1), yb - 0.12, 0.32),
                (x * 1.1 + 0.12, yb - 0.22, 0.17),
                (x * 1.1 + 0.24, yb - 0.40, 0.045),
                (x * 1.2 + 0.30 + 0.1 * k, yb - 0.75, 0.045),
            ],
            0.045,
            "rubber",
            9,
            5,
        )
        g.box((0.12, 0.05, 0.17), (x, yb - 0.02, 0.60), "ceramic_porcelain", b=0.012) if False else None
    piv = (0, yb - 0.14, 0.98)
    l = G()  # blades up: closed. Pull the bar and they come down and out.
    for x in (-0.30, 0, 0.30):
        l.box((0.026, 0.055, 0.60), (x, -0.0, 0.28), "copper_bar", b=0.004)
        l.box((0.05, 0.03, 0.05), (x, -0.03, 0.42), "ceramic_porcelain", b=0.006)
    l.box((0.80, 0.045, 0.055), (0, -0.055, 0.42), "wood_panel_a", b=0.008)
    l.pipe([(0, -0.07, 0.42), (0, -0.16, 0.43)], 0.016, "steel_worn", 8)
    l.pipe([(-0.12, -0.17, 0.43), (0.12, -0.17, 0.43)], 0.024, "red_worn_paint", 10)
    l.pipe([(0, -0.155, 0.43), (0, -0.185, 0.43)], 0.026, "steel_worn", 8)
    l.obj("lever", (0, 0, 0)).location = piv
    g.box((0.16, 0.05, 0.10), (0.36, yb - 0.02, 1.735) if False else (-0.42, yb - 0.03, 1.70), "steel_dark", b=0.008)
    g.lathe([(0.035, -0.02), (0.035, 0)], (-0.42, yb - 0.055, 1.70), "steel_worn", 12, "Y", cap=(1, 0))
    p = G()
    p.lathe([(0, -0.045), (0.018, -0.040), (0.028, -0.022), (0.030, 0)], (0, 0, 0), "lamp_amber_glow", 12, "Y")
    p.obj("lamp", (0, 0, 0)).location = (-0.42, yb - 0.075, 1.70)
    plaque(g, (0.15, yb - 0.002, 1.24), 0.20, 0.05, "3000 AMPERE", 0.018, "brass_bright", "ink_dark", 2)
    boxchips(g, (W + 0.06, D + 0.06, 0.04), (0, 0, H), 6, 0.02, 0.01, 3, "tftltr")
    [blot(g, (0.0, yb - 0.0015, z), (0, -1, 0), 0.16, "ink_dark", 12, int(z * 5), 1.2, 0.0008) for z in (1.27,)]
    col("switch", (1.26, 0.48, 1.95), (0, 0, 0.97))
    [col(f'door_{"lr"[s>0]}', (0.06, 0.56, 1.7), (s * 0.63, -0.46, 0.98)) for s in (-1, 1)]
    done(g, "main_switch", 9000, views=("front", "back"), shots=[shot("near", (0.25, -1.4, 1.6), (0, 0, 1.25), 32)])


def pump_big():
    g = N_(0.6, 0.35, 0.18)
    X = -0.62
    Z = 0.86  # shaft along X
    g.box((3.0, 1.25, 0.16), (0, 0, 0.08), "conc_c", b=0.02, cut=0.6)
    [g.box((2.8, 0.12, 0.16), (0, s * 0.40, 0.24), "mach_dark_paint", b=0.01, cut=0.7) for s in (-1, 1)]
    [g.box((0.10, 0.80, 0.12), (x, 0, 0.23), "mach_dark_paint") for x in (-1.2, -0.3, 0.4, 1.2)]
    # snail-shaped housing, thicker towards the outlet that goes up
    n = 22
    rows = []
    for i in range(n + 1):
        t = math.pi / 2 - 0.15 - 2 * math.pi * i / n * 0.97
        R = 0.36 + 0.10 * i / n
        r = 0.10 + 0.085 * i / n
        c, s = math.cos(t), math.sin(t)
        rows.append(
            [
                (X + r * 1.15 * math.cos(a), -(R + r * math.sin(a)) * c, Z + (R + r * math.sin(a)) * s)
                for a in [2 * math.pi * k / 9 for k in range(10)]
            ]
        )
    g.strip(rows, "mach_paint", True)
    [
        g.lathe([(0, -0.02), (0.44, -0.02), (0.46, 0), (0.46, 0.02), (0, 0.02)], (X + s * 0.12, 0, Z), "mach_paint", 26, "X")
        for s in (-1, 1)
    ]
    [bolts(g, (X + s * 0.14, 0, Z), 0.41, 18, "X", s, 0.017) for s in (-1, 1)]
    g.pipe([(X, -0.38, Z + 0.05), (X, -0.44, Z + 0.35), (X, -0.44, 1.98)], 0.165, "mach_paint", 14)
    flange(g, (X, -0.44, 1.50), 0.165, "Z", "steel_dark", 0.035, 10)
    flange(g, (X, -0.44, 1.98), 0.165, "Z", "steel_dark", 0.035, 10)
    g.pipe([(X, -0.44, 1.98), (X, -0.44, 2.18), (X, -0.34, 2.32), (X, -0.10, 2.36), (X, 0.55, 2.36)], 0.15, "mach_dark_paint", 14)
    flange(g, (X, 0.52, 2.36), 0.15, "Y")
    g.lathe([(0.24, -0.62), (0.24, -0.34), (0.30, -0.16)], (X, 0, Z), "mach_paint", 16, "X")
    flange(g, (X - 0.62, 0, Z), 0.20, "X", "steel_dark", 0.035, 10)
    g.pipe([(X - 0.62, 0, Z), (X - 0.80, 0, Z), (X - 0.86, 0, Z - 0.08), (X - 0.86, 0, 0.0)], 0.19, "mach_dark_paint", 14)
    g.box((0.34, 0.5, 0.42), (X, 0, 0.42), "mach_dark_paint", b=0.03)
    # bearing blocks, motor with cooling ribs
    for x in (-0.24, 0.40):
        g.box((0.13, 0.34, 0.56), (x, 0, 0.60), "mach_dark_paint", b=0.03)
        g.pipe([(x - 0.08, 0, Z), (x + 0.08, 0, Z)], 0.12, "steel_worn", 12)
        g.pipe([(x, 0, Z + 0.11), (x, 0, Z + 0.20)], 0.022, "brass", 7)
    M = 0.98
    g.lathe(
        [(0, -0.42), (0.26, -0.42), (0.34, -0.36), (0.35, -0.30), (0.35, 0.30), (0.34, 0.36), (0.27, 0.42), (0, 0.42)],
        (M, 0, Z),
        "mach_blue_paint",
        22,
        "X",
    )
    for k in range(20):
        a = 2 * math.pi * (k + 0.5) / 20
        g.box((0.56, 0.012, 0.05), (M, 0.365 * math.sin(a), Z + 0.365 * math.cos(a)), "mach_blue_paint", rot=(-a, 0, 0))
    g.box((0.62, 0.54, 0.10), (M, 0, 0.44), "mach_dark_paint", b=0.02)
    [g.box((0.10, 0.12, 0.22), (M + a * 0.2, b * 0.22, 0.52), "mach_dark_paint") for a in (-1, 1) for b in (-1, 1)]
    g.box((0.30, 0.20, 0.20), (M, -0.36, Z + 0.28), "mach_dark_paint", b=0.02)
    cable(
        g,
        [
            (M, -0.44, Z + 0.22),
            (M + 0.02, -0.52, Z - 0.1),
            (M + 0.05, -0.56, 0.40),
            (M + 0.2, -0.60, 0.18),
            (M + 0.52, -0.62, 0.03),
        ],
        0.028,
        "rubber",
        7,
        4,
    )
    ringx(g, (M, 0, Z + 0.40), 0.05, 0.012, "steel_worn", 12, 5)
    [g.box((0.012, 0.40, 0.014), (M + 0.421, 0, Z - 0.14 + 0.055 * k), "ink_dark") for k in range(6)]
    plaque(g, (M, -0.4615, Z + 0.28), 0.20, 0.09, "PUMP 2\n45 KW  1961", 0.024, "brass_bright", "ink_dark", 2)
    # cage round the flywheel, open to the eye
    C = 0.08
    for x in (C - 0.11, C + 0.11):
        ringx(g, (x, 0, Z), 0.53, 0.012, "paint_line_yellow", 28, 5, "X")
    for k in range(18):
        a = 2 * math.pi * k / 18
        g.pipe(
            [(C - 0.11, 0.53 * math.cos(a), Z + 0.53 * math.sin(a)), (C + 0.11, 0.53 * math.cos(a), Z + 0.53 * math.sin(a))],
            0.006,
            "steel_worn",
            4,
        )
    [
        g.pipe([(C + x, s * 0.42, 0.30), (C + x, s * 0.40, Z - 0.34)], 0.014, "steel_worn", 5)
        for x in (-0.11, 0.11)
        for s in (-1, 1)
    ]
    w = G()
    w.lathe(
        [(0.40, -0.05), (0.46, -0.05), (0.47, -0.04), (0.47, 0.04), (0.46, 0.05), (0.40, 0.05), (0.39, 0.0), (0.40, -0.05)],
        (0, 0, 0),
        "steel_worn",
        30,
        "X",
    )
    w.lathe([(0.05, -0.42), (0.05, 0.55)], (0, 0, 0), "steel_edge", 10, "X")
    w.lathe([(0.09, -0.07), (0.09, 0.07)], (0, 0, 0), "steel_dark", 12, "X", cap=(1, 1))
    for k in range(6):
        a = math.pi * k / 3
        w.pipe([(0, 0.08 * math.cos(a), 0.08 * math.sin(a)), (0, 0.41 * math.cos(a), 0.41 * math.sin(a))], 0.026, "steel_worn", 6)
    w.box((0.012, 0.05, 0.10), (0.052, 0, 0.43), "paint_line_yellow")
    w.obj("rotor", (0, 0, 0)).location = (C, 0, Z)
    q = random.Random(3)
    [
        blot(
            g, (X + q.uniform(-0.3, 0.4), q.uniform(-0.6, -0.5), 0.1605), (0, 0, 1), q.uniform(0.05, 0.13), "ink_dark", 12, i, 1.4
        )
        for i in range(4)
    ]
    drip(g, (X, -0.626, 0.95), (0, -1, 0), 0.0, 0.0) if False else None
    col("pump", (3.0, 1.25, 1.42), (0, 0, 0.71))
    col("pipe", (0.40, 0.9, 1.2), (X, -0.15, 1.9))
    done(g, "pump_big", 20000, views=("front", "back"), shots=[shot("near", (0.9, -2.2, 1.65), (-0.1, 0, 0.95), 30)])


def bushing(g, x, y, z, h, r=0.09, n=8, m="insul_porcelain"):
    P = [(r * 0.8, 0)]
    [
        P.extend(
            [
                (r * (1.25 - 0.35 * k / n), h * (k + 0.25) / n),
                (r * (1.30 - 0.35 * k / n), h * (k + 0.40) / n),
                (r * (0.72 - 0.2 * k / n), h * (k + 0.75) / n),
            ]
        )
        for k in range(n)
    ]
    g.lathe(P, (x, y, z), m, 12, cap=(0, 1))
    g.lathe([(r * 1.6, 0), (r * 1.6, 0.04), (r * 1.2, 0.06)], (x, y, z - 0.02), "steel_worn", 12, cap=(0, 1))
    g.pipe([(x, y, z + h), (x, y, z + h + 0.10)], 0.022, "copper_bar", 7)
    g.box((0.07, 0.05, 0.05), (x, y, z + h + 0.09), "copper_bar", b=0.005)


def transformer():
    g = N_(0.65, 0.35, 0.18)
    W, D, H = 1.75, 0.86, 1.45
    z0 = 0.22
    [g.box((2.2, 0.12, 0.10), (0, s * 0.34, 0.05), "steel_dark", b=0.01, cut=0.7) for s in (-1, 1)]
    [
        g.lathe([(0.09, -0.04), (0.09, 0.04)], (x, s * 0.34, 0.15), "steel_worn", 12, "Y", cap=(1, 1))
        for x in (-0.7, 0.7)
        for s in (-1, 1)
    ]
    g.box((W, D, H), (0, 0, z0 + H / 2), "mach_paint", b=0.02, cut=0.45)
    g.box((W + 0.12, D + 0.12, 0.05), (0, 0, z0 + H + 0.025), "mach_paint", b=0.008, cut=0.45)
    [
        g.lathe([(0.014, 0), (0.012, 0.016)], (x, s * (D / 2 + 0.035), z0 + H + 0.05), "steel_worn", 6, cap=(0, 1), smooth=False)
        for x in [-0.84 + 0.14 * k for k in range(13)]
        for s in (-1, 1)
    ]
    # cooling fins: front and back banks between two headers
    for s in (-1, 1):
        for x0 in (-0.44, 0.44):
            for k in range(11):
                g.box(
                    (0.016, 0.26, 1.05), (x0 - 0.33 + 0.066 * k, s * (D / 2 + 0.17), z0 + 0.68), "mach_paint", b=0.004, cut=0.55
                )
            for z in (z0 + 0.22, z0 + 1.14):
                g.pipe([(x0 - 0.36, s * (D / 2 + 0.17), z), (x0 + 0.36, s * (D / 2 + 0.17), z)], 0.042, "mach_dark_paint", 8)
                g.pipe([(x0, s * (D / 2 - 0.01), z), (x0, s * (D / 2 + 0.17), z)], 0.042, "mach_dark_paint", 8)
    # oil vessel on its arms, with the pipe down to the tank
    T = z0 + H + 0.05
    g.lathe(
        [(0, -0.62), (0.15, -0.61), (0.19, -0.58), (0.19, 0.58), (0.15, 0.61), (0, 0.62)],
        (0, 0.26, T + 0.42),
        "mach_paint",
        18,
        "X",
    )
    [g.box((0.05, 0.10, 0.30), (x, 0.26, T + 0.13), "mach_dark_paint") for x in (-0.4, 0.4)]
    g.pipe([(0.55, 0.26, T + 0.25), (0.55, 0.26, T + 0.12), (0.55, 0.10, T + 0.0)], 0.03, "steel_worn", 7)
    g.pipe([(-0.625, 0.26, T + 0.42), (-0.64, 0.26, T + 0.42)], 0.075, "steel_dark", 14)
    disc(g, (-0.6415, 0.26, T + 0.42), (-1, 0, 0), 0.065, "dial_face")
    g.pipe(
        [(-0.52, 0.20, T + 0.24), (-0.70, 0.14, T + 0.1), (-0.95, 0.10, T - 0.25), (-0.95, 0.10, T - 0.42)],
        0.014,
        "steel_worn",
        5,
    )
    g.lathe([(0.045, -0.18), (0.045, 0)], (-0.95, 0.10, T - 0.42), "glass", 10, cap=(1, 1))
    for x in (-0.55, 0, 0.55):
        bushing(g, x, -0.16, T, 0.62)
    for x in (-0.66, -0.22, 0.22, 0.66):
        cable(g, [(x, 0.02, T), (x, 0.03, T + 0.07)], 0.02, "rubber", 5, 1)
    for x in (-0.55, 0, 0.55):
        cable(
            g,
            [(x, -0.16, T + 0.70), (x + 0.02, -0.10, T + 0.86), (x + 0.03, 0.20, T + 0.95), (x + 0.03, 0.55, T + 0.90)],
            0.018,
            "rubber",
            6,
            5,
        )
    g.box((0.30, 0.16, 0.42), (W / 2 + 0.08, -0.12, z0 + 0.95), "mach_dark_paint", b=0.015)
    plaque(g, (0, -D / 2 - 0.302, z0 + 1.02), 0.34, 0.24, "DANGER\nHIGH\nVOLTAGE", 0.05, "sticker_yellow_paint", "ink_dark", 2)
    g.box((0.40, 0.012, 0.03), (0, -D / 2 - 0.293, z0 + 1.0), "steel_dark")
    q = random.Random(5)
    [drip(g, (x, -D / 2 - 0.302, z0 + 0.24), (0, -1, 0), q.uniform(0.05, 0.14), 0.02, "ink_dark", i) for i, x in enumerate(())]
    [
        blot(g, (q.uniform(-0.9, 0.9), q.uniform(-0.95, -0.62), 0.0015), (0, 0, 1), q.uniform(0.08, 0.20), "ink_dark", 14, i, 1.5)
        for i in range(4)
    ]
    g.pipe([(0.72, -D / 2, z0 + 0.10), (0.72, -D / 2 - 0.09, z0 + 0.10)], 0.028, "brass", 8)
    ringx(g, (0.72, -D / 2 - 0.10, z0 + 0.10), 0.045, 0.008, "red_worn_paint", 12, 5)
    boxchips(g, (W + 0.12, D + 0.12, 0.05), (0, 0, z0 + H + 0.025), 6, 0.018, 0.006, 4, "tf")
    col("trafo", (2.0, 1.5, 2.0), (0, 0, 1.0))
    done(g, "transformer", 20000, views=("front", "back"), shots=[shot("near", (1.0, -2.4, 1.7), (0, 0, 1.25), 30)])


def tank_tall():
    g = N_(0.6, 0.35, 0.18)
    R = 0.62
    z0 = 0.42
    H = 2.0
    g.lathe(
        [
            (0.0, z0 - 0.20),
            (0.30, z0 - 0.17),
            (0.50, z0 - 0.08),
            (R, z0 + 0.06),
            (R, z0 + 0.62),
            (R + 0.006, z0 + 0.625),
            (R + 0.006, z0 + 0.645),
            (R, z0 + 0.65),
            (R, z0 + 1.28),
            (R + 0.006, z0 + 1.285),
            (R + 0.006, z0 + 1.305),
            (R, z0 + 1.31),
            (R, z0 + H),
            (0.52, z0 + H + 0.14),
            (0.32, z0 + H + 0.24),
            (0, z0 + H + 0.28),
        ],
        (0, 0, 0),
        "mach_paint",
        28,
    )
    for k in range(4):
        a = math.pi / 4 + math.pi * k / 2
        x, y = 0.52 * math.cos(a), 0.52 * math.sin(a)
        g.box((0.12, 0.12, z0 + 0.22), (x, y, (z0 + 0.22) / 2), "mach_dark_paint", rot=(0, 0, a), b=0.01)
        g.box((0.24, 0.24, 0.025), (x * 1.05, y * 1.05, 0.0125), "steel_dark", rot=(0, 0, a))
        g.lathe([(0.016, 0), (0.014, 0.018)], (x * 1.23, y * 1.23, 0.025), "steel_worn", 6, cap=(0, 1), smooth=False)
    for z in (z0 + 0.30, z0 + 1.72):
        g.lathe([(R + 0.002, -0.04), (R + 0.016, -0.035), (R + 0.016, 0.035), (R + 0.002, 0.04)], (0, 0, z), "steel_dark", 28)
    # manhole with its bolts, in front
    z = z0 + 0.98
    g.lathe(
        [(0.25, -R - 0.09), (0.25, -R - 0.05), (0.20, -R - 0.05), (0.20, -R + 0.10)],
        (0, 0, z),
        "mach_dark_paint",
        20,
        "Y",
        cap=(1, 0),
    )
    bolts(g, (0, -R - 0.09, z), 0.215, 12, "Y", -1, 0.015)
    g.pipe([(-0.07, -R - 0.09, z), (-0.07, -R - 0.15, z), (0.07, -R - 0.15, z), (0.07, -R - 0.09, z)], 0.012, "steel_worn", 6)
    # pressure dial, safety valve, pipe over the top and down the back
    g.pipe([(0.30, -R + 0.08, z0 + 1.50), (0.30, -R - 0.05, z0 + 1.50)], 0.014, "brass", 6)
    o = (0.30, -R - 0.075, z0 + 1.50)
    g.lathe([(0.09, -0.03), (0.09, 0.03)], o, "steel_dark", 18, "Y", cap=(1, 1))
    disc(g, (0.30, -R - 0.1065, z0 + 1.50), (0, -1, 0), 0.080, "dial_face", 18)
    g.pipe([(0.30, -R - 0.109, z0 + 1.50), (0.25, -R - 0.109, z0 + 1.455)], 0.003, "ink_red", 3)
    for k in range(9):
        a = -0.6 + 0.55 * k
        p = (0.30 + 0.066 * math.cos(a), -R - 0.108, z0 + 1.50 + 0.066 * math.sin(a))
        g.box((0.010, 0.002, 0.004), p, "ink_dark", rot=(0, -a, 0))
    T = z0 + H + 0.26
    g.pipe(
        [
            (0, 0, T - 0.02),
            (0, 0, T + 0.14),
            (0.05, 0.10, T + 0.22),
            (0.12, 0.55, T + 0.22),
            (0.13, 0.72, T + 0.12),
            (0.13, 0.72, 0.10),
        ],
        0.05,
        "steel_worn",
        9,
    )
    flange(g, (0, 0, T + 0.06), 0.05, "Z", "steel_dark", 0.018, 6)
    flange(g, (0.13, 0.72, 1.35), 0.05, "Z", "steel_dark", 0.018, 6)
    g.pipe([(-0.24, 0, T - 0.06), (-0.24, 0, T + 0.10)], 0.028, "brass", 8)
    g.pipe([(-0.24, 0, T + 0.10), (-0.24, -0.0, T + 0.12), (-0.10, 0, T + 0.13)], 0.010, "steel_worn", 5)
    # drain with a small wheel
    g.pipe([(0, 0, z0 - 0.18), (0, -0.0, 0.16), (0, -0.10, 0.12), (0, -0.66, 0.12)], 0.040, "steel_worn", 9)
    g.lathe([(0.06, -0.07), (0.075, -0.04), (0.075, 0.04), (0.06, 0.07)], (0, -0.46, 0.12), "brass", 10, "Y", cap=(1, 1))
    g.pipe([(0, -0.46, 0.12), (0, -0.46, 0.29)], 0.012, "steel_worn", 6)
    ringx(g, (0, -0.46, 0.29), 0.075, 0.010, "red_worn_paint", 16, 5, "Z")
    g.box((0.15, 0.012, 0.012), (0, -0.46, 0.29), "red_worn_paint")
    g.box((0.012, 0.15, 0.012), (0, -0.46, 0.29), "red_worn_paint")
    # number, painted on round the belly
    k_ = G()
    S = Sheet(
        g,
        (-0.22, -R - 0.002, z0 + 1.52),
        (1, 0, 0),
        (0, 0, 1),
        0.4,
        0.3,
        curl=lambda u, v: -(R - math.sqrt(max(0, R * R - (u - 0.22) ** 2))),
    )
    S.l = 0.003
    S.type("3", 0, -0.07, 0.17, "sticker_white_paint", mono=False, align="C", bold=0.17, wob=0)
    for i in range(9):
        a = -math.pi / 2 + (-1.3 + 0.33 * i)
        drip(
            g,
            ((R + 0.003) * math.cos(a), (R + 0.003) * math.sin(a), z0 + (0.62 if i % 2 else 1.28)),
            (math.cos(a), math.sin(a), 0),
            0.10 + 0.05 * (i * 7 % 5),
            0.014,
            "rust_stain",
            i,
            0.002,
        )
    col("tank", (1.25, 1.25, 2.75), (0, 0, 1.37))
    col("pipe", (0.16, 0.16, 2.4), (0.13, 0.70, 1.2))
    done(g, "tank_tall", 14000, views=("front", "back"), shots=[shot("near", (0.7, -2.2, 1.65), (0, 0, 1.5), 32)])


def cable_drum():
    g = N_(0.6, 0.35, 0.18)
    R = 0.75
    Zc = R
    q = random.Random(9)  # lies on its rims, side to the front
    for s in (-1, 1):
        y = s * 0.42
        for side, rot in ((0, 0), (1, math.pi / 2)):  # two layers of boards, crossed
            yy = y + s * (0.018 if side == 0 else -0.018)
            n = 9
            w = 2 * R / n
            for i in range(n):
                a = -R + w * i + 0.003
                b = a + w - 0.006
                e = q.uniform(-0.012, 0.012) if side == 0 else 0
                if side == 0 and s < 0 and i == 7:
                    a += 0.03

                def h(x):
                    return math.sqrt(max(0.0004, (R * (1 if side == 0 else 0.985)) ** 2 - x * x))

                c = [
                    (a, -h(a)),
                    (a + (b - a) / 2, -h((a + b) / 2)),
                    (b, -h(b)),
                    (b, h(b) + 0 * e),
                    (a + (b - a) / 2, h((a + b) / 2)),
                    (a, h(a)),
                ]
                c = [(u, v) if rot == 0 else (-v, u) for u, v in c]
                F = [(u, yy - 0.017, Zc + v) for u, v in c]
                B = [(u, yy + 0.017, Zc + v) for u, v in c]
                m = "wood_reel" if (i * 5 + side) % 3 else "wood_reel_b"
                g.add(F, [tuple(range(6))], m)
                g.add(B[::-1], [tuple(range(6))], m)
                [g.add([F[(j + 1) % 6], F[j], B[j], B[(j + 1) % 6]], [(0, 1, 2, 3)], m) for j in range(6)]
        for k in range(6):
            a = math.pi * k / 3 + 0.26
            p = (0.40 * math.cos(a), y + s * 0.036, Zc + 0.40 * math.sin(a))
            g.lathe(
                [(0.040, 0), (0.040, 0.005)] if s > 0 else [(0.040, -0.005), (0.040, 0)],
                p,
                "steel_dark",
                10,
                "Y",
                cap=(s < 0, s > 0),
            )
            bolts(g, (p[0], p[1] + s * 0.005, p[2]), 0, 1, "Y", s, 0.020)
        g.lathe(
            (
                [(0.05, 0.0), (0.13, 0.0), (0.13, 0.012), (0.05, 0.012)]
                if s > 0
                else [(0.05, -0.012), (0.13, -0.012), (0.13, 0), (0.05, 0)]
            ),
            (0, y + s * 0.036, Zc),
            "steel_dark",
            14,
            "Y",
        )
        disc(g, (0, y + s * 0.0365, Zc), (0, s, 0), 0.052, "void")
        ringx(g, (0, y, Zc), R + 0.002, 0.010, "steel_dark", 36, 4)
    g.lathe([(0.34, -0.40), (0.34, 0.40)], (0, 0, Zc), "wood_reel_b", 18, "Y")
    for l, (r, n) in enumerate(((0.565, 15), (0.61, 11))):
        for i in range(n):
            y = -0.372 + 0.0525 * i + (0.026 if l else 0)
            ringx(g, (0, y, Zc), r + q.uniform(-0.004, 0.004), 0.0262, "rubber" if (i * 3 + l) % 7 else "black_crackle", 26, 6)
    y = -0.372 + 0.0525 * 11 + 0.026
    cable(
        g,
        [
            (0.0, y, Zc + 0.61),
            (0.32, y, Zc + 0.55),
            (0.60, y - 0.03, Zc + 0.20),
            (0.72, y - 0.06, Zc - 0.25),
            (0.86, y - 0.12, 0.12),
            (1.10, y - 0.22, 0.028),
            (1.32, y - 0.42, 0.028),
        ],
        0.026,
        "rubber",
        7,
        5,
    )
    g.pipe([(1.32, y - 0.42, 0.028), (1.36, y - 0.455, 0.028)], 0.014, "copper_bar", 7)
    for x in (-1, 1):
        for yy in (-0.42, 0.42):
            g.add(
                [
                    (x * 0.26, yy - 0.05, 0),
                    (x * 0.50, yy - 0.05, 0),
                    (x * 0.50, yy - 0.05, 0.16),
                    (x * 0.26, yy + 0.05, 0),
                    (x * 0.50, yy + 0.05, 0),
                    (x * 0.50, yy + 0.05, 0.16),
                ],
                (
                    [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]
                    if x > 0
                    else [(2, 1, 0), (3, 4, 5), (1, 4, 3, 0), (2, 5, 4, 1), (0, 3, 5, 2)]
                ),
                "wood_reel_b",
            )
    S = Sheet(g, (0.045, -0.4565, Zc + 0.235), (1, 0, 0), (0, 0, 1), 0.5, 0.2)
    S.l = 0.0012
    S.type("CABLE 4 x 95", 0, 0.0, 0.040, "sticker_white_paint", mono=False, align="C", bold=0.16, wob=0.1)
    S.type("240 M", 0, -0.066, 0.040, "sticker_white_paint", mono=False, align="C", bold=0.16, wob=0.1)
    col("drum", (1.5, 0.95, 1.5), (0, 0, 0.75))
    done(g, "cable_drum", 12000, views=("front", "back"), shots=[shot("near", (0.9, -1.7, 1.6), (0, 0, 0.8), 35)])


def tool_cart():
    g = N_(0.5, 0.3, 0.15)
    W, D = 0.78, 0.44
    q = random.Random(2)
    for x in (-1, 1):
        for y in (-1, 1):
            X, Y = x * 0.32, y * 0.16
            g.lathe([(0.06, -0.018), (0.06, 0.018)], (X, Y, 0.06), "rubber", 14, "X", cap=(1, 1))
            g.lathe([(0.03, -0.021), (0.03, 0.021)], (X, Y, 0.06), "steel_worn", 10, "X", cap=(1, 1))
            [g.box((0.006, 0.05, 0.10), (X + s * 0.026, Y, 0.09), "steel_worn") for s in (-1, 1)]
            g.box((0.07, 0.07, 0.01), (X, Y, 0.14), "steel_worn")
            g.box((0.03, 0.03, 0.74), (x * (W / 2 - 0.015), y * (D / 2 - 0.015), 0.50), "mach_blue_paint")
    for z in (0.155, 0.86):
        g.box((W, D, 0.012), (0, 0, z), "mach_blue_paint", b=0.003, cut=0.3)
        [g.box((W, 0.010, 0.06), (0, s * (D / 2 - 0.005), z + 0.03), "mach_blue_paint") for s in (-1, 1)]
        [g.box((0.010, D, 0.06), (s * (W / 2 - 0.005), 0, z + 0.03), "mach_blue_paint") for s in (-1, 1)]
    g.box((W - 0.04, D - 0.05, 0.36), (0, 0.0, 0.665), "mach_blue_paint", b=0.006, cut=0.3)
    for k in range(3):
        pull = 0.10 if k == 1 else 0
        z = 0.565 + 0.115 * k
        g.box((W - 0.08, 0.014, 0.10), (0, -D / 2 + 0.012 - pull, z), "mach_blue_paint", b=0.004)
        g.box((0.30, 0.014, 0.012), (0, -D / 2 - 0.004 - pull, z + 0.03), "steel_worn", b=0.002)
    [g.box((0.012, 0.12, 0.07), (s * (W / 2 - 0.06), -D / 2 - 0.035, 0.675), "steel_worn") for s in (-1, 1)]
    g.box((W - 0.12, 0.10, 0.004), (0, -D / 2 - 0.035, 0.645), "steel_dark")
    [
        g.pipe(
            [(-0.26 + 0.075 * k, -D / 2 - 0.07, 0.655), (-0.26 + 0.075 * k, -D / 2 + 0.0, 0.655)],
            0.008 + 0.001 * k,
            "chrome_bright",
            7,
        )
        for k in range(7)
    ]
    g.pipe(
        [(W / 2, -0.16, 0.90), (W / 2 + 0.09, -0.16, 0.96), (W / 2 + 0.09, 0.16, 0.96), (W / 2, 0.16, 0.90)],
        0.012,
        "steel_worn",
        7,
    )
    # tools on top: big spanner, hammer, pipe wrench, rag, oil can, jar with bolts
    t = 0.8675
    g.box((0.24, 0.024, 0.008), (-0.12, -0.10, t + 0.004), "steel_worn", rot=(0, 0, 0.25), b=0.002)
    [
        g.lathe(
            [(0.026, 0), (0.026, 0.010)],
            (-0.12 + s * 0.125 * math.cos(0.25), -0.10 + s * 0.125 * math.sin(0.25), t),
            "steel_worn",
            8,
            cap=(1, 1),
        )
        for s in (-1, 1)
    ]
    g.pipe([(-0.30, 0.04, t + 0.014), (-0.05, 0.09, t + 0.014)], 0.012, "wood_panel_a", 7)
    g.box((0.035, 0.10, 0.034), (-0.03, 0.094, t + 0.018), "steel_dark", rot=(0, 0, 0.2), b=0.005)
    crumple(g, 0.20, -0.10, t, 0.075, 4, "fabric_rag")
    g.lathe(
        [(0.045, 0), (0.048, 0.01), (0.048, 0.09), (0.012, 0.15), (0.008, 0.17)], (0.25, 0.09, t), "steel_dark", 14, cap=(1, 1)
    )
    g.pipe([(0.25, 0.09, t + 0.165), (0.30, 0.09, t + 0.21), (0.36, 0.09, t + 0.235)], 0.004, "brass", 5)
    g.lathe([(0.032, 0), (0.034, 0.004), (0.034, 0.075), (0.028, 0.085)], (0.10, 0.11, t), "glass", 12, cap=(1, 1))
    [
        g.lathe(
            [(0.009, 0), (0.008, 0.008)],
            (0.10 + 0.016 * math.cos(k * 1.3), 0.11 + 0.016 * math.sin(k * 1.3), t + 0.006 + 0.007 * k),
            "steel_worn",
            6,
            cap=(1, 1),
            smooth=False,
        )
        for k in range(7)
    ]
    g.box((0.34, 0.20, 0.16), (-0.14, 0.02, 0.245), "mach_dark_paint", b=0.008)
    g.pipe([(-0.24, 0.02, 0.325), (-0.24, 0.02, 0.36), (-0.04, 0.02, 0.36), (-0.04, 0.02, 0.325)], 0.007, "steel_worn", 6)
    cable(
        g,
        [(0.14 + 0.07 * math.cos(k * 0.7), 0.0 + 0.10 * math.sin(k * 0.7), 0.175 + 0.0045 * k) for k in range(20)],
        0.010,
        "rubber",
        5,
        1,
    )
    boxchips(g, (W, D, 0.07), (0, 0, 0.885), 6, 0.014, 0.005, 4, "tftltr")
    col("cart", (0.80, 0.46, 0.95), (0, 0, 0.475))
    done(g, "tool_cart", 6000, views=("front", "back"), shots=[shot("near", (0.4, -1.1, 1.55), (0, 0, 0.7), 40)])


def locker_row():
    g = N_(0.55, 0.35, 0.18)
    n = 5
    w = 0.38
    W = n * w
    D = 0.50
    H = 1.85
    z0 = 0.10
    q = random.Random(12)
    F = -D / 2
    g.box((W, D, 0.02), (0, 0, z0 + 0.01), "locker_paint")
    g.box((W, 0.012, H), (0, D / 2 - 0.006, z0 + H / 2), "locker_paint", cut=0.6)
    g.add(
        [(-W / 2, F, z0 + H), (W / 2, F, z0 + H), (W / 2, D / 2, z0 + H + 0.10), (-W / 2, D / 2, z0 + H + 0.10)],
        [(0, 1, 2, 3)],
        "locker_paint",
    )
    g.add(
        [(W / 2, D / 2, z0 + H), (-W / 2, D / 2, z0 + H), (-W / 2, D / 2, z0 + H + 0.10), (W / 2, D / 2, z0 + H + 0.10)],
        [(0, 1, 2, 3)],
        "locker_paint",
    )
    [
        g.add(
            ([(s * W / 2, F, z0 + H), (s * W / 2, D / 2, z0 + H), (s * W / 2, D / 2, z0 + H + 0.10)])[::s],
            [(0, 1, 2)],
            "locker_paint",
        )
        for s in (-1, 1)
    ]
    for i in range(n + 1):
        g.box((0.012 if 0 < i < n else 0.016, D, H), (-W / 2 + w * i, 0, z0 + H / 2), "locker_paint", cut=0.6)
    [
        g.box((0.04, 0.04, 0.10), (x, y, 0.05), "steel_dark")
        for x in (-W / 2 + 0.03, -W / 6, W / 6, W / 2 - 0.03)
        for y in (-0.2, 0.2)
    ]
    for i in range(n):
        x = -W / 2 + w * (i + 0.5)
        A = {1: 1.9, 3: 0.22}.get(i, 0.0)
        M = Matrix.Translation((x - w / 2 + 0.01, F - 0.004, z0 + H / 2 + 0.005)) @ Matrix.Rotation(-A, 4, "Z")
        m = "locker_b_paint" if i == 4 else "locker_paint"
        d = G()
        dw = w - 0.022
        d.box((dw, 0.016, H - 0.03), (dw / 2, 0, 0), m, b=0.003, cut=0.5)
        for zz in (0.62, -0.62):
            for k in range(5):
                d.box((dw * 0.55, 0.010, 0.010), (dw / 2, -0.011, zz + 0.035 * k), m, rot=(0.6, 0, 0))
                d.box((dw * 0.55, 0.002, 0.012), (dw / 2, -0.0088, zz + 0.035 * k - 0.014), "ink_dark")
        d.box((0.022, 0.03, 0.12), (dw - 0.035, -0.018, 0.0), "steel_worn", b=0.004)
        d.box((0.075, 0.003, 0.045), (dw / 2, -0.0095, 0.52), "brass_bright")
        if i != 1:
            S = Sheet(d, (dw / 2, -0.0112, 0.52), (1, 0, 0), (0, 0, 1), 0.07, 0.04)
            S.l = 0.0005
            S.type(str(11 + i), 0, -0.013, 0.026, "ink_dark", mono=False, align="C", bold=0.17, wob=0)
        boxchips(d, (dw, 0.016, H - 0.03), (dw / 2, 0, 0), 6, 0.013, 0.004, i + 3, "flfr")
        [
            blot(
                d,
                (q.uniform(0.05, dw - 0.05), -0.0085, q.uniform(-0.85, -0.4)),
                (0, -1, 0),
                q.uniform(0.012, 0.035),
                "rust_spot",
                10,
                i * 7 + j,
                1.4,
                0.0012,
            )
            for j in range(3)
        ]
        for (mm, sm), (V, Fc) in d.d.items():
            g.add([M @ Vector(v) for v in V], Fc, mm, sm)
        if A:
            g.box((w - 0.02, D - 0.03, 0.008), (x, 0.0, z0 + H - 0.32), "locker_paint")
            g.pipe([(x - w / 2, 0.02, z0 + H - 0.42), (x + w / 2, 0.02, z0 + H - 0.42)], 0.008, "steel_worn", 6)
    x = -W / 2 + w * 1.5  # open one: overall on its hook, boots, a helmet on the shelf
    g.pipe([(x, 0.02, z0 + H - 0.42), (x, 0.02, z0 + H - 0.50), (x - 0.12, 0.02, z0 + H - 0.56)], 0.004, "steel_worn", 4)
    rows = []
    for j in range(9):
        t = j / 8
        hw = 0.05 + 0.085 * min(1, t * 4) - 0.02 * math.sin(t * 3)
        rows.append(
            [
                (
                    x + hw * math.cos(a) * (1 + 0.10 * math.sin(5 * a + j)),
                    0.04 + 0.05 * math.sin(a) * (1 + 0.2 * math.sin(4 * a + 2)),
                    z0 + H - 0.52 - 0.95 * t,
                )
                for a in [2 * math.pi * k / 14 for k in range(15)]
            ]
        )
    g.strip(rows[::-1], "fabric_overall", True)
    for s in (-1, 1):
        bx = x + s * 0.07
        g.lathe([(0.05, 0), (0.052, 0.03), (0.046, 0.10), (0.050, 0.26)], (bx, 0.05, z0 + 0.02), "leather_boot", 10, cap=(1, 0))
        g.lathe([(0.05, 0.0), (0.05, 0.05), (0.03, 0.075), (0, 0.08)], (bx, -0.05, z0 + 0.02), "leather_boot", 10)
    g.lathe(
        [(0.14, 0), (0.12, 0.01), (0.118, 0.05), (0.09, 0.11), (0.0, 0.14)], (x, 0.02, z0 + H - 0.315), "bakelite_plastic", 16
    )
    boxchips(g, (W, D, 0.02), (0, 0, z0 + 0.012), 6, 0.02, 0.006, 2, "tf")
    g.box((0.30, 0.22, 0.12), (-W / 2 + 0.35, 0.06, z0 + H + 0.10), "carton", rot=(math.atan(0.2), 0, 0.2))
    a = 1.9
    col("lockers", (W + 0.02, D + 0.03, 1.98), (0, 0, 0.99))
    done(g, "locker_row", 10000, views=("front", "back"), shots=[shot("near", (0.5, -1.8, 1.6), (-0.15, 0, 1.1), 35)])


def mould_block(g, at, w, h, kind, seed, lean=0.0, yaw=0.0, m="conc_plaster"):
    """Half of a two-part plaster mould, hollow side to the front. kind: face, hand, foot."""
    q = random.Random(seed)
    T = 0.12
    nx, nz = (20, 26) if kind == "face" else (16, 20)
    E = Euler((-lean, 0, yaw)).to_matrix()
    o = Vector(at)
    gs = lambda x, s: math.exp(-((x / s) ** 2))

    def deep(u, v):  # u,v in -1..1
        if kind == "face":
            e = max(0, 1 - (u / 0.66) ** 2 - ((v - 0.02) / 0.80) ** 2)
            d = 0.062 * e**0.38 if e > 0 else 0
            d += min(1, e * 2) * (
                0.034 * gs(u, 0.10) * gs(v + 0.02, 0.20)
                + 0.016 * gs(u, 0.17) * gs(v + 0.16, 0.07)
                - 0.026 * (gs(u - 0.27, 0.15) + gs(u + 0.27, 0.15)) * gs(v - 0.18, 0.09)
                + 0.012 * gs(u, 0.24) * gs(v + 0.38, 0.055)
                - 0.012 * gs(u, 0.26) * gs(v + 0.47, 0.035)
                + 0.010 * gs(u, 0.22) * gs(v + 0.60, 0.08)
            )
            return max(0, d)
        if kind == "hand":
            d = 0.040 * max(0, 1 - (u / 0.42) ** 2 - ((v + 0.35) / 0.42) ** 2) ** 0.5
            for k, (x, l) in enumerate(((-0.32, 0.45), (-0.11, 0.62), (0.11, 0.66), (0.32, 0.52))):
                e = max(0, 1 - ((u - x * (1 + 0.25 * max(0, v))) / 0.095) ** 2)
                d = max(d, 0.030 * e**0.5 * (1 if -0.3 < v < l else 0))
            t = (v + 0.25) * 0.8 + (0.0)
            e = max(0, 1 - ((u + 0.45 + (v + 0.2) * 0.5) / 0.12) ** 2)
            return max(d, 0.030 * e**0.5 * (1 if -0.45 < v < 0.12 else 0))
        e = max(0, 1 - ((u - 0.08 * v) / (0.40 + 0.10 * v)) ** 2 - (v / 0.86) ** 2)
        return 0.055 * e**0.5

    rows = [
        [
            o
            + E
            @ Vector((w / 2 * (i / nx * 2 - 1), -T / 2 + deep(i / nx * 2 - 1, j / nz * 2 - 1), h / 2 + h / 2 * (j / nz * 2 - 1)))
            for i in range(nx + 1)
        ]
        for j in range(nz + 1)
    ]
    g.strip(rows, m, True)
    bk = [o + E @ Vector((x * w / 2, T / 2, z)) for x, z in ((-1, 0), (1, 0), (1, h), (-1, h))]
    g.add(bk[::-1], [(0, 1, 2, 3)], m)
    fr = [rows[0], [r[-1] for r in rows], rows[-1][::-1], [r[0] for r in rows][::-1]]
    for e_, (a, b) in zip(fr, ((0, 1), (1, 2), (2, 3), (3, 0))):
        g.add(list(e_) + [bk[b], bk[a]], [tuple(range(len(e_) + 2))[::-1]], m)
    for x, z in ((-0.86, 0.07), (0.86, 0.07), (-0.86, 0.93), (0.86, 0.93)):
        p = o + E @ Vector((x * w / 2, -T / 2 - 0.001, h * z))
        disc(g, p, E @ Vector((0, -1, 0)), 0.012, "ink_dark", 8)


def mould_rack():
    g = N_(0.42, 0.22, 0.15)
    W, D, H = 2.0, 0.62, 2.05
    q = random.Random(21)
    for x in (-1, 0, 1):
        for y in (-1, 1):
            g.box((0.045, 0.045, H), (x * (W / 2 - 0.022), y * (D / 2 - 0.022), H / 2), "steel_dark")
            g.box((0.10, 0.10, 0.008), (x * (W / 2 - 0.022), y * (D / 2 - 0.022), 0.004), "steel_worn")
    LV = (0.16, 0.68, 1.20, 1.72)
    for z in LV:
        for k in range(5):
            g.box(
                (W - 0.02, 0.112, 0.030),
                (q.uniform(-0.006, 0.006), -D / 2 + 0.068 + 0.121 * k, z - 0.015),
                "wood_reel" if (k + int(z * 9)) % 3 else "wood_reel_b",
                b=0.003,
                cut=0.5,
            )
        [g.box((W, 0.03, 0.05), (0, s * (D / 2 - 0.018), z - 0.055), "steel_dark", cut=0.7) for s in (-1, 1)]
    g.pipe([(-W / 2 + 0.02, D / 2, 0.1), (W / 2 - 0.02, D / 2, H - 0.1)], 0.010, "steel_worn", 5)
    g.pipe([(W / 2 - 0.02, D / 2 + 0.012, 0.1), (-W / 2 + 0.02, D / 2 + 0.012, H - 0.1)], 0.010, "steel_worn", 5)
    J = [
        (0, (-0.74, "foot"), (-0.45, "foot"), (0.22, "face"), (0.68, "face")),
        (1, (-0.72, "face"), (-0.30, "face"), (0.24, "hand"), (0.52, "hand"), (0.80, "hand")),
        (2, (-0.70, "hand"), (-0.42, "hand"), (0.30, "face"), (0.72, "face")),
    ]
    for l, *it in J:
        for k, (x, kd) in enumerate(it):
            w, h = {"face": (0.31, 0.40), "hand": (0.23, 0.36), "foot": (0.22, 0.38)}[kd]
            mould_block(
                g,
                (x, -0.12 + q.uniform(-0.04, 0.04), LV[l]),
                w,
                h,
                kd,
                l * 9 + k,
                0.16 + q.uniform(0, 0.08),
                q.uniform(-0.14, 0.14),
                "conc_plaster" if (l + k) % 3 else "conc_mould",
            )
        for k in range(3):
            x = -0.7 + 0.68 * k + q.uniform(-0.1, 0.1)
            g.box((0.28, 0.12, 0.33), (x, 0.19, LV[l] + 0.165), "conc_mould", rot=(0, 0, q.uniform(-0.08, 0.08)), b=0.012)
    # top: closed pairs, tied; one empty place with its outline in the dust
    for k, x in enumerate((-0.72, -0.30, 0.66)):
        g.box((0.34, 0.40, 0.12), (x, 0, LV[3] + 0.06), "conc_plaster", b=0.014)
        g.box((0.34, 0.40, 0.12), (x + 0.008, 0.004, LV[3] + 0.186), "conc_mould", b=0.014)
        [g.box((0.352, 0.022, 0.252), (x + 0.004, s * 0.11, LV[3] + 0.124), "strap_leather") for s in (-1, 1)]
    g.lathe([(0.12, 0), (0.15, 0.16), (0.145, 0.16), (0.115, 0.01), (0, 0.01)], (0.20, 0.0, LV[3]), "steel_worn", 16)
    blot(g, (0.20, 0.0, LV[3] + 0.05), (0, 0, 1), 0.12, "conc_plaster", 14, 1)
    for l, x, t in (
        (0, 0.45, "FACE"),
        (1, -0.5, "FACE"),
        (1, 0.52, "HAND L"),
        (2, -0.56, "HAND R"),
        (2, 0.5, "FACE"),
        (0, -0.6, "FOOT"),
    ):
        S = Sheet(g, (x, -D / 2 - 0.0035, LV[l] - 0.052), (1, 0, 0), (0, 0, 1), 0.13, 0.045, seed=l * 3 + int(x * 9), old=0.7)
        S.body("paper_old", 2, 2)
        S.type(t, 0, -0.009, 0.018, "ink", mono=False, align="C", bold=0.16, wob=0.3)
    for i in range(26):
        blot(
            g,
            (q.uniform(-0.95, 0.95), q.uniform(-0.30, 0.05), LV[i % 4] + 0.0008),
            (0, 0, 1),
            q.uniform(0.012, 0.04),
            "conc_plaster",
            8,
            i,
            1.4,
            0.001,
        )
    for i in range(8):
        x = q.uniform(-0.8, 0.8)
        g.box(
            (q.uniform(0.02, 0.05), q.uniform(0.02, 0.04), q.uniform(0.012, 0.03)),
            (x, -0.40 - q.uniform(0, 0.10), 0.010),
            "conc_plaster",
            rot=(q.uniform(-0.2, 0.2), 0, q.random() * 3),
        )
    col("rack", (2.02, 0.66, 2.05), (0, 0, 1.02))
    done(g, "mould_rack", 22000, views=("front", "back"), shots=[shot("near", (0.5, -1.6, 1.6), (0.1, 0, 1.15), 35)])


def roots(g, q, start, d, L, r, depth, grav, bound, m=("growth_a_ink", "growth_b_ink")):
    P = [Vector(start)]
    R = [r]
    n = max(4, int(L / 0.11))
    d = Vector(d).normalized()
    for i in range(n):
        d = (d + Vector((q.uniform(-1, 1), q.uniform(-1, 1), q.uniform(-1, 1))) * 0.34 + grav(P[-1])).normalized()
        P.append(bound(P[-1] + d * L / n, r * (1 - 0.8 * (i + 1) / n)))
        R.append(max(0.004, r * (1 - 0.86 * ((i + 1) / n) ** 1.2) * (1 + 0.16 * math.sin(i * 2.1 + r * 90))))
    tube(g, P, R, m[depth % 2], 8 if r > 0.04 else 6 if r > 0.018 else 4, 0.10, q)
    if depth > 0:
        for k in range(q.randint(2, 3) if depth > 1 else 2):
            i = q.randint(1, max(2, n - 2))
            e = (P[min(i + 1, n)] - P[i - 1]).normalized()
            s = e.cross(Vector((q.uniform(-1, 1), q.uniform(-1, 1), q.uniform(-1, 1)))).normalized()
            roots(g, q, P[i], e * 0.55 + s, L * q.uniform(0.42, 0.62), R[i] * 0.66, depth - 1, grav, bound, m)
    else:
        g.lathe([(0, -1.0 * R[-1] - 0.006), (R[-1] + 0.007, 0), (0, R[-1] + 0.006)], tuple(P[-1]), "growth_tip_ink", 6)


def core_growth_a():  # on the floor: comes out of one knot and creeps outwards
    g = N_(0.7, 0.10, 0.05)
    q = random.Random(31)
    B = lambda p, r: Vector((max(-1.4, min(1.4, p.x)), max(-1.1, min(1.1, p.y)), max(r * 0.55, min(0.55, p.z))))
    G_ = lambda p: Vector((0, 0, -1.2 * p.z - 0.06))
    for k in range(9):
        a = 2 * math.pi * k / 9 + q.uniform(-0.2, 0.2)
        roots(
            g,
            q,
            (0.10 * math.cos(a), 0.08 * math.sin(a), 0.16),
            (math.cos(a) * 1.3, math.sin(a), 0.35),
            q.uniform(1.0, 1.5),
            q.uniform(0.055, 0.085),
            2,
            G_,
            B,
        )
    for k in range(7):
        a = 0.9 * k
        g.lathe(
            [(0, -0.10), (0.10, -0.07), (0.14, 0), (0.10, 0.08), (0, 0.12)],
            (0.13 * math.cos(a), 0.11 * math.sin(a), 0.10 + 0.02 * (k % 3)),
            ("growth_a_ink", "growth_b_ink")[k % 2],
            9,
        )
    done(g, "core_growth_a", 14000, shots=[shot("near", (0.6, -1.9, 1.5), (0, 0, 0.1), 35)])


def core_growth_b():  # on a wall (the wall is at y 0 behind it), climbs from the floor
    g = N_(0.7, 0.10, 0.05)
    q = random.Random(47)
    B = lambda p, r: Vector((max(-1.1, min(1.1, p.x)), min(-r * 0.55, max(-0.32, p.y)), max(r * 0.5, min(2.75, p.z))))
    G_ = lambda p: Vector((0, -1.4 * p.y + 0.03, 0.10))
    for k in range(7):
        x = -0.36 + 0.12 * k
        roots(
            g,
            q,
            (x, -0.10, 0.02),
            (x * 1.6 + q.uniform(-0.2, 0.2), 0, 1.2),
            q.uniform(1.7, 2.6),
            q.uniform(0.045, 0.08),
            2,
            G_,
            B,
        )
    for k in range(5):
        a = -0.32 + 0.16 * k
        roots(
            g,
            q,
            (a, -0.10, 0.06),
            (a, -1, 0.0),
            0.45,
            0.05,
            1,
            lambda p: Vector((0, 0, -0.8 * p.z)),
            lambda p, r: Vector((p.x, max(-0.55, min(-r * 0.5, p.y)), max(r * 0.5, p.z))),
        )
    done(g, "core_growth_b", 14000, shots=[shot("near", (0.6, -2.0, 1.5), (0, 0, 1.2), 35)])


def rail_3m():
    g = N_(0.4, 0.25, 0.12)
    m = "steel_rail"
    g.pipe([(-1.476, 0, 0.0), (-1.476, 0, 1.0), (-1.42, 0, 1.05), (1.42, 0, 1.05), (1.476, 0, 1.0), (1.476, 0, 0)], 0.024, m, 9)
    [g.pipe([(-1.476, 0, z), (1.476, 0, z)], 0.014, m, 6) for z in (0.38, 0.71)]
    [g.pipe([(x, 0, 0), (x, 0, 1.05)], 0.020, m, 7) for x in (-0.5, 0.5)]
    g.box((2.95, 0.008, 0.11), (0, 0.018, 0.07), "steel_plate_a", cut=0.8)
    for x in (-1.44, -0.5, 0.5, 1.44):
        g.box((0.11, 0.11, 0.010), (x, 0, 0.005), "steel_dark")
        [
            g.lathe([(0.009, 0), (0.008, 0.010)], (x + a * 0.038, b * 0.038, 0.010), "steel_worn", 6, cap=(0, 1), smooth=False)
            for a in (-1, 1)
            for b in (-1, 1)
        ]
    [g.pipe([(a, 0, 1.0505), (b, 0, 1.0505)], 0.0243, "steel_edge", 9) for a, b in ((-1.0, -0.45), (0.1, 0.3), (0.7, 1.25))]
    col("rail", (3.0, 0.08, 1.08), (0, 0, 0.54))
    done(g, "rail_3m", 2000, views=("front",))


run(
    [
        core_heart,
        valve_station,
        core_bridge,
        cabin_desk,
        conduit_chair,
        main_switch,
        pump_big,
        transformer,
        tank_tall,
        cable_drum,
        tool_cart,
        locker_row,
        mould_rack,
        core_growth_a,
        core_growth_b,
        rail_3m,
    ]
)
