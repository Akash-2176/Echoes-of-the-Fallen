import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _lab import *

NAMES = ("LOCKS", "AIR", "LIFT", "LAMPS")  # the order on the panel, left to right (src/world/labs.ts reads the same)


def breaker_panel():
    g = new(0.5)
    W, D, H = 2.1, 0.34, 2.1
    y = -D / 2
    g.box((W, D, H - 0.1), (0, 0, H / 2 + 0.05), "cab_grey", b=0.012, cut=0.5)
    g.box((W - 0.06, D - 0.06, 0.1), (0, 0, 0.05), "steel_dark")
    [g.box((0.008, 0.006, H - 0.16), (x, y - 0.002, H / 2 + 0.05), "steel_dark") for x in (-0.52, 0, 0.52)]
    g.box((W - 0.10, 0.02, 0.94), (0, y - 0.008, 1.24), "plastic_black", b=0.004, cut=0.5)
    for k in range(4):
        x = -0.78 + 0.52 * k
        g.box((0.30, 0.03, 0.52), (x, y - 0.03, 1.18), "enamel", b=0.006)
        [g.box((0.05, 0.05, 0.07), (x + s * 0.075, y - 0.06, 1.39), "brass", b=0.004) for s in (-1, 1)]
        [g.box((0.05, 0.05, 0.07), (x + s * 0.075, y - 0.06, 0.98), "brass", b=0.004) for s in (-1, 1)]
        [
            g.lathe([(0.012, -0.012), (0.012, 0)], (x + a * 0.12, y - 0.045, 1.18 + b * 0.22), "steel", 6, "Y", cap=(1, 0))
            for a in (-1, 1)
            for b in (-1, 1)
        ]
        g.box((0.34, 0.012, 0.10), (x, y - 0.024, 1.555), "enamel", b=0.003)  # name plate
        t = G()
        t.text(NAMES[k], 0.062, (x, y - 0.0325, 1.555), "ink", depth=0, bold=0.02, res=2)
        t.obj(f"label_{k}")
        p = G()
        q = random.Random(k + 5)  # green paint slapped over the name
        rows = [
            [
                (
                    x - 0.165 + 0.33 * i / 9,
                    y - 0.0336 - 0.0010 * ((i + j) % 2),
                    1.555 + (-0.042 + 0.084 * j / 3) * (1 + 0.12 * q.uniform(-1, 1)) + 0.006 * math.sin(i * 1.3 + k),
                )
                for i in range(10)
            ]
            for j in range(4)
        ]
        p.strip(rows, "paint_door")
        [
            p.box(
                (0.008 + 0.006 * q.random(), 0.003, 0.03 + 0.05 * q.random()),
                (x + q.uniform(-0.13, 0.13), y - 0.0325, 1.50),
                "paint_door",
            )
            for _ in range(4)
        ]
        p.obj(f"over_{k}")
        h = G()
        hz = 0.98
        hy = y - 0.075  # knife switch, open: it leans out and down; the game turns it up
        for s in (-1, 1):
            h.box((0.020, 0.016, 0.40), (x + s * 0.075, hy, hz + 0.20), "brass")
        h.box((0.19, 0.022, 0.045), (x, hy, hz + 0.40), "plastic_black", b=0.004)
        h.pipe([(x, hy, hz + 0.42), (x, hy, hz + 0.46)], 0.012, "steel", 8)
        h.lathe([(0.016, 0.0), (0.024, 0.03), (0.024, 0.12), (0.018, 0.145), (0.0, 0.15)], (x, hy, hz + 0.45), "red_paint", 12)
        h.lathe([(0.014, -0.10), (0.014, 0.10)], (x, hy, hz), "steel_dark", 8, "X", cap=(1, 1))
        h.obj(f"handle_{k}", (x, hy, hz))
        l = G()
        l.lathe(
            [(0.0, -0.016), (0.012, -0.014), (0.018, -0.006), (0.018, 0)], (x + 0.20, y - 0.02, 1.65), "lamp_red_glow", 10, "Y"
        )
        l.obj(f"lamp_{k}", (x + 0.20, y - 0.02, 1.65))
        g.lathe([(0.024, -0.008), (0.024, 0.0)], (x + 0.20, y - 0.014, 1.65), "steel_dark", 10, "Y", cap=(1, 0))
    for i, x in enumerate((-0.78, -0.26, 0.26, 0.78)):
        gauge(g, (x, y - 0.002, 1.88), 0.075)
        needle(f"needle_{i}", (x, y - 0.002, 1.88), 0.07)
    g.box((1.2, 0.01, 0.09), (0, y - 0.003, 0.62), "stripe_yellow_paint")
    s = hung(g, 0, 0.62, y - 0.0088, 0, 1.2, 0.09)
    s.head("DANGER   3 x 380 V", 0.055, 0, -0.020, "ink", 0.02)
    s.fill([(-0.545, -0.034), (-0.475, -0.034), (-0.51, 0.030)], "ink")
    s.fill([(-0.533, -0.027), (-0.487, -0.027), (-0.51, 0.016)], "stripe_yellow_paint", 0.0008)
    s.fill(
        [(-0.505, 0.008), (-0.518, -0.010), (-0.511, -0.010), (-0.515, -0.024), (-0.501, -0.005), (-0.508, -0.005)], "ink", 0.0012
    )
    for i, (x, t) in enumerate(((-0.78, "AMPS"), (-0.26, "AMPS"), (0.26, "VOLTS"), (0.78, "VOLTS"))):
        c = hung(g, x, 1.88, y - 0.0216, 0, 0.15, 0.15)
        c.l = 0.0002
        c.type(t, 0, -0.040, 0.0125, "ink", mono=False, align="C", bold=0.15, wob=0)
        [
            c.type(
                str(k * (100 if t == "AMPS" else 125)),
                0.0385 * math.cos(math.radians(225 - 67.5 * k)),
                0.0385 * math.sin(math.radians(225 - 67.5 * k)) - 0.004,
                0.0078,
                "ink",
                mono=False,
                align="C",
                bold=0.14,
                wob=0,
            )
            for k in range(5)
        ]
        [screw(g, (x + a * 0.095, y, 1.88 + b * 0.095), (0, -1, 0), 0.006, "steel_worn") for a in (-1, 1) for b in (-1, 1)]
    P_ = ("MAIN 1", "MAIN 2", "MAIN 3", "MAIN 4")
    for k in range(4):
        x = -0.78 + 0.52 * k
        f = y - 0.0454
        s = hung(g, x, 1.18, f, 0, 0.30, 0.52)
        s.l = 0.0004
        s.type("ON", 0.118, 0.196, 0.017, "ink_red", mono=False, align="C", bold=0.16, wob=0)
        s.type("OFF", 0.112, -0.225, 0.017, "ink", mono=False, align="C", bold=0.16, wob=0)
        s.type("60 A", -0.115, -0.004, 0.013, "ink_soft", mono=False, align="C", bold=0.15, wob=0)
        s.type(P_[k], -0.112, -0.245, 0.010, "ink_soft", mono=False, align="C", bold=0.14, wob=0)
        for a in (-1, 1):
            g.lathe(
                [(0.013, -0.028), (0.015, -0.026), (0.015, 0.026), (0.013, 0.028)],
                (x + a * 0.075, y - 0.052, 1.185),
                "cream",
                9,
                cap=(1, 1),
            )
            [
                g.lathe(
                    [(0.0155, -0.007), (0.0155, 0.007)], (x + a * 0.075, y - 0.052, 1.185 + b * 0.026), "brass", 9, cap=(1, 1)
                )
                for b in (-1, 1)
            ]
            [
                screw(g, (x + a * 0.075 + c * 0.014, y - 0.0852, z), (0, -1, 0), 0.0065, "brass")
                for z in (1.39, 0.98)
                for c in (0,)
            ]
            (
                [
                    g.pipe([(x + a * 0.075, y - 0.045, z0), (x + a * 0.075, y - 0.045, z1)], 0.0055, "brass", 6)
                    for z0, z1 in ((1.36, 1.42), (1.0, 1.36))
                ]
                if a > 5
                else None
            )
        q = random.Random(k + 20)
        for i in range(3):
            blot(
                g,
                (x + q.choice((-1, 1)) * 0.075 + q.uniform(-0.02, 0.02), f, 1.315 + q.uniform(-0.01, 0.02)),
                (0, -1, 0),
                q.uniform(0.014, 0.032),
                "ink_stain",
                11,
                k * 3 + i,
                1.5,
                0.0003 + 0.0002 * i,
            )
        boxchips(g, (0.30, 0.03, 0.52), (x, y - 0.03, 1.18), 4, 0.010, 0.006, k + 3)
        [screw(g, (x + a * 0.155, y - 0.030, 1.555), (0, -1, 0), 0.0045, "brass") for a in (-1, 1)]
        card(g, x + 0.20, 1.605, y - 0.0025, 0.060, 0.020, "LIVE", None, "sticker_white_paint", "ink_red", screws=0, seed=k)
    # doors of the lower part: hinges, turn locks, an inspection card
    for i, (a, b) in enumerate(((-1.05, -0.52), (-0.52, 0), (0, 0.52), (0.52, 1.05))):
        h = 1 if i % 2 else -1
        hx = (b - 0.03) if h > 0 else a + 0.03
        [g.lathe([(0.009, -0.045), (0.009, 0.045)], (hx, y - 0.006, z), "steel_worn", 7, cap=(1, 1)) for z in (0.22, 0.70)]
        lx = (a + 0.06) if h > 0 else b - 0.06
        g.lathe([(0.020, 0), (0.020, -0.006), (0.017, -0.009), (0, -0.009)][::-1], (lx, y, 0.45), "steel_worn", 14, "Y")
        g.box((0.030, 0.012, 0.007), (lx, y - 0.014, 0.45), "steel_worn", b=0.002, rot=(0, (0.0, 0.5, -0.1, 0.0)[i], 0))
        streaks(g, a + 0.05, b - 0.05, 0.20, y - 0.0015, 2, 0.10, 0.012, seed=i)
        chips(g, (a + 0.02, y, 0.13), (b - 0.02, y, 0.13), (0, -1, 0), (0, 0, -1), 5, 0.020, 0.004, seed=i + 11)
    s = hung(g, -0.26, 0.42, y - 0.004, 0.04, 0.12, 0.17, None, 5, 0.7)
    s.body("paper_yellow")
    s.type("INSPECTED", -0.052, 0.066, 0.0095, bold=0.16)
    s.table(
        -0.052,
        0.052,
        (0.050, 0.050),
        (("DATE", "NAME"), ("MAR 85", "Oakes"), ("SEP 85", "Oakes"), ("MAR 86", "Oakes"), ("SEP 87", "")),
        0.0165,
        0.0072,
        hand=(0, 1),
    )
    s.hand("4 hums at night", -0.052, -0.062, 0.0085, "ink_red")
    screw(g, (-0.262, y - 0.005, 0.498), (0, -1, 0), 0.004, "brass")
    chips(g, (-W / 2, y, H), (W / 2, y, H), (0, -1, 0), (0, 0, 1), 12, 0.018, 0.012, seed=2)
    [chips(g, (a * W / 2, y, 0.1), (a * W / 2, y, H), (0, -1, 0), (a, 0, 0), 10, 0.018, 0.012, seed=5 + a) for a in (-1, 1)]
    [
        g.lathe([(0.05, H - 0.002), (0.05, H + 0.020), (0.042, H + 0.026)], (x, 0.02, 0), "steel_worn", 10)
        for x in (-0.8, -0.6, -0.4, 0.5, 0.7)
    ]
    [g.box((0.36, 0.012, 0.02), (s * 0.78, y - 0.004, 0.28 + 0.05 * k), "steel_dark") for s in (-1, 1) for k in range(5)]
    [g.pipe([(x, 0.02, H - 0.02), (x, 0.02, 2.68)], 0.035, "steel_worn", 8) for x in (-0.8, -0.6, -0.4, 0.5, 0.7)]
    col("col_a", (W, D + 0.1, H), (0, 0, H / 2))
    done(
        g,
        "breaker_panel",
        11500,
        views=("front", "face"),
        shots=[shot("switch", (-0.35, -1.15, 1.5), (-0.5, -0.1, 1.35)), shot("low", (0.35, -1.0, 0.7), (0, -0.1, 0.5))],
    )


def hospital_bed():
    """Iron hospital bed: enamelled tube ends, spring frame with a crank, mattress worn hollow, sheet drawn half back, leather straps."""
    g = new(0.55)
    L, W = 2.0, 0.88
    q = random.Random(5)
    for s, h in ((-1, 1.05), (1, 0.80)):
        y = s * L / 2
        g.pipe(
            [
                (-W / 2, y, 0.12),
                (-W / 2, y, h - 0.09),
                (-W / 2 + 0.027, y, h - 0.027),
                (-W / 2 + 0.09, y, h),
                (W / 2 - 0.09, y, h),
                (W / 2 - 0.027, y, h - 0.027),
                (W / 2, y, h - 0.09),
                (W / 2, y, 0.12),
            ],
            0.017,
            "enamel",
            8,
        )
        [g.pipe([(x, y, 0.42), (x, y, h)], 0.008, "enamel", 6) for x in (-0.26, -0.09, 0.09, 0.26)]
        g.pipe([(-W / 2, y, 0.42), (W / 2, y, 0.42)], 0.014, "enamel", 6)
        g.pipe([(-W / 2, y, 0.20), (W / 2, y, 0.20)], 0.011, "enamel", 6)
        for x in (-1, 1):
            X = x * W / 2
            g.lathe(
                [(0.055, -0.012), (0.058, -0.006), (0.058, 0.006), (0.055, 0.012)],
                (X, y + 0.0, 0.058),
                "rubber",
                14,
                "X",
                cap=(1, 1),
            )
            g.lathe([(0.030, -0.016), (0.030, 0.016)], (X, y, 0.058), "steel_worn", 10, "X", cap=(1, 1))
            [g.box((0.004, 0.026, 0.085), (X + a * 0.020, y, 0.088), "steel_worn") for a in (-1, 1)]
            g.lathe([(0.022, 0.118), (0.022, 0.135), (0.018, 0.14)], (X, y, 0), "steel_worn", 9, cap=(1, 1))
            for z, r in ((h - 0.30, 0.019), (0.42, 0.022)):
                g.lathe([(r, -0.014), (r + 0.001, 0), (r, 0.014)], (X, y, z), "enamel", 9)
            [
                blot(
                    g,
                    (X + q.uniform(-0.004, 0.004), y + s * 0.0168, z),
                    (0, s, 0),
                    q.uniform(0.006, 0.012),
                    "bare_steel" if k else "rust_spot",
                    6,
                    k + z * 9,
                    1.8,
                )
                for k, z in enumerate((h - 0.14, 0.52, 0.33))
            ]
    for x in (-1, 1):
        X = x * (W / 2 - 0.022)
        g.box((0.004, L - 0.04, 0.055), (X, 0, 0.44), "enamel", cut=0.7)
        g.box((0.026, L - 0.04, 0.004), (X - x * 0.012, 0, 0.415), "enamel", cut=0.7)
        chips(g, (X + x * 0.002, -0.8, 0.4675), (X + x * 0.002, 0.8, 0.4675), (0, 0, 1), (x, 0, 0), 7, 0.03, 0, seed=x + 3)
    for i in range(9):
        g.pipe(
            [(-W / 2 + 0.03, -L / 2 + 0.14 + 0.215 * i, 0.445), (W / 2 - 0.03, -L / 2 + 0.14 + 0.215 * i, 0.445)],
            0.004,
            "steel_worn",
            4,
            cap=False,
        )
    g.pipe([(0, -L / 2 + 0.09, 0.36), (0, -L / 2 + 0.44, 0.36)], 0.009, "steel_worn", 6)
    g.pipe([(0, -L / 2 + 0.09, 0.36), (0, -L / 2 + 0.09, 0.27), (0, -L / 2 + 0.05, 0.27)], 0.008, "steel_worn", 6)
    g.lathe([(0.012, -0.075), (0.014, -0.04), (0.012, 0)], (0, -L / 2 + 0.055, 0.27), "plastic_black", 8, "Y", cap=(1, 1))
    g.lathe([(0.016, -0.015), (0.016, 0.015)], (0, -L / 2 + 0.11, 0.36), "steel_worn", 8, "Y", cap=(1, 1))  # crank
    hw = W / 2 - 0.04
    y0, y1 = -L / 2 + 0.04, L / 2 - 0.04

    def top(x, y):  # the mattress, with a hollow where people lay
        e = max(0, 1 - (hw - abs(x)) / 0.05) ** 2 + max(0, 1 - min(y - y0, y1 - y) / 0.05) ** 2
        return (
            0.618
            + 0.010 * nz(x * 9, y * 7)
            - 0.045 * math.exp(-((x / 0.21) ** 2)) * (1 if y > y0 + 0.2 else 0.5)
            - 0.028 * min(1, e)
        )

    xs = [-hw, -hw + 0.015, -hw + 0.05] + [-0.28 + 0.07 * i for i in range(9)] + [hw - 0.05, hw - 0.015, hw]
    ys = [y0, y0 + 0.015, y0 + 0.05] + [y0 + 0.05 + (y1 - y0 - 0.1) * i / 15 for i in range(1, 15)] + [y1 - 0.05, y1 - 0.015, y1]
    rows = [[(x, y, top(x, y)) for x in xs] for y in ys]
    g.strip(rows, "mattress_fabric", True)
    for sx in (-1, 1):
        g.strip(
            [[(sx * (hw + 0.006 * math.sin(k * 1.1)), y, z) for k, y in enumerate(ys)][::-sx] for z in (0.468, 0.53)]
            + [[(sx * hw, y, top(hw, y)) for y in ys][::-sx]],
            "mattress_fabric",
            True,
        )
    for sy, yy in ((-1, y0), (1, y1)):
        g.strip(
            [[(x, yy, z) for x in xs][::-sy] for z in (0.468, 0.53)] + [[(x, yy, top(x, yy)) for x in xs][::-sy]],
            "mattress_fabric",
            True,
        )
    for z in (0.475, 0.588):
        g.pipe(
            [
                (-hw - 0.003, y0 - 0.003, z),
                (hw + 0.003, y0 - 0.003, z),
                (hw + 0.003, y1 + 0.003, z),
                (-hw - 0.003, y1 + 0.003, z),
            ],
            0.005,
            "linen_fabric",
            4,
            closed=True,
        )  # piping of the ticking
    aged(
        lambda p, n, s, c: (
            lerp(
                c,
                (c[0] * 0.62, c[1] * 0.50, c[2] * 0.34),
                max(
                    0,
                    min(
                        0.8,
                        1.5 * math.exp(-(((p.x - 0.03) / 0.17) ** 2) - ((p.y - 0.12) / 0.30) ** 2) * (0.7 + nz(p.x * 9, p.y * 9)),
                    ),
                ),
            )
            if s == 11 and p.z < 0.66 and n.z > 0.6 and p.y > -0.22 and p.y < 0.52
            else None
        )
    )
    # sheet: one skin from the hem on the left, over the mattress, to the hem on the right; tucked under at the foot, thrown back at the hips
    fold = (
        lambda x, y: 0.008
        + 0.010 * (0.5 + 0.5 * math.sin(x * 15 + y * 9 + 3 * nz(x * 3, y * 3)))
        + 0.012 * max(0, math.sin(y * 17 + x * 5 + 2 * nz(x * 4, y * 2, 5))) * (0.3 + 0.7 * min(1, (y - y0) / 0.3))
    )
    sy = [y0 - 0.012, y0 - 0.013, y0 - 0.010] + [y0 + 0.012 + 0.80 * i / 15 for i in range(16)]
    R = []
    for j, y in enumerate(sy):
        r = []
        ty = max(y, y0 + 0.004)
        drop = (0.47, 0.53, None)[j] if j < 3 else None
        wv = lambda sd: 0.012 * math.sin(y * 21 + sd) + 0.006 * math.sin(y * 47 + sd)
        hem = 0.39 + 0.018 * math.sin(y * 8) + 0.03 * nz(y * 4, 2)
        for k, x in enumerate((-hw - 0.013, -hw - 0.014, -hw - 0.012)):
            r.append(
                (
                    x - abs(wv(1)) * (1 - 0.4 * k) - 0.003,
                    y,
                    (hem, 0.49, top(-hw, ty) - 0.004)[k] if drop is None else max(drop, 0.45),
                )
            )
        for x in [-hw + 0.012, -hw + 0.05] + [-0.30 + 0.05 * i for i in range(13)] + [hw - 0.05, hw - 0.012]:
            r.append((x, y, (top(x, ty) + fold(x, y) * (1 if abs(x) < hw - 0.03 else 0.6)) if drop is None else drop))
        for k, x in enumerate((hw + 0.012, hw + 0.014, hw + 0.013)):
            r.append(
                (
                    x + abs(wv(4)) * (0.2 + 0.4 * k) + 0.003,
                    y,
                    (top(hw, ty) - 0.004, 0.49, hem)[k] if drop is None else max(drop, 0.45),
                )
            )
        R.append(r)
    lip = [
        [
            (x, y + 0.05 * math.sin(k * 0.35) - 0.0, z + 0.016 * (1 if 2 < k < len(R[0]) - 3 else 0))
            for k, (x, y, z) in enumerate(R[-1])
        ],
        [
            (
                x * 1.0,
                y - 0.14 + 0.05 * math.sin(k * 0.35) + 0.02 * math.sin(k * 1.3),
                z + (0.022 if 2 < k < len(R[0]) - 3 else 0),
            )
            for k, (x, y, z) in enumerate(R[-1])
        ],
    ]  # the turned-down edge
    g.strip(R + lip, "linen_fabric", True)
    rows = [
        [
            (
                -0.27 + 0.54 * i / 12,
                L / 2 - 0.43 + 0.34 * j / 8,
                top(0, 0.7)
                + 0.012
                + 0.105 * (max(0, 1 - abs(2 * i / 12 - 1) ** 3.2) * max(0, 1 - abs(2 * j / 8 - 1) ** 3.2)) ** 0.5
                - 0.030 * math.exp(-(((i - 6) / 2.6) ** 2) - ((j - 3.6) / 2.2) ** 2)
                + 0.006 * nz(i * 0.8, j * 0.9, 3),
            )
            for i in range(13)
        ]
        for j in range(9)
    ]
    g.strip(rows, "linen_fabric", True)  # pillow, a head's hollow in it

    def over(x, y):
        z = top(max(-hw + 0.02, min(hw - 0.02, x)), y)
        return z + (fold(x, y) + (0.030 if y > -0.32 else 0.006) if y < -0.10 else 0.005)

    for y, a in ((0.38, 0), (-0.18, 1)):  # leather straps with buckles, one open
        xe = hw + 0.034
        X = [-xe, -xe, -hw - 0.02] + [-0.36 + 0.06 * i for i in range(13)] + [hw + 0.02, xe, xe]
        n = len(X) if a else 9
        rows = [
            [
                (
                    X[i],
                    y + 0.024 * e + (0 if a else 0.012 * max(0, i - 3)),
                    (
                        (0.43, 0.52, None)[i]
                        if i < 2
                        else (
                            (0.52, 0.43)[i - len(X) + 2]
                            if i >= len(X) - 2
                            else over(X[i], y) + (0.004 if abs(X[i]) < hw else -0.012)
                        )
                    ),
                )
                for i in range(n)
            ]
            for e in (-1, 1)
        ]
        g.strip(rows, "strap_leather")
        cx = -0.02 if a else X[8]
        cy = y + (0 if a else 0.06)
        cz = over(cx, cy) + 0.010
        f = [
            (cx - 0.028, cy - 0.034, cz),
            (cx + 0.028, cy - 0.034, cz),
            (cx + 0.028, cy + 0.034, cz),
            (cx - 0.028, cy + 0.034, cz),
        ]
        g.pipe(f, 0.0035, "steel_worn", 5, closed=True)
        g.pipe([(cx - 0.028, cy, cz + 0.002), (cx + 0.030, cy + 0.002, cz + 0.004)], 0.0025, "steel_worn", 4)
        if a:
            for k in range(4):
                blot(g, (0.06 + 0.028 * k, y, over(0.06 + 0.028 * k, y) + 0.005), (0, 0, 1), 0.0035, "black_crackle", 6, k)
        else:
            rows = [
                [(X[-1] - 0.0, 0.38 + 0.024 * e - 0.004 * i, z) for i, z in enumerate((0.52, 0.46, 0.40, 0.31))] for e in (1, -1)
            ]
            g.strip(rows, "strap_leather")
            g.strip(
                [
                    [(X[-1] - 0.02, 0.38 + 0.024 * e, over(hw - 0.03, 0.38) - 0.01), (X[-1], 0.38 + 0.024 * e, 0.52)]
                    for e in (1, -1)
                ],
                "strap_leather",
            )
    # card holder at the foot
    g.box((0.15, 0.004, 0.10), (0.0, -L / 2 - 0.020, 0.86), "steel_worn", b=0.001)
    c = hung(g, 0, 0.86, -L / 2 - 0.0225, 0, 0.132, 0.082, old=0.5)
    c.body("paper_white")
    c.type("SLEEP LABORATORY", 0, 0.027, 0.0062, align="C")
    [c.rule(-0.055, 0.012 - 0.017 * k, 0.055, 0.012 - 0.017 * k) for k in range(3)]
    c.type("BED", -0.054, 0.0145, 0.005)
    c.type("NIGHT", -0.054, -0.0025, 0.005)
    c.hand("no visitors", -0.02, -0.0205, 0.008)
    col("col_a", (W, L, 0.75), (0, 0, 0.37))
    done(
        g,
        "hospital_bed",
        6000,
        views=("front", "face"),
        shots=[shot("foot", (0.9, -2.0, 1.35), (0.1, -0.6, 0.6)), shot("head", (1.1, 0.1, 1.4), (0, 0.5, 0.6))],
    )


def eeg():
    g = new(0.45)
    W, D = 1.15, 0.62
    for s in (-1, 1):
        g.box((0.40, D, 0.78), (s * (W / 2 - 0.20), 0, 0.41), "cream", b=0.012, cut=0.4)
        [g.box((0.16, 0.008, 0.010), (s * (W / 2 - 0.20), -D / 2 - 0.002, 0.66 - 0.03 * k), "steel_dark") for k in range(4)]
        g.box((0.02, 0.022, 0.12), (s * (W / 2 - 0.36), -D / 2 - 0.012, 0.52), "plastic_black", b=0.004)
    g.box((W, D, 0.05), (0, 0, 0.825), "steel_worn", b=0.008, cut=0.5)
    g.box((0.34, D - 0.06, 0.7), (0, 0.02, 0.40), "plastic_black")
    g.box((W - 0.06, 0.18, 0.36), (0, 0.20, 1.02), "cream", b=0.01, cut=0.4)
    g.box((W - 0.12, 0.006, 0.28), (0, 0.107, 1.03), "steel_dark")
    for r in range(2):
        for c in range(9):
            knob(g, (-0.45 + 0.112 * c, 0.104, 1.10 - 0.13 * r), "plastic_black", 0.024, 0.028)
            g.box((0.004, 0.004, 0.02), (-0.45 + 0.112 * c, 0.074, 1.118 - 0.13 * r), "enamel")
    [g.lathe([(0.007, -0.01), (0.007, 0)], (-0.45 + 0.112 * c, 0.104, 1.165), "red_paint", 6, "Y", cap=(1, 0)) for c in range(9)]
    rows = []
    # the paper runs over the desk and down into a pile on the floor
    for y, z in (
        (0.06, 0.856),
        (-0.10, 0.858),
        (-0.24, 0.858),
        (-0.31, 0.85),
        (-0.345, 0.80),
        (-0.36, 0.62),
        (-0.40, 0.35),
        (-0.46, 0.10),
        (-0.52, 0.03),
    ):
        rows.append([(x, y, z) for x in (-0.05, 0.20, 0.45)])
    g.strip(rows, "paper", False)
    for ch in range(8):
        x0 = -0.02 + 0.058 * ch
        P = [
            (x0 + 0.017 * math.sin(i * 2.1 + ch * 1.7) * math.sin(i * 0.37 + ch) * (i < 27), 0.05 - 0.36 * i / 40, 0.8590)
            for i in range(29)
        ] + [
            (x0, y_, z_)
            for y_, z_ in (
                (-0.24, 0.8590),
                (-0.3108, 0.8512),
                (-0.3462, 0.8006),
                (-0.3612, 0.62),
                (-0.4012, 0.3503),
                (-0.4611, 0.1005),
            )
        ]
        g.strip([[(x - 0.0014, y, z) for x, y, z in P], [(x + 0.0014, y, z) for x, y, z in P]], "ink")
        g.pipe([(x0 - 0.03, 0.09, 0.885), (x0, 0.05 - 0.36 * 0 - 0.0, 0.864)], 0.003, "steel", 4)
    for i in range(7):
        a = 0.05 * (i % 3 - 1)
        g.box((0.50, 0.30, 0.012), (0.20 + 0.01 * (i % 2), -0.62, 0.008 + 0.013 * i), "paper", rot=(0, 0, a))
    # printed panel, plate, switches, screws, rack handles
    s = hung(g, 0, 1.03, 0.1035, 0, W - 0.12, 0.28)
    s.l = 0.0003
    E_ = ("FRONT L", "FRONT R", "SIDE L", "SIDE R", "TOP", "BACK L", "BACK R", "EYE", "HEART")
    for c in range(9):
        x = -0.45 + 0.112 * c
        s.type(E_[c], x, 0.111, 0.0074, "sticker_white_paint", mono=False, align="C", bold=0.15, wob=0)
        s.type("GAIN", x, 0.028, 0.0052, "print_light", mono=False, align="C", wob=0)
        s.type("FILTER", x, -0.102, 0.0052, "print_light", mono=False, align="C", wob=0)
        for r in range(2):
            for i in range(7):
                a = math.radians(210 - 40 * i)
                u, v = x + 0.031 * math.cos(a), (0.07 - 0.13 * r) + 0.031 * math.sin(a)
                s.ink([(u, v), (x + 0.036 * math.cos(a), (0.07 - 0.13 * r) + 0.036 * math.sin(a))], 0.0011, "print_light")
        if c:
            s.rule(x - 0.056, -0.125, x - 0.056, 0.125, 0.0008, "print_mid")
    [screw(g, (a * (W / 2 - 0.072), 0.104, 1.03 + b * 0.128), (0, -1, 0), 0.005, "steel") for a in (-1, 1) for b in (-1, 1)]
    card(g, 0, 1.187, 0.1095, 0.36, 0.020, "BRAIN WAVE RECORDER   8 CHANNELS", None, "sticker_white_paint", "ink", screws=0)
    [
        cable(
            g,
            [
                (a * (W / 2 - 0.012), 0.107, 0.93),
                (a * (W / 2 - 0.012), 0.080, 0.94),
                (a * (W / 2 - 0.012), 0.078, 1.03),
                (a * (W / 2 - 0.012), 0.080, 1.12),
                (a * (W / 2 - 0.012), 0.107, 1.13),
            ],
            0.0055,
            "chrome_bright",
            6,
            2,
        )
        for a in (-1, 1)
    ]
    s = flat(g, -0.40, 0.0, 0.8508, 0, 0.30, 0.4)
    s.l = 0.0004
    [g.box((0.030, 0.022, 0.008), (-0.52 + 0.05 * k, 0.055, 0.854), "bakelite_plastic", b=0.002) for k in range(5)]
    [
        g.box(
            (0.012, 0.014, 0.012), (-0.52 + 0.05 * k, 0.055, 0.862), "print_light", b=0.002, rot=((-0.3, 0.3)[k in (1, 3)], 0, 0)
        )
        for k in range(5)
    ]
    [
        s.type(t, -0.12 + 0.05 * k, 0.030, 0.0055, "ink", mono=False, align="C", bold=0.15, wob=0)
        for k, t in enumerate(("MAINS", "PAPER", "PENS", "LAMP", "MARK"))
    ]
    for k, t in enumerate(("15", "30", "60")):
        g.lathe([(0.009, 0.850), (0.0085, 0.860), (0, 0.861)], (-0.50 + 0.04 * k, 0.0, 0), ("cream", "cream", "red_paint")[k], 10)
        s.type(t, -0.10 + 0.04 * k, -0.024, 0.0060, "ink", mono=False, align="C", bold=0.15, wob=0)
    s.type("MM / SEC", -0.06, -0.036, 0.0050, "ink", mono=False, align="C", wob=0)
    for a, L in (-1, ("CABLES", "PASTE", "LAMPS")), (1, ("PAPER", "PENS", "NIGHTS")):
        x = a * (W / 2 - 0.20)
        [g.box((0.385, 0.003, 0.003), (x, -D / 2 - 0.0005, z), "steel_dark") for z in (0.75,)]
        [holder(g, x + 0.02, -D / 2 - 0.001, 0.35 - 0.0 * k, L[2], 0.09, 0.026, seed=3) for k in (0,)]
        boxchips(g, (0.40, D, 0.78), (x, 0, 0.41), 6, 0.009, 0.012, a + 4, "tfflfrbf")
        streaks(g, x - 0.18, x + 0.18, 0.62, -D / 2 - 0.0008, 3, 0.16, 0.010, seed=a + 7)
    # ruled chart, time marks, what the night watch wrote
    for i in range(12):
        v = 0.045 - 0.028 * i
        g.quad((-0.048, v, 0.8587), (0.448, v, 0.8587), (0.448, v + 0.0006, 0.8587), (-0.048, v + 0.0006, 0.8587), "ink_line")
    s = flat(g, 0.20, -0.10, 0.8589, 0, 0.5, 0.3)
    s.l = 0.0005
    s.hand("03:20", -0.235, -0.115, 0.0135, "ink_red")
    s.ink([(-0.24, -0.095), (0.23, -0.095)], 0.0012, "ink_red")
    s.hand("all eight stop at once", -0.13, -0.118, 0.0110, "ink_red")
    s = flat(g, 0.21, -0.62, 0.1004, 0.0, 0.50, 0.30, None, 4, 0.5)
    s.body("paper_white", 3, 2)
    [
        s.ink(
            [
                (-0.24 + 0.008 * i, 0.115 - 0.032 * c + 0.009 * math.sin(i * 1.9 + c * 1.3) * math.sin(i * 0.31 + c))
                for i in range(48)
            ],
            0.0010,
            "ink",
        )
        for c in range(6)
    ]
    s.type("SUBJECT 7   NIGHT 30", -0.24, -0.135, 0.0100, bold=0.15)
    for i in range(5):
        a = 0.05 * (i % 3 - 1)
        g.box((0.49, 0.004, 0.0012), (0.20 + 0.01 * (i % 2), -0.7702, 0.014 + 0.018 * i), "paper_dark")
    # head box: eight sockets, leads that end in little cups
    g.box((0.15, 0.085, 0.040), (-0.37, -0.19, 0.871), "cream_dark_paint", b=0.005)
    s = flat(g, -0.37, -0.19, 0.8912, 0, 0.15, 0.085)
    s.l = 0.0003
    s.type("HEAD BOX", 0, 0.029, 0.0070, "ink", mono=False, align="C", bold=0.15, wob=0)
    C_ = (
        "card_red",
        "card_blue",
        "sticker_yellow_paint",
        "card_green",
        "sticker_white_paint",
        "print_dark",
        "card_red",
        "card_blue",
    )
    for k in range(8):
        x = -0.415 + 0.030 * (k % 4)
        yy = -0.182 - 0.022 * (k // 4)
        g.lathe([(0.0050, 0.891), (0.0050, 0.898), (0.0, 0.8985)], (x, yy, 0), C_[k], 7)
        cable(
            g,
            [
                (x, yy, 0.898),
                (x - 0.005, yy - 0.010, 0.918),
                (x - 0.02 - 0.012 * k, -0.27 - 0.008 * k, 0.875),
                (-0.46 - 0.010 * k, -0.335, 0.850),
                (-0.475 - 0.012 * k, -0.345, 0.72 - 0.022 * k),
            ],
            0.0016,
            C_[k],
            3,
            3,
        )
        g.lathe(
            [(0.0055, 0), (0.0045, -0.003), (0, -0.004)][::-1], (-0.475 - 0.012 * k, -0.345, 0.718 - 0.022 * k), "brass_bright", 7
        )
    q = random.Random(4)
    [
        g.pipe(
            [
                (-0.35 + 0.02 * i, 0.30, 1.12),
                (-0.5 - 0.05 * i, 0.36, 0.9 + 0.03 * i),
                (-0.75 - 0.03 * i, 0.32, 0.55),
                (-0.80, 0.2 - 0.03 * i, 0.05),
            ],
            0.004,
            ("red_paint", "ink", "stripe_yellow_paint", "cab_blue", "enamel")[i % 5],
            4,
        )
        for i in range(7)
    ]
    marker("at_log", (-0.36, -0.15, 0.855))
    col("col_a", (W, D, 0.86), (0, 0, 0.43))
    col("col_b", (W, 0.22, 1.25), (0, 0.2, 0.62))
    done(
        g,
        "eeg",
        9500,
        views=("front", "face"),
        shots=[shot("panel", (-0.25, -0.75, 1.35), (-0.2, 0.1, 1.0)), shot("paper", (0.35, -1.15, 1.45), (0.15, -0.2, 0.75))],
    )


def fume_hood():
    g = new(0.6)
    W, D, H = 1.8, 0.86, 2.35
    g.box((W, D, 0.84), (0, 0, 0.44), "cab_grey", b=0.008, cut=0.6)
    [drawer(g, -W / 2 + 0.2 + 0.35 * k + 0.0, -D / 2 - 0.008, 0.45, 0.33, 0.70, "cab_green") for k in range(5)]
    g.box((W + 0.04, D + 0.04, 0.05), (0, 0, 0.90), "top_black", b=0.01, cut=0.6)
    for s in (-1, 1):
        g.box((0.08, D, H - 0.92), (s * (W / 2 - 0.04), 0, (H + 0.92) / 2), "cab_grey", b=0.006, cut=0.5)
    g.box((W, 0.04, H - 0.92), (0, D / 2 - 0.02, (H + 0.92) / 2), "enamel", cut=0.5)
    g.box((W, D, 0.42), (0, 0, H - 0.21), "cab_grey", b=0.008, cut=0.6)
    g.box((W - 0.16, 0.012, 0.70), (0, -D / 2 + 0.05, 1.62), "glass")
    g.box((W - 0.16, 0.03, 0.035), (0, -D / 2 + 0.05, 1.27), "steel_worn", b=0.004)
    g.box((W - 0.16, 0.012, 0.02), (0, -D / 2 + 0.05, 1.62), "steel_worn")
    g.pipe([(0, 0.1, H), (0, 0.1, 2.95)], 0.16, "steel_worn", 14)
    [
        knob(g, (x, -D / 2 - 0.022, 0.905), c, 0.016, 0.03)
        for x, c in ((-0.6, "red_paint"), (-0.5, "stripe_yellow_paint"), (-0.4, "cab_blue"), (0.5, "red_paint"))
    ]
    bottle(g, -0.55, 0.18, 0.925, 0.07, 0.28, "amber_glass")
    bottle(g, -0.36, 0.22, 0.925, 0.05, 0.2, "clear_jar")
    g.lathe([(0.12, 0), (0.14, 0.04), (0.15, 0.17), (0.155, 0.18)], (0.18, 0.05, 0.925), "enamel", 16, cap=(1, 0))
    g.lathe([(0.145, 0.13), (0.0, 0.13)], (0.18, 0.05, 0.925), "flesh_dark", 16)
    q = random.Random(3)
    for i in range(16):
        a = q.random() * 6.28
        r = 0.12 * q.random()
        p = (0.18 + r * math.cos(a), 0.05 + r * math.sin(a), 1.05)
        t = (p[0] * 1.0 + 0.05 * math.cos(a), p[1] + 0.05 * math.sin(a), 1.12 + 0.14 * q.random())
        g.pipe([p, t], 0.004, "flesh_dark", 4, cap=False)
        g.lathe([(0.0, 0.03), (0.016, 0.018), (0.02, 0.0), (0.012, -0.012), (0, -0.016)], t, "flesh_a" if i % 3 else "flesh_b", 7)
    y = -D / 2
    card(g, -0.47, 2.27, y - 0.001, 0.42, 0.060, "FUME HOOD  1", None, "sticker_white_paint", "ink", screws=1)
    card(g, -0.02, 2.262, y - 0.001, 0.30, 0.052, "KEEP THE GLASS BELOW\nTHE RED LINE", None, "stripe_yellow_paint", "ink")
    for s_ in (-1, 1):
        (
            g.quad(
                (s_ * (W / 2 - 0.075), y - 0.0008, 1.50),
                (s_ * (W / 2 - 0.005), y - 0.0008, 1.50),
                (s_ * (W / 2 - 0.005), y - 0.0008, 1.512),
                (s_ * (W / 2 - 0.075), y - 0.0008, 1.512),
                "ink_red",
            )
            if s_ > 0
            else g.quad(
                (-W / 2 + 0.005, y - 0.0008, 1.50),
                (-W / 2 + 0.075, y - 0.0008, 1.50),
                (-W / 2 + 0.075, y - 0.0008, 1.512),
                (-W / 2 + 0.005, y - 0.0008, 1.512),
                "ink_red",
            )
        )
    s = hung(g, 0.60, 2.06, y - 0.0032, 0, 0.24, 0.24)
    gauge(g, (0.66, y - 0.004, 2.13), 0.062, 160)
    s = hung(g, 0.66, 2.13, y - 0.0238, 0, 0.12, 0.12)
    s.l = 0.0002
    s.type("AIR", 0, -0.032, 0.0115, "ink", mono=False, align="C", bold=0.15, wob=0)
    g.box((0.10, 0.012, 0.06), (0.45, y - 0.005, 2.13), "bakelite_plastic", b=0.003)
    [
        (
            g.box(
                (0.020, 0.014, 0.028),
                (0.43 + 0.04 * k, y - 0.015, 2.133),
                ("print_light", "red_worn_paint")[k],
                b=0.003,
                rot=((-0.3, 0.3)[k], 0, 0),
            )
        )
        for k in range(2)
    ]
    card(g, 0.45, 2.085, y - 0.001, 0.10, 0.014, "FAN    LAMP", None, None)
    # sash: cords over pulleys, two finger pulls, wire in the glass, dirt
    [
        g.pipe([(s_ * (W / 2 - 0.10), y + 0.045, 1.28), (s_ * (W / 2 - 0.10), y + 0.045, 1.96)], 0.0025, "steel_worn", 4)
        for s_ in (-1, 1)
    ]
    [g.box((0.16, 0.022, 0.016), (x, y + 0.028, 1.272), "steel_worn", b=0.004) for x in (-0.45, 0.45)]
    [g.box((0.014, 0.026, 0.72), (s_ * (W / 2 - 0.087), y + 0.045, 1.62), "steel_worn") for s_ in (-1, 1)]
    s = hung(g, 0.20, 1.62, y + 0.0435, 0, 1.4, 0.6)
    s.l = 0.0004
    s.hand("it opened the glass by itself", -0.60, -0.20, 0.030, "ink_red", rot=0.03)
    q = random.Random(9)
    [
        blot(
            g,
            (q.uniform(-0.7, 0.7), y + 0.0436, q.uniform(1.32, 1.60)),
            (0, -1, 0),
            q.uniform(0.012, 0.030),
            "print_mid",
            10,
            i,
            1.3,
        )
        for i in range(5)
    ]
    for x, t in ((-0.6, "GAS"), (-0.5, "AIR"), (-0.4, "WATER"), (0.5, "DRAIN")):
        card(g, x, 0.876, y - 0.0205, 0.060, 0.016, t, None, "sticker_white_paint", "ink")
    for k in range(5):
        x = -W / 2 + 0.2 + 0.35 * k
        f = y - 0.0175
        holder(g, x, f, 0.735, ("CLOTHS", "ACID", "DISHES", "", "WASTE")[k] or "EMPTY", 0.08, 0.024, seed=k)
        boxchips(g, (0.33, 0.018, 0.70), (x, y - 0.008, 0.45), 6, 0.016, 0.004, k + 2, "tfflfrbf")
        [g.lathe([(0.006, -0.025), (0.006, 0.025)], (x - 0.158, f - 0.001, z), "steel_worn", 7, cap=(1, 1)) for z in (0.20, 0.70)]
        streaks(g, x - 0.13, x + 0.13, 0.40, f - 0.0008, 2, 0.20, 0.012, seed=k + 4)
    chips(g, (-W / 2, y, H), (W / 2, y, H), (0, -1, 0), (0, 0, 1), 8, 0.018, 0.008, seed=1)
    [chips(g, (s_ * W / 2, y, 1.0), (s_ * W / 2, y, H), (0, -1, 0), (s_, 0, 0), 8, 0.018, 0.008, seed=6 + s_) for s_ in (-1, 1)]
    [screw(g, (s_ * (W / 2 - 0.04), y, z), (0, -1, 0), 0.007, "steel_worn") for s_ in (-1, 1) for z in (1.0, 1.42, 1.85)]
    for z, r in ((H + 0.012, 0.185), (2.62, 0.170)):
        g.lathe([(r, z - 0.012), (r, z + 0.012)], (0, 0.1, 0), "steel_worn", 14, cap=(1, 1))
    label(g, -0.55, 0.18, 1.010, 0.0715, 0.10, 0.075, ("FORMALIN", "10 %"), 0.014, seed=2)
    label(g, -0.36, 0.22, 0.99, 0.0512, 0.075, 0.055, ("WATER",), 0.012, seed=3)
    q = random.Random(5)
    [
        blot(
            g,
            (0.18 + 0.24 * math.cos(a), 0.05 + 0.18 * math.sin(a), 0.9252),
            (0, 0, 1),
            q.uniform(0.02, 0.055),
            ("flesh_dark", "flesh_a", "ink_coffee")[i % 3],
            11,
            i,
            0.8,
            0.0004 + 0.0002 * i,
        )
        for i, a in enumerate((0.3, 1.6, 2.4, 3.6, 4.4, 5.5))
    ]
    [
        cable(
            g,
            [
                (0.18 + 0.14 * math.cos(a), 0.05 + 0.14 * math.sin(a), 1.09),
                (0.18 + 0.20 * math.cos(a), 0.05 + 0.17 * math.sin(a), 1.05),
                (0.18 + 0.21 * math.cos(a + 0.1), 0.05 + 0.18 * math.sin(a + 0.1), 0.94),
                (0.18 + 0.33 * math.cos(a + 0.25), 0.05 + 0.26 * math.sin(a + 0.25), 0.928),
            ],
            0.005,
            "flesh_dark",
            5,
            3,
        )
        for a in (0.5, 2.5, 3.5, 5.3)
    ]
    col("col_a", (W, D, H), (0, 0, H / 2))
    done(g, "fume_hood", 8000, views=("front", "face"), shots=[shot("inside", (-0.1, -1.5, 1.45), (0, 0, 1.2))])


def shelf_unit():
    g = new(0.45)
    W, D, H = 1.2, 0.45, 1.95
    [
        g.box((0.035, 0.035, H), (x * (W / 2 - 0.018), y * (D / 2 - 0.018), H / 2), "steel_worn", cut=0.5)
        for x in (-1, 1)
        for y in (-1, 1)
    ]
    Z = (0.12, 0.58, 1.04, 1.50, 1.93)
    [g.box((W, D, 0.028), (0, 0, z), "steel_worn", b=0.004, cut=0.45) for z in Z]
    for s in (-1, 1):
        g.pipe([(s * W / 2, -D / 2, 0.2), (s * W / 2, D / 2, 1.8)], 0.006, "steel", 4)
    q = random.Random(9)
    n_ = j_ = 0
    BOXES = (
        ("film", "1 - 40"),
        ("lamps", "red"),
        ("forms",),
        ("shoes", "keep"),
        ("SUBJECT 5", "clothes"),
        ("wax", "drums"),
        ("tapes", "87"),
        ("toys", "sleep lab"),
    )
    for z in Z[:4]:
        x = -W / 2 + 0.12
        while x < W / 2 - 0.12:
            t = q.random()
            w = q.uniform(0.10, 0.30)
            if t < 0.45 and x + w < W / 2 - 0.05:
                h = q.uniform(0.12, 0.30)
                g.box(
                    (w, 0.30, h),
                    (x + w / 2 - 0.05, 0.0, z + 0.014 + h / 2),
                    "archive_carton",
                    rot=(0, 0, q.uniform(-0.02, 0.02)),
                    b=0.003,
                )
                s = hung(g, x + w / 2 - 0.05, z + 0.014 + h * 0.55, -0.1525, 0, min(0.13, w * 0.8), 0.052, None, int(x * 50), 0.7)
                s.body(("paper_white", "paper_old")[n_ % 2], 2, 1)
                t_ = BOXES[n_ % len(BOXES)]
                n_ += 1
                [
                    s.hand(l, 0, 0.006 - 0.021 * i, min(0.0140, min(0.13, w * 0.8) * 0.9 / (len(l) * 0.72)), "ink", align="C")
                    for i, l in enumerate(t_)
                ]
                g.box(
                    (w + 0.003, 0.303, min(0.035, h * 0.25)),
                    (x + w / 2 - 0.05, 0, z + 0.014 + h - 0.012),
                    "archive_lid_carton",
                    b=0.003,
                )
                tape(g, (x + w / 2 - 0.05, -0.1535, z + 0.014 + h - 0.035), (1, 0, 0), (0, 0, 1), 0.040, 0.05)
                x += w + 0.03
            elif t < 0.8:
                r = q.uniform(0.05, 0.075)
                h = q.uniform(0.18, 0.28)
                g.lathe([(r, 0), (r, h), (r * 0.9, h + 0.01)], (x, -0.05, z + 0.014), "glass", 12)
                g.lathe([(r * 0.95, 0.004), (r * 0.95, h * 0.72)], (x, -0.05, z + 0.014), "liquid_a", 12, cap=(1, 1))
                g.lathe([(r * 1.04, h), (r * 1.04, h + 0.025)], (x, -0.05, z + 0.014), "plastic_black", 12, cap=(1, 1))
                label(
                    g,
                    x,
                    -0.05,
                    z + 0.014 + h * 0.42,
                    r * 1.01,
                    r * 1.35,
                    0.050,
                    (("DAY 1", "SMALL"), ("DAY 9", "GROWS"), ("DAY 21", "AWAKE"), ("EMPTY",))[j_ % 4],
                    0.0125,
                    seed=j_,
                )
                j_ += 1
                [
                    g.lathe(
                        [(0, 0.022), (0.016, 0.014), (0.022, 0), (0.012, -0.016), (0, -0.02)],
                        (x + 0.3 * r * math.cos(a), -0.05 + 0.3 * r * math.sin(a), z + 0.014 + h * (0.18 + 0.16 * i)),
                        ("flesh_a", "flesh_dark")[i % 2],
                        7,
                    )
                    for i, a in enumerate((0.4, 2.6, 4.4))
                ]
                x += r * 2 + 0.05
            else:
                x += 0.12
    for a in (-1, 1):  # slotted posts, bolts, shelf cards
        for k in range(17):
            z = 0.08 + 0.11 * k
            x = a * (W / 2 - 0.018)
            g.box((0.008, 0.001, 0.034), (x, -D / 2 - 0.0004, z), "plastic_black")
        for z in Z:
            [
                screw(
                    g, (a * (W / 2 - 0.018) + e * 0.0, -D / 2 - 0.0006, z + e * 0.012 - 0.004), (0, -1, 0), 0.0065, "steel_worn"
                )
                for e in (0,)
            ]
            drip(g, (a * (W / 2 - 0.018) + 0.004, -D / 2 - 0.0008, z - 0.012), (0, -1, 0), 0.06, 0.008, seed=int(z * 50) + a)
    for z, t in zip(Z[:4], ("LAMPS AND TAPES", "SAMPLES 1986", "SAMPLES 1987", "CLOTHES")):
        card(g, -0.36, z - 0.001, -D / 2 - 0.0145 + 0.0140, 0.17, 0.021, t, None, "paper_old", "ink", seed=int(z * 9))
        chips(
            g,
            (-W / 2 + 0.05, -D / 2, z + 0.014),
            (W / 2 - 0.05, -D / 2, z + 0.014),
            (0, -1, 0),
            (0, 0, 1),
            4,
            0.016,
            0.004,
            "rust_spot",
            int(z * 31),
        )
    col("col_a", (W, D, H), (0, 0, H / 2))
    done(g, "shelf_unit", 7800, views=("front", "face"))


def bookcase():
    g = new(0.4)
    W, D, H = 1.3, 0.34, 2.0
    [g.box((0.03, D, H), (s * (W / 2 - 0.015), 0, H / 2), "wood", cut=0.5) for s in (-1, 1)]
    g.box((W, 0.015, H), (0, D / 2 - 0.01, H / 2), "wood_dark", cut=0.6)
    Z = (0.06, 0.44, 0.82, 1.20, 1.58, 1.985)
    n_ = 0
    SPINES = (
        "SLEEP",
        "LIGHT",
        "DREAMS",
        "VOICES",
        "NIGHT 1 - 9",
        "MOLD",
        "ECHO",
        "STATION",
        "THE EAR",
        "FEAR",
        "LAMPS",
        "REPORT 86",
        "REPORT 87",
        "CHILDREN",
        "MEMORY",
    )
    [g.box((W - 0.02, D, 0.026), (0, 0, z), "wood", cut=0.5) for z in Z]
    q = random.Random(12)
    for z in Z[:5]:
        x = -W / 2 + 0.05
        while x < W / 2 - 0.09:
            t = q.uniform(0.022, 0.055)
            h = q.uniform(0.21, 0.31)
            if q.random() < 0.08:
                x += q.uniform(0.05, 0.22)
                continue
            m = q.choice(("book_a", "book_b", "book_c", "book_d", "book_d", "archive_carton"))
            lean = q.uniform(-0.02, 0.02) if q.random() < 0.85 else 0.16
            g.box((t, 0.22, h), (x + t / 2, -0.02, z + 0.014 + h / 2), m, rot=(0, lean, 0))
            zc = z + 0.014 + h / 2
            up = lambda d: (x + t / 2 + d * math.sin(lean), -0.1307, zc + d * math.cos(lean))
            g.box(
                (t * 0.80, 0.0008, h * 0.24),
                up(h * 0.20),
                ("paper_old", "ink", "dial_face")[n_ % 3] if m != "ink" else "paper_old",
                rot=(0, lean, 0),
                skip="+y",
            )
            [
                g.box((t * 0.98, 0.0012, 0.0030), up(e), ("brass", "dial_face")[n_ % 2], rot=(0, lean, 0), skip="+y")
                for e in (h * 0.38, -h * 0.36, -h * 0.40)[: 1 + (n_ % 3) // 2]
            ]
            if t > 0.033:  # the title runs up the spine
                S_ = Sheet(
                    g,
                    (up(h * 0.20)[0], -0.1313, up(h * 0.20)[2]),
                    (math.sin(lean), 0, math.cos(lean)),
                    (-math.cos(lean), 0, math.sin(lean)),
                    h * 0.24,
                    t * 0.8,
                )
                S_.l = 0.0004
                T_ = SPINES[n_ % len(SPINES)]
                S_.type(
                    T_,
                    0,
                    -t * 0.17,
                    min(t * 0.36, h * 0.24 * 0.9 / (len(T_) * 0.80)),
                    "ink" if n_ % 3 != 1 else "dial_face",
                    mono=False,
                    align="C",
                    bold=0.15,
                    wob=0,
                )
            if n_ % 5 == 0:
                (
                    g.box(
                        (t * 0.86, 0.20, 0.003),
                        (x + t / 2 + h * 0.5 * math.sin(lean), -0.02, z + 0.014 + h * math.cos(lean) * 0.5 + h * 0.5 + 0.0005),
                        "paper_old",
                        skip="-z",
                    )
                    if lean < 0.05
                    else None
                )
            n_ += 1
            x += t + 0.003 + abs(lean) * (0.12 if abs(lean) < 0.05 else h * 0.95)
    for z, t in zip(Z[1:5], ("REPORTS", "THE MIND", "PHYSICS", "OLD LOGS")):
        holder(g, 0, -D / 2 - 0.0005, z - 0.001, t, 0.10, 0.018, seed=int(z * 9), m="brass")
    chips(
        g, (-W / 2, -D / 2, Z[5] + 0.013), (W / 2, -D / 2, Z[5] + 0.013), (0, -1, 0), (0, 0, 1), 7, 0.018, 0.002, "wood_pale", 3
    )
    [
        chips(g, (s * W / 2, -D / 2, 0.05), (s * W / 2, -D / 2, H), (0, -1, 0), (s, 0, 0), 8, 0.016, 0.002, "wood_pale", 5 + s)
        for s in (-1, 1)
    ]
    s = Sheet(g, (0.33, -0.158, Z[2] + 0.055), (0.98, -0.2, 0), (0, -0.30, 0.95), 0.13, 0.10, None, 3, 0.6)
    s.body("paper_yellow", 2, 2)
    s.hand("who moved\nthe red one?", -0.055, 0.022, 0.0125, "ink_red")
    [
        g.box(
            (0.20, 0.26, 0.012),
            (0.38 + 0.01 * k, 0.0, H + 0.004 + 0.012 * k),
            ("book_c", "paper_old", "book_a")[k],
            rot=(0, 0, 0.15 * k),
        )
        for k in range(3)
    ]
    col("col_a", (W, D, H), (0, 0, H / 2))
    done(g, "bookcase", 9200, views=("front", "face"), shots=[shot("spines", (0.15, -0.95, 1.45), (0.1, 0, 1.3))])


def cell():
    """The containment cell: a steel room with a thick window, like an altitude chamber. Front (window) -Y."""
    g = new(0.7)
    W, D, H = 3.6, 3.2, 2.75
    ww, wh, wz = 2.0, 1.25, 1.52
    dx = -1.25
    m = "paint_sealed"
    us = spans(-W / 2, W / 2, 0.5, -ww / 2 + 0.35, ww / 2 + 0.35, dx - 0.42, dx + 0.42)
    vs = spans(0, H, 0.5, wz - wh / 2, wz + wh / 2, 0.12, 2.05)
    inwin = lambda u, v: abs(u - 0.35) < ww / 2 and abs(v - wz) < wh / 2
    indoor = lambda u, v: abs(u - dx) < 0.42 and 0.12 < v < 2.05
    g.plate(
        us,
        vs,
        lambda u, v: not inwin(u, v) and not indoor(u, v),
        lambda u, v, w: (u, -D / 2 + w, v),
        0.16,
        m,
        "enamel",
        "steel_worn",
    )
    for s in (-1, 1):
        g.box((0.16, D - 0.32, H), (s * (W / 2 - 0.08), 0, H / 2), m, cut=0.6)
        g.box((0.01, D - 0.33, H - 0.1), (s * (W / 2 - 0.165), 0, H / 2), "enamel", cut=0.6)
    g.box((W, 0.16, H), (0, D / 2 - 0.08, H / 2), m, cut=0.6)
    g.box((W - 0.33, 0.01, H - 0.1), (0, D / 2 - 0.165, H / 2), "enamel", cut=0.6)
    g.box((W, D, 0.12), (0, 0, H + 0.06), m, cut=0.8)
    g.box((W - 0.3, D - 0.3, 0.02), (0, 0, 0.01), "steel_worn", cut=0.6)
    g.box((W - 0.33, D - 0.33, 0.01), (0, 0, H - 0.01), "enamel", cut=0.6)
    for x in (-W / 2, -0.72, 1.42, W / 2):
        g.box((0.12, 0.14, H + 0.1), (x, -D / 2 - 0.05, H / 2), "steel_dark", b=0.012, cut=0.6)
    for s in (-1, 1):
        [g.box((0.14, 0.12, H + 0.1), (s * (W / 2 + 0.05), y, H / 2), "steel_dark", b=0.012, cut=0.6) for y in (-0.8, 0.2, 1.2)]
    # window: heavy bolted frame, two panes
    F = 0.13
    [
        g.box((ww + 2 * F, 0.10, F), (0.35, -D / 2 - 0.03, wz + s * (wh / 2 + F / 2)), "steel_worn", b=0.012, cut=0.5)
        for s in (-1, 1)
    ]
    [g.box((F, 0.10, wh), (0.35 + s * (ww / 2 + F / 2), -D / 2 - 0.03, wz), "steel_worn", b=0.012, cut=0.5) for s in (-1, 1)]
    for i in range(12):
        [
            g.lathe(
                [(0.018, -0.022), (0.022, 0)],
                (0.35 - ww / 2 + ww * i / 11, -D / 2 - 0.08, wz + s * (wh / 2 + F / 2)),
                "steel",
                6,
                "Y",
                cap=(1, 0),
            )
            for s in (-1, 1)
        ]
    for i in range(6):
        [
            g.lathe(
                [(0.018, -0.022), (0.022, 0)],
                (0.35 + s * (ww / 2 + F / 2), -D / 2 - 0.08, wz - wh / 2 + 0.1 + (wh - 0.2) * i / 5),
                "steel",
                6,
                "Y",
                cap=(1, 0),
            )
            for s in (-1, 1)
        ]
    g.box((ww, 0.02, wh), (0.35, -D / 2 + 0.02, wz), "glass")
    g.box((ww, 0.02, wh), (0.35, -D / 2 + 0.12, wz), "glass")
    s = hung(g, 0.35, wz + wh / 2 + 0.27, -D / 2 - 0.0022, 0, 2.2, 0.2)
    s.head("ECHO  CELL 1", 0.12, 0, -0.045, "stripe_yellow_paint", 0.02)
    g.box((1.3, 0.004, 0.05), (0.35, -D / 2 - 0.003, wz - wh / 2 - 0.2), "stripe_yellow_paint")
    # speaker below the window
    g.box((0.24, 0.03, 0.16), (0.35, -D / 2 - 0.02, wz - wh / 2 - 0.36), "steel_dark", b=0.006)
    [g.box((0.18, 0.004, 0.008), (0.35, -D / 2 - 0.037, wz - wh / 2 - 0.41 + 0.02 * k), "plastic_black") for k in range(6)]
    # hatch with a wheel
    h = G()
    h.box((0.90, 0.12, 1.99), (dx, -D / 2 - 0.05, 1.085), m, b=0.03, cut=0.5)
    h.box((0.70, 0.02, 0.75), (dx, -D / 2 - 0.115, 1.55), m, b=0.008)
    h.box((0.70, 0.02, 0.75), (dx, -D / 2 - 0.115, 0.62), m, b=0.008)
    [h.box((0.16, 0.06, 0.05), (dx + 0.40, -D / 2 - 0.12, z), "steel_dark", b=0.008) for z in (0.35, 1.09, 1.83)]
    [
        h.pipe([(dx - 0.47, -D / 2 - 0.06, z - 0.12), (dx - 0.47, -D / 2 - 0.06, z + 0.12)], 0.03, "steel_dark", 8)
        for z in (0.4, 1.75)
    ]
    h.lathe([(0.05, -0.10), (0.055, 0)], (dx + 0.1, -D / 2 - 0.12, 1.09), "steel_dark", 12, "Y", cap=(1, 0))
    y_ = -D / 2 - 0.1255
    [
        screw(h, (dx + a * 0.32, y_, c_ + b * 0.33), (0, -1, 0), 0.010, "steel_worn")
        for a in (-1, 0, 1)
        for b in (-1, 1)
        for c_ in (1.55, 0.62)
    ]
    [
        chips(
            h,
            (dx + s * 0.45, -D / 2 - 0.11, 0.12),
            (dx + s * 0.45, -D / 2 - 0.11, 2.05),
            (0, -1, 0),
            (s, 0, 0),
            10,
            0.024,
            0.028,
            seed=8 + s,
        )
        for s in (-1, 1)
    ]
    boxchips(h, (0.70, 0.02, 0.75), (dx, -D / 2 - 0.115, 0.62), 6, 0.022, 0.008, 5)
    boxchips(h, (0.70, 0.02, 0.75), (dx, -D / 2 - 0.115, 1.55), 5, 0.018, 0.008, 9)
    streaks(h, dx - 0.3, dx + 0.3, 1.17, y_ - 0.0004, 5, 0.20, 0.016, seed=9)
    s = hung(h, dx - 0.06, 1.72, y_ - 0.0002, 0, 0.6, 0.3)
    s.type("1", -0.18, -0.07, 0.15, "stripe_yellow_paint", mono=False, align="C", bold=0.16, wob=0)
    s = hung(h, dx + 0.10, 1.77, y_ - 0.0002)
    s.l = 0.0008
    [
        s.type(t, -0.10, 0.02 - 0.034 * i, 0.0165, "sticker_white_paint", mono=False, bold=0.15, wob=0)
        for i, t in enumerate(("TURN THE WHEEL", "LEFT TO CLOSE", "TWO PEOPLE ONLY"))
    ]
    [
        blot(
            h,
            (dx + 0.1 + 0.14 * math.cos(a), y_ - 0.0004, 1.09 + 0.2 * math.sin(a)),
            (0, -1, 0),
            r_,
            "bare_steel",
            10,
            int(a * 9),
            0.6,
        )
        for a, r_ in ((0.2, 0.020), (1.2, 0.013), (3.4, 0.022))
    ]
    h.obj("hatch", (dx - 0.47, -D / 2 - 0.06, 0))
    w = G()
    c = (dx + 0.1, -D / 2 - 0.235, 1.09)
    w.pipe(
        [(c[0] + 0.17 * math.cos(a), c[1], c[2] + 0.17 * math.sin(a)) for a in [k * math.pi / 12 for k in range(24)]],
        0.016,
        "red_paint",
        7,
        closed=True,
    )
    [
        w.pipe([(c[0], c[1] + 0.01, c[2]), (c[0] + 0.165 * math.cos(a), c[1], c[2] + 0.165 * math.sin(a))], 0.011, "red_paint", 6)
        for a in (0.5, 2.6, 4.7)
    ]
    w.lathe([(0.034, -0.02), (0.034, 0.03)], c, "steel", 12, "Y", cap=(1, 1))
    w.obj("wheel", c)
    # purge lever box to the right of the window
    bx = 1.62
    by = -D / 2 - 0.10
    g.box((0.24, 0.14, 0.62), (bx, by, 1.18), "stripe_yellow_paint", b=0.008)
    g.box((0.18, 0.01, 0.09), (bx, by - 0.073, 1.42), "plastic_black")
    g.text("PURGE", 0.05, (bx, by - 0.0795, 1.42), "enamel", depth=0, bold=0.02)
    g.box((0.05, 0.012, 0.34), (bx, by - 0.07, 1.14), "plastic_black")
    l = G()
    l.pipe([(bx, by - 0.06, 1.28), (bx, by - 0.17, 1.30)], 0.013, "steel", 8)
    (
        l.lathe(
            [(0.022, -0.19), (0.024, -0.17), (0.024, -0.06), (0.016, -0.05)],
            (bx, by - 0.05, 1.30),
            "red_paint",
            10,
            "Y",
            cap=(1, 1),
        )
        if 0
        else l.lathe([(0.0, -0.07), (0.022, -0.066), (0.024, 0.066), (0, 0.07)], (bx, by - 0.19, 1.30), "red_paint", 10, "X")
    )
    l.obj("purge", (bx, by, 1.28))
    [gauge(g, (-0.62 + 0.0, -D / 2 - 0.12 + 0.02, z), 0.07) for z in ()]
    for i, (x, z) in enumerate(((-0.42, 2.42), (-0.16, 2.42))):
        gauge(g, (x, -D / 2 - 0.005, z), 0.08)
        needle(f"needle_{i}", (x, -D / 2 - 0.005, z), 0.075, 140)
    for x, m2, r in (
        (-1.7, "red_paint", 0.045),
        (-1.55, "steel_worn", 0.03),
        (1.0, "steel_worn", 0.05),
        (1.25, "stripe_yellow_paint", 0.03),
    ):
        g.pipe([(x, 0.4, H + 0.1), (x, 0.4, 3.2), (x, D / 2 + 0.1, 3.4)], r, m2, 8)
    r = G()
    r.lathe([(0.05, 0), (0.05, 0.05), (0.03, 0.075), (0, 0.08)], (dx, -D / 2 - 0.03, 2.28), "lamp_red_glow", 10)
    r.obj("lamp", (dx, -D / 2 - 0.03, 2.28))
    g.box((0.14, 0.12, 0.03), (dx, -D / 2 - 0.03, 2.265), "steel_dark")
    q = random.Random(6)
    for i in range(30):  # it grew in there too
        x = W / 2 - 0.2 - q.random() ** 2 * 0.9
        y = D / 2 - 0.2 - q.random() ** 2 * 0.7
        r_ = 0.03 + 0.05 * q.random()
        hh = 0.12 + 0.35 * q.random() * (1 - abs(x - W / 2) / 1.2)
        g.pipe([(x, y, 0.02), (x + 0.03 * q.random(), y, hh)], 0.007, "flesh_dark", 4, cap=False)
        g.lathe(
            [(0, r_ * 1.5), (r_ * 0.8, r_), (r_, 0), (r_ * 0.6, -r_ * 0.7), (0, -r_ * 0.9)],
            (x, y, hh),
            "flesh_a" if i % 2 else "flesh_b",
            7,
        )
    F_ = -D / 2
    m2 = "steel_worn"
    # weld beads, runs under the bolts, chips on every edge people pass
    for x in (-W / 2 + 0.09, -0.655, 1.355, W / 2 - 0.09):
        cable(g, [(x + 0.004 * math.sin(k * 2.3), F_ - 0.001, 0.1 + k * 0.33) for k in range(9)], 0.0065, m, 5, 2)
    [
        drip(
            g,
            (0.35 - ww / 2 + ww * i / 11, F_ - 0.0012, wz - wh / 2 - F - 0.002),
            (0, -1, 0),
            (0.10, 0.22, 0.07, 0.16)[i % 4],
            0.016,
            seed=i,
        )
        for i in range(12)
    ]
    [
        drip(g, (0.35 - ww / 2 + ww * i / 11, F_ - 0.0812, wz + wh / 2 + F / 2 - 0.02), (0, -1, 0), 0.045, 0.010, seed=i + 30)
        for i in range(12)
    ]
    [
        chips(
            g,
            (0.35 - ww / 2 - F, F_ - 0.08, z),
            (0.35 + ww / 2 + F, F_ - 0.08, z),
            (0, -1, 0),
            (0, 0, -1),
            9,
            0.020,
            0.012,
            "bare_steel",
            int(z * 9),
        )
        for z in (wz - wh / 2 - F,)
    ]
    [
        chips(
            g,
            (x + s * 0.06, F_ - 0.12, 0.05),
            (x + s * 0.06, F_ - 0.12, H),
            (0, -1, 0),
            (s, 0, 0),
            8,
            0.022,
            0.012,
            seed=int(x * 9) + s + 20,
        )
        for x in (-W / 2, -0.72, 1.42, W / 2)
        for s in (-1, 1)
    ]
    q = random.Random(17)
    [
        blot(
            g,
            (q.choice((q.uniform(-0.6, 1.3), q.uniform(-0.6, 1.3))), F_, q.uniform(0.06, 0.42)),
            (0, -1, 0),
            q.uniform(0.02, 0.07),
            ("rust_stain", "rust_spot", "steel_worn")[i % 3],
            11,
            i,
            q.uniform(0.5, 1.2),
            0.0009 + 0.0001 * i,
        )
        for i in range(16)
    ]
    streaks(g, -0.6, 1.3, 0.75, F_ - 0.0008, 7, 0.35, 0.022, seed=3)
    card(
        g,
        0.95,
        0.36,
        F_ - 0.0015,
        0.52,
        0.17,
        "DO NOT OPEN\nWHILE THE LAMP IS RED",
        None,
        "sticker_white_paint",
        "ink_red",
        screws=1,
    )
    card(
        g,
        -0.03,
        0.36,
        F_ - 0.0015,
        0.34,
        0.10,
        "GLASS  2 x 40 MM\nINSPECTED  NOV 1987",
        0.0165,
        "sticker_white_paint",
        "ink",
        screws=1,
    )
    card(g, 0.35, 0.36, F_ - 0.0008, 0.24, 0.022, "SPEAK HERE", None, None, "sticker_white_paint")
    for i, t in enumerate(("PRESSURE", "AIR")):
        card(g, (-0.42, -0.16)[i], 2.312, F_ - 0.0012, 0.13, 0.024, t, None, "sticker_white_paint", "ink", seed=i)
        [screw(g, ((-0.42, -0.16)[i] + a * 0.098, F_, 2.42 + b * 0.0), (0, -1, 0), 0.007, m2) for a in (-1, 1) for b in (0,)]
    # on the inner side of the glass: a palm with fingers that are too long, and breath
    s = hung(g, 0.86, 1.47, F_ + 0.0085, 0.12, 0.3, 0.4)
    s.l = 0.0004
    s.fill(
        [(0.045 * math.cos(k * 0.55) * (1 + 0.12 * math.sin(k * 2)), 0.05 * math.sin(k * 0.55)) for k in range(12)][:11],
        "print_light",
    )
    for k, (u, v, L, a) in enumerate(
        (
            (-0.040, 0.045, 0.115, 0.20),
            (-0.014, 0.052, 0.150, 0.05),
            (0.013, 0.050, 0.142, -0.06),
            (0.038, 0.042, 0.112, -0.20),
            (0.050, -0.005, 0.070, -0.95),
        )
    ):
        c_, s_ = math.sin(-a), math.cos(a)
        [
            s.fill(
                [
                    (u + c_ * t0 - s_ * w0, v + s_ * t0 + c_ * w0 * 0),
                    (u + c_ * t0 + s_ * w0, v + s_ * t0),
                    (u + c_ * t1 + s_ * w0 * 0.9, v + s_ * t1),
                    (u + c_ * t1 - s_ * w0 * 0.9, v + s_ * t1),
                ],
                "print_light",
            )
            for t0, t1, w0 in ((0.004, L * 0.36, 0.0085), (L * 0.42, L * 0.68, 0.0078), (L * 0.73, L, 0.0070))
        ]
    s = hung(g, 0.20, 1.20, F_ + 0.0085, -0.04, 0.9, 0.2)
    s.l = 0.0004
    s.hand("let me out  it is me  helen", -0.42, 0.0, 0.046, "print_light")
    # pipes get flanges and tags; the hatch box gets a seal and a number
    for x, mm, r in (
        (-1.7, "red_paint", 0.045),
        (-1.55, "steel_worn", 0.03),
        (1.0, "steel_worn", 0.05),
        (1.25, "stripe_yellow_paint", 0.03),
    ):
        g.lathe([(r * 1.9, H + 0.12), (r * 1.9, H + 0.145), (r * 1.1, H + 0.15)], (x, 0.4, 0), "steel_dark", 10, cap=(1, 1))
        g.lathe([(r * 1.25, 2.98), (r * 1.25, 3.04)], (x, 0.4, 0), "steel_dark", 10, cap=(1, 1))
    [screw(g, (bx + a * 0.10, by - 0.07, z), (0, -1, 0), 0.006, m2) for a in (-1, 1) for z in (0.90, 1.465)]
    boxchips(g, (0.24, 0.14, 0.62), (bx, by, 1.18), 6, 0.014, 0.008, 3)
    card(g, bx, 0.925, by - 0.0705, 0.17, 0.032, "BREAK THE SEAL FIRST", None, "sticker_white_paint", "ink_red")
    s = hung(g, bx, 1.14, by - 0.0762, 0, 0.05, 0.34)
    s.l = 0.0003
    [s.rule(-0.018, -0.14 + 0.028 * k, 0.018, -0.14 + 0.028 * k, 0.0012, "sticker_white_paint") for k in range(11)]
    card(g, bx + 0.07, 1.29, by - 0.0705, 0.07, 0.020, "SAFE", None, None, "ink")
    card(g, bx + 0.07, 0.99, by - 0.0705, 0.07, 0.020, "BURN", None, None, "ink_red")
    cable(
        g,
        [(bx - 0.03, by - 0.11, 1.29), (bx - 0.075, by - 0.085, 1.24), (bx - 0.08, by - 0.075, 1.20)],
        0.0015,
        "brass_bright",
        4,
        3,
    )
    g.lathe([(0.011, -0.004), (0.011, 0)], (bx - 0.08, by - 0.075, 1.19), "red_worn_paint", 8, "Y", cap=(1, 1))
    # tally marks scratched beside the hatch
    s = hung(g, -0.655 + 0.06, 0.0, F_, 0, 0.1, 0.1) if 0 else hung(g, -0.17, 0.62, F_ - 0.0010, 0, 0.4, 0.2)
    [
        s.ink(
            [(-0.15 + 0.030 * k + 0.012 * j, 0.03 - 0.004 * (j % 2)), (-0.147 + 0.030 * k + 0.012 * j, -0.03 + 0.003 * (k % 3))],
            0.0022,
            "bare_steel",
        )
        for k in range(0, 8, 2)
        for j in range(4)
    ]
    [s.ink([(-0.158 + 0.030 * k, -0.018), (-0.105 + 0.030 * k, 0.016)], 0.0022, "bare_steel") for k in range(0, 8, 2)]
    marker("at_figure", (0.35, -D / 2 + 0.62, 0.02))
    marker("at_light", (0.35, -0.1, 2.55))
    marker("at_speaker", (0.35, -D / 2 - 0.05, wz - wh / 2 - 0.36))
    for n_, s, a in (
        ("w", (0.16, D, H), (-W / 2 + 0.08, 0, H / 2)),
        ("e", (0.16, D, H), (W / 2 - 0.08, 0, H / 2)),
        ("n", (W, 0.16, H), (0, D / 2 - 0.08, H / 2)),
        ("low", (W - 0.95, 0.22, 0.85), (0.45, -D / 2 + 0.05, 0.425)),
        ("pw", (0.12, 0.24, H), (-0.76, -D / 2 + 0.02, H / 2)),
        ("pe", (0.62, 0.36, H), (1.6, -D / 2 - 0.02, H / 2)),
        ("hatch", (0.95, 0.2, H), (dx, -D / 2, H / 2)),
        ("sw", (0.14, 0.2, H), (-W / 2 + 0.05, -D / 2, H / 2)),
    ):
        col("col_" + n_, s, a)
    done(
        g,
        "cell",
        14000,
        views=("front", "face"),
        shots=[shot("window", (0.55, -4.3, 1.6), (0.55, -1.6, 1.5)), shot("hatch", (-0.85, -4.0, 1.6), (-1.1, -1.6, 1.2))],
    )


def sealed_door():
    g = new(0.5)
    W, H = 1.7, 2.2
    y = -0.10
    g.box((4.0, 0.10, 0.12), (0.95, y - 0.06, H + 0.22), "steel_dark", b=0.01, cut=0.8)
    g.box((0.10, 0.12, 0.10), (-1.0, y - 0.05, H + 0.22), "steel_dark")
    l = G()
    y1 = y - 0.12
    l.box((W + 0.16, 0.14, H + 0.08), (0, y1, H / 2 + 0.05), "paint_sealed", b=0.02, cut=0.45)
    [l.box((W - 0.1, 0.03, 0.10), (0, y1 - 0.08, z), "steel_worn", b=0.01, cut=0.5) for z in (0.42, 1.12, 1.86)]
    [l.box((0.08, 0.03, H - 0.2), (s * (W / 2 - 0.10), y1 - 0.08, H / 2 + 0.05), "steel_worn", b=0.01, cut=0.5) for s in (-1, 1)]
    for i in range(8):
        [
            l.lathe([(0.014, -0.018), (0.018, 0)], (s * (W / 2 - 0.10), y1 - 0.095, 0.2 + 0.26 * i), "steel", 6, "Y", cap=(1, 0))
            for s in (-1, 1)
        ]
    l.box((0.46, 0.02, 0.18), (0, y1 - 0.075, 1.60), "glass")
    [l.box((0.54, 0.04, 0.04), (0, y1 - 0.08, 1.60 + s * 0.11), "steel_dark") for s in (-1, 1)]
    l.box((0.46, 0.01, 0.18), (0, y1 - 0.071, 1.60), "plastic_black")
    l.box((0.30, 0.03, 0.05), (0, y1 - 0.09, 1.12), "plastic_black")
    s = hung(l, 0, 0.77, y1 - 0.0705, 0, 0.6, 0.5)
    s.type("1", 0, -0.17, 0.36, "stripe_yellow_paint", mono=False, align="C", bold=0.16, wob=0)
    [l.lathe([(0.06, -0.02), (0.06, 0.02)], (s * 0.6, y - 0.06, H + 0.17), "steel", 12, "Y", cap=(1, 1)) for s in (-1, 1)]
    [l.box((0.06, 0.02, 0.16), (s * 0.6, y1 - 0.03, H + 0.10), "steel_dark") for s in (-1, 1)]
    y2 = y1 - 0.0712
    card(l, 0, 1.785, y2, 0.62, 0.058, "AUTHORISED STAFF ONLY", None, "sticker_white_paint", "ink_red", screws=1)
    card(l, -0.44, 0.30, y2, 0.30, 0.075, "DOOR STAYS SHUT\nWHEN IT IS QUIET", None, "sticker_white_paint", "ink", screws=1)
    s = hung(l, 0.42, 1.44, y2 - 0.0010, 0.05, 0.15, 0.21, corner(0.15, 0.21, 1, -1, 0.05, 0.02), 4, 0.5)
    s.body()
    s.head("CLOSED", 0.0165, 0, 0.072, "ink_red", 0.013)
    s.type("BY ORDER OF DR A. VORNE\n18 NOVEMBER 1987", -0.066, 0.048, 0.0046, gap=2)
    s.hand("IT KNOWS\nOUR NAMES", -0.060, -0.005, 0.0170, "ink_red", gap=1.7)
    [tape(l, (0.42 + a * 0.062, y2 - 0.0022, 1.44 + 0.10), (1, 0, 0.2 * a), (-0.2 * a, 0, 1), 0.05, 0.018) for a in (-1, 1)]
    [
        chips(
            l,
            (s_ * (W + 0.16) / 2, y1 - 0.07, 0.03),
            (s_ * (W + 0.16) / 2, y1 - 0.07, H + 0.08),
            (0, -1, 0),
            (s_, 0, 0),
            11,
            0.026,
            0.018,
            seed=4 + s_,
        )
        for s_ in (-1, 1)
    ]
    chips(l, (-W / 2, y1 - 0.07, 0.012), (W / 2, y1 - 0.07, 0.012), (0, -1, 0), (0, 0, -1), 10, 0.030, 0.018, "rust_spot", 3)
    streaks(l, -0.7, 0.7, 0.36, y2, 9, 0.20, 0.020, seed=5)
    streaks(l, -0.7, 0.7, 1.06, y2, 6, 0.22, 0.016, seed=6)
    [
        drip(l, (s_ * (W / 2 - 0.10), y1 - 0.0956, 0.19 + 0.26 * i), (0, -1, 0), 0.09, 0.012, seed=i + 9 * s_)
        for i in range(1, 8, 2)
        for s_ in (-1, 1)
    ]
    for k in range(5):
        l.quad(
            (0.18 + 0.05 * k, y2 - 0.0006, 0.98 - 0.01 * k),
            (0.183 + 0.05 * k, y2 - 0.0006, 0.98 - 0.01 * k),
            (0.24 + 0.05 * k, y2 - 0.0006, 0.62 - 0.015 * k),
            (0.234 + 0.05 * k, y2 - 0.0006, 0.62 - 0.015 * k),
            "bare_steel",
        )
    l.obj("leaf", (0, y1, 0))
    px = -1.28
    g.box((0.22, 0.06, 0.34), (px, y - 0.03, 1.30), "cab_grey", b=0.008)
    g.box((0.16, 0.004, 0.05), (px, y - 0.062, 1.43), "plastic_black")
    s = hung(g, px, 1.43, y - 0.0641, 0, 0.2, 0.05)
    s.type("KEY", 0, -0.013, 0.027, "enamel", mono=False, align="C", bold=0.16, wob=0)
    [screw(g, (px + a * 0.097, y - 0.060, 1.30 + b * 0.155), (0, -1, 0), 0.0055, "steel_worn") for a in (-1, 1) for b in (-1, 1)]
    boxchips(g, (0.22, 0.06, 0.34), (px, y - 0.03, 1.30), 5, 0.012, 0.008, 2)
    card(g, px, 1.185, y - 0.0605, 0.17, 0.036, "TURN ONCE.\nSTAND BACK.", None, "sticker_white_paint", "ink")
    [g.box((0.050, 0.016, 0.022), (px, y - 0.010, z), "steel_worn", b=0.003) for z in (1.62, 2.1, 2.5)]
    g.lathe([(0.034, -0.004), (0.034, 0)], (px, y - 0.06, 1.27), "steel_worn", 14, "Y", cap=(1, 0))
    [
        blot(
            g,
            (px + 0.03 * math.cos(a), y - 0.0606, 1.27 + 0.03 * math.sin(a)),
            (0, -1, 0),
            0.010,
            "bare_steel",
            7,
            int(a * 7),
            0.5,
        )
        for a in (0.5, 2, 3.6)
    ]
    g.lathe([(0.026, -0.012), (0.026, 0)], (px, y - 0.06, 1.27), "brass", 12, "Y", cap=(1, 0))
    g.box((0.005, 0.004, 0.024), (px, y - 0.073, 1.27), "ink")
    g.pipe([(px, y - 0.03, 1.47), (px, y - 0.03, 2.6)], 0.013, "steel_worn", 6)
    r = G()
    r.lathe([(0, -0.018), (0.012, -0.014), (0.014, 0)], (px, y - 0.06, 1.36), "lamp_red_glow", 9, "Y")
    r.obj("lamp", (px, y - 0.06, 1.36))
    marker("at_key", (px, y - 0.075, 1.27))
    col("col_leaf", (W + 0.16, 0.2, H), (0, y1, H / 2))
    done(
        g,
        "sealed_door",
        6500,
        views=("front", "face"),
        shots=[shot("sign", (0.2, -1.5, 1.6), (0.1, -0.2, 1.5)), shot("keybox", (-1.1, -0.75, 1.4), (-1.28, -0.1, 1.3))],
    )


def lab_door():
    g = new(0.4)
    W, H = 1.02, 2.08
    l = G()
    t = 0.045
    zz = 1.55
    hw, hh = 0.15, 0.24
    us = spans(-W / 2, W / 2, 0.4, -hw, hw)
    vs = spans(0.01, H, 0.45, zz - hh, zz + hh)
    l.plate(
        us,
        vs,
        lambda u, v: not (abs(u) < hw and abs(v - zz) < hh),
        lambda u, v, w: (u, -t / 2 + w, v),
        t,
        "paint_door",
        "paint_door",
        "paint_door",
    )
    l.box((2 * hw, 0.006, 2 * hh), (0, 0, zz), "glass")
    [l.wire((-hw, 0.0, zz - hh + 0.08 * k), (hw, 0.0, zz - hh + 0.08 * k), 0.0012) for k in range(1, 6)]
    [l.wire((-hw + 0.075 * k, 0.001, zz - hh), (-hw + 0.075 * k, 0.001, zz + hh), 0.0012) for k in range(1, 4)]
    for s in (-1, 1):
        [l.box((2 * hw + 0.05, 0.012, 0.03), (0, s * (t / 2 + 0.002), zz + q * (hh + 0.01)), "steel_worn") for q in (-1, 1)]
        [l.box((0.03, 0.012, 2 * hh), (q * (hw + 0.01), s * (t / 2 + 0.002), zz), "steel_worn") for q in (-1, 1)]
        l.box((W - 0.08, 0.004, 0.26), (0, s * (t / 2 + 0.002), 0.17), "steel_worn", cut=0.5)
        l.box((0.07, 0.006, 0.24), (W / 2 - 0.09, s * (t / 2 + 0.003), 1.06), "steel_worn", b=0.002)
        l.pipe(
            [
                (W / 2 - 0.09, s * (t / 2), 1.08),
                (W / 2 - 0.09, s * (t / 2 + 0.055), 1.08),
                (W / 2 - 0.21, s * (t / 2 + 0.055), 1.075),
            ],
            0.010,
            "steel",
            7,
        )
    [
        l.pipe([(-W / 2, -t / 2 - 0.006, z - 0.05), (-W / 2, -t / 2 - 0.006, z + 0.05)], 0.012, "steel_worn", 6)
        for z in (0.25, 1.05, 1.85)
    ]
    for s in (-1, 1):  # both faces: screws, scuffs, worn edge at the handle, words on the push plate, a closer arm plate
        n = (0, s, 0)
        Y = lambda e: s * (t / 2 + e)
        [screw(l, (W / 2 - 0.09 + a * 0.024, Y(0.0052), 1.06 + b * 0.108), n, 0.0032, "steel") for a in (-1, 1) for b in (-1, 1)]
        [screw(l, (a * (W / 2 - 0.07), Y(0.004), 0.17 + b * 0.11), n, 0.0036, "steel") for a in (-1, 0, 1) for b in (-1, 1)]
        [screw(l, (a * (hw + 0.012), Y(0.008), zz + b * (hh + 0.01)), n, 0.0034, "steel") for a in (-1, 1) for b in (-1, 1)]
        S_ = Sheet(l, (W / 2 - 0.09, Y(0.0062), 1.145), (-s, 0, 0), (0, 0, 1), 0.07, 0.05)
        S_.l = 0.0004
        S_.type("PUSH", 0, 0, 0.0125, "ink", mono=False, align="C", bold=0.15, wob=0)
        l.lathe(
            [(0.013, 0.004), (0.013, 0.012), (0.010, 0.014)] if s > 0 else [(0.010, -0.014), (0.013, -0.012), (0.013, -0.004)],
            (W / 2 - 0.09, s * t / 2, 0.985),
            "brass",
            9,
            "Y",
            cap=(1, 1),
        )
        l.box((0.003, 0.002, 0.013), (W / 2 - 0.09, Y(0.0148), 0.982), "black_crackle")
        [
            chips(
                l,
                (a * W / 2, s * t / 2, 0.35),
                (a * W / 2, s * t / 2, 1.9),
                n,
                (a, 0, 0),
                7 if a > 0 else 4,
                0.016,
                0.002,
                ("wood_pale", "bare_steel")[a < 0],
                3 + s + a,
            )
            for a in (-1, 1)
        ]
        q = random.Random(5 + s)
        for k in range(7):
            x = q.uniform(-0.40, 0.30)
            z = q.choice((0.36, 0.74, 0.80, 0.84)) + q.uniform(-0.03, 0.03)
            L = q.uniform(0.06, 0.22)
            l.quad(
                *[
                    (x_, Y(0.0007), z_)
                    for x_, z_ in ((x, z), (x + L, z + q.uniform(-0.01, 0.01)), (x + L * 0.9, z + 0.008), (x + 0.01, z + 0.005))
                ][:: (1 if s < 0 else -1)],
                ("bare_steel", "ink_shoe", "print_mid")[k % 3],
            )
        [drip(l, (x, Y(0.0072), 0.285), n, 0.05, 0.010, seed=int(x * 30)) for x in (-0.3, 0.12)]
    [
        l.lathe([(0.007, z - 0.062), (0.007, z + 0.062)], (-W / 2, -t / 2 - 0.006, 0), "steel_worn", 6, cap=(1, 1))
        for z in (0.25, 1.05, 1.85)
    ]
    l.obj("leaf", (-W / 2, 0, 0))
    done(G(), "lab_door", 2200, views=("front", "back"), shots=[shot("push", (0.55, -0.75, 1.25), (0.35, 0, 1.1))])


def lift_doors():
    g = new(0.4)
    for s, n in ((-1, "door_l"), (1, "door_r")):
        l = G()
        W = 0.96
        l.box((W, 0.04, 2.13), (s * W / 2, 0, 1.075), "steel_worn", b=0.004, cut=0.45)
        [l.box((W - 0.14, 0.006, 0.012), (s * W / 2, q * 0.022, 0.3 + 0.3 * k), "steel_dark") for k in range(6) for q in (-1, 1)]
        l.box((0.03, 0.05, 2.1), (s * 0.015, 0, 1.06), "rubber")
        q_ = random.Random(3 if s < 0 else 8)
        for q in (-1, 1):
            nn = (0, q, 0)
            Y = q * 0.0206
            for k in range(9):
                x = s * q_.uniform(0.12, 0.85)
                z = q_.choice((0.42, 0.82, 0.90, 1.02)) + q_.uniform(-0.03, 0.03)
                L = q_.uniform(0.08, 0.30) * s
                l.quad(
                    *[
                        (a, Y, b)
                        for a, b in (
                            (x - L / 2, z),
                            (x + L / 2, z + q_.uniform(-0.012, 0.012)),
                            (x + L / 2 * 0.9, z + 0.007),
                            (x - L / 2, z + 0.004),
                        )
                    ][:: (1 if (s * q) < 0 else -1)],
                    ("bare_steel", "ink_shoe", "bare_steel")[k % 3],
                )
            card_ = Sheet(l, (s * 0.34, Y + q * 0.0004, 1.65), (-q, 0, 0), (0, 0, 1), 0.24, 0.10, None, 4, 0.6)
            card_.body("sticker_white_paint", 2, 1)
            (
                [
                    card_.type(
                        t, 0, 0.014 - 0.034 * i, 0.0165, "ink_red" if i == 0 else "ink", mono=False, align="C", bold=0.15, wob=0
                    )
                    for i, t in enumerate(("KEEP HANDS CLEAR", "DOORS CLOSE FAST"))
                ]
                if q < 0 or 1
                else None
            )
            chips(l, (s * 0.032, q * 0.02, 0.1), (s * 0.032, q * 0.02, 2.05), nn, (-s, 0, 0), 7, 0.014, 0.004, "rust_spot", 5 + q)
            [
                drip(l, (s * x, Y, z), nn, 0.12, 0.012, seed=int(x * 77))
                for x, z in ((0.25, 0.29), (0.6, 0.59), (0.45, 0.29), (0.8, 1.19))
            ]
        l.obj(n, (0, 0, 0))
    done(G(), "lab_lift_doors", 2700, views=("front", "face"))


def tube_lamp():
    g = new(0.3)
    L = 1.24
    g.box((0.16, L, 0.055), (0, 0, -0.03), "enamel", b=0.008, cut=0.5)
    [g.box((0.20, L, 0.006), (s * 0.075, 0, -0.075), "enamel", rot=(0, s * 0.55, 0), cut=0.5) for s in (-1, 1)]
    [g.box((0.12, 0.03, 0.045), (0, s * (L / 2 - 0.02), -0.08), "enamel") for s in (-1, 1)]
    t = G()
    [t.lathe([(0.013, -L / 2 + 0.03), (0.013, L / 2 - 0.03)], (s * 0.032, 0, -0.085), "tube_glow", 8, "Y") for s in (-1, 1)]
    t.obj("tube")
    for s in (-1, 1):
        [g.box((0.022, 0.014, 0.034), (a * 0.032, s * (L / 2 - 0.034), -0.083), "sticker_white_paint", b=0.002) for a in (-1, 1)]
        [
            g.lathe([(0.0136, -0.012), (0.0136, 0.012)], (a * 0.032, s * (L / 2 - 0.052), -0.085), "chrome_bright", 8, "Y")
            for a in (-1, 1)
        ]
        [screw(g, (a * 0.055, s * (L / 2 - 0.10), -0.0575), (0, 0, -1), 0.004, "steel") for a in (-1, 1)]
    g.lathe(
        [(0.0095, -0.060), (0.0105, -0.058), (0.0105, -0.075), (0.008, -0.078)][::-1], (0, 0.30, -0.02), "cream", 9, cap=(1, 1)
    )
    [g.lathe([(0.006, -0.012), (0.006, 0)], (0, s * 0.42, 0), "steel_worn", 6, cap=(1, 1)) for s in (-1, 1)]
    q = random.Random(5)
    [
        blot(
            g,
            (s_ * 0.100, q.uniform(-0.55, 0.55), -0.0925),
            (s_ * -0.52, 0, -0.85),
            q.uniform(0.004, 0.010),
            "ink_shoe",
            7,
            i,
            0.7,
            0.0030,
        )
        for i, s_ in enumerate((-1, 1, -1, 1, 1, -1))
    ]
    aged(
        lambda p, nn, su, c: (
            lerp(
                c,
                (c[0] * 0.55, c[1] * 0.42, c[2] * 0.24),
                max(0, min(0.7, (abs(p.y) - 0.50) * 6 * (0.6 + nz(p.x * 20, p.y * 9)))),
            )
            if su == 8 and abs(p.y) > 0.5
            else None
        )
    )
    marker("at_light", (0, 0, -0.2))
    done(g, "tube_lamp", 1300, ground=False, views=("low", "front"))


def red_lamp():
    g = new(0.2)
    g.box((0.16, 0.05, 0.22), (0, -0.025, 0), "cab_grey", b=0.01)
    g.lathe([(0.062, -0.03), (0.068, 0)], (0, -0.05, 0.0), "steel_dark", 12, "Y", cap=(1, 0))
    b = G()
    b.lathe([(0, -0.085), (0.03, -0.078), (0.048, -0.05), (0.05, -0.0)], (0, -0.075, 0), "lamp_red_glow", 12, "Y")
    b.obj("bulb")
    [
        g.pipe(
            [
                (0.062 * math.cos(a), -0.075, 0.062 * math.sin(a)),
                (0.055 * math.cos(a), -0.14, 0.055 * math.sin(a)),
                (0, -0.172, 0),
            ],
            0.005,
            "steel",
            5,
        )
        for a in [k * math.pi / 3 for k in range(6)]
    ]
    g.lathe([(0.06, -0.115), (0.064, -0.115), (0.064, -0.107), (0.06, -0.107)], (0, 0, 0), "steel", 12, "Y")
    [screw(g, (a * 0.066, -0.050, b * 0.096), (0, -1, 0), 0.0052, "steel") for a in (-1, 1) for b in (-1, 1)]
    boxchips(g, (0.16, 0.05, 0.22), (0, -0.025, 0), 4, 0.010, 0.010, 4)
    card(g, 0, -0.086, -0.0505, 0.112, 0.020, "KEEP OUT WHEN LIT", None, "sticker_white_paint", "ink_red")
    g.lathe([(0.013, 0.108), (0.013, 0.130), (0.009, 0.134)], (0, -0.025, 0), "steel_worn", 8, cap=(1, 1))
    cable(g, [(0, -0.025, 0.13), (0, -0.020, 0.17), (0.0, -0.004, 0.20)], 0.005, "rubber", 6, 3)
    g.lathe([(0.0555, -0.100), (0.0585, -0.100), (0.0585, -0.093), (0.0555, -0.093)], (0, 0, 0), "steel", 12, "Y")
    [drip(g, (x, -0.0508, -0.045), (0, -1, 0), 0.05, 0.008, seed=int(x * 99)) for x in (-0.05, 0.055)]
    marker("at_light", (0, -0.25, 0))
    done(g, "red_lamp", 1300, ground=False, views=("front", "face"))


def lantern():
    g = new(0.2)
    g.lathe([(0.075, 0), (0.085, 0.01), (0.085, 0.05), (0.05, 0.075), (0.035, 0.085)], (0, 0, 0), "red_paint", 14, cap=(1, 0))
    g.lathe([(0.040, 0.09), (0.058, 0.14), (0.058, 0.18), (0.036, 0.235)], (0, 0, 0), "glass", 14)
    g.lathe([(0.038, 0.235), (0.052, 0.245), (0.03, 0.29), (0.022, 0.30)], (0, 0, 0), "red_paint", 12, cap=(0, 1))
    f = G()
    f.lathe([(0.0, 0.10), (0.012, 0.115), (0.010, 0.145), (0.0, 0.185)], (0, 0, 0), "lamp_amber_glow", 8)
    f.obj("flame")
    [
        cable(
            g, [(s * 0.075, 0, 0.03), (s * 0.085, 0, 0.12), (s * 0.07, 0, 0.25), (s * 0.035, 0, 0.275)], 0.006, "steel_worn", 6, 3
        )
        for s in (-1, 1)
    ]
    cable(
        g,
        [
            (-0.085, 0, 0.20),
            (-0.086, 0, 0.27),
            (-0.062, 0, 0.345),
            (0, 0, 0.385),
            (0.062, 0, 0.345),
            (0.086, 0, 0.27),
            (0.085, 0, 0.20),
        ],
        0.0033,
        "steel",
        5,
        3,
    )
    g.lathe([(0.0855, 0.030), (0.0875, 0.032), (0.0875, 0.037), (0.0855, 0.039)], (0, 0, 0), "red_paint", 16)
    g.lathe([(0.034, 0.084), (0.040, 0.088), (0.040, 0.094), (0.034, 0.098)], (0, 0, 0), "brass", 14)
    g.lathe([(0.013, 0.092), (0.013, 0.104), (0.009, 0.106)], (0, 0, 0), "brass", 10, cap=(0, 1))
    g.pipe([(0.03, 0, 0.090), (0.072, 0, 0.086)], 0.0028, "brass", 6)
    g.lathe([(0.011, -0.003), (0.011, 0.003)], (0.074, 0, 0.086), "brass", 10, "X", cap=(1, 1))
    g.lathe([(0.015, 0.050), (0.015, 0.066), (0.012, 0.069)], (-0.048, -0.030, 0), "brass", 10, cap=(1, 1))
    [
        g.pipe(
            [(0.062 * math.cos(a), 0.062 * math.sin(a), z) for a in [k * math.pi / 8 for k in range(16)]],
            0.0016,
            "steel_worn",
            4,
            closed=True,
        )
        for z in (0.130, 0.185)
    ]
    [
        g.pipe(
            [
                (0.036 * math.cos(a), 0.036 * math.sin(a), 0.095),
                (0.062 * math.cos(a), 0.062 * math.sin(a), 0.130),
                (0.062 * math.cos(a), 0.062 * math.sin(a), 0.185),
                (0.040 * math.cos(a), 0.040 * math.sin(a), 0.238),
            ],
            0.0014,
            "steel_worn",
            4,
            cap=False,
        )
        for a in (0.785, 2.356, 3.927, 5.498)
    ]
    [
        g.box((0.008, 0.002, 0.010), (0.041 * math.cos(a), 0.041 * math.sin(a), 0.262), "black_crackle", rot=(0, 0, a + 1.571))
        for a in [k * math.pi / 4 for k in range(8)]
    ]
    q = random.Random(4)
    [
        blot(
            g,
            (0.0865 * math.cos(a), 0.0865 * math.sin(a), z),
            (math.cos(a), math.sin(a), 0),
            q.uniform(0.004, 0.009),
            ("bare_steel", "rust_spot")[i % 2],
            7,
            i,
            0.7,
            0.0014,
        )
        for i, (a, z) in enumerate([(q.uniform(-3, 0.2), q.choice((0.013, 0.045, 0.034))) for _ in range(9)])
    ]
    label(g, 0, 0, 0.022, 0.0862, 0.055, 0.012, ("ASHMOOR STATION",), 0.0055, "brass", -0.0, 2, 0.4, nu=5)
    [
        blot(
            g,
            (0.0445 * math.cos(a), 0.0445 * math.sin(a), 0.222),
            (math.cos(a), math.sin(a), 0.3),
            0.012,
            "ink_stain",
            9,
            int(a * 5),
            0.8,
            0.0005,
        )
        for a in (-1.2, -2.2, 0.6)
    ]
    marker("at_light", (0, 0, 0.16))
    marker("at_grip", (0, 0, 0.385))
    done(g, "lantern", 2400)


def desk_lamp():
    g = new(0.2)
    g.lathe([(0.085, 0), (0.09, 0.012), (0.06, 0.03), (0.015, 0.035)], (0, 0, 0), "cab_green", 14, cap=(1, 1))
    cable(
        g,
        [(0, 0, 0.03), (0.018, 0.018, 0.13), (0.022, 0.020, 0.24), (-0.005, -0.010, 0.37), (-0.05, -0.10, 0.42)],
        0.007,
        "brass",
        8,
        4,
    )
    g.lathe([(0.025, 0.075), (0.05, 0.06), (0.085, -0.03), (0.082, -0.03), (0.045, 0.05)], (-0.055, -0.13, 0.38), "cab_green", 14)
    b = G()
    b.lathe([(0, -0.022), (0.022, -0.01), (0.022, 0.015), (0.01, 0.04)], (-0.055, -0.13, 0.375), "lamp_amber_glow", 9)
    b.obj("bulb")
    g.lathe([(0.020, 0.034), (0.020, 0.042), (0.010, 0.046)], (0, 0, 0), "brass", 10, cap=(0, 1))
    g.lathe([(0.011, -0.012), (0.011, 0.012)], (-0.05, -0.10, 0.42), "brass", 9, "X", cap=(1, 1))
    [
        g.lathe([(0.007, -0.006), (0.007, 0.004)], (-0.05 + s * 0.016, -0.10, 0.42), "brass_bright", 7, "X", cap=(1, 1))
        for s in (-1, 1)
    ]
    g.lathe([(0.007, 0.030), (0.0065, 0.040), (0, 0.041)], (0.045, -0.030, -0.010), "cream", 9)
    g.lathe([(0.0835, -0.0315), (0.0862, -0.030), (0.0862, -0.026), (0.084, -0.024)], (-0.055, -0.13, 0.38), "brass", 16)
    g.lathe([(0.024, 0.074), (0.018, 0.082), (0, 0.084)], (-0.055, -0.13, 0.38), "cab_green", 12)
    (
        [
            g.box(
                (0.012, 0.002, 0.004),
                (-0.055 + 0.040 * math.cos(a), -0.13 + 0.040 * math.sin(a), 0.4465),
                "black_crackle",
                rot=(0, 0.9, a),
            )
            for a in [k * math.pi / 4 for k in range(8)]
        ]
        if 0
        else None
    )
    cable(g, [(0, 0.075, 0.012), (0.02, 0.105, 0.004), (0.07, 0.115, 0.004), (0.11, 0.08, 0.004)], 0.0030, "rubber", 6, 4)
    q = random.Random(6)
    [
        blot(
            g,
            (0.0885 * math.cos(a), 0.0885 * math.sin(a), 0.007),
            (math.cos(a), math.sin(a), 0),
            0.007,
            "bare_steel",
            7,
            i,
            0.6,
            0.0010,
        )
        for i, a in enumerate((-1.2, -2.4, 0.3, -0.4))
    ]
    [
        blot(
            g,
            (-0.055 + 0.0845 * math.cos(a), -0.13 + 0.0845 * math.sin(a), 0.358),
            (math.cos(a), math.sin(a), 0.4),
            0.008,
            "bare_steel",
            7,
            i,
            0.7,
            0.0012,
        )
        for i, a in enumerate((-1.0, -2.0, 2.6))
    ]
    marker("at_light", (-0.055, -0.13, 0.33))
    done(g, "desk_lamp", 1600)


def logbook():
    """Night log lying open: cloth boards, sewn pages, a pen, entries that get shorter."""
    g = new(0.12, dust=0.12, low=0)
    g.box((0.30, 0.22, 0.004), (0, 0, 0.002), "book_d", b=0.001, cut=0.1)
    [g.box((0.012, 0.222, 0.0052), (s * 0.143, 0, 0.0026), "leather") for s in (-1, 1)]
    for s in (-1, 1):  # two swollen halves of paper
        rows = []
        for i in range(8):
            t = i / 7
            x = s * (0.002 + 0.140 * t)
            z = 0.006 + 0.0215 * (1 - (1 - min(1, t * 3.2)) ** 2) * (1 - 0.32 * t**2)
            rows.append([(x, y, z) for y in (-0.103, 0.103)])
        (
            g.strip(rows if s < 0 else rows[::-1], "paper_old", True)
            if 0
            else g.strip([r[::1] for r in (rows[::-1] if s < 0 else rows)], "paper_old", True)
        )
        e = rows[-1]
        Q = [(e[0][0], -0.103, 0.004), (e[0][0], 0.103, 0.004), e[1], e[0]]
        g.add(Q if s > 0 else Q[::-1], [(0, 1, 2, 3)], "paper_dark")
        for y in (-1, 1):
            P = [r[0 if y < 0 else 1] for r in rows]
            [
                g.add(
                    ([(a[0], a[1], 0.004), (b[0], b[1], 0.004), b, a])[:: (1 if (s * y) < 0 else -1)],
                    [(0, 1, 2, 3)],
                    "paper_dark",
                )
                for a, b in zip(P, P[1:])
            ]
    H_ = lambda x: 0.006 + 0.0215 * (1 - (1 - min(1, (abs(x) - 0.002) / 0.140 * 3.2)) ** 2) * (
        1 - 0.32 * ((abs(x) - 0.002) / 0.140) ** 2
    )
    L = flat(g, -0.072, 0, 0, 0, 0.134, 0.200, lambda u, v: H_(u - 0.072) + 0.0006, 3, 0.35)
    R = flat(g, 0.072, 0, 0, 0, 0.134, 0.200, lambda u, v: H_(u + 0.072) + 0.0006, 5, 0.35)
    for S_ in (L, R):
        S_.body("paper_white", 8, 2)
        S_.l = 0.0006
        [S_.rule(-0.060, 0.066 - 0.0128 * k, 0.060, 0.066 - 0.0128 * k, 0.0003, "ink_line") for k in range(13)]
        S_.ink([(-0.040, 0.090), (-0.040, -0.094)], 0.0004, "ink_red")
    L.type("NIGHT LOG", -0.060, 0.080, 0.0066, bold=0.15)
    L.type("NOV 1987", 0.022, 0.080, 0.0050)
    for k, (a, b) in enumerate(
        (
            ("22:00", "all asleep"),
            ("23:10", "lamp 4 is out"),
            ("23:40", "new bulb"),
            ("00:30", "8 chairs"),
            ("01:15", "8 chairs"),
            ("01:50", "a voice, room 2"),
            ("02:05", "room 2 is empty"),
            ("02:20", "7 chairs"),
            ("02:40", "who took it?"),
            ("02:55", "oakes says: count"),
            ("03:00", "again. 7."),
        )
    ):
        L.hand(a, -0.0610, 0.0695 - 0.0128 * k, 0.0060, "ink_blue")
        L.hand(b, -0.036, 0.0695 - 0.0128 * k, 0.0066, "ink_blue")
    for k, (a, b) in enumerate(
        (("03:05", "it sat down"), ("03:08", "it has my coat"), ("03:12", "it has my voice"), ("03:20", ""))
    ):
        R.hand(a, -0.0610, 0.0695 - 0.0128 * k, 0.0060, "ink_blue")
        R.hand(b, -0.036, 0.0695 - 0.0128 * k, 0.0074, "ink_blue")
    R.hand("do not", -0.050, -0.002, 0.0170, "ink_red", rot=-0.10)
    R.hand("answer it", -0.045, -0.031, 0.0170, "ink_red", rot=-0.10)
    R.ring(0.028, -0.068, 0.026, 0.0022)
    g.pipe([(0.030, -0.098, 0.0315), (0.118, -0.055, 0.0300)], 0.0036, "bakelite_plastic", 7)
    g.pipe([(0.030, -0.098, 0.0315), (0.0225, -0.1017, 0.0305)], 0.0032, "brass", 7, r2=0.0006)
    g.pipe([(0.088, -0.071, 0.0350), (0.114, -0.0585, 0.0342)], 0.0010, "brass", 4)
    g.box((0.008, 0.07, 0.0006), (0.006, -0.120, 0.0020), "card_red", rot=(0, 0, 0.12))
    done(g, "logbook", 3600, views=("front", "desk"))


def key_board():
    g = new(0.15, low=0)
    g.box((0.42, 0.016, 0.30), (0, -0.008, 0), "wood", b=0.003, cut=0.15)
    [g.box((0.42, 0.006, 0.012), (0, -0.018, s * 0.144), "wood", b=0.002) for s in (-1, 1)]
    [g.box((0.012, 0.006, 0.276), (s * 0.204, -0.018, 0), "wood", b=0.002) for s in (-1, 1)]
    [screw(g, (a * 0.19, -0.016, b * 0.12), (0, -1, 0), 0.0045, "brass") for a in (-1, 1) for b in (-1, 1)]
    L = ("LAB", "STORE", "ROOF", "CONTAINMENT")
    s = hung(g, 0, 0.121, -0.0162, 0, 0.2, 0.03)
    s.type("KEYS   SIGN THE BOOK", 0, -0.006, 0.0095, "sticker_white_paint", mono=False, align="C", wob=0, bold=0.15)
    for k in range(4):
        x = -0.15 + 0.10 * k
        g.lathe([(0.007, -0.0185), (0.007, -0.016)], (x, 0, 0.03), "brass", 9, "Y", cap=(1, 0))
        g.pipe([(x, -0.017, 0.03), (x, -0.034, 0.029), (x, -0.044, 0.032), (x, -0.049, 0.041)], 0.0022, "brass", 6)
        [g.box((0.094, 0.003, 0.0016), (x, -0.0172, 0.085 + a * 0.0125), "brass") for a in (-1, 1)]
        [g.box((0.0016, 0.003, 0.0266), (x + a * 0.0465, -0.0172, 0.085), "brass") for a in (-1, 1)]
        c = hung(g, x, 0.085, -0.0168, 0, 0.091, 0.024, old=0.7, seed=k)
        c.body("paper_white", 3, 1)
        c.type(
            L[k],
            0,
            -0.0042,
            0.0084 if k < 3 else 0.0080,
            "ink",
            mono=False,
            align="C",
            wob=0.05,
            bold=0.16,
            wide=0.80 if k < 3 else 0.72,
        )
        if k in (0, 1):  # small keys on rings with a paper tag
            y = -0.046
            g.pipe(
                [(x + 0.012 * math.cos(a), y, 0.020 + 0.012 * math.sin(a)) for a in [j * math.pi / 6 for j in range(12)]],
                0.0011,
                "steel_worn",
                4,
                closed=True,
            )
            g.lathe(
                [(0.004, -0.001), (0.0105, -0.001), (0.0105, 0.001), (0.004, 0.001), (0.004, -0.001)],
                (x, y, -0.001),
                "steel_worn",
                12,
                "Y",
            )
            g.box((0.0052, 0.002, 0.040), (x, y, -0.030), "steel_worn")
            [g.box((0.004, 0.002, 0.0045), (x + 0.0045, y, -0.034 - 0.006 * i), "steel_worn") for i in range(3)]
        if k == 3:
            [
                blot(g, (x + q_, -0.0162, z_), (0, -1, 0), r_, "sticker_white_paint" if 0 else "wood_pale", 8, i)
                for i, (q_, z_, r_) in enumerate(((0.004, 0.004, 0.007), (-0.006, -0.012, 0.005)))
            ]  # the varnish is worn off where this key hung
    marker("at_key", (0.15, -0.046, 0.018))
    done(g, "key_board", 2000, wall=True, views=("front", "face"), shots=[shot("text", (0.12, -0.30, 0.12), (0.09, 0, 0.06))])


def key():
    """An old lever-lock key with a small red fibre tag on a split ring."""
    g = new(0.1, dust=0, low=0)
    m = "brass"
    g.pipe(
        [(0.0145 * math.cos(a) * 1.15, 0, 0.0145 * math.sin(a) * 0.95) for a in [j * math.pi / 9 for j in range(18)]],
        0.0032,
        m,
        7,
        closed=True,
    )
    g.lathe(
        [
            (0.0036, -0.0165),
            (0.0058, -0.0175),
            (0.0058, -0.0195),
            (0.0040, -0.0205),
            (0.0052, -0.0225),
            (0.0052, -0.0245),
            (0.0036, -0.0255),
            (0.0036, -0.070),
            (0.0028, -0.072),
        ][::-1],
        (0, 0, 0),
        m,
        10,
        cap=(1, 0),
    )
    for z, h, w in ((-0.0665, 0.0045, 0.013), (-0.0585, 0.0080, 0.010), (-0.0505, 0.0045, 0.013)):
        g.box((w, 0.0026, h), (w / 2 + 0.002, 0, z), m, b=0.0004)
    g.box((0.0045, 0.0026, 0.021), (0.0045, 0, -0.0585), m)
    g.pipe(
        [
            (-0.016 + 0.009 * math.cos(a), 0.0048 * math.sin(a), -0.0060 + 0.009 * math.sin(a))
            for a in [j * math.pi / 6 for j in range(12)]
        ],
        0.0009,
        "steel_worn",
        5,
        closed=True,
    )
    a = 0.42
    T = hung(g, -0.0264, -0.0251, -0.0040, -a, 0.0165, 0.034, old=0)
    H = [
        (-0.0082, -0.015),
        (-0.0062, -0.017),
        (0.0062, -0.017),
        (0.0082, -0.015),
        (0.0082, 0.012),
        (0.0045, 0.017),
        (-0.0045, 0.017),
        (-0.0082, 0.012),
    ]
    f = [T.P(u, v, 0) for u, v in H]
    k = [T.P(u, v, -0.0014) for u, v in H]
    n = len(H)
    g.add(
        f + k,
        [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i + n, (i + 1) % n + n, (i + 1) % n, i) for i in range(n)],
        "red_paint",
    )
    T.ink([(0.0021 * math.cos(j * math.pi / 4), 0.0128 + 0.0021 * math.sin(j * math.pi / 4)) for j in range(9)], 0.0010, "brass")
    T.type("CELL", 0, 0.0030, 0.0040, "sticker_white_paint", align="C", wob=0, bold=0.17)
    T.type("1", 0, -0.0085, 0.0085, "sticker_white_paint", align="C", wob=0, bold=0.15)
    done(g, "key_vorne", 1100, ground=False, views=("front", "face"))


def wall_map():
    """Framed floor plan under old varnish: rooms, doors, a red pin for the visitor."""
    import json

    g = new(0.15, low=0)
    P = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "plan.json")))
    W, H = 1.3, 1.46
    F = 0.032
    g.box((W - 0.01, 0.008, H - 0.01), (0, -0.004, 0), "wood_dark")
    [g.box((W, 0.024, F), (0, -0.012, s * (H / 2 - F / 2)), "wood_dark", b=0.005) for s in (-1, 1)]
    [g.box((F, 0.024, H - 2 * F), (s * (W / 2 - F / 2), -0.012, 0), "wood_dark", b=0.005) for s in (-1, 1)]
    [screw(g, (a * (W / 2 - F / 2), -0.024, b * (H / 2 - F / 2)), (0, -1, 0), 0.007, "brass") for a in (-1, 1) for b in (-1, 1)]
    S = hung(g, 0, 0, -0.0092, 0, W - 2 * F + 0.006, H - 2 * F + 0.006, seed=2, old=0.55)
    S.body("paper_old", 10, 12)
    s = 0.0235
    ox, oz = 0, -22.0
    f = lambda x, z: ((x - ox) * s, -(z - oz) * s - 0.05)
    hw, hh = W / 2 - F, H / 2 - F
    N = {
        "night": ("NIGHT DESK",),
        "power": ("POWER",),
        "prep": ("PREPARATION",),
        "sleep": ("SLEEP", "LABORATORY"),
        "office": ("DIRECTOR", "DR A. VORNE"),
        "store": ("COLD", "STORE"),
        "contain": ("CONTAINMENT",),
    }
    for r in P["rooms"]:
        (a, b), (c, d) = f(r["x0"], r["z1"]), f(r["x1"], r["z0"])
        fill = {
            "power": "paper_yellow",
            "contain": "card_red",
            "sleep": "paper_blue",
            "prep": "paper_green",
            "store": "paper_pink",
            "office": "paper_white",
            "night": "paper_white",
        }.get(r["id"], "paper_white")
        S.rect(a, b, c, d, fill, 0.0004)
        S.frame(a, b, c, d, 0.0052, "ink")
        if r["id"] == "contain":
            [
                S.ink([(a + 0.012, b + 0.02 + 0.05 * k), (a + 0.05, b + 0.058 + 0.05 * k)], 0.004, "paper_pink", 0.0008)
                for k in range(6)
            ]
            [
                S.ink([(c - 0.05, b + 0.02 + 0.05 * k), (c - 0.012, b + 0.058 + 0.05 * k)], 0.004, "paper_pink", 0.0008)
                for k in range(6)
            ]
        if r["id"] in N:
            L = N[r["id"]]
            sz = 0.0165 if r["id"] not in ("power", "night", "office") else 0.0125
            for i, t in enumerate(L):
                S.l = 0.0012
                S.type(
                    t,
                    (a + c) / 2,
                    (b + d) / 2 + (len(L) - 1) * sz * 0.8 - i * sz * 1.6 - sz / 2,
                    sz if t != "DR A. VORNE" else 0.0098,
                    "ink" if r["id"] != "contain" else "paper_white",
                    mono=False,
                    align="C",
                    wob=0,
                    bold=0.15,
                    wide=0.78 if r["id"] != "power" else 0.72,
                )
                S.l = 0.0004
    S.l = 0.0009
    for d in P["doors"]:
        x, z = f(d["x"], d["z"])
        w = d["w"] * s / 2
        (
            S.rect(x - w, z - 0.0042, x + w, z + 0.0042, "paper_white")
            if d["axis"] == "x"
            else S.rect(x - 0.0042, z - w, x + 0.0042, z + w, "paper_white")
        )
        if d["kind"] == "leaf":
            S.l = 0.0012
            k = [(w * 2 * math.cos(t), w * 2 * math.sin(t)) for t in (0, 0.5, 1.0, 1.4)]
            S.ink(
                (
                    [(x - w + a, z + b) for a, b in k] + [(x - w, z)]
                    if d["axis"] == "x"
                    else [(x + b, z - w + a) for a, b in k] + [(x, z - w)]
                ),
                0.0012,
                "ink_soft",
            )
            S.l = 0.0009
    for w in P["windows"]:
        x, z = f(w["x"], w["z"])
        S.rect(x - 0.0012, z - w["w"] * s / 2, x + 0.0012, z + w["w"] * s / 2, "paper_blue")
    S.l = 0.0012
    S.head("LEVEL 1   LABORATORIES", 0.050, 0, hh - 0.062, "ink", 0.012, res=2)
    S.type("ASHMOOR STATION    SAFETY PLAN 3    REVISED MAY 1986", 0, hh - 0.118, 0.0125, "ink_soft", align="C")
    S.rule(-hw + 0.05, hh - 0.135, hw - 0.05, hh - 0.135, 0.0016)
    x, z = f(0, 1.4)
    S.type("LIFT", x, z - 0.006, 0.0125, mono=False, align="C", bold=0.15, wob=0)
    x, z = f(0, -45.5)
    S.type("SERVICE\nLIFT", x, z + 0.004, 0.0085, mono=False, align="C", bold=0.15, wob=0, wide=0.7)
    y0 = -hh + 0.10
    S.type("YELLOW  POWER", -hw + 0.075, y0 + 0.10, 0.012)
    S.type("BLUE    SLEEP LABORATORY", -hw + 0.075, y0 + 0.075, 0.012)
    S.type("RED     CONTAINMENT", -hw + 0.075, y0 + 0.05, 0.012)
    S.type("GREEN   PREPARATION", -hw + 0.075, y0 + 0.025, 0.012)
    [
        S.rect(-hw + 0.040, y0 + 0.0985 - 0.025 * i, -hw + 0.064, y0 + 0.1135 - 0.025 * i, m)
        for i, m in enumerate(("paper_yellow", "paper_blue", "card_red", "paper_green"))
    ]
    S.type("IN CASE OF ALARM WALK TO THE LIFT. DO NOT RUN.\nDO NOT SPEAK.", -hw + 0.040, y0 - 0.035, 0.0125, "ink_red")
    [S.ink([(hw - 0.12, y0 + a), (hw - 0.12, y0 + b)], 0.0022, "ink") for a, b in ((0.0, 0.09),)]
    S.fill([(hw - 0.132, y0 + 0.07), (hw - 0.120, y0 + 0.066), (hw - 0.120, y0 + 0.105)], "ink")
    S.type("N", hw - 0.12, y0 + 0.113, 0.018, mono=False, align="C", bold=0.14)
    [
        S.rect(
            hw - 0.26 + 0.0235 * 2.5 * i,
            y0 - 0.038,
            hw - 0.26 + 0.0235 * 2.5 * (i + 1),
            y0 - 0.030,
            ("ink", "paper_white")[i % 2],
        )
        for i in range(2)
    ]
    S.frame(hw - 0.26, y0 - 0.038, hw - 0.26 + 0.1175, y0 - 0.030, 0.001)
    S.type("0      5 M", hw - 0.263, y0 - 0.025, 0.0095)
    x, z = f(-6.6, -2.6)
    g.lathe([(0.0, -0.012), (0.007, -0.010), (0.0085, -0.005), (0.006, 0)], (x, -0.0105, z), "red_paint", 10, "Y")
    (
        S.type("YOU ARE HERE", x - 0.012, z - 0.030, 0.0118, "ink_red", mono=False, align="R", bold=0.16, wob=0)
        if 0
        else S.type("YOU ARE\nHERE", x - 0.045, z + 0.004, 0.0135, "ink_red", mono=False, align="R", bold=0.16, wob=0)
    )
    S.ink([(x - 0.040, z + 0.002), (x - 0.012, z)], 0.0016, "ink_red")
    S.ring(0.45, -0.30, 0.040, 0.0045, k=26, a1=5.4)
    [
        S.fill(
            [
                (hw - 0.03 + 0.02 * a - 0.0, -0.2 - 0.03 * k),
                (hw - 0.03 + 0.02 * a + 0.012, -0.2 - 0.03 * k - 0.004),
                (hw - 0.03 + 0.02 * a + 0.004, -0.21 - 0.03 * k - 0.006),
            ],
            "ink_coffee_thin",
        )
        for a, k in ((0, 0), (0.5, 1.4), (-0.4, 2.2))
    ]
    done(
        g,
        "wall_map",
        6000,
        wall=True,
        views=("face",),
        shots=[shot("close", (-0.05, -0.75, 0.18), (-0.05, 0, 0.14)), shot("low", (-0.2, -0.8, -0.45), (-0.2, 0, -0.45))],
    )


def wall_phone():
    g = new(0.15)
    g.box((0.22, 0.07, 0.30), (0, -0.035, 0), "cab_grey", b=0.01)
    [g.box((0.13, 0.004, 0.007), (0, -0.072, 0.10 - 0.016 * k), "plastic_black") for k in range(5)]
    g.lathe([(0.02, -0.012), (0.022, 0)], (0.05, -0.07, -0.08), "red_paint", 10, "Y", cap=(1, 0))
    card(g, -0.045, -0.080, -0.0705, 0.09, 0.03, "LIFT", None, "paper_old", "ink", screws=0)
    [screw(g, (a * 0.095, -0.070, b * 0.135), (0, -1, 0), 0.0045, "steel") for a in (-1, 1) for b in (-1, 1)]
    boxchips(g, (0.22, 0.07, 0.30), (0, -0.035, 0), 5, 0.011, 0.010, 3)
    g.box((0.155, 0.003, 0.095), (0, -0.0705, 0.068), "steel_worn", b=0.001)
    [screw(g, (a * 0.070, -0.0722, 0.068 + b * 0.040), (0, -1, 0), 0.003, "steel") for a in (-1, 1) for b in (-1, 1)]
    card(g, 0, 0.0, -0.0705, 0.150, 0.022, "PRESS AND SPEAK", None, "sticker_white_paint", "ink")
    card(g, 0.052, -0.118, -0.0702, 0.070, 0.016, "CALL", None, None, "sticker_white_paint")
    g.lathe([(0.031, -0.003), (0.031, 0)], (0.05, -0.07, -0.08), "steel_worn", 14, "Y", cap=(1, 0))
    [g.box((0.044, 0.014, 0.018), (0, -0.010, z), "steel_worn", b=0.003) for z in (0.36, 0.75, 1.1)]
    g.lathe([(0.017, 0.148), (0.017, 0.166)], (0, -0.03, 0), "steel_worn", 8, cap=(1, 1))
    blot(g, (0.052, -0.0702, -0.045), (0, -1, 0), 0.026, "ink_shoe", 11, 2, 1.2, 0.0004)
    drip(g, (-0.06, -0.0708, -0.135), (0, -1, 0), 0.02, 0.006, seed=2)
    s = hung(g, 0.02, 0.104, -0.0742, 0.06, 0.10, 0.028, None, 3, 0.6)
    s.body("tape_clear_paper", 2, 1)
    s.hand("it answers first", -0.046, -0.004, 0.0078, "ink_red")
    g.pipe([(0, -0.03, 0.15), (0, -0.03, 1.2)], 0.011, "steel_worn", 6)
    l = G()
    l.lathe([(0, -0.016), (0.012, -0.012), (0.014, 0)], (-0.06, -0.07, -0.125), "lamp_amber_glow", 8, "Y")
    l.obj("lamp")
    done(g, "wall_phone", 1800, ground=False, views=("front",), shots=[shot("close", (0.12, -0.62, 0.05), (0, 0, -0.0))])


A = [breaker_panel, hospital_bed, eeg, fume_hood, shelf_unit, bookcase]
B = [
    cell,
    sealed_door,
    lab_door,
    lift_doors,
    tube_lamp,
    red_lamp,
    lantern,
    desk_lamp,
    logbook,
    key_board,
    key,
    wall_map,
    wall_phone,
]
run({"A": A, "B": B}.get(os.environ.get("PART"), A + B))
