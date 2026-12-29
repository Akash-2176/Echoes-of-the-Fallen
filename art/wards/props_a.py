"""The Wards, first part: doors, keys, papers with a job in the game, beds, the table in the chapel, the reception.
References (looked at or read only, nothing copied; no brands):
 code lock: dormakaba.com Simplex 900/1000 pages, locksmithledger.com "The Evolution of Pushbutton Locks" (cast housing, solid metal buttons, turn knob below)
 drip pump: patents US4256437A (1978), US3985133A (1974), J. Med. Eng. Technol. fourth report on infusion pumps 1984 (box on a pole with two clamps, thumb wheels for ml and ml/h, start-stop, red alarm lamps)
 restraint bed, isolation door, long wards: commons.wikimedia.org psychiatric museum pictures. The rest from general knowledge of American state hospitals 1950 to 1987."""

import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _wards import *


def _wear_door(l, W, H, t, seed, chip="wood_pale", hand=0.98):
    q = random.Random(seed)
    for s in (-1, 1):
        n = (0, s, 0)
        [
            chips(
                l,
                (a * W / 2, s * t / 2, 0.08),
                (a * W / 2, s * t / 2, H - 0.05),
                n,
                (a, 0, 0),
                9 if a > 0 else 5,
                0.020,
                0.002,
                chip,
                seed + s + a,
            )
            for a in (-1, 1)
        ]
        chips(l, (-W / 2, s * t / 2, 0.012), (W / 2, s * t / 2, 0.012), n, (0, 0, -1), 7, 0.022, 0.002, chip, seed + s * 3)
        scuffs(l, q, 8, -W / 2 + 0.05, W / 2 - 0.2, (0.30, 0.34, 0.62, 0.80), s * t / 2, s, (chip, "ink_shoe", "print_mid"))
        [
            blot(
                l,
                (W / 2 - 0.10 + q.uniform(-0.05, 0.05), s * t / 2, hand + q.uniform(-0.16, 0.2)),
                n,
                q.uniform(0.008, 0.022),
                chip,
                9,
                seed + i + s,
                1.5,
                0.0009,
            )
            for i in range(5)
        ]


def ward_door():
    """Old ward door, 1.02 x 2.08: stiles and rails of painted wood, two small wired panes side by side, brass push plate, knob and kick plate."""
    g = new(0.4)
    W, H, t = 1.02, 2.08, 0.045
    l = G()
    S = 0.115
    joinery(
        l,
        W,
        H,
        t,
        [
            (-W / 2 + S, -0.022, 1.40, H - S - 0.02, "glass"),
            (0.022, W / 2 - S, 1.40, H - S - 0.02, "glass"),
            (-W / 2 + S, -0.022, 0.26, 1.24 - 0.02, "panel"),
            (0.022, W / 2 - S, 0.26, 1.22, "panel"),
        ],
        "ward_paint",
        cut=0.4,
    )
    for a, b in ((-W / 2 + S, -0.022), (0.022, W / 2 - S)):
        [l.wire((a + 0.01 + 0.052 * k, 0, 1.41), (a + 0.01 + 0.052 * k, 0, H - S - 0.03), 0.0009) for k in range(1, 7)]
        [l.wire((a + 0.01, 0.001, 1.41 + 0.052 * k), (b - 0.01, 0.001, 1.41 + 0.052 * k), 0.0009) for k in range(1, 10)]
    # one pane is cracked, a corner is mended with tape
    [
        l.quad((x0, -0.0032, z0), (x1, -0.0032, z1), (x1 + 0.0025, -0.0032, z1), (x0 + 0.0025, -0.0032, z0), "print_white")
        for x0, z0, x1, z1 in (
            (0.07, 1.42, 0.15, 1.60),
            (0.15, 1.60, 0.13, 1.78),
            (0.15, 1.60, 0.29, 1.70),
            (0.29, 1.70, 0.36, 1.68),
        )
    ]
    tape(l, (0.15, -0.0045, 1.60), (1, 0, 0.15), (-0.15, 0, 1), 0.11, 0.024)
    tape(l, (0.14, -0.0048, 1.60), (0.3, 0, 1), (-1, 0, 0.3), 0.10, 0.024)
    for s in (-1, 1):
        n = (0, s, 0)
        l.box((0.075, 0.003, 0.30), (W / 2 - 0.0575, s * (t / 2 + 0.0014), 1.21), "brass", b=0.001)
        [
            screw(l, (W / 2 - 0.0575 + a * 0.028, s * (t / 2 + 0.0028), 1.21 + b * 0.138), n, 0.003, "brass")
            for a in (-1, 1)
            for b in (-1, 1)
        ]
        S_ = Sheet(l, (W / 2 - 0.0575, s * (t / 2 + 0.0030), 1.315), (-s, 0, 0), (0, 0, 1), 0.07, 0.05)
        S_.l = 0.0004
        S_.type("PUSH" if s < 0 else "PULL", 0, 0, 0.0125, "ink", mono=False, align="C", bold=0.15, wob=0)
        l.box((W - 0.06, 0.002, 0.19), (0, s * (t / 2 + 0.001), 0.12), "brass", cut=0.5)
        [
            screw(l, (a * (W / 2 - 0.05), s * (t / 2 + 0.002), 0.12 + b * 0.08), n, 0.0034, "brass")
            for a in (-1, 0, 1)
            for b in (-1, 1)
        ]
        [
            blot(
                l,
                (W / 2 - 0.0575 + 0.008 * k, s * (t / 2 + 0.0032), 1.17 + 0.03 * k),
                n,
                0.018,
                "ink_stain",
                10,
                k + s,
                1.4,
                0.0004,
            )
            for k in range(2)
        ]
    doorknob(l, W / 2 - 0.0575, 0.96, t)
    hinges(l, W, t, (0.25, 1.05, 1.85), "brass")
    _wear_door(l, W, H, t, 3)
    aged(
        lambda p, nn, su, c: (
            lerp(
                c,
                (c[0] * 0.55, c[1] * 0.50, c[2] * 0.40),
                max(0, min(0.6, math.exp(-(((p.x - 0.40) / 0.13) ** 2) - ((p.z - 1.08) / 0.30) ** 2) * 0.8)),
            )
            if su == 8
            else None
        )
    )
    part(l, "leaf", (-W / 2, 0, 0))
    done(G(), "ward_door", 6000, views=("front", "back"), shots=[shot("push", (0.75, -0.8, 1.35), (0.32, 0, 1.2))])


def cell_door():
    """Isolation door: steel sheet on a frame with rivets, observation slit shut by a slide, food flap, big hand bolt in keeps, box lock. Inside: canvas padding."""
    g = new(0.4, low=0.18)
    W, H, t = 1.02, 2.08, 0.055
    l = G()
    Y = -t / 2
    f = (0, -1, 0)
    l.box((W, t, H - 0.01), (0, 0, 0.01 + (H - 0.01) / 2), "cell_paint", b=0.004, cut=0.4)
    fr = 0.085
    for a in (-1, 1):
        l.box((fr, 0.008, H - 0.012), (a * (W / 2 - fr / 2), Y - 0.004, 0.01 + (H - 0.01) / 2), "cell_paint", b=0.002, cut=0.5)
    for z in (0.055, 0.74, 1.30, H - 0.045):
        l.box((W - 2 * fr, 0.008, fr), (0, Y - 0.004, z), "cell_paint", b=0.002)
    q = random.Random(4)
    n0 = [(a * (W / 2 - fr / 2), z) for a in (-1, 1) for z in [0.09 + 0.19 * k for k in range(11)]] + [
        (x, z) for x in (-0.30, -0.15, 0, 0.15, 0.30) for z in (0.055, 0.74, 1.30, H - 0.045)
    ]
    [l.lathe([(0, -0.0045), (0.005, -0.0035), (0.0085, 0)], (x, Y - 0.008, z), "cell_paint", 7, "Y") for x, z in n0]
    # observation slit at eye height, shut: guide rails, the slide with its little knob
    zs = 1.60
    l.box((0.30, 0.010, 0.105), (0, Y - 0.004, zs), "steel_worn", b=0.002)
    [l.box((0.34, 0.016, 0.014), (0, Y - 0.012, zs + k * 0.052), "steel_worn", b=0.003) for k in (-1, 1)]
    l.box((0.225, 0.006, 0.088), (0.012, Y - 0.013, zs), "cell_dark_paint", b=0.002)
    knob(l, (0.10, Y - 0.016, zs), "brass", 0.012, 0.024)
    [screw(l, (a * 0.158, Y - 0.020, zs + k * 0.052), f, 0.004, "steel") for a in (-1, 1) for k in (-1, 1)]
    chips(l, (-0.10, Y - 0.016, zs + 0.044), (0.12, Y - 0.016, zs + 0.044), f, (0, 0, 1), 5, 0.012, 0.002, seed=2)
    [
        l.quad(
            (x, Y - 0.0163, zs - 0.02),
            (x + 0.07, Y - 0.0163, zs - 0.016),
            (x + 0.07, Y - 0.0163, zs - 0.0135),
            (x, Y - 0.0163, zs - 0.0185),
            "bare_steel",
        )
        for x in (-0.08, -0.01)
    ]
    # flap for the tray
    l.box((0.36, 0.006, 0.17), (0, Y - 0.003, 1.02), "steel_worn")
    l.box((0.33, 0.010, 0.14), (0, Y - 0.007, 1.02), "cell_paint", b=0.003)
    l.lathe([(0.007, -0.15), (0.007, 0.15)], (0, Y - 0.010, 0.947), "steel_worn", 7, "X", cap=(1, 1))
    l.box((0.016, 0.012, 0.05), (0, Y - 0.016, 1.10), "steel_worn", b=0.003)
    l.lathe([(0.009, -0.006), (0.009, 0)], (0, Y - 0.022, 1.115), "steel", 8, "Y", cap=(1, 0))
    # lock case, key hole with a swinging cover
    l.box((0.15, 0.030, 0.19), (0.37, Y - 0.022, 1.02), "iron_steel", b=0.005)
    [screw(l, (0.37 + a * 0.060, Y - 0.037, 1.02 + b * 0.080), f, 0.0055, "steel") for a in (-1, 1) for b in (-1, 1)]
    l.lathe([(0.021, -0.004), (0.024, 0)], (0.37, Y - 0.037, 1.00), "brass", 12, "Y", cap=(1, 0))
    l.lathe([(0.0065, -0.0006), (0.0065, 0)], (0.37, Y - 0.0412, 1.006), "black_crackle", 9, "Y", cap=(1, 0))
    l.box((0.0062, 0.0008, 0.022), (0.37, Y - 0.0414, 0.993), "black_crackle")
    l.box((0.020, 0.003, 0.050), (0.343, Y - 0.0425, 1.020), "brass", b=0.001, rot=(0, -1.9, 0))
    [
        l.quad(
            (0.37 + a, Y - 0.0375, 0.968 + b),
            (0.37 + a + 0.026, Y - 0.0375, 0.955 + b),
            (0.37 + a + 0.026, Y - 0.0375, 0.9565 + b),
            (0.37 + a, Y - 0.0375, 0.970 + b),
            "bare_steel",
        )
        for a, b in ((-0.02, 0), (-0.005, -0.008), (-0.03, 0.012))
    ]
    # keeps for the bolt (fixed on the leaf); the bolt itself is its own node
    zb = 1.225
    for x in (0.17, 0.33, 0.475):
        l.box((0.030, 0.004, 0.080), (x, Y - 0.010, zb), "iron_steel")
        [l.box((0.030, 0.030, 0.009), (x, Y - 0.024, zb + k * 0.0215), "iron_steel", b=0.002) for k in (-1, 1)]
        l.box((0.030, 0.009, 0.052), (x, Y - 0.041, zb), "iron_steel", b=0.002)
        [screw(l, (x, Y - 0.012, zb + k * 0.034), f, 0.0045, "steel") for k in (-1, 1)]
    b = G()
    b.lathe(
        [(0.011, -0.215), (0.0155, -0.207), (0.0155, 0.207), (0.011, 0.215)],
        (0.315, Y - 0.024, zb),
        "bare_steel",
        12,
        "X",
        cap=(1, 1),
    )
    b.pipe(
        [(0.25, Y - 0.024, zb), (0.25, Y - 0.075, zb - 0.004), (0.25, Y - 0.080, zb - 0.010), (0.25, Y - 0.080, zb - 0.088)],
        0.0085,
        "bare_steel",
        8,
    )
    b.lathe(
        [(0, -0.100), (0.011, -0.096), (0.0145, -0.086), (0.011, -0.076), (0.008, -0.074)], (0.25, Y - 0.080, zb), "bare_steel", 9
    )
    b.lathe([(0.0172, -0.006), (0.0172, 0.006)], (0.225, Y - 0.024, zb), "brass", 12, "X", cap=(1, 1))
    [blot(b, (x, Y - 0.0396, zb + 0.002), f, 0.007, "rust_spot", 7, i, 1.0, 0.0002) for i, x in enumerate((0.12, 0.41, 0.50))]
    hinges(l, W, t + 0.012, (0.30, 1.70), "iron_steel", h=0.15, r=0.012)
    [l.box((0.36, 0.007, 0.050), (-W / 2 + 0.20, Y - 0.0110, z), "iron_steel", b=0.002) for z in (0.30, 1.70)]
    [
        l.lathe([(0, -0.006), (0.006, -0.004), (0.009, 0)], (-W / 2 + 0.09 + 0.10 * k, Y - 0.0145, z), "iron_steel", 7, "Y")
        for k in range(3)
        for z in (0.30, 1.70)
    ]
    s = hung(l, 0, 1.80, Y - 0.0010, 0, 0.26, 0.05)
    s.l = 0.0003
    s.type("KEEP BOLTED", 0, -0.005, 0.018, "red_worn_paint", mono=False, align="C", bold=0.16, wob=0.05)
    chips(l, (W / 2 - 0.10, Y - 0.008, 0.75), (W / 2 - 0.10, Y - 0.008, 1.28), f, (-1, 0, 0), 4, 0.02, 0.002, seed=3)
    [
        chips(l, (a * W / 2, Y - 0.008, 0.05), (a * W / 2, Y - 0.008, 2.0), f, (a, 0, 0), 9, 0.022, 0.002, seed=6 + a)
        for a in (-1, 1)
    ]
    streaks(l, -0.42, 0.42, 0.70, Y - 0.0006, 5, 0.24, 0.014, seed=2)
    streaks(l, -0.12, 0.14, 1.545, Y - 0.0006, 3, 0.16, 0.010, seed=5)
    scuffs(l, q, 9, -0.40, 0.2, (0.28, 0.35, 0.50), Y, -1, ("bare_steel", "rust_spot", "ink_shoe"))
    # inside: canvas padding in quilted squares, rubbed and scratched
    nx, nz_ = 5, 9
    x0, x1, z0, z1 = -W / 2 + 0.075, W / 2 - 0.075, 0.10, H - 0.09
    N = 4

    def pad(i, j):
        u, v = i / (nx * N) * nx, j / (nz_ * N) * nz_
        e = (abs(math.sin(math.pi * u)) * abs(math.sin(math.pi * v))) ** 0.45
        return 0.010 + 0.034 * e

    rows = [
        [
            (
                x0 + (x1 - x0) * i / (nx * N),
                -Y + (pad(i, j) if 0 < i < nx * N and 0 < j < nz_ * N else 0),
                z0 + (z1 - z0) * j / (nz_ * N),
            )
            for i in range(nx * N + 1)
        ][::-1]
        for j in range(nz_ * N + 1)
    ]
    l.strip(rows, "canvas_fabric", True)
    [
        l.lathe(
            [(0.010, 0), (0.009, 0.005), (0, 0.007)][::-1] if 0 else [(0.010, 0), (0.009, 0.005), (0, 0.007)],
            (x0 + (x1 - x0) * i / nx, -Y + 0.006, z0 + (z1 - z0) * j / nz_),
            "canvas_dark_fabric",
            7,
            "Y",
        )
        for i in range(1, nx)
        for j in range(1, nz_)
    ]
    aged(
        lambda p, nn, su, c: (
            lerp(
                c,
                (c[0] * 0.52, c[1] * 0.44, c[2] * 0.32),
                max(
                    0,
                    min(
                        0.75,
                        0.9 * (nz(p.x * 4, p.z * 3) + 0.15)
                        + 0.7 * math.exp(-(((p.z - 1.0) / 0.35) ** 2)) * (0.5 + nz(p.x * 8, p.z * 8)),
                    ),
                ),
            )
            if su == 11 and p.y > 0
            else None
        )
    )
    aged(
        lambda p, nn, su, c: (
            [
                q_
                * (
                    0.42
                    + 0.58
                    * min(
                        1,
                        (
                            abs(math.sin(math.pi * (p.x - x0) / (x1 - x0) * nx))
                            * abs(math.sin(math.pi * (p.z - z0) / (z1 - z0) * nz_))
                        )
                        * 3,
                    )
                    ** 0.6
                )
                for q_ in c
            ]
            if su == 11 and p.y > 0
            else None
        )
    )
    s = Sheet(l, (0.05, -Y + 0.0465, 1.16), (-1, 0, 0), (0, 0, 1), 0.6, 0.5)
    s.l = 0
    for k in range(4):
        u, v = -0.12 + 0.045 * k, 0.10 + 0.01 * k
        s.ink([(u, v), (u - 0.012, v - 0.10), (u - 0.006, v - 0.22 + 0.02 * k)], 0.0034, "wood_dark")
    leaf = part(l, "leaf", (-W / 2, 0, 0))
    part(b, "bolt", (0.315, Y - 0.024, zb), leaf)
    for i in (1, 2, 3):
        p = G()
        p.lathe([(0.0, -0.0045), (0.052, -0.0045), (0.058, -0.002), (0.058, 0)], (0, Y - 0.0082, 1.945 - 0.0), "enamel", 24, "Y")
        s = hung(p, 0, 1.945, Y - 0.0130, 0, 0.1, 0.1)
        s.l = 0.0002
        s.ring(0, 0, 0.049, 0.0018, "ink", 0, 6.2832, 28, 0.0002) if 0 else None
        s.head(str(i), 0.080, 0, 0.0, "ink", 0.02, res=3)
        [screw(p, (a * 0.046, Y - 0.0118, 1.945), f, 0.0032, "steel") for a in (-1, 1)]
        [
            blot(p, (x, Y - 0.0129, z), f, r, "rust_spot", 8, i + k, 1.0)
            for k, (x, z, r) in enumerate(((0.030 + 0.004 * i, 1.975, 0.005), (-0.036, 1.92, 0.004)))
        ]
        part(p, f"plate_{i}", (0, Y, 1.945), leaf)
    marker("at_slit", (0, Y - 0.02, zs), parent=leaf)
    marker("at_lock", (0.37, Y - 0.045, 1.0), parent=leaf)
    show_only("plate_1", "plate_3")
    done(
        G(),
        "cell_door",
        14000,
        views=("front", "back"),
        shots=[shot("bolt", (0.75, -0.85, 1.45), (0.22, 0, 1.22)), shot("slit", (0.1, -0.75, 1.75), (0, 0, 1.72))],
    )


def code_door():
    """Upholstered door of a director's room: wine leather over padding, held by rows of brass nails; and on the wall right of it a lock with ten push buttons."""
    g = new(0.4)
    W, H, t = 1.17, 2.13, 0.05
    l = G()
    Y = -t / 2
    l.box((W, t, H - 0.01), (0, 0, 0.01 + (H - 0.01) / 2), "mahogany_wood", b=0.004, cut=0.5)
    M = 0.055
    for s in (-1, 1):
        nx, nn = 5, 9
        k = 4
        x0, x1, z0, z1 = -W / 2 + M, W / 2 - M, 0.24, H - M
        dx, dz = (x1 - x0) / nx, (z1 - z0) / nn

        def pad(x, z):  # diamonds: folds run between the buttons
            u, v = (x - x0) / dx, (z - z0) / dz
            a, b = u + v, u - v
            e = (abs(math.sin(math.pi * a / 2)) * abs(math.sin(math.pi * b / 2))) ** 0.40
            ed = min(1, min(x - x0, x1 - x, z - z0, z1 - z) / 0.03)
            return (0.004 + 0.046 * e) * ed**0.6

        A, B = nx * k, nn * k
        vs = [
            (x0 + (x1 - x0) * i / A, s * (t / 2 + pad(x0 + (x1 - x0) * i / A, z0 + (z1 - z0) * j / B)), z0 + (z1 - z0) * j / B)
            for j in range(B + 1)
            for i in range(A + 1)
        ]
        F = []
        for j in range(B):
            for i in range(A):  # split every square along the fold that crosses it
                q0, q1, q2, q3 = j * (A + 1) + i, j * (A + 1) + i + 1, (j + 1) * (A + 1) + i + 1, (j + 1) * (A + 1) + i
                T_ = (
                    [(q0, q1, q2), (q0, q2, q3)]
                    if (i - j) % (2 * k) == 0
                    else [(q0, q1, q3), (q1, q2, q3)] if (i + j + 1) % (2 * k) == 0 else [(q0, q1, q2), (q0, q2, q3)]
                )
                F += T_ if s < 0 else [f[::-1] for f in T_]
        l.add(vs, F, "leather_wine" if s < 0 else "leather_green", True)
        [
            l.lathe(
                [(0, -0.010), (0.007, -0.0085), (0.010, -0.003)] if s < 0 else [(0.010, 0.003), (0.007, 0.0085), (0, 0.010)],
                (x0 + dx * i, s * (t / 2 + 0.002), z0 + dz * j),
                "leather_wine_dark" if s < 0 else "leather_green",
                7,
                "Y",
            )
            for i in range(1, nx)
            for j in range(1, nn)
            if (i + j) % 2 == 0
        ]
        # brass nails all round
        P = [(x0 + (x1 - x0) * i / 26, z) for i in range(27) for z in (z0, z1)] + [
            (x, z0 + (z1 - z0) * j / 44) for j in range(1, 44) for x in (x0, x1)
        ]
        [
            l.add(
                [
                    (x + 0.0065 * math.cos(a), s * (t / 2 + 0.0006), z + 0.0065 * math.sin(a))
                    for a in [1.2566 * i for i in range(5)]
                ]
                + [(x, s * (t / 2 + 0.0048), z)],
                [(i, (i + 1) % 5, 5) if s < 0 else ((i + 1) % 5, i, 5) for i in range(5)],
                "brass_bright",
            )
            for m_, (x, z) in enumerate(P)
            if (m_ * 7 + s) % 31
        ]
        l.box((W - 0.09, 0.002, 0.165), (0, s * (t / 2 + 0.001), 0.12), "brass", cut=0.5)
        [
            screw(l, (a * (W / 2 - 0.06), s * (t / 2 + 0.002), 0.12 + b * 0.07), (0, s, 0), 0.0034, "brass")
            for a in (-1, 0, 1)
            for b in (-1, 1)
        ]
        l.box((0.045, 0.004, 0.26), (W / 2 - 0.028, s * (t / 2 + 0.002), 1.03), "brass", b=0.0015)
        l.pipe(
            fillet(
                [
                    (W / 2 - 0.028, s * (t / 2 + 0.002), 1.12),
                    (W / 2 - 0.028, s * (t / 2 + 0.060), 1.12),
                    (W / 2 - 0.028, s * (t / 2 + 0.060), 0.95),
                    (W / 2 - 0.028, s * (t / 2 + 0.002), 0.95),
                ],
                0.02,
            ),
            0.0085,
            "brass",
            8,
        )
        chips(l, (W / 2, s * t / 2, 0.1), (W / 2, s * t / 2, 2.0), (0, s, 0), (1, 0, 0), 8, 0.014, 0.003, "wood_pale", seed=s + 5)
    # a split in the leather, the stuffing comes out
    p0 = V3((0.19, Y - 0.036, 0.64))
    l.add(
        [
            p0 + V3((-0.045, 0, 0.012)),
            p0 + V3((-0.01, -0.004, -0.007)),
            p0 + V3((0.05, 0, -0.015)),
            p0 + V3((0.012, -0.005, 0.010)),
        ],
        [(0, 1, 2, 3)],
        "fluff_paper",
    )
    l.add(
        [
            p0 + V3((-0.052, -0.0012, 0.015)),
            p0 + V3((-0.01, -0.0052, -0.011)),
            p0 + V3((-0.01, -0.0052, -0.007)),
            p0 + V3((-0.045, -0.0012, 0.012)),
        ],
        [(0, 1, 2, 3)],
        "leather_wine_dark",
    )

    def folds(p, nn, su, c):
        if su != 13 or p.x > 0.7:
            return None
        u, v = (p.x + W / 2 - M) / ((W - 2 * M) / 5), (p.z - 0.24) / ((H - M - 0.24) / 9)
        e = abs(math.sin(math.pi * (u + v) / 2)) * abs(math.sin(math.pi * (u - v) / 2))
        k = 0.22 + 0.95 * min(1, e * 2.4) ** 0.7
        return [x * k for x in c]

    aged(folds)
    hinges(l, W, t, (0.28, 1.08, 1.88), "brass", h=0.12)
    aged(
        lambda p, nn, su, c: (
            lerp(
                c,
                (0.20, 0.085, 0.06),
                max(
                    0,
                    min(
                        0.55,
                        0.75 * math.exp(-(((p.x - 0.36) / 0.20) ** 2) - ((p.z - 1.05) / 0.33) ** 2)
                        + 0.5 * max(0, nz(p.x * 3, p.z * 3) - 0.15),
                    ),
                ),
            )
            if su == 13 and p.y < 0
            else None
        )
    )
    part(l, "leaf", (-W / 2, 0, 0))
    # the lock: back on the wall face (y -0.10: half of a 0.2 m wall)
    k_ = G()
    cx, cz, wy = 0.95, 1.30, -0.10
    bw, bh = 0.135, 0.330
    k_.box((bw + 0.022, 0.006, bh + 0.022), (cx, wy - 0.003, cz), "steel_worn", b=0.002)
    k_.box((bw, 0.034, bh), (cx, wy - 0.022, cz), "pewter_steel", b=0.009)
    (
        [
            screw(k_, (cx + a * (bw / 2 + 0.0005), wy - 0.006, cz + b * (bh / 2 + 0.0005)), (0, -1, 0), 0.0045, "steel")
            for a in (-1, 1)
            for b in (-1, 1)
        ]
        if 0
        else None
    )
    fy = wy - 0.039
    s = hung(k_, cx, cz, fy - 0.0002, 0, bw, bh)
    s.type("PRESS FOUR", 0, 0.143, 0.0070, "ink", mono=False, align="C", bold=0.15, wob=0)
    s.frame(-bw / 2 + 0.010, -0.104, bw / 2 - 0.010, 0.136, 0.0009, "ink")
    k_.lathe([(0.030, -0.003), (0.034, 0)], (cx, fy, cz - 0.133), "steel_worn", 16, "Y", cap=(1, 0)) if 0 else None
    D = {}
    for i, d in enumerate("1234567890"):
        x = cx + (-0.029 if i % 2 == 0 else 0.029)
        z = cz + 0.108 - 0.046 * (i // 2)
        k_.lathe([(0.0195, -0.0035), (0.0215, 0)], (x, fy, z), "steel_worn", 16, "Y", cap=(1, 0))
        b = G()
        b.lathe(
            [(0, -0.0135), (0.0135, -0.0135), (0.0160, -0.0115), (0.0165, -0.002), (0.0165, 0)],
            (x, fy - 0.0030, z),
            "chrome_bright",
            16,
            "Y",
        )
        s = hung(b, x, z, fy - 0.01655, 0, 0.03, 0.03)
        s.l = 0.0001
        s.type(d, 0.0024, -0.0085, 0.0170, "ink", align="C", bold=0.15, wob=0, mono=False)
        (
            b.quad(
                (x - 0.011, fy - 0.0166, z - 0.004),
                (x + 0.002, fy - 0.0166, z - 0.012),
                (x + 0.003, fy - 0.0166, z - 0.0112),
                (x - 0.010, fy - 0.0166, z - 0.0032),
                "print_mid",
            )
            if i % 3 == 1
            else None
        )
        D[d] = (b, (x, fy, z))
    k_.lathe([(0.0125, -0.004), (0.014, 0)], (cx + 0.040, fy, cz - 0.133), "steel_worn", 12, "Y", cap=(1, 0))
    m = G()
    m.lathe(
        [(0, -0.013), (0.006, -0.0115), (0.0095, -0.006), (0.0095, -0.003)],
        (cx + 0.040, fy, cz - 0.133),
        "lamp_red_glow",
        10,
        "Y",
    )
    k_.box((0.050, 0.010, 0.016), (cx - 0.018, fy - 0.009, cz - 0.133), "steel", b=0.004)
    k_.lathe([(0.013, -0.006), (0.016, 0)], (cx - 0.018, fy, cz - 0.133), "steel_worn", 12, "Y", cap=(1, 0))
    boxchips(k_, (bw, 0.034, bh), (cx, wy - 0.022, cz), 5, 0.008, 0.009, 4, m="brass")
    [
        k_.quad(
            (cx + a, fy - 0.0004, cz + b),
            (cx + a + 0.018, fy - 0.0004, cz + b + 0.006),
            (cx + a + 0.018, fy - 0.0004, cz + b + 0.0072),
            (cx + a, fy - 0.0004, cz + b + 0.0012),
            "bare_steel",
        )
        for a, b in ((-0.055, -0.118), (0.035, -0.112), (0.02, 0.128))
    ]
    k_.pipe(
        [(cx, wy - 0.012, cz + bh / 2), (cx, wy - 0.012, cz + bh / 2 + 0.10), (cx, wy + 0.004, cz + bh / 2 + 0.13)],
        0.007,
        "steel_worn",
        7,
    )
    k_.lathe([(0.011, cz + bh / 2 - 0.002), (0.011, cz + bh / 2 + 0.014)], (cx, wy - 0.012, 0), "brass", 8, cap=(1, 1))
    lo = part(k_, "lock", (cx, wy, cz))
    [part(b, f"key_{d}", o, lo) for d, (b, o) in D.items()]
    part(m, "lamp", (cx + 0.040, fy, cz - 0.133), lo)
    marker("at_lock", (cx, fy - 0.02, cz), parent=lo)
    done(G(), "code_door", 16000, views=("front", "back"), shots=[shot("lock", (1.15, -0.80, 1.42), (0.95, -0.1, 1.30))])


# ---------------------------------------------------------------- keys
def _bigkey(k, M, L=0.11, wards=0, m="steel_worn"):
    """Mortice key along +y (bow at +y, tip at -y) through the origin, lying flat in xy."""
    g = G()
    y1 = L / 2
    g.pipe(
        [(0.0155 * math.sin(a) * 0.9, y1 - 0.0165 + 0.0165 * math.cos(a), 0) for a in [2 * math.pi * i / 14 for i in range(14)]],
        0.0036,
        m,
        6,
        closed=True,
    )
    g.lathe(
        [(0.0058, y1 - 0.0365), (0.0072, y1 - 0.0345), (0.0072, y1 - 0.0325), (0.0050, y1 - 0.030)],
        (0, 0, 0),
        m,
        9,
        "Y",
        cap=(1, 1),
    )
    g.lathe([(0.0036, -L / 2), (0.0042, -L / 2 + 0.002), (0.0042, y1 - 0.034)], (0, 0, 0), m, 9, "Y", cap=(1, 1))
    B = (
        [
            (0, 0.004),
            (0.0175, 0.004),
            (0.0175, 0.009),
            (0.0125, 0.009),
            (0.0125, 0.0125),
            (0.0175, 0.0125),
            (0.0175, 0.0180),
            (0.0145, 0.0180),
            (0.0145, 0.0225),
            (0, 0.0225),
        ]
        if wards == 0
        else (
            [
                (0, 0.004),
                (0.0175, 0.004),
                (0.0175, 0.0115),
                (0.0110, 0.0115),
                (0.0110, 0.0150),
                (0.0175, 0.0150),
                (0.0175, 0.0225),
                (0, 0.0225),
            ]
            if wards == 1
            else [
                (0, 0.004),
                (0.0150, 0.004),
                (0.0150, 0.0075),
                (0.0180, 0.0075),
                (0.0180, 0.0160),
                (0.0120, 0.0160),
                (0.0120, 0.0225),
                (0, 0.0225),
            ]
        )
    )
    n = len(B)
    P = [(x, -L / 2 + y) for x, y in B]
    g.add(
        [(x, y, -0.0018) for x, y in P] + [(x, y, 0.0018) for x, y in P],
        [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)],
        m,
    )
    put(k, g, M)


def _keytag(g, M, t, m="tin_steel", n=0):
    k = G()
    k.lathe([(0, -0.0007), (0.0125, -0.0007), (0.0125, 0.0007), (0, 0.0007)], (0, -0.0125, 0), m, 16)
    s = Sheet(k, (0, -0.0135, 0.0009), (1, 0, 0), (0, 1, 0), 0.02, 0.02)
    s.l = 0.0001
    s.type(t, 0, -0.0045, 0.0090, "ink", mono=False, align="C", bold=0.15, wob=0)
    s = Sheet(k, (0, -0.0135, -0.0009), (-1, 0, 0), (0, 1, 0), 0.02, 0.02)
    s.l = 0.0001
    s.type(t, 0, -0.0045, 0.0090, "ink", mono=False, align="C", bold=0.15, wob=0)
    put(g, k, M)


def cell_keys():
    """Three big keys on an iron ring, hanging from a wall hook on a small board."""
    g = new(0.15, low=0)
    g.box((0.115, 0.014, 0.085), (0, -0.007, 0.012), "oak_wood", b=0.003)
    card(g, 0, 0.037, -0.0142, 0.092, 0.018, "CELLS 1 2 3", None, "paper_old", "ink", seed=2)
    [screw(g, (a * 0.048, -0.014, 0.010), (0, -1, 0), 0.0036, "brass") for a in (-1, 1)]
    g.lathe([(0.011, -0.003), (0.012, 0)], (0, -0.014, 0.008), "brass", 10, "Y", cap=(1, 0))
    g.pipe(fillet([(0, -0.014, 0.008), (0, -0.046, 0.004), (0, -0.052, 0.020)], 0.012), 0.0034, "brass", 7)
    chips(g, (-0.0575, -0.014, 0.0545), (0.0575, -0.014, 0.0545), (0, -1, 0), (0, 0, 1), 4, 0.006, 0.002, "wood_pale", seed=1)
    R = 0.040
    cz = 0.0045 - R
    g.pipe(
        [
            (R * math.sin(a), -0.040 + 0.002 * math.sin(a * 2), cz + R * math.cos(a))
            for a in [2 * math.pi * i / 26 for i in range(26)]
        ],
        0.0026,
        "iron_steel",
        7,
        closed=True,
    )
    for i, (a, tw) in enumerate(((-0.62, 0.5), (0.03, -0.25), (0.55, 0.75))):  # hang from the ring; the bow goes round it
        px, pz = R * math.sin(math.pi + a * 0.75) * 1.0, cz + R * math.cos(math.pi + a * 0.75)
        M = (
            Matrix.Translation((px, -0.040, pz - 0.0))
            @ Matrix.Rotation(tw, 4, "Z")
            @ Matrix.Rotation(-a * 0.16, 4, "Y")
            @ Matrix.Rotation(math.pi / 2, 4, "X")
            @ Matrix.Translation((0, -0.055 + 0.0045, 0))
        )
        _bigkey(g, M, 0.11, i, ("steel_worn", "iron_steel", "tin_steel")[i])
    _keytag(
        g,
        Matrix.Translation((0.036, -0.0415, cz - 0.012)) @ Matrix.Rotation(0.35, 4, "Y") @ Matrix.Rotation(math.pi / 2, 4, "X"),
        "W",
        m="brass",
    )
    done(g, "cell_keys", 2200, wall=True, views=("face", "front"))


def cell_key():
    g = new(0.08, low=0)
    _bigkey(g, Matrix.Identity(4), 0.11, 1, "steel_worn")
    [blot(g, (x, y, 0.0037), (0, 0, 1), 0.0022, "rust_spot", 6, i) for i, (x, y) in enumerate(((0, 0.0), (0.0005, -0.02)))]
    done(g, "cell_key", 900, ground=False, views=("desk", "front"))


# ---------------------------------------------------------------- the files
SUBJ = dict(
    s3=(
        "3",
        "ABEL, RUTH",
        "61",
        "F",
        "2 NOVEMBER 1987",
        (0.80, 0.76, 0.72),
        (0.62, 0.61, 0.60),
        "bun",
        0.85,
        "Slept badly for thirty years.\nNow she does not wake.",
        "L.P.",
    ),
    s7=(
        "7",
        "MARSH, HELEN",
        "9",
        "F",
        "19 OCTOBER 1987",
        (0.82, 0.78, 0.74),
        (0.075, 0.068, 0.062),
        "bob",
        0.0,
        "Mother says: a deep sleeper.\nLamp stays on. She asked.",
        "L.P.",
    ),
    s12=(
        "12",
        "REEDISH, CARL",
        "45",
        "M",
        "14 NOVEMBER 1987",
        (0.72, 0.68, 0.64),
        (0.10, 0.095, 0.09),
        "crop",
        0.45,
        "Big man, very quiet.\nTreatment 1 to 6 done.",
        "L.P.",
    ),
)


def patient_file():
    """Brown card folder 24 x 32 with a tab, a passport photo under a clip and a typed form; three names, one is shown."""
    g = new(0.08, dust=0.14, low=0)
    W, H = 0.24, 0.32
    q = random.Random(3)
    g.box((W, H, 0.0016), (0, 0, 0.0008), "folder_card", b=0.0004)
    [
        pile(
            g,
            0.001,
            0.001,
            5,
            0.212,
            0.292,
            0,
            2,
            0.0011,
            0.0016,
            ("paper_white", "paper_old", "paper_yellow", "paper_white", "paper_blue"),
            0.018,
        )
    ]
    cu = lambda u, v: 0.0075 + 0.0022 * max(0, (u + W / 2) / W) + 0.012 * max(0, (u / W + 0.5) - 0.72) ** 2 * 3
    s = flat(g, 0, 0, 0.0, 0, W, H, cu, 3, 0.45)
    rows = []
    s.body("folder_card", 8, 8)
    # front cover has thickness at its edge; the tab stands out at the top
    g.strip(
        [
            [(W / 2, y, cu(W / 2, 0)) for y in (-H / 2, H / 2)][::-1],
            [(W / 2, y, cu(W / 2, 0) - 0.0010) for y in (-H / 2, H / 2)][::-1],
        ],
        "folder_in_card",
    )
    g.box((0.085, 0.016, 0.0012), (-0.065, H / 2 + 0.007, 0.0072), "folder_card", b=0.0003)
    g.pipe([(-W / 2 - 0.0002, -H / 2, 0.0042), (-W / 2 - 0.0002, H / 2, 0.0042)], 0.0040, "folder_card", 7)
    s.l = 0.0009
    s.type("ASHMOOR STATION   WARD 2", -0.108, 0.142, 0.0052, "ink", bold=0.13)
    s.rule(-0.108, 0.136, 0.108, 0.136, 0.0006, "ink")
    s.ring(0.062, -0.098, 0.033, 0.0026, "ink_coffee_thin", 0.3, 5.6, 24, 0.0009)
    stamp(s, "NOT WOKEN", 0.045, -0.062, 0.0115, 0.14, "ink_red")
    [s.rule(a, b, a + c, b + d, 0.0005, "print_mid") for a, b, c, d in ((-0.09, -0.02, 0.05, 0.006), (0.02, -0.13, 0.04, -0.008))]
    for k, (no, nm, age, sx, dt, skin, hc, st, ag, note, sig) in SUBJ.items():
        n = G()
        s = flat(n, 0, 0, 0.0, 0, W, H, cu, 3, 0.45)
        s.l = 0.0010
        # the tab
        t = flat(n, -0.065, H / 2 + 0.0075, 0.0079, 0, 0.078, 0.012, None, 2, 0.4)
        t.body("paper_white", 2, 1)
        t.type(f"{no}  {nm}", 0, -0.0030, 0.0062, "ink", mono=False, align="C", bold=0.16, wob=0.03)
        c = flat(n, 0.028, 0.067, 0.0099 + 0.0006, 0.0, 0.142, 0.112, lambda u, v: 0.0010 * (u + 0.07) / 0.07, 5, 0.3)
        c.body("paper_white", 3, 3)
        c.type("SUBJECT", -0.064, 0.036, 0.0062, "ink_soft")
        c.head(no, 0.034, -0.014, 0.038, "ink", 0.012)
        c.rule(-0.066, 0.023, 0.066, 0.023, 0.0005)
        y = 0.010
        for a, b in (("NAME", nm), ("AGE", f"{age}   {sx}"), ("FELL ASLEEP", dt)):
            c.type(a, -0.064, y + 0.0004, 0.0036, "ink_soft")
            c.type(b, -0.064, y - 0.0085, 0.0060, "ink", bold=0.14, mono=False)
            y -= 0.0182
        # photo, held by a paper clip at the edge of the cover
        w, h = 0.056, 0.072
        p = flat(n, -0.081, 0.082, 0.0100, 0.05, w, h, lambda u, v: 0.0008 + 0.003 * max(0, -v / h) ** 2 * 4, 7, 0.35)
        p.body("photo_paper", 3, 4)
        fw, fh = w - 0.007, h - 0.008
        L0 = p.l
        bg = lambda u, v: GREY(0.30 + 0.18 * gau(u, v, -0.004, 0.012, 0.022))
        grid(p, -fw / 2, -fh / 2, fw / 2, fh / 2, 6, 8, bg, L0 + 0.0002)
        R = 0.0128 if st != "bob" else 0.0125
        fy = 0.0075
        coat = {"bun": GREY(0.16), "bob": GREY(0.50), "crop": GREY(0.27)}[st]
        sh = fw / 2 - 0.0005 if st != "bob" else 0.0185
        O = [
            (-sh, -fh / 2),
            (sh, -fh / 2),
            (sh * 0.99, -0.0205),
            (0.0115, -0.0135),
            (0.0060, -0.0095),
            (-0.0060, -0.0095),
            (-0.0115, -0.0135),
            (-sh * 0.99, -0.0205),
        ]
        blob(
            p,
            O,
            lambda u, v: tuple(x * (1.05 - 0.35 * (u > 0) * u / 0.02 + 0.3 * nz(u * 400, v * 300)) for x in coat),
            (0, -0.020),
            3,
            L0 + 0.0004,
        )
        poly(
            p,
            [(-0.0062, -0.0105), (0.0062, -0.0105), (0.0056, 0.002), (-0.0056, 0.002)],
            tuple(x * 0.62 for x in skin),
            L0 + 0.0006,
        )
        poly(
            p,
            [(-0.0070, -0.0128), (0, -0.0215), (0.0070, -0.0128), (0.0052, -0.0095), (0, -0.0135), (-0.0052, -0.0095)],
            GREY(0.70) if st != "crop" else GREY(0.42),
            L0 + 0.0007,
        )
        p.l = L0 + 0.0008
        face(
            p, 0, fy, R, skin, hc, st, ag, 0.0 if st != "bob" else 0.35, cols=False, glasses=st == "bun", eyes=(0.05, 0.05, 0.05)
        )
        p.l = L0 + 0.0026
        p.type(f"ASH 87/{int(no):02d}", 0, -fh / 2 + 0.0012, 0.0030, "print_white", align="C")
        clip(p, -0.0185, h / 2 - 0.005, sc=1.0)
        s.hand(note, -0.100, -0.012, 0.0082, "ink_blue", gap=1.75, bold=0.10)
        s.hand(sig, -0.100 + 0.0, -0.046, 0.0095, "ink_blue", bold=0.09)
        part(n, f"name_{no}")
    (
        show_only("name_3", "name_12")
        if not os.environ.get("NAME")
        else show_only(*[f"name_{k}" for k in ("3", "7", "12") if k != os.environ["NAME"]])
    )
    done(
        g,
        "patient_file",
        9500,
        ground=True,
        views=("desk",),
        shots=[shot("close", (0, -0.10, 0.42), (0, 0.0, 0.0)), shot("photo", (-0.06, 0.03, 0.20), (-0.045, 0.075, 0))],
    )


def nurse_book():
    """Bound ward book, open, in the hand of Nurse Penn. It tells where the numbers of the lock come from, not the numbers."""
    g = new(0.08, dust=0.12, low=0)
    W, H = 0.205, 0.285
    a, b = openbook(g, W, H, "leather_black", 0.015, 2)
    for s, d in ((a, "MON 16 NOV"), (b, "WED 18 NOV")):
        s.type("WARD BOOK" if s is a else "NIGHT", -0.088, 0.1245, 0.0058, "ink_soft", bold=0.13)
        s.type(d + " 1987", 0.088, 0.1245, 0.0050, "ink_soft", align="R")
        s.rule(-0.092, 0.119, 0.092, 0.119, 0.0006, "ink_soft")
        [s.rule(-0.092, 0.119 - 0.0135 * k, 0.092, 0.119 - 0.0135 * k, 0.00025, "ink_line") for k in range(1, 18)]
        s.rule(-0.070 if s is b else -0.072, 0.119, -0.070 if s is b else -0.072, -0.125, 0.0003, "ink_red")
    ln = lambda s, k, t, m="ink_blue", tm=None, sz=0.0078: (
        s.hand(t, -0.066, 0.1078 - 0.0135 * k, sz, m, bold=0.105, wob=0.6),
        s.hand(tm, -0.0915, 0.1078 - 0.0135 * k, 0.0056, m, bold=0.12, wob=0.5) if tm else None,
    )
    for k, (tm, t) in enumerate(
        (
            ("21:00", "All twelve in bed."),
            ("22:10", "Mrs Abel will not eat."),
            (None, "She does not wake for it."),
            ("23:30", "Day room: TV was on."),
            (None, "Nobody had been there."),
            ("01:15", "Three of them now"),
            (None, "who do not wake at all."),
            ("02:40", "Doctor came down, alone,"),
            (None, "to his private room."),
        )
    ):
        ln(a, k, t, tm=tm)
    ln(a, 10, "He has a new lock with", tm="03:00")
    ln(a, 11, "buttons, and he told me how")
    ln(a, 12, "he keeps the number in his")
    ln(a, 13, "head. I wish he had not.")
    a.hand("L. Penn", 0.030, -0.105, 0.0098, "ink_blue", bold=0.09)
    for k, t in enumerate(
        (
            "It is the three who did",
            "not wake. He takes their",
            "subject numbers and puts",
            "them one after the other,",
            "as they fell asleep.",
            "The first one first.",
        )
    ):
        ln(b, k, t, sz=0.0084)
    b.ink(
        [(-0.066, 0.119 - 0.0135 * 5 + 0.0004), (-0.02, 0.119 - 0.0135 * 5 - 0.0006), (0.030, 0.119 - 0.0135 * 5 + 0.0004)],
        0.0008,
        "ink_red",
    )
    b.ink([(-0.066, 0.0345), (-0.02, 0.0338), (0.028, 0.0346)], 0.0008, "ink_red")
    for k, t in enumerate(('"So I never forget them,"', "he said. As if anyone could.")):
        ln(b, 7 + k, t)
    ln(b, 10, "Their files are gone from", tm="04:20")
    ln(b, 11, "Records. I put one where")
    ln(b, 12, "nobody looks: in a bed.")
    ln(b, 14, "I hear my name in the hall.", m="ink_red")
    ln(b, 15, "It is my own voice.", m="ink_red")
    b.ring(0.050, -0.095, 0.028, 0.0024, "ink_coffee_thin", 1.2, 6.6, 22, 0.0004)
    inkbits(b, 4, 3)
    pn = G()
    pn.lathe(
        [(0.0012, -0.070), (0.0042, -0.060), (0.0048, -0.040), (0.0048, 0.055), (0.0040, 0.066), (0, 0.068)],
        (0, 0, 0),
        "bakelite_ink",
        9,
        "Y",
        cap=(1, 0),
    )
    pn.lathe([(0.0051, -0.004), (0.0051, 0.000)], (0, 0, 0), "gold_brass", 9, "Y")
    pn.box((0.0022, 0.040, 0.0012), (0, 0.036, 0.0054), "gold_brass")
    put(g, pn, turned((0.108, -0.121, 0.0222), 1.50))
    done(
        g,
        "nurse_book",
        11000,
        views=("desk",),
        shots=[shot("left", (-0.10, -0.06, 0.33), (-0.10, 0, 0.01)), shot("right", (0.10, -0.06, 0.33), (0.10, 0, 0.01))],
    )


# ---------------------------------------------------------------- light
def candle():
    """Tin chamber stick: dish with a finger ring, socket, a half burnt candle, wax in the dish."""
    g = new(0.12, low=0)
    g.lathe(
        [
            (0.050, 0),
            (0.054, 0.0015),
            (0.071, 0.012),
            (0.0735, 0.0125),
            (0.0735, 0.0145),
            (0.070, 0.0145),
            (0.053, 0.004),
            (0.018, 0.004),
            (0.0165, 0.010),
            (0.0165, 0.036),
            (0.0185, 0.037),
            (0.0185, 0.039),
            (0.0145, 0.039),
        ],
        (0, 0, 0),
        "tin_steel",
        22,
        cap=(1, 0),
    )
    g.pipe(
        [
            (0.071 + 0.017 + 0.019 * math.cos(a), 0, 0.018 + 0.019 * math.sin(a))
            for a in [2 * math.pi * i / 14 for i in range(14)]
        ],
        0.0026,
        "tin_steel",
        6,
        closed=True,
    )
    g.box((0.026, 0.016, 0.002), (0.074, 0, 0.0375), "tin_steel", b=0.0006)
    [
        g.lathe([(0.0025, 0), (0.002, 0.0015)], (0.055 + 0.007 * i, 0.0, 0.0055 + 0.004 * i), "steel", 6, cap=(0, 1))
        for i in (0, 1)
    ]
    taper(g, 0, 0, 0.012, 0.0128, 0.095, 3, runs=4)
    q = random.Random(2)
    [
        g.lathe([(r, 0.0), (r * 0.8, 0.0025), (0, 0.0035)], (x, y, 0.0042), "candle_ink", 9)
        for x, y, r in ((-0.022, -0.012, 0.013), (-0.030, 0.006, 0.009), (0.006, -0.028, 0.011))
    ]
    [g.lathe([(0.0012, 0), (0.0012, 0.036)], (0, 0, 0), "pine_wood", 4, cap=(1, 1)) for _ in ()]
    mt = G()
    mt.box((0.042, 0.0022, 0.0022), (0, 0, 0), "pine_wood")
    mt.lathe([(0, 0.018), (0.0018, 0.020), (0.0018, 0.024), (0, 0.026)], (0, 0, 0), "wick_ink", 6, "X")
    put(g, mt, turned((-0.012, 0.036, 0.0068), 0.5))
    f = G()
    flame(f, 0.002, 0, 0.108)
    part(f, "flame", (0.002, 0, 0.110))
    marker("at_light", (0.002, 0, 0.145))
    aged(
        lambda p, nn, su, c: (
            lerp(c, (0.10, 0.060, 0.035), max(0, min(0.6, nz(p.x * 30, p.y * 30, p.z * 20) * 1.4))) if su == 10 else None
        )
    )
    done(g, "candle", 1600, views=("front", "desk"))


def candle_stand():
    """Votive stand of a chapel: three rising rows of cups in wrought iron, a drip tray, a coin box."""
    g = new(0.25)
    W = 0.86
    m = "iron_steel"
    f = G()
    q = random.Random(8)
    for s in (-1, 1):
        x = s * W / 2
        g.pipe(fillet([(x, -0.22, 0.0), (x, -0.16, 0.06), (x, 0, 0.10), (x, 0.16, 0.06), (x, 0.22, 0)], 0.08), 0.011, m, 7)
        g.pipe([(x, 0, 0.09), (x, 0, 1.12)], 0.012, m, 8)
        g.lathe([(0.016, 1.11), (0.020, 1.13), (0.012, 1.15), (0.018, 1.17), (0, 1.195)], (x, 0, 0), m, 9)
        g.pipe([(x, -0.17, 0.80), (x, 0.02, 0.84), (x, 0.18, 1.06)], 0.009, m, 6)
        [g.lathe([(0.017, z - 0.008), (0.019, z), (0.017, z + 0.008)], (x, 0, 0), m, 9) for z in (0.30, 0.62)]
        k = [
            (x, 0.0 + 0.055 * t * math.cos(t * 3.2), 0.46 + 0.055 * t * math.sin(t * 3.2)) for t in [i / 12 for i in range(3, 15)]
        ]
        g.pipe(k, 0.0045, m, 5)
    g.pipe([(-W / 2, 0, 0.30), (W / 2, 0, 0.30)], 0.009, m, 7)
    g.pipe([(-W / 2, 0, 0.62), (W / 2, 0, 0.62)], 0.009, m, 7)
    H = []
    for r, (y, z, n) in enumerate(((-0.13, 0.80, 4), (0.01, 0.90, 4), (0.15, 1.02, 4))):
        g.box((W, 0.115, 0.004), (0, y, z), m, b=0.001)
        [g.box((W, 0.005, 0.022), (0, y + e * 0.057, z + 0.009), m, b=0.001) for e in (-1, 1)]
        g.pipe([(-W / 2, y, z - 0.012), (W / 2, y, z - 0.012)], 0.0065, m, 6)
        for i in range(n):
            x = -0.315 + 0.21 * i + 0.0 * r
            h = (0.13, 0.085, 0.055, 0.150, 0.10, 0.075, 0.14, 0.045, 0.120, 0.065, 0.105, 0.090)[r * 4 + i]
            g.lathe(
                [
                    (0.030, 0.002),
                    (0.026, 0.006),
                    (0.013, 0.010),
                    (0.013, 0.030),
                    (0.0215, 0.036),
                    (0.0225, 0.040),
                    (0.0145, 0.040),
                ],
                (x, y, z),
                "brass",
                11,
                cap=(1, 0),
            )
            taper(g, x, y, z + 0.012, 0.0115, h, r * 4 + i, runs=3)
            flame(f, x + 0.002, y, z + 0.012 + h - 0.001, 0.9 + 0.25 * q.random())
            H.append((x, y, z + h))
            for _ in range(2):
                r_ = q.uniform(0.006, 0.014)
                g.lathe(
                    [(r_, 0), (r_ * 0.7, 0.0022), (0, 0.003)],
                    (x + q.uniform(-0.05, 0.05), y + q.uniform(-0.03, 0.03), z + 0.002),
                    "candle_ink",
                    7,
                )
        [
            g.pipe([(x, y - 0.0585, z + 0.017), (x + 0.001, y - 0.060, z - L)], 0.0032, "candle_ink", 5, r2=0.0045)
            for x, L in ((q.uniform(-0.35, 0.35), q.uniform(0.02, 0.06)) for _ in range(3))
        ]
    g.box((0.17, 0.10, 0.136), (0.22, -0.02, 0.697), "iron_steel", b=0.004)
    g.box((0.055, 0.004, 0.006), (0.22, -0.071, 0.745), "black_crackle")
    card(g, 0.22, 0.695, -0.0705, 0.13, 0.036, "ONE LIGHT\nONE NAME", None, "paper_old", seed=3)
    g.box((0.03, 0.018, 0.034), (0.29, -0.076, 0.66), "brass", b=0.004)
    g.pipe(
        [(0.281, -0.076, 0.675), (0.281, -0.076, 0.695), (0.299, -0.076, 0.695), (0.299, -0.076, 0.675)], 0.0028, "steel_worn", 5
    )
    part(f, "flame", (0, 0, 0.9))
    marker("at_light", (0, -0.02, 1.12))
    col("col_a", (W + 0.03, 0.42, 1.1), (0, 0, 0.55))
    done(g, "candle_stand", 9000, views=("front", "face"), shots=[shot("close", (0.25, -0.75, 1.25), (0.1, 0, 0.98))])


# ---------------------------------------------------------------- the wall that is not there
def ward_wall_false():
    """A doorway closed with bricks in a hurry: thick mortar pressed out of the joints, some plaster, half a coat of ward paint."""
    g = new(0.25, dust=0.1, low=0.10)
    W, H, T = 1.5, 2.3, 0.25
    q = random.Random(11)
    bl, bh, jt = 0.235, 0.082, 0.014
    n = round((H) / (bh))
    bh = H / n
    front = []
    PL = [(-0.62, 1.86, 0.34, 0.40), (0.55, 0.55, 0.42, 0.62), (0.30, 1.98, 0.55, 0.22), (-0.55, 0.30, 0.30, 0.30)]
    inpl = lambda x, z: any(((x - a) / w) ** 2 + ((z - b) / h) ** 2 < 1 + 0.55 * nz(x * 5, z * 5) for a, b, w, h in PL)
    g.box((W, T - 0.05, H), (0, 0, H / 2), "mortar_grey", cut=0.5)
    for s in (-1, 1):
        for j in range(n):
            x = -W / 2 - (bl / 2 if j % 2 else 0)
            z = (j + 0.5) * bh
            while x < W / 2 - 0.01:
                a, b = max(-W / 2, x + jt / 2), min(W / 2, x + bl - jt / 2)
                x += bl
                if b - a < 0.03:
                    continue
                m = ("brick_a", "brick_b", "brick_c", "brick_a")[q.randrange(4)]
                d = q.uniform(0.012, 0.024)
                cx = (a + b) / 2
                wi = b - a
                y = s * (T / 2 - 0.025)
                r = q.uniform(-0.012, 0.012)
                if s > 0:
                    if q.random() < 0.94:
                        g.quad(
                            (b, y + 0.010, z - bh / 2 + jt / 2),
                            (a, y + 0.010, z - bh / 2 + jt / 2),
                            (a, y + 0.010, z + bh / 2 - jt / 2),
                            (b, y + 0.010, z + bh / 2 - jt / 2),
                            m,
                        )
                    continue
                h = bh - jt
                yf = y - d
                yo = [yf + q.uniform(-0.003, 0.003) for _ in range(4)]
                O = [(a, z - h / 2), (b, z - h / 2), (b, z + h / 2), (a, z + h / 2)]
                e_ = 0.006
                I = [
                    (a + e_ * q.uniform(0.6, 1.6), z - h / 2 + e_),
                    (b - e_ * q.uniform(0.6, 1.6), z - h / 2 + e_),
                    (b - e_ * q.uniform(0.6, 1.6), z + h / 2 - e_),
                    (a + e_ * q.uniform(0.6, 1.6), z + h / 2 - e_),
                ]
                g.add(
                    [(u, yf + 0.012, v) for u, v in O] + [(u, yy, v + r * (u - cx)) for (u, v), yy in zip(I, yo)],
                    [(4, 5, 6, 7)] + [(k, (k + 1) % 4, (k + 1) % 4 + 4, k + 4) for k in range(4)],
                    m,
                )
                if q.random() < 0.22:
                    xx = q.uniform(a, b)
                    g.lathe(
                        [(0, -0.017), (0.012, -0.015), (0.022 * q.uniform(0.6, 1.3), -0.004), (0.026, 0)],
                        (xx, y, z - bh / 2),
                        "mortar_grey",
                        6,
                        "Y",
                    )
    # plaster that was begun and never finished, painted below like the ward
    st = 0.05
    nx, nz_ = int(W / st), int(H / st)
    hgt = lambda x, z: -T / 2 - 0.004 - 0.004 * nz(x * 4, z * 4)
    V = {}
    F = []
    F2 = []
    L = []

    def vid(i, j):
        if (i, j) not in V:
            x, z = -W / 2 + i * st, j * st
            jx, jz = q.uniform(-0.021, 0.021), q.uniform(-0.021, 0.021)
            V[i, j] = len(L)
            L.append((max(-W / 2, min(W / 2, x + jx)), hgt(x, z), max(0, min(H, z + jz))))
        return V[i, j]

    for i in range(nx):
        for j in range(nz_):
            if inpl(-W / 2 + (i + 0.5) * st, (j + 0.5) * st):
                (F2 if (j + 0.5) * st < 1.4 else F).append((vid(i, j), vid(i + 1, j), vid(i + 1, j + 1), vid(i, j + 1)))
    for FF, m in ((F, "white_paint"), (F2, "ward_paint")):
        used = sorted({k for f in FF for k in f})
        ix = {k: i for i, k in enumerate(used)}
        g.add([L[k] for k in used], [tuple(ix[k] for k in f) for f in FF], m)
    E = {}
    [E.__setitem__((f[k], f[(k + 1) % 4]), 1) for f in F + F2 for k in range(4)]
    [
        g.add(
            [L[a], L[b], (L[b][0], -T / 2 + 0.022, L[b][2]), (L[a][0], -T / 2 + 0.022, L[a][2])],
            [(3, 2, 1, 0)],
            "plaster_concrete",
        )
        for a, b in E
        if (b, a) not in E
    ]
    [
        g.box(
            (0.10 * q.uniform(0.5, 1.3), 0.05, 0.03),
            (q.uniform(-0.6, 0.6), -T / 2 - 0.02, 0.015),
            "mortar_grey",
            rot=(q.uniform(-0.3, 0.3), 0, q.uniform(-1, 1)),
            b=0.006,
        )
        for _ in range(5)
    ]
    col("col_wall", (W, T, H), (0, 0, H / 2))
    done(g, "ward_wall_false", 14000, views=("front", "back"))


# ---------------------------------------------------------------- beds
def _chart(g, y, z, seed=2, no="", nm="", tilt=0.10):
    """Metal chart holder hooked over the foot rail, with a clipboard sheet."""
    k = G()
    k.box((0.20, 0.0035, 0.265), (0, -0.002, -0.13), "tin_steel", b=0.001)
    k.box((0.09, 0.010, 0.022), (0, -0.007, -0.018), "steel_worn", b=0.003)
    [
        k.pipe(
            fillet([(a * 0.06, 0, -0.02), (a * 0.06, 0.002, 0.012), (a * 0.06, 0.026, 0.012), (a * 0.06, 0.028, -0.012)], 0.008),
            0.003,
            "steel_worn",
            5,
        )
        for a in (-1, 1)
    ]
    s = hung(k, 0, -0.142, -0.0045, 0, 0.185, 0.235, corner(0.185, 0.235, 1, -1, 0.06, 0.014), seed, 0.45)
    s.body("paper_white")
    s.type("TEMPERATURE", -0.082, 0.098, 0.0062, "ink", bold=0.15)
    s.type("BED " + no, 0.082, 0.098, 0.0062, "ink", align="R", bold=0.15)
    s.rule(-0.084, 0.090, 0.084, 0.090, 0.0006, "ink")
    s.hand(nm, -0.080, 0.076, 0.0095, "ink_blue")
    [s.rule(-0.075, 0.058 - 0.018 * i, 0.080, 0.058 - 0.018 * i, 0.0003, "ink_line") for i in range(7)]
    [s.rule(-0.075 + 0.0155 * i, -0.05, -0.075 + 0.0155 * i, 0.058, 0.0003, "ink_line") for i in range(11)]
    q = random.Random(seed)
    s.ink(
        [
            (-0.075 + 0.0155 * i, 0.010 + 0.012 * math.sin(i * 1.7 + seed) + (-0.05 if i > 8 else 0) + q.uniform(-0.005, 0.005))
            for i in range(11)
        ],
        0.0011,
        "ink_red",
    )
    s.hand("sleeps.", -0.078, -0.068, 0.0085, "ink_blue")
    s.hand("sleeps.", -0.030, -0.082, 0.0085, "ink_blue")
    s.hand("still sleeps.", 0.002, -0.098, 0.0085, "ink_blue")
    put(g, k, Matrix.Translation((0, y, z)) @ Matrix.Rotation(-tilt, 4, "X"))


def ward_bed():
    """Dormitory bed: iron tube, striped ticking worn hollow, folded blanket, canvas straps with buckles (one hangs open), chart at the foot."""
    g = new(0.5)
    L, W = 2.0, 0.95
    hw, y0, y1 = iron_bed(g, L, W, 1.08, 0.86)
    top = lambda x, y: 0.575 + 0.008 * nz(x * 8, y * 7) - 0.040 * math.exp(-((x / 0.22) ** 2)) * (1 if y > -0.6 else 0.5)
    T = mattress(g, hw, y0, y1, 0.43, top)
    stain(0.02, 0.10, 0.18, 0.32)
    stain(-0.15, -0.55, 0.10, 0.12, 0.7)
    pillow(g, 0.02, 0.70, 0.56, 0.36, top(0, 0.7) + 0.006, 0.105)
    strapset(g, hw, 0.22, top)
    strapset(g, hw, -0.35, top, True, side=-1)
    q = random.Random(4)
    for i in range(3):
        z = top(0.3, -0.7) - 0.012 + 0.028 * i
        g.box(
            (0.70 - 0.02 * i, 0.36, 0.027),
            (0.0 + 0.006 * i, -0.72, z + 0.022),
            "blanket_grey_wool" if i != 1 else "blanket_wool",
            b=0.011,
            rot=(0, 0, 0.02 * (i - 1)),
            cut=0.2,
        )
    g.box((0.60, 0.05, 0.003), (0.012, -0.66, top(0.3, -0.7) + 0.0905), "canvas_dark_fabric")
    s = flat(g, 0.01, -0.80, top(0.3, -0.7) + 0.0912, 0.02, 0.30, 0.05)
    s.type("ASHMOOR WARD 2", 0, -0.008, 0.017, "ink", mono=False, align="C", bold=0.13)
    _chart(g, -L / 2 + 0.0, 0.86, 3, "4", "W. Crane")
    marker("at_chart", (0, -L / 2 - 0.03, 0.72))
    col("col_bed", (W, L, 0.62), (0, 0, 0.31))
    col("col_head", (W, 0.06, 1.08), (0, L / 2 - 0.02, 0.54))
    col("col_foot", (W, 0.06, 0.86), (0, -L / 2 + 0.02, 0.43))
    done(
        g,
        "ward_bed",
        14000,
        views=("front",),
        shots=[shot("foot", (0.7, -2.0, 1.4), (0, -0.6, 0.6)), shot("side", (-1.9, -0.6, 1.5), (0, 0.1, 0.5))],
    )


def ward_bed_shape():
    """The same bed; on it a person under a white sheet that hangs down on both sides. The sheet is its own node; under it the bed is empty and still pressed in."""
    g = new(0.5)
    L, W = 2.0, 0.95
    hw, y0, y1 = iron_bed(g, L, W, 1.08, 0.86, seed=9)
    top = lambda x, y: 0.575 + 0.006 * nz(x * 8, y * 7) - 0.050 * math.exp(-((x / 0.20) ** 2) - ((y - 0.05) / 0.75) ** 2)
    mattress(g, hw, y0, y1, 0.43, top)
    stain(0, 0.10, 0.20, 0.62, 1.1, (0.50, 0.42, 0.32))
    pillow(g, 0, 0.70, 0.56, 0.34, top(0, 0.7) + 0.006, 0.095, dent=0.055)
    strapset(g, hw, -0.35, lambda x, y: top(x, y), True, side=1)
    _chart(g, -L / 2, 0.86, 6, "9", "")
    s = G()

    def body(x, y):  # somebody on the back: head, chest with folded hands, hips, knees, feet
        E = lambda a, b, c, d, h, p=2.0: h * max(0, 1 - (abs((x - a) / c) ** p + abs((y - b) / d) ** p)) ** 0.5
        return max(
            E(0, 0.70, 0.105, 0.135, 0.250),
            E(0, 0.70, 0.31, 0.21, 0.125, 4.0),
            E(0, 0.36, 0.24, 0.27, 0.195, 2.6),
            E(0, 0.22, 0.13, 0.10, 0.235),
            E(0, 0, 0.20, 0.30, 0.165, 2.4),
            E(-0.095, -0.36, 0.085, 0.46, 0.150),
            E(0.095, -0.36, 0.085, 0.46, 0.155),
            E(-0.085, -0.42, 0.06, 0.10, 0.185),
            E(0.09, -0.82, 0.055, 0.055, 0.215),
            E(-0.085, -0.82, 0.055, 0.055, 0.205),
            E(-0.27, 0.18, 0.055, 0.34, 0.10),
            E(0.27, 0.18, 0.055, 0.34, 0.10),
        )

    nx, ny = 30, 46
    X = [-hw * 1.0 + 2 * hw * i / nx for i in range(nx + 1)]
    Y = [-0.945 + 1.87 * j / ny for j in range(ny + 1)]
    Z = [[body(x, y) for x in X] for y in Y]
    for _ in range(9):  # cloth is pulled tight over the high places
        N = [r[:] for r in Z]
        for j in range(ny + 1):
            for i in range(nx + 1):
                a = [Z[jj][ii] for jj, ii in ((j - 1, i), (j + 1, i), (j, i - 1), (j, i + 1)) if 0 <= jj <= ny and 0 <= ii <= nx]
                N[j][i] = max(body(X[i], Y[j]), 0.96 * sum(a) / len(a))
        Z = N
    fd = (
        lambda x, y, z: 0.006 * math.sin(x * 26 + y * 7 + 3 * nz(x * 3, y * 3)) * (1 - min(1, z / 0.17))
        + 0.007 * nz(x * 12, y * 10, 2)
        + 0.004 * math.sin(y * 34 + x * 9) * (0.03 < z < 0.16)
    )
    rows = []
    for j, y in enumerate(Y):
        r = []
        hem = 0.33 + 0.02 * math.sin(y * 7) + 0.03 * nz(y * 4, 2)
        w = lambda k, sd: 0.016 * k * math.sin(y * 20 + sd) + 0.008 * k * math.sin(y * 43 + sd)
        for k, (o, z) in enumerate(((0.058, hem), (0.056, 0.42), (0.046, 0.52))):
            r.append((-hw - o - w(1 - 0.35 * k, 1) - 0.004, y, z))
        for i, x in enumerate(X):
            e = max(0, 1 - (hw - abs(x)) / 0.03)
            r.append((x * (1.012 + 0.05 * (i in (0, nx))), y, top(x, y) + 0.010 + Z[j][i] + fd(x, y, Z[j][i]) - 0.020 * e))
        for k, (o, z) in enumerate(((0.046, 0.52), (0.056, 0.42), (0.058, hem + 0.02))):
            r.append((hw + o + w(0.3 + 0.35 * k, 4) + 0.004, y, z))
        rows.append(r)
    foot = [
        [
            (x, y - 0.030 - 0.010 * k, max(0.30, (z if abs(x) < hw + 0.005 else z) - (0.10 * k if abs(x) < hw + 0.005 else 0)))
            for x, y, z in rows[0]
        ]
        for k in (2, 1)
    ]
    s.strip(foot + rows, "linen_white_fabric", True)
    hem = [(x, y + 0.004, z + 0.003) for x, y, z in rows[-1]]
    s.pipe(hem, 0.0045, "linen_white_fabric", 4)
    part(s, "sheet", (0, 0, 0.6))
    aged(
        lambda p, n, su, c: (
            lerp(
                c,
                (c[0] * 0.72, c[1] * 0.60, c[2] * 0.44),
                max(
                    0,
                    min(
                        0.55,
                        1.2 * (nz(p.x * 3 + 4, p.y * 3) - 0.05)
                        + 0.8 * math.exp(-((p.x / 0.09) ** 2) - ((p.y - 0.70) / 0.10) ** 2),
                    ),
                ),
            )
            if su == 11 and p.z > 0.6
            else None
        )
    )
    marker("at_chart", (0, -L / 2 - 0.03, 0.72))
    marker("at_sheet", (0, 0.25, 0.80))
    col("col_bed", (W, L, 0.75), (0, 0, 0.375))
    col("col_head", (W, 0.06, 1.08), (0, L / 2 - 0.02, 0.54))
    done(
        g,
        "ward_bed_shape",
        16000,
        views=("front",),
        shots=[shot("side", (-1.7, -0.9, 1.35), (0, 0.1, 0.6)), shot("head", (0.75, -0.35, 1.45), (0, 0.45, 0.7))],
    )


# ---------------------------------------------------------------- Carl's bed on wheels and his pump
def gurney():
    """Wheeled stretcher: thin black pad at 0.72, folding legs, drop-down side rails, straps, oxygen bottle below. Head at +y."""
    g = new(0.45)
    L, W, Z = 2.05, 0.66, 0.72
    m = "steel_worn"
    g.pipe(
        fillet(
            [
                (-W / 2, -L / 2 + 0.02, Z - 0.075),
                (W / 2, -L / 2 + 0.02, Z - 0.075),
                (W / 2, L / 2 - 0.02, Z - 0.075),
                (-W / 2, L / 2 - 0.02, Z - 0.075),
            ],
            0.07,
            5,
            True,
        ),
        0.017,
        m,
        8,
        closed=True,
    )
    [g.pipe([(-W / 2, y, Z - 0.077), (W / 2, y, Z - 0.077)], 0.010, m, 6) for y in (-0.62, -0.2, 0.2, 0.62)]
    g.box((W - 0.05, L - 0.07, 0.004), (0, 0, Z - 0.060), "enamel", cut=0.6)
    hw = W / 2 - 0.02
    pad = lambda x, y: Z - 0.0 - 0.0035 * max(0, 1 - abs(x) / 0.2) + 0.0015 * nz(x * 8, y * 8) - 0.0
    g.box((2 * hw, L - 0.06, 0.055), (0, 0, Z - 0.0290), "vinyl_black_leather", b=0.012, cut=0.3, skip="")
    g.pipe(
        fillet(
            [
                (-hw - 0.002, -L / 2 + 0.03, Z - 0.012),
                (hw + 0.002, -L / 2 + 0.03, Z - 0.012),
                (hw + 0.002, L / 2 - 0.03, Z - 0.012),
                (-hw - 0.002, L / 2 - 0.03, Z - 0.012),
            ],
            0.03,
            3,
            True,
        ),
        0.004,
        "leather_black",
        5,
        closed=True,
    )
    [g.box((2 * hw - 0.03, 0.004, 0.003), (0, y, Z - 0.0005), "black_crackle") for y in (-0.34, 0.34)]
    for s in (-1, 1):
        y = s * 0.70
        g.pipe([(-W / 2 + 0.03, y, Z - 0.08), (-W / 2 + 0.03, y * 1.02, 0.16)], 0.014, m, 8)
        g.pipe([(W / 2 - 0.03, y, Z - 0.08), (W / 2 - 0.03, y * 1.02, 0.16)], 0.014, m, 8)
        g.pipe([(-W / 2 + 0.03, y * 1.02, 0.19), (W / 2 - 0.03, y * 1.02, 0.19)], 0.012, m, 7)
        [castor(g, x * (W / 2 - 0.03), y * 1.02, 0.165, 0.065, (0.4 * x + s), w=0.028) for x in (-1, 1)]
    [g.pipe([(x * (W / 2 - 0.03), -0.70, 0.19), (x * (W / 2 - 0.03), 0.70, 0.19)], 0.010, m, 7) for x in (-1, 1)]
    [g.pipe([(x * (W / 2 - 0.03), -0.68, 0.24), (x * (W / 2 - 0.03), 0.40, Z - 0.10)], 0.008, m, 6) for x in (-1, 1)]
    [g.pipe([(-W / 2 + 0.03, y, 0.19), (W / 2 - 0.03, y, 0.19)], 0.008, m, 6) for y in (-0.35, 0.05, 0.42)]
    for x in (-1, 1):  # rails, folded down so that he can sit up
        X = x * (W / 2 + 0.035)
        g.pipe(
            fillet([(X, -0.45, Z - 0.10), (X, -0.45, Z - 0.33), (X, 0.45, Z - 0.33), (X, 0.45, Z - 0.10)], 0.05),
            0.009,
            "chrome_bright",
            7,
        )
        g.pipe([(X, -0.45, Z - 0.12), (X, 0.45, Z - 0.12)], 0.008, "chrome_bright", 6)
        [g.pipe([(X, y, Z - 0.12), (X, y, Z - 0.33)], 0.006, "chrome_bright", 6) for y in (-0.15, 0.15)]
        [g.box((0.030, 0.030, 0.040), (x * (W / 2 + 0.018), y, Z - 0.090), "steel_dark", b=0.004) for y in (-0.45, 0.45)]
    g.pipe(
        fillet(
            [
                (-W / 2 + 0.05, -L / 2 + 0.02, Z - 0.075),
                (-W / 2 + 0.05, -L / 2 - 0.045, Z - 0.060),
                (W / 2 - 0.05, -L / 2 - 0.045, Z - 0.060),
                (W / 2 - 0.05, -L / 2 + 0.02, Z - 0.075),
            ],
            0.05,
        ),
        0.012,
        "chrome_bright",
        7,
    )
    g.lathe([(0.017, -0.16), (0.017, 0.16)], (0, -L / 2 - 0.045, Z - 0.060), "rubber", 9, "X", cap=(1, 1))
    # straps hang open at both sides
    for y, sd in ((0.42, 1), (-0.20, 2), (-0.66, 3)):
        for x in (-1, 1):
            X = x * (W / 2 + 0.012)
            L_ = 0.26 + 0.05 * ((sd + x) % 3)
            band(
                g,
                [
                    (x * (W / 2 - 0.06), y, Z - 0.062),
                    (X, y, Z - 0.055),
                    (X + x * 0.010, y + 0.004, Z - 0.10),
                    (X + x * 0.008, y + 0.010, Z - 0.10 - L_ * 0.5),
                    (X + x * 0.014, y + 0.004, Z - 0.10 - L_),
                ],
                (0, 0.045 * -x, 0),
                0.004,
                "strap_leather",
                True,
            )
            (buckle(g, (X + x * 0.014, y + 0.004, Z - 0.11 - L_), (0, 0, -1), (0, 1, 0), 0.05, 0.034) if x > 0 else None)
    g.lathe(
        [(0.012, -0.32), (0.052, -0.29), (0.055, -0.27), (0.055, 0.20), (0.045, 0.245), (0.020, 0.265), (0.018, 0.29)],
        (0.05, 0.0, 0.255),
        "cab_green",
        14,
        "Y",
        cap=(1, 1),
    )
    [
        g.pipe(
            [(0.05 + 0.058 * math.cos(a), y, 0.255 + 0.058 * math.sin(a)) for a in [2 * math.pi * i / 12 for i in range(12)]],
            0.004,
            "steel_dark",
            4,
            closed=True,
        )
        for y in (-0.18, 0.12)
    ]
    g.box((0.03, 0.05, 0.03), (0.05, 0.30, 0.255), "brass", b=0.004)
    tape(g, (-0.10, -L / 2 + 0.36, Z - 0.0008 + 0.0012), (1, 0, 0), (0, 1, 0), 0.17, 0.05, "tape_clear_paper")
    s = flat(g, -0.10, -L / 2 + 0.36, Z + 0.0008, 0, 0.17, 0.05)
    s.hand("SUBJECT 12", 0, -0.007, 0.0165, "ink", align="C", bold=0.13)
    # cracks and a mended tear in the vinyl
    q = random.Random(3)
    sh = flat(g, 0, 0, Z + 0.0002, 0, 0.6, 1.9)
    sh.l = 0.0003
    [
        sh.ink([(x, y), (x + 0.03, y + 0.012), (x + 0.055, y - 0.004)], 0.0016, "fluff_paper")
        for x, y in ((-0.22, 0.55), (0.17, -0.42), (0.05, 0.12), (-0.12, -0.05))
    ]
    tape(g, (0.16, 0.30, Z + 0.0006), (1, 0.3, 0), (-0.3, 1, 0), 0.13, 0.045, "tape_clear_paper")
    chips(g, (-W / 2, -0.6, Z - 0.058), (-W / 2, 0.6, Z - 0.058), (0, 0, 1), (-1, 0, 0), 4, 0.02, 0, "rust_spot")
    aged(
        lambda p, n, su, c: (
            lerp(
                c,
                (0.13, 0.115, 0.10),
                max(
                    0, min(0.5, 0.6 * math.exp(-(((p.x) / 0.16) ** 2) - ((p.y - 0.1) / 0.7) ** 2) * (0.7 + nz(p.x * 9, p.y * 6)))
                ),
            )
            if su == 13 and n.z > 0.7
            else None
        )
    )
    marker("at_body", (0, 0, Z))
    col("col_a", (W + 0.08, L + 0.08, Z), (0, 0, Z / 2))
    done(g, "gurney", 9000, views=("front",), shots=[shot("side", (-2.1, -0.7, 1.2), (0, 0, 0.45))])


def drip_pump():
    """Drip stand with a pump clamped to it, about 1980: glass bottle, drip chamber, line through the pump, thumb wheels, a green running lamp, one switch."""
    g = new(0.3)
    m = "chrome_bright"
    for k in range(5):
        a = k * 2 * math.pi / 5 + 0.3
        c, s_ = math.cos(a), math.sin(a)
        g.pipe([(0, 0, 0.105), (c * 0.10, s_ * 0.10, 0.112), (c * 0.27, s_ * 0.27, 0.080)], 0.013, "steel_worn", 7)
        castor(g, c * 0.265, s_ * 0.265, 0.082, 0.030, a + 0.7 * k, w=0.018)
    g.lathe([(0.034, 0.085), (0.036, 0.10), (0.030, 0.135), (0.016, 0.15)], (0, 0, 0), "steel_worn", 12, cap=(1, 1))
    g.pipe([(0, 0, 0.13), (0, 0, 1.18)], 0.0135, m, 9)
    g.lathe([(0.020, 1.14), (0.020, 1.19), (0.017, 1.195)], (0, 0, 0), "steel_worn", 10, cap=(1, 1))
    g.pipe([(0.018, 0, 1.165), (0.045, 0, 1.165)], 0.004, "steel_worn", 6)
    g.lathe([(0.012, -0.004), (0.012, 0.004)], (0.050, 0, 1.165), "plastic_black", 9, "X", cap=(1, 1))
    g.pipe([(0, 0, 1.18), (0, 0, 1.93)], 0.0095, m, 8)
    [
        g.pipe(fillet([(0, 0, 1.92), (s * 0.12, 0, 1.965), (s * 0.13, 0, 1.925), (s * 0.145, 0, 1.945)], 0.025), 0.0055, m, 6)
        for s in (-1, 1)
    ]
    # the bottle hangs upside down in its wire bail
    bx = -0.13
    bz = 1.62
    g.lathe(
        [(0.017, 0), (0.017, 0.030), (0.036, 0.055), (0.044, 0.075), (0.044, 0.225), (0.038, 0.24), (0, 0.242)],
        (bx, 0, bz),
        "jar_flint_glass",
        16,
        cap=(1, 0),
    )
    g.lathe([(0.0186, -0.012), (0.0186, 0.012), (0.014, 0.013)][::1], (bx, 0, bz), "tin_steel", 12, cap=(1, 0))
    g.lathe([(0.0447, 0.078), (0.0447, 0.128)], (bx, 0, bz), "saline_ink", 16)
    label(g, bx, 0, bz + 0.165, 0.044, 0.105, 0.075, ("SALINE 0.9 %", "1000 ML", "ROOM P  12"), 0.0095, seed=4)
    g.pipe(
        [
            (bx - 0.046, 0, bz + 0.13),
            (bx - 0.044, 0, bz + 0.25),
            (bx, 0, 1.925),
            (bx + 0.044, 0, bz + 0.25),
            (bx + 0.046, 0, bz + 0.13),
        ],
        0.0022,
        "steel_worn",
        5,
    )
    g.pipe(
        [(bx + 0.0465 * math.cos(a), 0.0465 * math.sin(a), bz + 0.135) for a in [2 * math.pi * i / 14 for i in range(14)]],
        0.0020,
        "steel_worn",
        4,
        closed=True,
    )
    # the pump
    px, pz = 0, 1.02
    W, D, H = 0.26, 0.15, 0.21
    y = -0.105
    F = y - D / 2
    g.box((W, D, H), (px, y, pz), "pump_plastic", b=0.010)
    g.box((W - 0.03, 0.005, H - 0.035), (px, F - 0.0015, pz), "panel_dial", b=0.002)
    f = (0, -1, 0)
    [g.box((0.05, 0.035, 0.022), (px, -0.018, pz + k * 0.06), "steel_dark", b=0.004) for k in (-1, 1)]
    [
        g.lathe([(0.020, k * 0.06 - 0.011 + pz), (0.020, k * 0.06 + 0.011 + pz)], (0, 0, 0), "steel_dark", 10, cap=(1, 1))
        for k in (-1, 1)
    ]
    g.pipe(
        fillet(
            [
                (-0.07, y, pz + H / 2 - 0.005),
                (-0.07, y, pz + H / 2 + 0.038),
                (0.07, y, pz + H / 2 + 0.038),
                (0.07, y, pz + H / 2 - 0.005),
            ],
            0.02,
        ),
        0.007,
        "plastic_black",
        7,
    )
    P = F - 0.0042
    s = hung(g, px, pz, P, 0, W, H)
    s.l = 0.0002
    g.box((0.098, 0.004, 0.036), (px - 0.055, P, pz + 0.052), "plastic_black", b=0.001)
    g.box((0.088, 0.0015, 0.028), (px - 0.055, P - 0.0024, pz + 0.052), "screen_glass")
    d = hung(g, px - 0.055, pz + 0.052, P - 0.0034, 0, 0.08, 0.03)
    d.type("0418", 0, -0.0085, 0.0170, "lamp_red_glow", align="C", bold=0.13, wob=0)
    s.type("ML GIVEN", -0.103, 0.076, 0.0052, "ink", mono=False, bold=0.15, wob=0)
    for n, (x, z, t, dg) in enumerate(((-0.055, -0.004, "RATE  ML / H", "040"), (-0.055, -0.054, "VOLUME  ML", "999"))):
        s.type(t, x - 0.048, z + 0.0195, 0.0052, "ink", mono=False, bold=0.15, wob=0)
        g.box((0.062, 0.003, 0.026), (px + x - 0.017, P, pz + z), "plastic_black", b=0.0008)
        for i, c in enumerate(dg):
            X = px + x - 0.037 + 0.020 * i
            g.lathe([(0.011, -0.0075), (0.011, 0.0075)], (X, P + 0.0055, pz + z), "white_paint", 10, "X", cap=(1, 1))
            t_ = hung(g, X, pz + z, P - 0.0064, 0, 0.015, 0.02)
            t_.type(c, 0, -0.0052, 0.0104, "ink", align="C", bold=0.14, wob=0, mono=False)
    for i, (t, mm) in enumerate((("AIR", "lamp_dead_glass"), ("BLOCKED", "lamp_dead_glass"), ("EMPTY", "lamp_dead_glass"))):
        z = 0.040 - 0.017 * i
        g.lathe([(0, -0.005), (0.0035, -0.004), (0.0045, 0)], (px + 0.034, P, pz + z), mm, 8, "Y")
        s.type(t, 0.043, z - 0.0026, 0.0052, "ink", mono=False, bold=0.15, wob=0)
    lm = G()
    lm.lathe(
        [(0, -0.009), (0.005, -0.0075), (0.0075, -0.003), (0.0075, 0)], (px + 0.040, P, pz + 0.072), "lamp_green_glow", 10, "Y"
    )
    g.lathe([(0.009, -0.002), (0.010, 0)], (px + 0.040, P, pz + 0.072), "steel_dark", 12, "Y", cap=(1, 0))
    s.type("RUNS", 0.053, 0.0692, 0.0056, "ink", mono=False, bold=0.15, wob=0)
    # switch: guarded toggle
    sx, sz = px + 0.075, pz - 0.052
    g.box((0.052, 0.003, 0.062), (sx, P - 0.0005, sz), "enamel", b=0.001)
    g.lathe([(0.009, -0.006), (0.0105, -0.004), (0.0105, 0)], (sx, P - 0.002, sz), "chrome_bright", 6, "Y", cap=(1, 0))
    w = hung(g, sx, sz, P - 0.0022, 0, 0.05, 0.06)
    w.l = 0.0002
    w.type("ON", 0, 0.0205, 0.0062, "ink", mono=False, align="C", bold=0.16, wob=0)
    w.type("OFF", 0, -0.0265, 0.0062, "ink_red", mono=False, align="C", bold=0.16, wob=0)
    sw = G()
    sw.pipe([(sx, P - 0.004, sz), (sx, P - 0.026, sz + 0.0115)], 0.0030, "chrome_bright", 8, r2=0.0046)
    sw.lathe([(0.0, -0.0055), (0.0055, 0), (0, 0.0055)], (sx, P - 0.027, sz + 0.012), "tag_red_ink", 8)
    # the line: chamber, down through the cassette at the side, out again and to a needle taped to the bottle side of the stand
    g.lathe(
        [(0.0025, -0.060), (0.009, -0.052), (0.009, -0.018), (0.004, -0.012), (0.0035, -0.004)], (bx, 0, bz - 0.010), "glass", 9
    )
    cable(
        g,
        [
            (bx, 0, bz - 0.070),
            (bx - 0.012, -0.03, bz - 0.18),
            (-0.155, -0.10, pz + 0.25),
            (-0.150, y - 0.03, pz + 0.10),
            (-0.142, y - 0.03, pz + 0.05),
        ],
        0.0024,
        "clear_jar",
        5,
        5,
    )
    g.box((0.020, 0.060, 0.13), (-W / 2 - 0.010, y - 0.02, pz), "plastic_grey", b=0.004)
    cable(
        g,
        [
            (-0.142, y - 0.03, pz - 0.06),
            (-0.150, y - 0.03, pz - 0.14),
            (-0.10, -0.16, pz - 0.33),
            (0.02, -0.15, pz - 0.42),
            (0.085, -0.09, pz - 0.26),
            (0.055, -0.040, pz - 0.13),
            (0.020, -0.022, pz - 0.12),
        ],
        0.0024,
        "clear_jar",
        5,
        6,
    )
    g.box((0.020, 0.028, 0.010), (0.012, -0.020, pz - 0.12), "tape_clear_paper", b=0.002)
    cable(g, [(0.014, -0.022, pz - 0.12), (0.004, -0.030, pz - 0.15), (0.006, -0.032, pz - 0.19)], 0.0024, "clear_jar", 5, 3)
    g.pipe([(0.006, -0.032, pz - 0.19), (0.006, -0.032, pz - 0.225)], 0.0010, "chrome_bright", 4)
    card(g, px - 0.0, pz - 0.088, P - 0.0006, 0.10, 0.014, "SERVICED 6 / 87", None, "paper_yellow", seed=2)
    cable(
        g,
        [
            (0.06, y + D / 2, pz - 0.08),
            (0.06, 0.03, pz - 0.16),
            (0.035, 0.030, pz - 0.40),
            (0.025, 0.020, 0.40),
            (0.05, 0.05, 0.20),
            (0.030, 0.035, 0.30),
        ],
        0.0035,
        "rubber",
        5,
        5,
    )
    plug(g, (0.030, 0.035, 0.30), (-0.1, 0, 0.9))
    boxchips(g, (W, D, H), (px, y, pz), 4, 0.008, 0.010, 3, m="print_white")
    part(lm, "lamp", (px + 0.040, P, pz + 0.072))
    part(sw, "switch", (sx, P - 0.004, sz))
    marker("at_light", (px + 0.04, P - 0.05, pz + 0.072))
    marker("at_switch", (sx, P - 0.03, sz))
    col("col_a", (0.42, 0.42, 1.95), (0, 0, 0.975))
    done(g, "drip_pump", 11000, views=("front",), shots=[shot("panel", (0.12, -0.78, 1.12), (0, -0.15, 1.02))])


# ---------------------------------------------------------------- the table in the chapel
def chair_wood():
    g = new(0.35)
    chair_(g)
    col("col_a", (0.42, 0.44, 0.45), (0, 0, 0.225))
    col("col_back", (0.42, 0.07, 0.93), (0, 0.21, 0.465))
    done(g, "chair_wood", 3500, views=("front", "back"))


def _watch(g, at, a=0.0, tm=(3, 20)):
    """Open pocket watch lying on its back, twelve o'clock along +y."""
    k = G()
    R = 0.0245
    k.lathe(
        [(R * 0.80, 0), (R, 0.0035), (R * 1.02, 0.0065), (R, 0.0095), (R * 0.93, 0.0105), (R * 0.90, 0.0095)],
        (0, 0, 0),
        "gold_brass",
        26,
        cap=(1, 0),
    )
    k.lathe([(R * 0.905, 0.0092), (0, 0.0092)], (0, 0, 0), "china_dial", 26)
    s = flat(k, 0, 0, 0.0095, 0, 0.05, 0.05)
    s.l = 0.0001
    N = "12 1 2 3 4 5 6 7 8 9 10 11".split()
    for i, t in enumerate(N):
        b = math.pi / 2 - i * math.pi / 6
        s.type(t, R * 0.68 * math.cos(b), R * 0.68 * math.sin(b) - 0.0019, 0.0038, "ink", mono=False, align="C", bold=0.13, wob=0)
        s.ink([(R * 0.82 * math.cos(b), R * 0.82 * math.sin(b)), (R * 0.88 * math.cos(b), R * 0.88 * math.sin(b))], 0.0005, "ink")
    h = math.pi / 2 - (tm[0] + tm[1] / 60) * math.pi / 6
    mi = math.pi / 2 - tm[1] * math.pi / 30
    s.l = 0.0004
    s.ink([(-R * 0.08 * math.cos(h), -R * 0.08 * math.sin(h)), (R * 0.46 * math.cos(h), R * 0.46 * math.sin(h))], 0.0013, "ink")
    s.l = 0.0006
    s.ink(
        [(-R * 0.10 * math.cos(mi), -R * 0.10 * math.sin(mi)), (R * 0.76 * math.cos(mi), R * 0.76 * math.sin(mi))], 0.0009, "ink"
    )
    k.lathe([(0.0013, 0.0096), (0.0010, 0.0108), (0, 0.0109)], (0, 0, 0), "gold_brass", 8)
    k.lathe(
        [(0.0030, R * 0.98), (0.0030, R + 0.0030), (0.0045, R + 0.0035), (0.0045, R + 0.0085), (0.0030, R + 0.0095)],
        (0, 0, 0.0055),
        "gold_brass",
        9,
        "Y",
        cap=(1, 1),
    )
    k.pipe(
        [(0.0085 * math.sin(b), R + 0.008 + 0.0085 * math.cos(b), 0.0055) for b in [2 * math.pi * i / 14 for i in range(14)]],
        0.0011,
        "gold_brass",
        5,
        closed=True,
    )
    # hinged lid, open to the left, with words inside
    l = G()
    l.lathe(
        [(0, -0.0060), (R * 0.80, -0.0050), (R * 1.01, -0.0016), (R, 0), (R * 0.95, -0.0012), (R * 0.76, -0.0036), (0, -0.0044)],
        (R, 0, 0.0),
        "gold_brass",
        26,
    )
    s = Sheet(l, (R, 0, -0.0033), (1, 0, 0), (0, 1, 0), 0.04, 0.04)
    s.l = 0.0002
    s.type("T.C.", 0, 0.0025, 0.0070, "ink", mono=False, align="C", bold=0.10, wob=0, slant=0.2)
    s.type("KEEP TIME", 0, -0.0075, 0.0034, "ink", mono=False, align="C", bold=0.12, wob=0)
    put(k, l, Matrix.Translation((R * 0.985, 0, 0.0098)) @ Matrix.Rotation(-0.55, 4, "Y"))
    P = [
        (0, R + 0.018, 0.003),
        (0.008, R + 0.034, 0.0013),
        (-0.010, R + 0.050, 0.0013),
        (-0.034, R + 0.044, 0.0013),
        (-0.052, R + 0.052, 0.0013),
        (-0.070, R + 0.040, 0.0013),
        (-0.075, R + 0.018, 0.0013),
    ]
    Q = []
    for i in range(len(P) - 1):
        A, B = V3(P[i]), V3(P[i + 1])
        n = max(1, int((B - A).length / 0.0046))
        Q += [A + (B - A) * j / n for j in range(n)]
    for i in range(len(Q) - 1):
        d = (Q[i + 1] - Q[i]).normalized()
        n = d.cross(V3((0, 0, 1))).normalized() if i % 2 else V3((0, 0, 1))
        c = (Q[i] + Q[i + 1]) / 2
        k.pipe(
            [c + d * 0.0031 * math.cos(b) + n * 0.0014 * math.sin(b) for b in [math.pi / 3 * j for j in range(6)]],
            0.00045,
            "gold_brass",
            3,
            closed=True,
        )
    put(g, k, turned(at, a))


def table_two():
    """Small table with a white cloth, laid for two (front and back); the chess board is pushed to one side, a watch lies open, one candle burns."""
    g = new(0.25, dust=0.10, low=0.06)
    W, D, Z = 0.86, 0.80, 0.74
    m = "oak_wood"
    [
        g.lathe(
            [
                (0.016, 0),
                (0.020, 0.03),
                (0.024, 0.30),
                (0.020, 0.32),
                (0.027, 0.345),
                (0.020, 0.37),
                (0.028, 0.44),
                (0.028, 0.60),
            ],
            (x * (W / 2 - 0.07), y * (D / 2 - 0.07), 0),
            m,
            9,
            cap=(1, 0),
        )
        for x in (-1, 1)
        for y in (-1, 1)
    ]
    [g.box((0.058, 0.058, 0.13), (x * (W / 2 - 0.07), y * (D / 2 - 0.07), 0.655), m) for x in (-1, 1) for y in (-1, 1)]
    [g.box((W - 0.19, 0.02, 0.10), (0, y * (D / 2 - 0.07), 0.665), m) for y in (-1, 1)]
    [g.box((0.02, D - 0.19, 0.10), (x * (W / 2 - 0.07), 0, 0.665), m) for x in (-1, 1)]
    g.box((W, D, 0.022), (0, 0, Z - 0.013), m, b=0.004)
    tablecloth(g, W, D, Z, 0.17, "cloth_white_fabric", seed=2)
    z = Z + 0.0045
    aged(
        lambda p, n, su, c: (
            lerp(
                c,
                (c[0] * 0.70, c[1] * 0.52, c[2] * 0.34),
                max(
                    0,
                    min(
                        0.6,
                        1.2 * math.exp(-(((math.hypot(p.x + 0.27, p.y - 0.02) - 0.045) / 0.012) ** 2))
                        + 0.8 * (nz(p.x * 4 + 2, p.y * 4) - 0.12),
                    ),
                ),
            )
            if su == 11 and n.z > 0.6
            else None
        )
    )
    for s in (-1, 1):
        y = s * 0.245
        a = 0 if s < 0 else math.pi
        x0 = -0.10
        dish(g, x0, y, z, 0.125)
        dish(g, x0, y, z + 0.0065, 0.092, n=20) if s < 0 else None
        r = -s
        cutlery(g, x0 - 0.160 * r, y, z, "fork", a)
        cutlery(g, x0 + 0.158 * r, y, z, "knife", a)
        cutlery(g, x0 + 0.182 * r, y + 0.005 * s, z, "spoon", a, L=0.16)
        tumbler(g, x0 + 0.165 * r, y - s * 0.135, z, 0.031, 0.10)
    k = G()
    [
        k.box(
            (0.115 - 0.004 * i, 0.115 - 0.004 * i, 0.0022),
            (0, 0, 0.0012 + 0.0022 * i),
            "cloth_white_fabric",
            rot=(0, 0, 0.02 * i),
        )
        for i in range(3)
    ]
    k.box((0.115, 0.007, 0.0006), (0, -0.045, 0.0078), "cloth_red_fabric")
    put(g, k, turned((-0.10, -0.245, z + 0.0145), 0.785))
    put(g, k, turned((-0.10, 0.245, z + 0.009), 0.785 + 0.1))
    MEN = (
        ("e1", "k", "beech_wood"),
        ("d1", "r", "beech_wood"),
        ("f3", "n", "beech_wood"),
        ("a2", "p", "beech_wood"),
        ("b2", "p", "beech_wood"),
        ("e4", "p", "beech_wood"),
        ("f2", "p", "beech_wood"),
        ("g2", "p", "beech_wood"),
        ("c4", "b", "beech_wood"),
        ("e8", "k", "walnut_wood"),
        ("d8", "q", "walnut_wood"),
        ("a8", "r", "walnut_wood"),
        ("c6", "n", "walnut_wood"),
        ("a7", "p", "walnut_wood"),
        ("b7", "p", "walnut_wood"),
        ("e5", "p", "walnut_wood"),
        ("f7", "p", "walnut_wood"),
        ("g6", "p", "walnut_wood"),
    )
    chessboard(g, turned((0.268, 0.055, z), 0.10), 0.030, MEN, 0.013)
    [
        chessman(g, x, y, z, k_, mm)
        for x, y, k_, mm in (
            (0.33, -0.155, "p", "walnut_wood"),
            (0.355, -0.180, "b", "walnut_wood"),
            (0.30, -0.175, "p", "beech_wood"),
        )
    ]
    L = G()
    chessman(L, 0, 0, 0, "q", "beech_wood")
    put(g, L, turned((0.385, -0.25, z + 0.0105), 0.7, 1.45))
    # a jug of water glass, bread board with half a loaf, the candle
    g.lathe(
        [
            (0.040, 0),
            (0.045, 0.004),
            (0.014, 0.010),
            (0.012, 0.020),
            (0.012, 0.055),
            (0.018, 0.062),
            (0.018, 0.066),
            (0.0125, 0.066),
        ],
        (-0.245, 0.0, z),
        "brass",
        14,
        cap=(1, 0),
    )
    taper(g, -0.245, 0, z + 0.058, 0.0115, 0.105, 5, runs=4)
    f = G()
    flame(f, -0.243, 0, z + 0.058 + 0.1035, 1.05)
    part(f, "flame", (-0.243, 0, z + 0.165))
    marker("at_light", (-0.243, 0, z + 0.20))
    g.box((0.20, 0.115, 0.012), (-0.02, 0.0, z + 0.006), "oak_dark_wood", b=0.003)
    A_ = [-0.35 + (math.pi + 0.7) * j / 10 for j in range(11)]
    en = lambda i: (1 - max(0, (i - 5) / 4) ** 2.6) ** 0.5 if i < 9 else 0.12
    rows = [
        [
            (
                -0.075 + 0.0165 * i,
                0.047 * math.cos(a) * (0.25 + 0.75 * en(i)),
                z
                + 0.012
                + max(0, 0.024 + 0.036 * math.sin(a) * (1 if math.sin(a) > 0 else 1.9))
                * (0.35 + 0.65 * en(i))
                * (1 + 0.06 * nz(i, a * 3)),
            )
            for a in A_
        ]
        for i in range(10)
    ]
    g.strip([r[::-1] for r in rows], "crust_paper", True)
    g.add(rows[0], [tuple(range(11))], "crumb_paper")
    g.add(rows[-1], [tuple(range(11))[::-1]], "crust_paper")
    [
        g.strip(
            [
                [
                    (-0.045 + 0.032 * i + dx, 0.030 * t_, z + 0.012 + 0.0615 - 0.020 * t_ * t_ + (0.002 if 0 else -0.0005))
                    for t_ in (-1, -0.5, 0, 0.5, 1)
                ]
                for dx in (0, 0.006)
            ],
            "crumb_paper",
        )
        for i in range(3)
    ]
    g.box((0.014, 0.080, 0.058), (-0.100, 0.0, z + 0.041), "crumb_paper", rot=(0, -0.5, 0), b=0.006)
    [
        g.box((0.004, 0.004, 0.003), (x_, y_, z + 0.0135), "crumb_paper", rot=(0, 0, x_ * 90))
        for x_, y_ in ((-0.09, -0.045), (-0.06, -0.05), (-0.105, -0.035), (0.075, 0.04))
    ]
    w = G()
    _watch(w, (0.095, -0.335, z), -0.12)
    part(w, "watch", (0.095, -0.335, z))
    marker("at_watch", (0.095, -0.335, z + 0.02))
    col("col_a", (W + 0.04, D + 0.04, Z), (0, 0, Z / 2))
    done(
        g,
        "table_two",
        17000,
        views=("front",),
        shots=[shot("top", (-0.05, -0.95, 1.55), (0, 0, 0.76)), shot("watch", (0.10, -0.48, 0.97), (0.09, -0.33, 0.75))],
    )


# ---------------------------------------------------------------- plates, board, reception
WPL = (
    ("dorm", "DORMITORY", "NO TALKING AFTER 21:00"),
    ("day", "DAY ROOM", "VISITORS 14:00 TO 16:00"),
    ("bath", "BATHS", "TWO NURSES AT ALL TIMES"),
    ("chapel", "CHAPEL", "ALWAYS OPEN"),
    ("treat", "TREATMENT", "STAFF ONLY"),
    ("records", "RECORDS", "ASK THE NURSE"),
    ("nurse", "NURSES", "RING ONCE"),
    ("private", "PRIVATE", "THE DIRECTOR"),
)


def ward_plates():
    """Eight plates, each its own node centred on its own origin; spread out here only to be seen side by side (the game sets y to 0)."""
    new(0.12, low=0)
    W, H = 0.30, 0.078
    for i, (n, a, b) in enumerate(WPL):
        o = (0, 0, 0.45 - 0.12 * i)
        g = G()
        x, y, z = o
        q = random.Random(i + 3)
        br = n == "private"
        g.box((W, 0.005, H), (x, -0.0025, z), "brass_bright" if br else "enamel", b=0.0018)
        s = hung(g, x, z, -0.0052, 0, W, H)
        tm = "ink" if br else "walltone_ink"
        s.type(a, 0, 0.0010, 0.0200, tm, mono=False, align="C", wob=0, bold=0.16, wide=0.88)
        s.type(b, 0, -0.0245, 0.0078, tm if n != "treat" else "ink_red", align="C", wob=0, bold=0.15, mono=False)
        s.frame(-W / 2 + 0.0065, -H / 2 + 0.0065, W / 2 - 0.0065, H / 2 - 0.0065, 0.0011, tm)
        [
            screw(g, (x + c * (W / 2 - 0.0150), -0.005, z), (0, -1, 0), 0.0042, "brass" if q.random() < 0.7 else "rust_spot")
            for c in (-1, 1)
        ]
        for k in range(3):
            u, v = q.choice((-1, 1)) * W / 2, q.uniform(-0.03, 0.03)
            r = q.uniform(0.004, 0.010)
            u -= math.copysign(r * 1.15, u)
            blot(g, (x + u, -0.0050, z + v), (0, -1, 0), r, "steel_dark", 9, k + i, 1.2, 0.0004)
            blot(g, (x + u, -0.0050, z + v), (0, -1, 0), r * 0.65, "rust_spot", 7, k + i, 1.1, 0.0007) if not br else None
        (
            drip(g, (x + (W / 2 - 0.015) * q.choice((-1, 1)), -0.0052, z - 0.004), (0, -1, 0), 0.026, 0.005, seed=i)
            if not br
            else None
        )
        s.l = 0.0007
        [
            s.rule(u, v, u + q.uniform(0.01, 0.04), v + q.uniform(-0.01, 0.01), 0.0003, "print_mid")
            for u, v in ((q.uniform(-0.13, 0.1), q.uniform(-0.028, 0.028)) for _ in range(3))
        ]
        g.obj("plate_" + n, o)
    done(G(), "ward_plates", 5500, wall=True, views=("face",), shots=[shot("close", (0, -0.45, 0.40), (0, 0, 0.40))])


BOARD = (
    ("1", "FINCH, HAROLD", "1", "g"),
    ("2", "LIND, ROSA", "2", "g"),
    ("3", "ABEL, RUTH", "3", "k"),
    ("4", "CRANE, WALTER", "4", "y"),
    ("5", "MOSS, EDITH", "5", "g"),
    ("6", "PIKE, SAMUEL", "6", "r"),
    ("7", "MARSH, HELEN", "OWN ROOM", "k"),
    ("8", "TULL, GEORGE", "8", "y"),
    ("9", "VOSS, ANNA", "9", "g"),
    ("10", "DUNN, PETER", "CELL 2", "r"),
    ("11", "QUILL, MARIE", "11", "y"),
    ("12", "REEDISH, CARL", "MOVED", "k"),
)


def ward_board():
    """The board behind the nurses: twelve rows of name strips and coloured tags on hooks."""
    g = new(0.12, dust=0.12, low=0)
    W, H = 1.8, 1.1
    F = 0.045
    g.box((W - 0.04, 0.014, H - 0.04), (0, -0.007, 0), "slate_ink", cut=0.4)
    [g.box((W, 0.030, F), (0, -0.015, s * (H / 2 - F / 2)), "oak_wood", b=0.005) for s in (-1, 1)]
    [g.box((F, 0.030, H - 2 * F), (s * (W / 2 - F / 2), -0.015, 0), "oak_wood", b=0.005) for s in (-1, 1)]
    [screw(g, (a * (W / 2 - F / 2), -0.030, b * (H / 2 - F / 2)), (0, -1, 0), 0.006, "brass") for a in (-1, 1) for b in (-1, 1)]
    y = -0.0145
    q = random.Random(12)
    s = hung(g, 0, 0, y, 0, W - 0.09, H - 0.09)
    s.type("WARD 2", -0.82, 0.455, 0.040, "chalk_ink", mono=False, bold=0.13, wob=0)
    s.type("NOVEMBER 1987", 0.30, 0.455, 0.030, "chalk_ink", mono=False, bold=0.12, wob=0.05)
    x = (-0.835, -0.70, 0.02, 0.42, 0.66)
    [
        s.type(t, u + 0.012, 0.402, 0.0165, "chalk_ink", mono=False, bold=0.13, wob=0)
        for t, u in zip(("NO", "NAME", "BED", "TAG"), x)
    ]
    s.rule(-0.84, 0.440, 0.84, 0.440, 0.0020, "chalk_ink")
    rh = 0.067
    z0 = 0.392
    for i in range(13):
        s.rule(-0.84, z0 - rh * i, 0.63, z0 - rh * i, 0.0012, "chalk_ink")
    [s.rule(u, z0, u, z0 - rh * 12, 0.0012, "chalk_ink") for u in (-0.84, -0.712, 0.008, 0.408, 0.63)]
    TM = dict(g="tag_green_ink", y="tag_yellow_ink", r="tag_red_ink", k="tag_black_ink")
    for i, (no, nm, bed, tg) in enumerate(BOARD):
        z = z0 - rh * (i + 0.5)
        s.type(no, -0.772, z - 0.013, 0.026, "chalk_ink", mono=False, align="C", bold=0.13, wob=0)
        t = hung(g, -0.355 + q.uniform(-0.008, 0.008), z, y - 0.0022, q.uniform(-0.008, 0.008), 0.62, 0.046, None, i, 0.35)
        t.body("paper_white" if i % 3 else "paper_old", 4, 1)
        t.type(nm, -0.295, -0.0105, 0.0215, "ink", mono=False, bold=0.135, wob=0.03)
        [g.box((0.012, 0.004, 0.054), (sx, y - 0.002, z), "tin_steel") for sx in (-0.671, -0.039)]
        if len(bed) < 3:
            s.type(bed, 0.205, z - 0.013, 0.026, "chalk_ink", mono=False, align="C", bold=0.13, wob=0)
        else:
            s.hand(bed, 0.205, z - 0.012, 0.024, "chalk_ink", align="C", bold=0.10)
        if bed == "MOVED":
            s.ink([(0.09, z + 0.004), (0.20, z - 0.003), (0.32, z + 0.004)], 0.0020, "chalk_ink") if 0 else None
        hx = 0.52
        g.pipe([(hx, y, z + 0.022), (hx, y - 0.016, z + 0.020), (hx, y - 0.018, z + 0.028)], 0.0018, "brass", 5)
        k = G()
        k.lathe([(0, -0.0016), (0.021, -0.0016), (0.0225, 0), (0.021, 0.0016), (0, 0.0016)], (0, 0, -0.024), TM[tg], 18, "Y")
        k.lathe([(0.0035, -0.0022), (0.0035, 0.0022)], (0, 0, -0.007), "black_crackle", 7, "Y", cap=(1, 1))
        u = hung(k, 0, -0.026, -0.0019, 0, 0.04, 0.04)
        u.l = 0.0002
        u.type(no, 0.002, -0.0075, 0.0150, "sticker_white_paint" if tg != "y" else "ink", mono=False, align="C", bold=0.13, wob=0)
        put(g, k, Matrix.Translation((hx, y - 0.0095, z + 0.024)) @ Matrix.Rotation(q.uniform(-0.12, 0.12), 4, "Y"))
    # what the colours mean; black is not explained
    s.type("TAGS", 0.690, 0.345, 0.018, "chalk_ink", mono=False, bold=0.13, wob=0)
    for i, (m, t) in enumerate(
        (("tag_green_ink", "WAKES\nALONE"), ("tag_yellow_ink", "WAKE BY\nHAND"), ("tag_red_ink", "CALL THE\nDOCTOR"))
    ):
        z = 0.27 - 0.105 * i
        g.lathe([(0, -0.004), (0.016, -0.004), (0.018, 0)], (0.708, y, z), m, 14, "Y")
        s.type(t, 0.738, z + 0.004, 0.0125, "chalk_ink", mono=False, bold=0.12, wob=0, gap=1.6)
    p = hung(g, 0.745, -0.17, y - 0.001, -0.04, 0.15, 0.20, lambda u, v: 0.012 * max(0, (-v - 0.02) / 0.08) ** 2, 4, 0.4)
    p.body("paper_yellow")
    p.hand("Who hangs up\nblack ones?\nWe have no\nblack ones.\nL.P.", -0.064, 0.055, 0.0125, "ink", gap=1.9)
    pin(g, 0.742, -0.082, "card_red", y + 0.0005)
    g.box((0.36, 0.035, 0.010), (0.30, -0.032, -H / 2 + 0.052), "oak_wood", b=0.002)
    [
        g.lathe([(0.0055, -l / 2), (0.0055, l / 2)], (xx, -0.038, -H / 2 + 0.0625), mm, 8, "X", cap=(1, 1))
        for xx, l, mm in ((0.18, 0.06, "chalk_ink"), (0.27, 0.035, "chalk_ink"))
    ]
    g.box((0.10, 0.030, 0.022), (0.39, -0.034, -H / 2 + 0.068), "blanket_wool", b=0.004)
    [
        blot(
            g,
            (q.uniform(-0.8, 0.6), y, q.uniform(-0.40, 0.38)),
            (0, -1, 0),
            q.uniform(0.03, 0.08),
            "walltone_ink",
            10,
            i,
            0.5,
            0.0002,
        )
        for i in range(7)
    ]
    chips(g, (-W / 2, -0.03, -H / 2), (W / 2, -0.03, -H / 2), (0, -1, 0), (0, 0, -1), 9, 0.016, 0.004, "wood_pale", seed=1)
    done(
        g,
        "ward_board",
        14500,
        wall=True,
        views=("face",),
        shots=[shot("left", (-0.35, -0.95, 0.1), (-0.35, 0, 0.1)), shot("right", (0.45, -0.95, 0), (0.45, 0, 0))],
    )


def ward_counter():
    """Reception of the ward: panelled front, dark worn top with a raised ledge for visitors, bell, visitors' book, card box, lamp stump of a telephone."""
    g = new(0.45)
    L, D, H = 3.4, 0.75, 1.1
    q = random.Random(7)
    m = "white_paint"
    f = (0, -1, 0)
    g.box((L - 0.10, D - 0.14, 0.10), (0, 0.02, 0.05), "steel_dark")
    g.box((L, 0.022, H - 0.136), (0, -D / 2 + 0.070, 0.10 + (H - 0.136) / 2), "ward_paint", cut=0.5)
    [
        g.box((0.024, D - 0.10, H - 0.16), (s * (L / 2 - 0.012), 0.02, 0.10 + (H - 0.20) / 2), "ward_paint", b=0.003, cut=0.5)
        for s in (-1, 1)
    ]
    n = 5
    w = (L - 0.10) / n
    for i in range(n):  # framed panels
        x = -L / 2 + 0.05 + w * (i + 0.5)
        y = -D / 2 + 0.059
        [
            g.box((0.055, 0.014, H - 0.26), (x + s * (w / 2 - 0.0275), y - 0.006, 0.10 + (H - 0.24) / 2), "ward_paint", b=0.003)
            for s in (-1, 1)
        ]
        [g.box((w - 0.11, 0.014, h), (x, y - 0.006, z), "ward_paint", b=0.003) for z, h in ((0.145, 0.09), (H - 0.175, 0.07))]
        streaks(g, x - 0.2, x + 0.2, H - 0.25, y - 0.0008, 2, 0.12, 0.012, seed=i)
        scuffs(g, q, 3, x - 0.25, x + 0.15, (0.22, 0.30), y, -1, ("wood_pale", "ink_shoe", "print_mid"))
        chips(
            g,
            (x + w / 2 - 0.03, y - 0.013, 0.12),
            (x + w / 2 - 0.03, y - 0.013, 0.9),
            f,
            (1, 0, 0),
            4,
            0.018,
            0.003,
            "wood_pale",
            seed=i,
        )
    g.box((L - 0.06, 0.012, 0.10), (0, -D / 2 + 0.052, 0.15), "steel_worn", cut=0.6)
    [screw(g, (-L / 2 + 0.10 + i * 0.40, -D / 2 + 0.046, 0.15), f, 0.005, "steel") for i in range(9)]
    zt = 0.92
    g.box((L, D - 0.24, 0.032), (0, 0.10, zt), "laminate_brown_wood", b=0.004, cut=0.5)
    g.box((L + 0.03, 0.30, 0.036), (0, -D / 2 + 0.15, H - 0.018), "laminate_brown_wood", b=0.007, cut=0.5)
    g.box((L, 0.022, H - 0.036 - zt), (0, -D / 2 + 0.285, (H + zt) / 2 - 0.012), "white_paint", cut=0.6)
    g.box((L + 0.034, 0.010, 0.028), (0, -D / 2 - 0.002, H - 0.018), "steel_worn", b=0.002)
    aged(
        lambda p, nn, su, c: (
            lerp(
                c,
                (c[0] * 1.7 + 0.03, c[1] * 1.55 + 0.03, c[2] * 1.35 + 0.02),
                max(
                    0,
                    min(
                        0.55,
                        0.8
                        * (math.exp(-(((p.x - 0.35) / 0.45) ** 2)) + math.exp(-(((p.x + 1.1) / 0.3) ** 2)))
                        * math.exp(-(((p.y + 0.33) / 0.13) ** 2)),
                    ),
                ),
            )
            if su == 5 and p.z > H - 0.01
            else None
        )
    )
    # staff side: shelves, three drawers, a waste of forms
    for i in range(4):
        x = -L / 2 + 0.012 + (L - 0.024) * i / 3
        (
            g.box((0.022, D - 0.16, zt - 0.12), (x if i in (1, 2) else x * 0.985, 0.06, 0.10 + (zt - 0.12) / 2), m)
            if i in (1, 2)
            else None
        )
    g.box((L - 0.06, D - 0.18, 0.018), (0, 0.055, 0.11), m)
    g.box(((L - 0.05) / 3, D - 0.20, 0.018), (-L / 3 + 0.0, 0.05, 0.48), m)
    g.box(((L - 0.05) / 3, D - 0.20, 0.018), (L / 3, 0.05, 0.48), m)
    for i in range(3):
        z = 0.24 + 0.235 * i
        g.box((1.08, 0.018, 0.215), (0, D / 2 - 0.055, z), "cream_paint", b=0.004)
        [g.box((0.11, 0.020, 0.014), (sx * 0.27, D / 2 - 0.035, z + 0.04), "steel_worn", b=0.004) for sx in (-1, 1)]
        k = G()
        card(k, 0, 0, 0, 0.09, 0.03, ("FORMS", "LINEN LISTS", "LOST THINGS")[i], None, "paper_old", seed=i)
        put(g, k, turned((0, D / 2 - 0.0455, z + 0.045), math.pi))
    for x, n_, z in ((-1.35, 5, 0.489), (-1.05, 3, 0.489), (-1.2, 6, 0.119), (1.05, 4, 0.119), (1.35, 3, 0.489)):
        pile(
            g,
            x,
            0.10,
            n_,
            0.24,
            0.32,
            q.uniform(-0.1, 0.1),
            n_,
            0.014,
            z,
            ("folder_card", "paper_old", "card_grey", "folder_card"),
        )
    # on the ledge: bell, visitors' book, sign, pen on a chain
    by, Z = -D / 2 + 0.14, H
    bx = 0.62
    g.lathe([(0.042, 0), (0.045, 0.004), (0.040, 0.010), (0.012, 0.012)], (bx, by, Z), "bakelite_ink", 18, cap=(1, 1))
    g.lathe([(0.0385, 0.014), (0.0375, 0.022), (0.030, 0.036), (0.015, 0.045), (0, 0.047)], (bx, by, Z), "brass_bright", 20)
    g.lathe([(0.0045, 0.045), (0.0045, 0.054), (0.0085, 0.056), (0.0085, 0.061), (0, 0.063)], (bx, by, Z), "chrome_bright", 10)
    k = G()
    k.box((0.13, 0.006, 0.055), (0, 0, 0.028), "oak_wood", b=0.0015, rot=(-0.18, 0, 0))
    k.box((0.13, 0.035, 0.006), (0, 0.006, 0.003), "oak_wood", b=0.0015)
    s = Sheet(k, (0, -0.0040 - 0.0005, 0.0285), (1, 0, 0), (0, 0.18, 1), 0.12, 0.05)
    s.l = 0.0006
    s.type("RING ONCE", 0, 0.004, 0.0125, "ink", mono=False, align="C", bold=0.15, wob=0)
    s.type("THEN WAIT", 0, -0.015, 0.0085, "ink", mono=False, align="C", bold=0.15, wob=0)
    put(g, k, turned((bx + 0.15, by + 0.03, Z), -0.12))
    k = G()
    a, b = openbook(k, 0.17, 0.215, "leather_green", 0.010, 4, None)
    for s, hd in ((a, "VISITORS"), (b, "1987")):
        s.type(hd, 0, 0.0905, 0.0070, "ink", align="C", bold=0.14)
        [s.rule(-0.076, 0.082 - 0.0145 * i, 0.076, 0.082 - 0.0145 * i, 0.0003, "ink_line") for i in range(13)]
        s.rule(-0.042, 0.082, -0.042, -0.098, 0.0003, "ink_line")
        s.rule(0.030, 0.082, 0.030, -0.098, 0.0003, "ink_line")
    for i, (d, n_, w_) in enumerate(
        (
            ("4 Oct", "M. Finch", "bed 1"),
            ("4 Oct", "J. Abel", "bed 3"),
            ("11 Oct", "Mrs Marsh", "Helen"),
            ("18 Oct", "Mrs Marsh", "Helen"),
            ("20 Oct", "Mrs Marsh", "sent home"),
            ("25 Oct", "J. Abel", "bed 3"),
            ("1 Nov", "Mrs Marsh", "sent home"),
        )
    ):
        [
            a.hand(t, u, 0.0705 - 0.0145 * i, 0.0062, ("ink_blue", "ink", "ink_blue")[i % 3], bold=0.11)
            for t, u in ((d, -0.075), (n_, -0.040), (w_, 0.033))
        ]
    for i, (d, n_, w_) in enumerate(
        (
            ("8 Nov", "Mrs Marsh", "sent home"),
            ("15 Nov", "J. Abel", "sent home"),
            ("15 Nov", "E. Reedish", "sent home"),
            ("", "no more visits.", ""),
        )
    ):
        [
            b.hand(t, u, 0.0705 - 0.0145 * i, 0.0062, "ink_blue" if i < 3 else "ink_red", bold=0.11)
            for t, u in ((d, -0.075), (n_, -0.040), (w_, 0.033))
            if t
        ]
    put(g, k, turned((-0.12, by - 0.005, Z), -0.06))
    k = G()
    k.lathe(
        [(0.0012, -0.066), (0.0038, -0.058), (0.0042, 0.050), (0.0030, 0.066)], (0, 0, 0.0045), "bakelite_ink", 8, "Y", cap=(1, 1)
    )
    put(g, k, turned((0.14, by - 0.03, Z), 0.5))
    cable(
        g,
        [
            (0.112, by + 0.028, Z + 0.004),
            (0.15, by + 0.06, Z + 0.002),
            (0.21, by + 0.03, Z + 0.002),
            (0.25, by + 0.07, Z + 0.002),
            (0.262, by + 0.085, Z + 0.006),
        ],
        0.0013,
        "steel_worn",
        4,
        6,
    )
    g.lathe([(0.010, 0), (0.008, 0.008)], (0.262, by + 0.085, Z), "brass", 9, cap=(0, 1))
    k = G()
    k.box((0.30, 0.010, 0.20), (0, 0, 0.10), "oak_dark_wood", b=0.003)
    s = hung(k, 0, 0.10, -0.0055, 0, 0.28, 0.18, None, 6, 0.45)
    s.body("paper_white", 3, 3)
    s.head("VISITING", 0.034, 0, 0.058, "ink", 0.012)
    s.type(
        "SUNDAY  14:00 TO 16:00\nONE HOUR EACH\nDO NOT WAKE ANYBODY",
        0,
        0.020,
        0.0105,
        "ink",
        mono=False,
        align="C",
        gap=2.1,
        bold=0.13,
    )
    s.hand("closed until further notice", 0, -0.062, 0.0110, "ink_red", align="C")
    put(g, k, Matrix.Translation((-1.12, by + 0.05, Z)) @ Matrix.Rotation(-0.16, 4, "X"))
    g.box((0.10, 0.05, 0.006), (-1.12, by + 0.085, Z + 0.003), "oak_dark_wood")
    g.box((0.012, 0.075, 0.15), (-1.12, by + 0.088, Z + 0.072), "oak_dark_wood", rot=(0.32, 0, 0))
    # behind the ledge, on the desk: card box, blotter with papers, stamps, a dead desk telephone
    z = zt + 0.016
    g.box((0.17, 0.13, 0.10), (1.05, 0.20, z + 0.05), "cab_green", b=0.004)
    [
        g.box(
            (0.145, 0.0014, 0.095 + 0.01 * (i % 4 == 0)),
            (1.05, 0.150 + 0.012 * i, z + 0.085),
            "paper_white" if i % 4 else "card_blue",
            rot=(-0.10, 0, 0),
        )
        for i in range(9)
    ]
    g.box((0.62, 0.40, 0.004), (0.10, 0.17, z + 0.002), "card_green")
    pile(g, 0.02, 0.17, 3, seed=5, z=z + 0.004)
    k = G()
    s = flat(k, 0, 0, 0, 0, 0.21, 0.297, corner(0.21, 0.297, 1, 1, 0.07, 0.02), 3, 0.4)
    s.body("paper_white")
    s.head("MISSING FROM RECORDS", 0.0125, 0, 0.120, "ink", 0.012)
    s.type("THREE PATIENT FILES.\nWHOEVER HAS THEM:\nPUT THEM BACK.\nNO QUESTIONS.", -0.09, 0.085, 0.0070, gap=2.2)
    s.hand("Not one of us took them.", -0.088, 0.000, 0.0085, "ink_blue")
    s.hand("L. Penn", 0.02, -0.030, 0.0105, "ink_blue", bold=0.09)
    put(g, k, turned((0.22, 0.19, z + 0.018), math.pi - 0.15))
    for i, x in enumerate((0.52, 0.58, 0.64)):
        g.lathe(
            [(0.016, 0), (0.016, 0.014), (0.008, 0.020), (0.0065, 0.045), (0.0115, 0.055), (0.0105, 0.068), (0, 0.074)],
            (x, 0.32, z),
            ("beech_wood", "walnut_wood", "beech_wood")[i],
            10,
            cap=(1, 0),
        )
    g.lathe([(0.034, 0), (0.036, 0.080), (0.033, 0.080), (0.031, 0.006), (0, 0.006)], (-0.40, 0.30, z), "enamel", 14, cap=(1, 0))
    [
        g.pipe(
            [
                (-0.40 + 0.012 * math.cos(a), 0.30 + 0.012 * math.sin(a), z + 0.01),
                (-0.40 + 0.030 * math.cos(a), 0.30 + 0.030 * math.sin(a), z + 0.15),
            ],
            0.0034,
            mm,
            6,
        )
        for a, mm in ((0.4, "red_worn_paint"), (2.1, "bakelite_ink"), (3.9, "sticker_yellow_paint"), (5.2, "bakelite_ink"))
    ]
    tp = G()
    tp.strip(
        [
            rloop(0.20, 0.20, 0.02, 0.0),
            rloop(0.20, 0.20, 0.02, 0.02),
            rloop(0.17, 0.12, 0.02, 0.065, 0, 0.02),
            rloop(0.165, 0.11, 0.02, 0.068, 0, 0.02),
        ],
        "bakelite_ink",
        False,
        True,
    )
    tp.add(rloop(0.165, 0.11, 0.02, 0.068, 0, 0.02), [tuple(range(16))], "bakelite_ink")
    tp.lathe([(0.046, 0), (0.044, 0.008), (0, 0.008)], (0, -0.045, 0.040), "china_dial", 18)
    tp.lathe(
        [(0.040, 0.0085), (0.044, 0.013), (0.018, 0.013), (0.018, 0.0135), (0, 0.0135)], (0, -0.045, 0.040), "bakelite_ink", 18
    )
    [
        tp.lathe([(0.0058, 0.0002), (0, 0.0002)], (0.031 * math.cos(a), -0.045 + 0.031 * math.sin(a), 0.053), "china_dial", 8)
        for a in [-0.5 + 0.52 * i for i in range(10)]
    ]
    [tp.box((0.018, 0.05, 0.028), (x, 0.03, 0.080), "bakelite_ink", b=0.005) for x in (-0.055, 0.055)]
    tp.pipe([(-0.10, 0.03, 0.108), (-0.055, 0.03, 0.118), (0.055, 0.03, 0.118), (0.10, 0.03, 0.108)], 0.013, "bakelite_ink", 9)
    [
        tp.lathe(
            [(0.018, -0.030), (0.029, -0.018), (0.029, -0.004), (0.014, 0.008)], (x, 0.03, 0.108), "bakelite_ink", 12, cap=(1, 1)
        )
        for x in (-0.10, 0.10)
    ]
    put(g, tp, turned((-0.85, 0.16, z), math.pi + 0.25))
    cable(
        g,
        [
            (-0.95, 0.10, z + 0.10),
            (-1.05, 0.02, z + 0.02),
            (-1.0, -0.06, z + 0.006),
            (-0.90, -0.04, z + 0.006),
            (-0.84, 0.05, z + 0.02),
        ],
        0.0035,
        "rubber",
        5,
        5,
    )
    cable(
        g,
        [
            (-0.80, 0.06, z + 0.01),
            (-0.70, -0.03, z + 0.004),
            (-0.66, 0.10, z + 0.004),
            (-0.62, 0.30, z + 0.004),
            (-0.60, 0.345, z + 0.002),
            (-0.60, 0.352, z - 0.10),
        ],
        0.003,
        "rubber",
        5,
        4,
    )
    chips(g, (-L / 2, -D / 2 - 0.006, H - 0.004), (L / 2, -D / 2 - 0.006, H - 0.004), f, (0, 0, 1), 10, 0.02, 0.002, seed=1)
    s = flat(g, 0, by, H + 0.0004, 0, 3.3, 0.26)
    s.l = 0.0003
    [s.ring(x, y, 0.038, 0.0026, "ink_coffee", a, a + 5.2, 24, 0.0003) for x, y, a in ((0.33, -0.04, 0.5), (1.18, 0.02, 2.0))]
    [
        s.ink([(x, y), (x + q.uniform(0.05, 0.2), y + q.uniform(-0.02, 0.02))], 0.0010, "wood_pale")
        for x, y in ((q.uniform(-1.5, 1.4), q.uniform(-0.10, 0.10)) for _ in range(9))
    ]
    marker("at_bell", (bx, by, H + 0.05))
    marker("at_book", (-0.12, by, H + 0.02))
    col("col_a", (L + 0.03, D, H), (0, 0, H / 2))
    done(
        g,
        "ward_counter",
        19000,
        views=("front", "back"),
        shots=[shot("ledge", (0.25, -1.25, 1.75), (0.22, -0.2, 1.1)), shot("staff", (0.1, 1.5, 1.7), (0, 0, 0.95))],
    )


run(
    [
        cell_door,
        ward_door,
        code_door,
        cell_keys,
        cell_key,
        patient_file,
        nurse_book,
        candle,
        candle_stand,
        ward_wall_false,
        ward_bed_shape,
        ward_bed,
        gurney,
        drip_pump,
        table_two,
        chair_wood,
        ward_plates,
        ward_counter,
        ward_board,
    ]
)
