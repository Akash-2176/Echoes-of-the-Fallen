# The buildings of Areas 3, 4 and 5 from their ground plans (art/wards, art/core, art/echo: plan.json). ONLY=wards_shell|core_shell|echo_shell sh art/build.sh deep/shell
# One object per room ("room_<id>"), so what is out of view is not drawn. SHOTS=a,b picks the preview pictures.
import sys, os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _deepkit import *

HALF = dict(cm=("conc_white_a", "conc_white_b"))
LIFT = dict(
    low="sheet_lift", hl=1.0, up=("sheet_lift",), floor=("plain", ("steel_dark",), 0.6), ceil="flat", cm=("steel",), dirt=0.7
)
PRIVATE = dict(
    low=("wood_rich_a", "wood_rich_b", "wood_rich_a", "wood_rich_c"),
    hl=2.1,
    up=("conc_cream_b", "conc_cream_a"),
    floor=("plain", ("carpet_a", "carpet_b", "carpet_a"), 0.9),
    ceil="flat",
    cm=("conc_cream_a", "conc_cream_b"),
    skirt="wood_rich_b",
    dado=None,
    step=0.45,
    dirt=0.8,
)


def panels(
    S, rid, h=2.1, w=0.84, m=("wood_rich_a", "wood_rich_b", "wood_rich_c"), rows=((0.24, 0.92), (1.04, 1.96)), cap="wood_rich_b"
):
    """Raised wooden panelling: stiles, rails, fields, a shelf moulding on top."""
    g = S.O[rid]
    q = S.q
    for sd in "nsew":
        W = S.W(rid, sd)
        for a, b in S.free(rid, sd, 0, h, 0.075, 0.2):
            n = max(1, round((b - a) / w))
            d = (b - a) / n
            for v0, v1 in ((0.12, rows[0][0]), *[(rows[i][1], rows[i + 1][0]) for i in range(len(rows) - 1)], (rows[-1][1], h)):
                slab(g, *W, a, b, v0, v1, 0, 0.022, m[1])
            for i in range(n + 1):
                u = a + i * d
                slab(g, *W, max(a, u - 0.05), min(b, u + 0.05), rows[0][0], rows[-1][1], 0, 0.024, m[1], b=0.004)
            for i in range(n):
                for v0, v1 in rows:
                    slab(
                        g,
                        *W,
                        a + i * d + 0.085,
                        a + (i + 1) * d - 0.085,
                        v0 + 0.045,
                        v1 - 0.045,
                        0,
                        0.016,
                        m[0] if q.random() < 0.7 else m[2],
                        b=0.012,
                    )
            slab(g, *W, a, b, h, h + 0.035, 0, 0.05, cap, b=0.008)


# =================================================================== Area 3
NW = (
    (
        (
            -0.40,
            0.04,
            0.21,
            0.30,
            "paper_white",
            0.02,
            (
                ("VISITING", "h", 0.022),
                ("SUNDAY   14:00 - 15:00\nNOT BEHIND THE\nBLUE LINE.\nNOBODY CAME IN\nOCTOBER.", "t", 0.0088),
            ),
        ),
        (
            -0.10,
            0.08,
            0.21,
            0.28,
            "paper_old",
            -0.03,
            (("MEALS", "h", 0.024), ("07:00   PORRIDGE\n12:00   SOUP\n18:00   BREAD, TEA", "t", 0.0092)),
        ),
        (
            0.19,
            -0.05,
            0.21,
            0.29,
            "paper_green",
            0.03,
            (
                ("NIGHT ROUND", "h", 0.020),
                ("22:00  LAMPS\n00:00  LAMPS\n02:00  LAMPS\n04:00  LAMPS", "t", 0.0095),
                ("02:00 is the last one", "r", 0.012),
            ),
        ),
        (0.47, 0.10, 0.15, 0.11, "paper_yellow", -0.05, (("have you seen\nmy slippers?", "b", 0.013),)),
    ),
    (
        (
            -0.42,
            0.02,
            0.21,
            0.30,
            "paper_white",
            -0.02,
            (("BATHS", "h", 0.026), ("MON  WED  FRI\nTWO AT A TIME.\nSTAY WITH THEM.", "t", 0.0090)),
        ),
        (
            -0.12,
            0.06,
            0.21,
            0.29,
            "paper_blue",
            0.03,
            (
                ("TO ALL NURSES", "h", 0.018),
                ("IF A PATIENT WAVES\nFROM THE FAR END OF\nTHE HALL, CHECK THE\nBED FIRST.", "t", 0.0088),
                ("L.P.", "b", 0.016),
            ),
        ),
        (
            0.19,
            0.03,
            0.21,
            0.30,
            "paper_old",
            -0.03,
            (
                ("CHAPEL", "h", 0.024),
                ("OPEN DAY AND NIGHT.\nPLEASE PUT OUT\nTHE CANDLES.", "t", 0.0092),
                ("please do not", "r", 0.015),
            ),
        ),
        (0.46, -0.08, 0.17, 0.13, "paper_pink", 0.04, (("draughts today\nat four", "b", 0.014),)),
    ),
)


def lightwindow(S, rid, sd, u, v0=0.80, w=1.05, h=2.05, seed=1, lost=0.12):
    """A window onto nothing: a painted view on opal glass, with dead tubes behind it. Below ground nobody would have seen the sky."""
    g = S.O[rid]
    W = S.W(rid, sd)
    q = random.Random(seed)
    fr = "wood_white"
    nu, nv = 2, 5
    for k in (-1, 1):
        slab(g, *W, u + k * w / 2 - 0.045, u + k * w / 2 + 0.045, v0 - 0.04, v0 + h + 0.04, 0, 0.07, fr)
    for v in (v0, v0 + h):
        slab(g, *W, u - w / 2, u + w / 2, v - 0.045, v + 0.045, 0, 0.07, fr)
    slab(g, *W, u - w / 2 - 0.09, u + w / 2 + 0.09, v0 - 0.085, v0 - 0.045, 0, 0.15, fr, b=0.008)
    wquad(g, W, [(u - w / 2, v0), (u + w / 2, v0), (u + w / 2, v0 + h), (u - w / 2, v0 + h)], "void", 0.004)
    for k in (-0.3, 0.0, 0.3):
        g.pipe([pt(*W, u + k * w, v0 + 0.1, 0.016), pt(*W, u + k * w, v0 + h - 0.1, 0.016)], 0.013, "tube_off_glass", 6)
    slab(g, *W, u - 0.014, u + 0.014, v0, v0 + h, 0.03, 0.062, fr, b=0.004)
    for j in range(1, nv):
        slab(g, *W, u - w / 2, u + w / 2, v0 + h * j / nv - 0.012, v0 + h * j / nv + 0.012, 0.03, 0.060, fr, b=0.004)
    for i in range(nu):
        for j in range(nv):
            a, b = u - w / 2 + w * i / nu + 0.012, u - w / 2 + w * (i + 1) / nu - 0.012
            c, d = v0 + h * j / nv + 0.010, v0 + h * (j + 1) / nv - 0.010
            if q.random() < lost:  # broken pane
                e = q.uniform(0.25, 0.6)
                wquad(
                    g,
                    W,
                    [
                        (a, c),
                        (b, c),
                        (b, c + (d - c) * e * 0.4),
                        (a + (b - a) * 0.45, c + (d - c) * e * 0.25),
                        (a, c + (d - c) * e),
                    ],
                    "opal_glass_b",
                    0.040,
                )
                continue
            m = ("opal_glass_d", "opal_glass_c", "opal_glass_b", "opal_glass_a", "opal_glass_a")[j]
            wquad(g, W, [(a, c), (b, c), (b, d), (a, d)], m, 0.040)
            if j == 1:
                hh = lambda x: 0.32 + 0.30 * nz(x * 2.2, seed * 1.7)
                n = 5
                ps = [(a + (b - a) * k / n, c + (d - c) * hh(a + (b - a) * k / n)) for k in range(n + 1)]
                [wquad(g, W, [(p[0], c), (r[0], c), r, p], "opal_glass_d", 0.0412) for p, r in zip(ps, ps[1:])]


def ironcolumn(S, rid, x, z, r=0.075):
    g = S.O[rid]
    h = S.R[rid]["h"]
    g.lathe(
        [
            (r * 2.0, 0),
            (r * 2.0, 0.05),
            (r * 1.5, 0.09),
            (r * 1.5, 0.16),
            (r * 1.05, 0.24),
            (r, 0.30),
            (r * 0.92, h - 0.62),
            (r * 1.25, h - 0.60),
            (r * 1.25, h - 0.54),
            (r * 0.95, h - 0.50),
            (r * 1.1, h - 0.36),
            (r * 1.9, h - 0.16),
            (r * 2.3, h - 0.12),
            (r * 2.3, h),
        ],
        (x, y_(z), 0),
        "iron_col",
        10,
    )
    S.col("column", (0.24, 0.24, h), (x, y_(z), h / 2))
    for k in range(5):
        a = S.q.random() * 6.28
        blot(
            g,
            (x + math.cos(a) * r * 0.985, y_(z) + math.sin(a) * r * 0.985, S.q.uniform(0.4, 2.2)),
            (math.cos(a), math.sin(a), 0),
            S.q.uniform(0.012, 0.03),
            "rust_spot",
            7,
            k,
            1.6,
            0.003,
        )


def pads(S, rid, torn, text, seed):
    """Quilted canvas on all walls; what was left in it."""
    g = S.O[rid]
    q = random.Random(seed)
    rows = ((0.10, 0.80), (0.83, 1.53), (1.56, 2.26))
    spots = []
    for sd in "nsew":
        W = S.W(rid, sd)
        for a, b in S.free(rid, sd, 0, 2.2, 0.09, 0.2):
            n = max(1, round((b - a) / 0.58))
            d = (b - a) / n
            slab(g, *W, a, b, 0.02, 0.09, 0, 0.06, "canvas_floor_leather", b=0.012, cut=1.2)
            slab(g, *W, a, b, 2.27, 2.33, 0, 0.05, "wood_frame", b=0.006, cut=1.4)
            for i in range(n):
                for v0, v1 in rows:
                    u0, u1 = a + i * d + 0.010, a + (i + 1) * d - 0.010
                    m = q.choice(("canvas_fabric_a", "canvas_fabric_a", "canvas_fabric_b", "canvas_fabric_c"))
                    N = 4
                    sag = q.uniform(0.75, 1.15)
                    R = []
                    for j in range(N + 1):
                        row = []
                        for k in range(N + 1):
                            s, t = k / N * 2 - 1, j / N * 2 - 1
                            e = (1 - abs(s) ** 3.2) * (1 - abs(t) ** 3.2)
                            f = 0.012 + 0.060 * sag * max(0, e) ** 0.6
                            f -= 0.022 * max(0, 1 - math.hypot(s, t) / 0.45)
                            row.append(pt(*W, u0 + (u1 - u0) * (s + 1) / 2, v0 + (v1 - v0) * (t + 1) / 2, max(0.006, f)))
                        R.append(row)
                    V = [p for r in R for p in r]
                    F = []
                    inn = Vector(W[2])
                    for j in range(N):
                        for k in range(N):
                            f = (j * (N + 1) + k, j * (N + 1) + k + 1, (j + 1) * (N + 1) + k + 1, (j + 1) * (N + 1) + k)
                            nn = (Vector(V[f[1]]) - Vector(V[f[0]])).cross(Vector(V[f[3]]) - Vector(V[f[0]]))
                            F.append(f if nn.dot(inn) > 0 else f[::-1])
                    g.add(V, F, m, True)
                    blot(g, pt(*W, (u0 + u1) / 2, (v0 + v1) / 2, 0.050 * sag), W[2], 0.014, "strap_leather", 5, 1, 1.0, 0.003)
                    spots.append((W, (u0 + u1) / 2, (v0 + v1) / 2, u1 - u0, v1 - v0))
                    if q.random() < 0.25:
                        blot(
                            g,
                            pt(*W, u0 + (u1 - u0) * q.uniform(0.3, 0.7), v0 + (v1 - v0) * q.uniform(0.3, 0.7), 0.070 * sag),
                            W[2],
                            q.uniform(0.05, 0.13),
                            "canvas_stain_fabric",
                            13,
                            int(q.random() * 99),
                            0.8,
                            0.003,
                        )
    mid = [p for p in spots if 0.9 < p[2] < 1.5]
    for W, u, v, w, h in q.sample(mid, min(5, len(mid))):  # nails: four or five lines close together
        a = q.uniform(-0.25, 0.25)
        n = q.choice((4, 5, 4))
        L = q.uniform(0.14, 0.30)
        u0 = u - 0.09
        for k in range(n):
            x = u0 + k * 0.024
            wquad(
                g,
                W,
                [
                    (x - 0.003, v + L / 2 - 0.012 * k),
                    (x + 0.003, v + L / 2 - 0.012 * k),
                    (x + a * L + 0.0015, v - L / 2 + 0.01 * q.random()),
                    (x + a * L - 0.0015, v - L / 2),
                ],
                "ink_scratch",
                0.074,
            )
    for W, u, v, w, h in q.sample([p for p in spots if p[2] < 1.5 and p not in mid[:1]], torn):  # torn open, wool comes out
        blot(g, pt(*W, u, v, 0.069), W[2], 0.15, "ink_scratch", 11, seed, 1.35, 0.004)
        for k in range(9):
            c = pt(*W, u + q.uniform(-0.09, 0.09), v + q.uniform(-0.17, 0.13), q.uniform(0.062, 0.09))
            r = q.uniform(0.03, 0.065)
            g.lathe([(0, -r * 0.7), (r, -r * 0.1), (r * 0.75, r * 0.5), (0, r * 0.7)], c, "wool_stuffing", 5)
        for k in range(4):
            c = pt(*W, u + q.uniform(-0.25, 0.25), 0, q.uniform(0.1, 0.4))
            r = q.uniform(0.02, 0.05)
            g.lathe([(r, 0), (r * 0.8, r * 0.5), (0, r * 0.75)], c, "wool_stuffing", 6)
    if text:
        W, u, v, w, h = max(mid, key=lambda p: abs(p[0][2][0]) * 2 - abs(p[1] - (S.R[rid]["z0"] + S.R[rid]["z1"]) / 2))
        S_ = wsheet(g, W, u, v, w, h, 0.077, 0, seed)
        [S_.hand(t, 0, 0.12 - 0.10 * i, 0.045, "ink_scratch", align="C", bold=0.13) for i, t in enumerate(text)]


def wards():
    LK = {
        "lift": LIFT,
        "wardhall": dict(
            low="mortar_sea",
            hl=1.4,
            up=("conc_white_a", "conc_white_b"),
            floor=("plain", ("rub_lino_a", "rub_lino_b", "rub_lino_c"), 0.8),
            ceil="plaster",
            skirt="trim_sea",
            dado="mortar_sea_dark",
            path=(0.27, 0.215, 0.15),
            dirt=1.0,
        ),
        "dorm": dict(
            low="mortar_dorm",
            hl=1.15,
            up=("conc_grey_a", "conc_grey_b"),
            floor=("check", ("rub_dorm_a", "rub_dorm_b"), 0.6),
            ceil="plaster",
            skirt="trim_dark",
            dado="trim_dark",
        ),
        "dayroom": dict(
            low="mortar_day",
            hl=0.95,
            up=("conc_yellow_a", "conc_yellow_b"),
            floor=("parquet", ("wood_pq_a", "wood_pq_b", "wood_pq_c"), 0.49),
            ceil="board",
            skirt="wood_panel_b",
            dado="wood_panel_b",
            path=(0.36, 0.25, 0.14),
        ),
        "bath": dict(
            low="tile_white",
            hl=2.1,
            up=("conc_grey_a", "conc_grey_b"),
            floor=("plain", ("tile_floor_a", "tile_floor_b", "tile_floor_a"), 0.9),
            ceil="plaster",
            skirt="tile_edge",
            dado="tile_edge",
        ),
        "chapel": dict(
            low="wood_panel_b",
            hl=1.2,
            up=("conc_cream_a", "conc_chapel"),
            floor=("planks", ("wood_floor_a", "wood_floor_b", "wood_floor_c"), 0.17),
            ceil="flat",
            cm=("conc_cream_a", "conc_cream_b"),
            skirt=None,
            dado=None,
            dirt=0.8,
        ),
        "treat": dict(
            low="tile_treat",
            hl=1.65,
            up=("conc_grey_a", "conc_grey_b"),
            floor=("plain", ("terr_dark", "terr_dark", "terr_b"), 0.6),
            ceil="board",
            skirt="trim_dark",
            dado="trim_sea",
        ),
        "padded": dict(
            low="canvas_floor_leather",
            hl=2.3,
            up=("conc_grey_b", "conc_grey_a"),
            floor=("plain", ("canvas_floor_leather",), 0.8),
            ceil="flat",
            cm=("conc_grey_a", "conc_grey_b"),
        ),
        "child": dict(
            low=("paper_child_a", "paper_child_a", "paper_child_b"),
            hl=2.35,
            up=("conc_white_a", "conc_white_b"),
            floor=("plain", ("rub_child_a", "rub_child_b", "rub_child_a"), 0.6),
            ceil="plaster",
            skirt="wood_white",
            dado="wood_white",
            step=0.53,
            dirt=0.8,
        ),
        "office": dict(
            low="mortar_office",
            hl=1.05,
            up=("conc_cream_a", "conc_cream_b"),
            floor=("check", ("terr_dark", "terr_b"), 0.6),
            ceil="board",
            skirt="trim_dark",
            dado="trim_dark",
        ),
        "nurse": dict(
            low="mortar_nurse",
            hl=1.25,
            up=("conc_cream_a", "conc_cream_b"),
            floor=("plain", ("terr_c", "terr_a", "terr_a"), 0.6),
            ceil="board",
            skirt="wood_white",
            dado="wood_white",
            dirt=0.7,
        ),
        "private": PRIVATE,
    }
    S = Shell("wards", LK, 31)
    S.bare()
    O = S.O
    q = S.q
    for d in S.P["doors"]:
        S.doorframe(
            d,
            (
                "steel_dark"
                if d["id"] == "lift"
                else (
                    "steel_worn"
                    if d["kind"] == "cell"
                    else (
                        "wood_rich_b"
                        if d["id"] == "private"
                        else "wood_panel_b" if d["id"] in ("chapel", "day_s", "day_e") else "wood_white"
                    )
                )
            ),
        )
    for w in S.P["windows"]:
        S.window(w, "wood_white", 3 if w["id"] == "nurse" else 2, "wood_panel_b")
    halls = ("entry", "south", "west", "east", "north")
    # handrail along every hall wall, on brackets, worn bright by eleven thousand walks to the bath
    for rid in halls:
        g = O[rid]
        for sd in "nsew":
            W = S.W(rid, sd)
            for a, b in S.free(rid, sd, 0.7, 0.95, 0.16, 0.5):
                n = max(1, round((b - a - 0.2) / 1.3))
                g.pipe(
                    [
                        pt(*W, a, 0.86, 0.03),
                        pt(*W, a + 0.05, 0.86, 0.075),
                        *[pt(*W, a + 0.1 + (b - a - 0.2) * i / n, 0.86, 0.075) for i in range(n + 1)],
                        pt(*W, b - 0.05, 0.86, 0.075),
                        pt(*W, b, 0.86, 0.03),
                    ],
                    0.024,
                    "wood_panel_a",
                    6,
                )
                for i in range(n + 1):
                    u = a + 0.1 + (b - a - 0.2) * i / n
                    g.pipe(
                        [pt(*W, u, 0.79, 0.0), pt(*W, u, 0.79, 0.06), pt(*W, u, 0.845, 0.075)], 0.009, "iron_dark", 3, cap=False
                    )
                    slab(g, *W, u - 0.022, u + 0.022, 0.755, 0.825, 0, 0.006, "iron_dark")
    # heating and water pipes below the ceiling, all the way round
    for rid, sd, u0, u1 in (
        ("west", "w", -32.9, -10.3),
        ("east", "e", -32.9, -10.3),
        ("north", "n", -13.9, 13.9),
        ("south", "s", -13.9, -4.2),
        ("south", "s", 4.2, 13.9),
    ):
        W = S.W(rid, sd)
        S.pipe_run(rid, *W, u0, u1, 2.78, 0.055, "paint_grey", 0.13)
        S.pipe_run(rid, *W, u0, u1, 2.66, 0.028, "mortar_sea_dark", 0.09, n=6)
    for sd, k in (("w", -1), ("e", 1)):
        S.pipe_run("entry", *S.W("entry", sd), -7.0, -0.1, 2.78, 0.055, "paint_grey", 0.13)
    for rid, sd, u in (
        ("entry", "w", -4.4),
        ("entry", "e", -4.4),
        ("south", "s", -9.2),
        ("south", "s", 9.2),
        ("west", "e", -15.0),
        ("west", "e", -29.0),
        ("east", "w", -13.6),
        ("east", "w", -24.6),
        ("north", "n", -7.4),
        ("north", "n", 7.4),
    ):
        S.radiator(rid, S.W(rid, sd), u)
    # words on the walls
    W = S.W("entry", "w")
    g = O["entry"]
    wtext(g, W, "LEVEL 2", 0.30, -1.75, 2.12, "mortar_sea_dark")
    wtext(g, W, "WARDS", 0.15, -1.75, 1.82, "mortar_sea_dark")
    W = S.W("south", "n")
    g = O["south"]
    wtext(g, W, "DORMITORY", 0.20, -1.75, 1.98, "mortar_sea_dark")
    arrow(g, W, -2.88, 1.98, 0.38, -1, "mortar_sea_dark")
    wtext(g, W, "DAY ROOM", 0.20, 1.70, 1.98, "mortar_sea_dark")
    arrow(g, W, 2.72, 1.98, 0.38, 1, "mortar_sea_dark")
    wtext(g, W, "CELLS", 0.15, -1.38, 1.68, "mortar_sea_dark")
    wtext(g, W, "NURSES", 0.15, 1.50, 1.68, "mortar_sea_dark")
    W = S.W("west", "e")
    g = O["west"]
    wtext(g, W, "BATHS", 0.14, -22.8, 1.95, "mortar_sea_dark")
    W = S.W("east", "w")
    wtext(O["east"], W, "TREATMENT", 0.14, -26.4, 1.95, "mortar_sea_dark")
    W = S.W("north", "s")
    wtext(O["north"], W, "CHAPEL", 0.15, -1.75, 1.95, "mortar_sea_dark")
    S.board("entry", S.W("entry", "e"), -1.9, NW[0], 1)
    S.board("west", S.W("west", "w"), -24.6, NW[1], 2)
    S.extinguisher("south", S.W("south", "n"), -9.6)
    S.extinguisher("north", S.W("north", "n"), 4.6)
    for rid, sd, u in (
        ("entry", "w", -6.2),
        ("south", "n", -3.6),
        ("south", "n", 3.6),
        ("west", "e", -13.0),
        ("east", "w", -15.6),
        ("east", "w", -21.8),
        ("north", "s", -6.0),
        ("north", "s", 6.0),
        ("west", "e", -20.2),
    ):
        S.conduit(rid, S.W(rid, sd), u, 1.45, 2.6)
    # a blue line on the floor: patients stay behind it
    for rid, z0, z1 in (("entry", -7.15, -0.05),):
        for k in range(12):
            a = -3.9 + 0.65 * k
            (
                face(
                    g := O[rid],
                    [
                        (a + 0.01, y_(-1.42), 0.0036),
                        (a + 0.64, y_(-1.42), 0.0036),
                        (a + 0.64, y_(-1.34), 0.0036),
                        (a + 0.01, y_(-1.34), 0.0036),
                    ],
                    "paint_line_blue",
                    (0, 0, 1),
                )
                if q.random() > 0.12
                else None
            )
    # dormitory: iron columns, beams, dead windows
    for x in (-7.4, -3.6):
        for z in (-13.8, -17.6):
            ironcolumn(S, "dorm", x, z)
    for x in (-7.4, -3.6):
        O["dorm"].box((0.20, 10.8, 0.22), (x, y_(-15.8), 3.29), "iron_col", b=0.01, cut=1.2, skip="-y+y+z")
    for z in (-13.8, -17.6):
        O["dorm"].box((10.7, 0.14, 0.12), (-5.45, y_(z), 3.34), "iron_col", cut=1.2, skip="-x+x+z")
    for i, u in enumerate((-12.6, -15.8, -19.0)):
        lightwindow(S, "dorm", "e", u, seed=i + 3)
    for i, u in enumerate((-8.9, -5.45, -2.0)):
        lightwindow(S, "dorm", "n", u, seed=i + 9, lost=0.2 if i == 1 else 0.08)
        S.radiator("dorm", S.W("dorm", "n"), u, 10, 0.52)
    for x0, x1, z in (
        (-10.4, -7.9, -12.7),
        (-10.4, -7.9, -15.4),
        (-3.1, -0.5, -14.2),
        (-3.1, -0.5, -17.4),
    ):  # curtain rails between the beds
        g = O["dorm"]
        g.pipe([(x0, y_(z), 2.35), (x1, y_(z), 2.35)], 0.012, "steel_rail", 6)
        [g.pipe([(x, y_(z), 2.35), (x, y_(z), 3.4)], 0.006, "steel_rail", 4) for x in (x0 + 0.05, (x0 + x1) / 2, x1 - 0.05)]
        e = q.choice((x0, x1 - 0.5))
        n = 9
        R = [
            [
                (
                    e + 0.5 * k / n + 0.02 * math.sin(j),
                    y_(z) + 0.045 * math.sin(k * 2.3 + j * 0.3) * (1 + 0.3 * j),
                    2.34 - (1.5 + 0.12 * nz(k * 0.7, z)) * j / 4,
                )
                for k in range(n + 1)
            ]
            for j in range(5)
        ]
        g.strip(R, "sheet_fabric", True)
        g.strip([[(p[0], p[1] + 0.004, p[2]) for p in r] for r in R[::-1]], "sheet_fabric", True)
    # day room: a painted lake somebody loved, faded; hatch to nowhere
    W = S.W("day", "n")
    g = O["day"]
    u0, u1, v0, v1 = 2.2, 7.4, 1.05, 2.95
    k_ = right(W)
    fx = lambda t: (u0 + (u1 - u0) * t if k_ > 0 else u1 - (u1 - u0) * t)

    def paint(ps, m, w):
        wquad(g, W, [(fx(a), v0 + (v1 - v0) * b) for a, b in ps], m, w)

    n = 12
    for i in range(n):
        a, b = i / n, (i + 1) / n
        paint(
            [(a, 0.50), (b, 0.50), (b, 0.98 + 0.02 * nz(b * 5)), (a, 0.98 + 0.02 * nz(a * 5))],
            "paper_m_sky" if False else "print_sky",
            0.0030,
        )
        paint([(a, 0.02), (b, 0.02), (b, 0.50), (a, 0.50)], "print_hill_far", 0.0030)

    def hills(f, base, m, w):
        for i in range(24):
            a, b = i / 24, (i + 1) / 24
            paint([(a, base), (b, base), (b, f(b)), (a, f(a))], m, w)

    hills(lambda t: 0.62 + 0.13 * nz(t * 3.1, 2.0) + 0.05 * nz(t * 9, 1.0), 0.49, "print_hill", 0.0036)
    hills(lambda t: 0.53 + 0.05 * nz(t * 7, 5.0) + 0.03 * nz(t * 19, 3.0), 0.46, "print_tree", 0.0042)
    for a, b, c in ((0.30, 0.36, 0.10), (0.55, 0.28, 0.16), (0.42, 0.20, 0.12), (0.66, 0.40, 0.07), (0.22, 0.26, 0.06)):
        paint([(a, b), (a + c, b), (a + c * 0.96, b + 0.012), (a + 0.01, b + 0.012)], "print_white", 0.0040)
    paint([(0.70, 0.24), (0.80, 0.24), (0.785, 0.18), (0.715, 0.18)], "print_dark", 0.0046)
    paint([(0.748, 0.25), (0.756, 0.25), (0.756, 0.42), (0.748, 0.42)], "print_dark", 0.0046)  # a boat without anybody in it
    for i in range(9):
        t = 0.03 + 0.012 * i + 0.02 * q.random()
        hh = 0.30 + 0.22 * q.random()
        paint([(t - 0.018, 0.03), (t + 0.018, 0.03), (t, 0.03 + hh)], "print_tree", 0.0050)
        t = 0.97 - 0.012 * i - 0.02 * q.random()
        paint([(t - 0.02, 0.03), (t + 0.02, 0.03), (t, 0.03 + hh * 0.9)], "print_tree", 0.0052)
    for i in range(16):
        s = (fx(q.uniform(0.05, 0.95)), v0 + (v1 - v0) * q.uniform(0.08, 0.92))
        blot(g, pt(*W, *s), W[2], q.uniform(0.03, 0.17), q.choice(("conc_yellow_a", "conc_yellow_b")), 11, i * 7, 0.8, 0.0062)
    for a, b in ((u0 - 0.03, u1 + 0.03),):
        [slab(g, *W, a, b, v - 0.02, v + 0.02, 0, 0.014, "wood_panel_b", cut=1.2) for v in (v0, v1)]
        [slab(g, *W, u - 0.02, u + 0.02, v0, v1, 0, 0.014, "wood_panel_b", cut=1.0) for u in (a, b)]
    W = S.W("day", "w")
    lightwindow(S, "day", "w", -13.0, seed=21)
    lightwindow(S, "day", "w", -16.4, seed=22)
    [S.radiator("day", W, u, 10, 0.52) for u in (-13.0, -16.4)]
    # bath: drains, shower pipes, a rail for the curtains
    g = O["bath"]
    for x, z in ((-8.9, -24.6), (-6.0, -27.2), (-8.9, -30.0)):
        blot(g, (x, y_(z), 0), (0, 0, 1), 0.55, "terr_stain", 15, int(z * -9), 1, 0.0022)
        g.lathe([(0.13, 0.006), (0.115, 0.008), (0.105, 0.004), (0, 0.0042)][::-1], (x, y_(z), 0), "steel_worn", 16)
        [g.box((0.17 - 0.05 * abs(k), 0.009, 0.003), (x, y_(z) + k * 0.028, 0.0065), "ink_dark") for k in range(-3, 4)]
    W = S.W("bath", "n")
    S.pipe_run("bath", *W, -10.6, -4.3, 2.32, 0.032, "steel_worn", 0.08)
    for i in range(5):
        u = -10.0 + 1.3 * i
        g.pipe(
            [pt(*W, u, 2.32, 0.08), pt(*W, u, 2.40, 0.12), pt(*W, u, 2.42, 0.30), pt(*W, u, 2.34, 0.38)], 0.013, "steel_worn", 6
        )
        g.lathe([(0.018, 0.06), (0.055, 0.0), (0.05, -0.012), (0, -0.012)][::-1], pt(*W, u, 2.28, 0.39), "steel_worn", 12)
        g.pipe([pt(*W, u, 1.15, 0.03), pt(*W, u, 2.32, 0.08)], 0.012, "steel_worn", 6)
        [
            g.lathe([(0.034, -0.012), (0.034, 0.012)], pt(*W, u + d, 1.12, 0.07), m_, 8, "Y", cap=(1, 1))
            for d, m_ in ((-0.07, "card_blue"), (0.07, "card_red"))
        ]
        slab(g, *W, u - 0.11, u + 0.11, 1.10, 1.14, 0.0, 0.05, "steel_worn", b=0.006)
        drip(g, pt(*W, u + 0.02, 1.09, 0.0), W[2], q.uniform(0.4, 0.9), 0.05, "rust_stain", i, 0.003)
    W = S.W("bath", "e")
    S.pipe_run("bath", *W, -32.6, -21.6, 2.62, 0.05, "paint_grey", 0.12)
    lightwindow(S, "bath", "s", -6.2, 1.0, 0.9, 1.55, 31, 0.25)
    # chapel: panelling, roof beams, the blind window, a runner between the benches
    panels(S, "chapel", 1.2, 0.80, ("wood_panel_a", "wood_panel_b", "wood_panel_a"), ((0.22, 1.06),), "wood_panel_b")
    g = O["chapel"]
    h = 4.4
    for z in (-31.4, -29.0, -26.6, -24.2, -22.2):
        g.box((7.8, 0.20, 0.26), (0, y_(z), h - 0.13), "wood_beam", b=0.012, cut=1.1, skip="-x+x+z")
        for k in (-1, 1):
            g.pipe(
                [
                    (k * 3.88, y_(z), h - 1.25),
                    (k * 3.72, y_(z), h - 1.15),
                    (k * 3.1, y_(z), h - 0.50),
                    (k * 2.55, y_(z), h - 0.24),
                ],
                0.07,
                "wood_beam",
                6,
                smooth=False,
            )
            g.box((0.16, 0.20, 1.4), (k * 3.82, y_(z), h - 0.75), "wood_beam", b=0.01, cut=1.0)
            g.box((0.24, 0.26, 0.14), (k * 3.79, y_(z), h - 1.50), "wood_beam", b=0.02)
    for x in (-2.4, -0.8, 0.8, 2.4):
        g.box((0.11, 11.4, 0.12), (x, y_(-27.1), h - 0.06), "wood_beam", cut=1.4, skip="-y+y+z")
    W = S.W("chapel", "s")
    c = (0, 2.75)
    R = 0.74
    P = lambda r, a, w: pt(*W, c[0] + r * math.cos(a), c[1] + r * math.sin(a), w)
    n = 28
    for i in range(n):  # stone ring, set in
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        for r0, r1, w0, w1, m in (
            (R + 0.16, R + 0.13, 0.0, 0.05, "conc_grey_b"),
            (R + 0.13, R + 0.02, 0.05, 0.05, "conc_grey_a"),
            (R + 0.02, R, 0.05, 0.012, "conc_grey_b"),
        ):
            face(
                g,
                [P(r0, a, w0), P(r0, b, w0), P(r1, b, w1), P(r1, a, w1)],
                m,
                tuple(
                    Vector(W[2]) * 0.7
                    + (Vector(P(1, (a + b) / 2, 0)) - Vector(P(0, 0, 0)))
                    * (0.5 if r0 > R + 0.14 else -0.5 if r0 < R + 0.1 else 0)
                ),
            )
        face(g, [P(R, a, 0.010), P(R, b, 0.010), P(0, 0, 0.010)], "void", W[2])
    for i in range(8):
        a = 2 * math.pi * (i + 0.5) / 8
        m = (
            "blind_glass_a",
            "blind_glass_c",
            "blind_glass_a",
            "blind_glass_d",
            "blind_glass_a",
            "blind_glass_b",
            "blind_glass_a",
            "blind_glass_c",
        )[i]
        ps = [(R * 0.30 * math.cos(a + t) + 0, R * 0.30 * math.sin(a + t)) for t in (-0.32, 0.32)] + [
            (R * r * math.cos(a + t), R * r * math.sin(a + t))
            for r, t in ((0.72, 0.34), (0.90, 0.20), (0.95, 0), (0.90, -0.20), (0.72, -0.34))
        ]
        if i != 5:
            wquad(g, W, [(c[0] + x, c[1] + v) for x, v in ps], m, 0.018)
        g.pipe([P(0.20, a + 0.39, 0.022), P(R, a + 0.39, 0.022)], 0.016, "iron_dark", 4)
    blot(g, P(0, 0, 0.018), W[2], 0.17, "blind_glass_d", 12, 3, 1.0)
    g.pipe([P(0.20, 2 * math.pi * k / 16, 0.022) for k in range(16)], 0.016, "iron_dark", 4, closed=True)
    wquad(g, W, [(-0.055, 1.30), (0.055, 1.30), (0.055, 1.95), (-0.055, 1.95)], "conc_white_a", 0.0032)
    wquad(
        g, W, [(-0.22, 1.68), (0.22, 1.68), (0.22, 1.78), (-0.22, 1.78)], "conc_white_a", 0.0036
    )  # the pale place where a cross hung
    for i in range(9):
        z0 = -32.3 + 1.0 * i
        face(
            g,
            [(-0.55, y_(z0), 0.005), (0.55, y_(z0), 0.005), (0.55, y_(z0 + 1.0), 0.005), (-0.55, y_(z0 + 1.0), 0.005)],
            "carpet_aisle",
            (0, 0, 1),
        )
        [
            face(
                g,
                [
                    (k * 0.50 - 0.025, y_(z0), 0.0062),
                    (k * 0.50 + 0.025, y_(z0), 0.0062),
                    (k * 0.50 + 0.025, y_(z0 + 1.0), 0.0062),
                    (k * 0.50 - 0.025, y_(z0 + 1.0), 0.0062),
                ],
                "carpet_edge",
                (0, 0, 1),
            )
            for k in (-1, 1)
        ]
    face(
        g,
        [(-2.6, y_(-23.2), 0.0), (2.6, y_(-23.2), 0.0), (2.6, y_(-23.2), 0.14), (-2.6, y_(-23.2), 0.14)],
        "wood_panel_b",
        (0, 1, 0),
    )
    g.box((5.2, 1.78, 0.14), (0, y_(-22.31), 0.07), "wood_floor_c", b=0.01, cut=0.9, skip="-z-y")
    S.col("step", (5.2, 1.8, 0.14), (0, y_(-22.3), 0.07))
    for sd, k in (("w", -1), ("e", 1)):  # lamp brackets without lamps, prayer boards
        W = S.W("chapel", sd)
        for z in (-30.2, -27.8, -25.4):
            g.pipe([pt(*W, z, 2.1, 0), pt(*W, z, 2.05, 0.12), pt(*W, z, 2.15, 0.22), pt(*W, z, 2.24, 0.22)], 0.011, "brass", 6)
            g.lathe([(0.015, 0), (0.05, 0.02), (0.055, 0.035)], pt(*W, z, 2.22, 0.22), "brass", 6)
            drip(g, pt(*W, z, 2.0, 0), W[2], 0.4, 0.05, "conc_wet", int(-z), 0.003)
    # treatment: ceiling track with a hook, a row of sockets, a lead curtain rail
    g = O["treat"]
    h = 3.2
    for x in (6.4, 8.6):
        g.box((0.06, 10.6, 0.05), (x, y_(-27.1), h - 0.03), "steel_rail", cut=1.6, skip="+z")
    g.box((2.5, 0.12, 0.08), (7.45, y_(-26.2), h - 0.09), "steel_dark", b=0.01)
    g.pipe([(7.6, y_(-26.2), h - 0.1), (7.6, y_(-26.2), 2.35)], 0.012, "steel", 6)
    g.pipe(
        [(7.6 + 0.05 * math.cos(a / 8 * 5), y_(-26.2), 2.30 + 0.05 * math.sin(a / 8 * 5)) for a in range(8)], 0.012, "steel", 6
    )
    W = S.W("treat", "n")
    for i in range(7):
        u = 4.7 + 0.9 * i
        slab(g, *W, u - 0.09, u + 0.09, 1.16, 1.30, 0, 0.03, "bakelite_plastic", b=0.006)
        [blot(g, pt(*W, u + k * 0.035, 1.23, 0.03), W[2], 0.014, "brass", 8, 1, 1.0, 0.002) for k in (-1, 1)]
    slab(g, *W, 4.4, 10.4, 1.34, 1.40, 0, 0.05, "steel_dark", b=0.006, cut=1.4)
    W = S.W("treat", "s")
    lightwindow(S, "treat", "s", 7.4, 1.0, 1.4, 1.7, 41, 0.1)
    W = S.W("treat", "w")
    slab(g, *W, -25.3, -23.7, 1.75, 2.45, 0, 0.05, "opal_glass_a", b=0.004)
    [
        slab(g, *W, a, b, c_, d, 0, 0.07, "steel_dark", b=0.006, cut=0.8)
        for a, b, c_, d in (
            (-25.36, -23.64, 1.70, 1.75),
            (-25.36, -23.64, 2.45, 2.50),
            (-25.36, -25.3, 1.75, 2.45),
            (-23.7, -23.64, 1.75, 2.45),
        )
    ]  # viewer for pictures of heads
    for k in range(3):
        u = -25.02 + 0.52 * k
        wquad(g, W, [(u - 0.20, 1.82), (u + 0.20, 1.82), (u + 0.20, 2.38), (u - 0.20, 2.38)], "ink_dark", 0.0525)
        blot(g, pt(*W, u, 2.13, 0.0525), W[2], 0.155, "opal_glass_b", 14, k + 2, 1.2, 0.001)
        blot(g, pt(*W, u, 2.15, 0.0525), W[2], 0.13, "opal_glass_d", 14, k + 2, 1.2, 0.002)
        blot(g, pt(*W, u + 0.02, 2.17, 0.0525), W[2], (0.05, 0.05, 0.085)[k], "ink_dark", 9, k, 1.0, 0.003)
    # isolation cells
    pads(S, "cell_1", 1, None, 5)
    pads(S, "cell_2", 2, ("it has", "my voice"), 6)
    pads(S, "cell_3", 1, None, 8)
    for rid in ("cell_1", "cell_2", "cell_3"):
        r = S.R[rid]
        g = O[rid]
        x, z = (r["x0"] + r["x1"]) / 2, (r["z0"] + r["z1"]) / 2
        g.lathe([(0.16, 0), (0.16, -0.04), (0.13, -0.10), (0.0, -0.12)][::-1], (x, y_(z), 2.7), "opal_glass_b", 12)
        [
            g.pipe(
                [
                    (x + 0.17 * math.cos(a), y_(z) + 0.17 * math.sin(a), 2.7),
                    (x + 0.15 * math.cos(a), y_(z) + 0.15 * math.sin(a), 2.57),
                    (x, y_(z), 2.55),
                ],
                0.006,
                "iron_dark",
                4,
            )
            for a in (0, 1.05, 2.1, 3.14, 4.19, 5.24)
        ]
        S.floorstains(rid, 4, "ink_stain", 0.25)
        for i in range(1, 4):
            face(
                g,
                [
                    (r["x0"], y_(r["z0"] + 0.85 * i - 0.008), 0.002),
                    (r["x1"], y_(r["z0"] + 0.85 * i - 0.008), 0.002),
                    (r["x1"], y_(r["z0"] + 0.85 * i + 0.008), 0.002),
                    (r["x0"], y_(r["z0"] + 0.85 * i + 0.008), 0.002),
                ],
                "ink_seam",
                (0, 0, 1),
            )
    # Helen's room: stars on the paper, half of it torn down
    rid = "helen"
    g = O[rid]
    for sd in "nsew":
        W = S.W(rid, sd)
        for a, b in S.free(rid, sd, 0.2, 2.2, 0.12, 0.3):
            for i in range(int((b - a) / 0.31)):
                for j in range(7):
                    u = a + 0.12 + i * 0.31 + (0.155 if j % 2 else 0)
                    v = 0.26 + j * 0.30
                    if u > b - 0.05:
                        continue
                    r = 0.020 + 0.010 * ((i * 7 + j * 3) % 3) / 2
                    t = 0.3 * ((i * 5 + j) % 4)
                    wquad(
                        g,
                        W,
                        [
                            (
                                u + (r if k % 2 == 0 else r * 0.45) * math.cos(t + k * math.pi / 4),
                                v + (r if k % 2 == 0 else r * 0.45) * math.sin(t + k * math.pi / 4),
                            )
                            for k in range(8)
                        ],
                        "paper_child_star",
                        0.0022,
                    )
            for k in range(max(1, int((b - a) / 0.95))):  # torn strips: ragged upright shapes, the paper hangs down in a tongue
                u = q.uniform(a + 0.2, b - 0.25)
                w = q.uniform(0.22, 0.62)
                t0 = 2.33
                L = q.uniform(0.5, 1.9)
                n = 7
                if u + w > b:
                    w = b - u - 0.02
                e = [(u + 0.05 * q.random(), u + w - 0.05 * q.random()) for _ in range(n)]
                e[-1] = (u + w * 0.12, u + w * 0.85)
                for i in range(n - 1):
                    va, vb = t0 - L * i / (n - 1), t0 - L * (i + 1) / (n - 1)
                    wquad(
                        g,
                        W,
                        [(e[i + 1][0] - 0.012, vb), (e[i + 1][1] + 0.012, vb), (e[i][1] + 0.012, va), (e[i][0] - 0.012, va)],
                        "paper_child_back",
                        0.0030,
                    )
                    wquad(
                        g,
                        W,
                        [(e[i + 1][0], vb), (e[i + 1][1], vb), (e[i][1], va), (e[i][0], va)],
                        "conc_cream_wet" if q.random() < 0.3 else "conc_cream_b",
                        0.0040,
                    )
                x0_, x1_ = e[-1]
                T_ = [
                    [
                        pt(*W, x0_ - 0.012 * i - 0.01, t0 - L + 0.01 - dv * min(L, 0.8), dw),
                        pt(*W, x1_ + 0.012 * i + 0.01, t0 - L + 0.01 - dv * min(L, 0.8) * 1.12, dw * 1.2),
                    ]
                    for i, (dv, dw) in enumerate(
                        ((0, 0.005), (-0.05, 0.05), (0.02, 0.095), (0.18, 0.10), (0.40, 0.075), (0.52, 0.09))
                    )
                ]
                g.strip(T_, "paper_child_back")
                g.strip([[p for p in r][::-1] for r in T_], "paper_child_a")
    for i in range(14):
        r = S.R[rid]
        x, z = q.uniform(r["x0"] + 0.2, r["x1"] - 0.2), q.choice((r["z0"] + q.uniform(0.1, 0.5), r["z1"] - q.uniform(0.1, 0.5)))
        a = q.random() * 6.28
        S_ = flat(
            g,
            x,
            y_(z),
            0.006 + 0.0006 * i,
            a,
            q.uniform(0.08, 0.2),
            q.uniform(0.12, 0.4),
            seed=i,
            curl=corner(0.12, 0.2, 1, 1, 0.12, 0.03),
        )
        S_.body(q.choice(("paper_child_back", "paper_child_a")), 2, 2)
    # nurses, records, Vorne
    g = O["nurse"]
    W = S.W("nurse", "n")
    lightwindow(S, "nurse", "e", -20.6, 1.0, 1.3, 1.35, 51, 0.0)
    W = S.W("nurse", "s")
    slab(g, *W, 15.4, 17.2, 1.42, 1.55, 0, 0.12, "wood_white", b=0.006)
    [slab(g, *W, 15.55 + 0.3 * k, 15.60 + 0.3 * k, 1.34, 1.42, 0.03, 0.09, "brass") for k in range(6)]
    g = O["records"]
    W = S.W("records", "e")
    [slab(g, *W, -16.6, -10.8, v, v + 0.03, 0, 0.03, "steel_dark", cut=1.4) for v in (1.9, 2.3)]
    S.pipe_run("records", *S.W("records", "n"), 14.4, 19.8, 2.5, 0.05, "paint_grey", 0.1)
    panels(S, "private")
    g = O["private"]
    r = S.R["private"]
    for sd in "nsew":
        W = S.W("private", sd)
        a, b = S.span("private", sd)
        slab(g, *W, a, b, 2.86, 3.0, 0, 0.12, "conc_cream_a", b=0.04, cut=1.5)
        slab(g, *W, a, b, 2.80, 2.86, 0, 0.05, "conc_cream_b", b=0.01, cut=1.5)
    g.lathe(
        [(0.55, 0), (0.52, -0.03), (0.36, -0.035), (0.33, -0.06), (0.12, -0.07), (0.0, -0.09)][::-1],
        (0, y_(-40.6), 3.0),
        "conc_cream_a",
        20,
    )
    a, b, c_, d = -3.7, 3.7, -44.2, -37.0
    for x0, x1, z0, z1 in ((a, b, c_, c_ + 0.16), (a, b, d - 0.16, d), (a, a + 0.16, c_, d), (b - 0.16, b, c_, d)):
        face(g, [(x0, y_(z0), 0.003), (x1, y_(z0), 0.003), (x1, y_(z1), 0.003), (x0, y_(z1), 0.003)], "carpet_edge", (0, 0, 1))
    # the years
    for rid, n in (
        ("entry", 14),
        ("south", 30),
        ("west", 26),
        ("east", 26),
        ("north", 28),
        ("dorm", 18),
        ("day", 18),
        ("treat", 22),
        ("records", 10),
        ("nurse", 10),
        ("bath", 10),
        ("lift", 8),
        ("helen", 6),
    ):
        S.scuffs(rid, n)
    for rid, n in (
        ("entry", 5),
        ("south", 9),
        ("west", 9),
        ("east", 7),
        ("north", 9),
        ("dorm", 8),
        ("day", 6),
        ("bath", 9),
        ("chapel", 5),
        ("treat", 6),
        ("records", 3),
    ):
        S.runs(rid, n, "conc_cream_wet" if rid not in ("bath", "treat") else "conc_wet")
    for rid, n in (
        ("entry", 4),
        ("south", 8),
        ("west", 8),
        ("east", 8),
        ("north", 8),
        ("dorm", 7),
        ("day", 6),
        ("bath", 6),
        ("chapel", 5),
        ("treat", 5),
        ("records", 3),
        ("nurse", 2),
    ):
        S.cracks(rid, n)
    for rid, n in (("entry", 1), ("south", 4), ("west", 4), ("east", 3), ("north", 4), ("dorm", 3), ("day", 2), ("bath", 2)):
        S.holesinplaster(rid, n)
    for rid in halls:
        S.cracks(rid, 3, 0.2, "mortar_sea_dark")
    S.badtiles("bath", 12, 7)
    S.badtiles("treat", 6, 4)
    for rid, n, m in (
        ("entry", 4, "ink_shoe"),
        ("south", 7, "ink_shoe"),
        ("west", 6, "ink_shoe"),
        ("east", 6, "ink_shoe"),
        ("north", 7, "ink_shoe"),
        ("dorm", 7, "ink_shoe"),
        ("day", 6, "ink_stain"),
        ("treat", 6, "terr_stain"),
        ("records", 3, "terr_stain"),
        ("nurse", 3, "terr_stain"),
        ("chapel", 3, "ink_dark"),
        ("private", 5, "ink_dark"),
    ):
        S.floorstains(rid, n, m)
    for rid, n in (
        ("entry", 3),
        ("south", 7),
        ("west", 6),
        ("east", 8),
        ("north", 5),
        ("day", 5),
        ("dorm", 5),
        ("records", 16),
        ("nurse", 7),
        ("treat", 4),
        ("private", 4),
    ):
        S.papers(rid, n)
    S.wheels("entry", [(0.5 + 0.2 * math.sin(k * 0.5), -0.8 - 0.6 * k) for k in range(11)])
    S.wheels("south", [(-10 + 0.6 * k, -8.9 + 0.2 * math.sin(k * 0.4)) for k in range(34)])
    S.wheels("east", [(12.4 + 0.15 * math.sin(k * 0.5), -10.4 - 0.6 * k) for k in range(30)])
    S.wheels("west", [(-12.6 + 0.15 * math.sin(k * 0.4), -11 - 0.6 * k) for k in range(28)])
    S.wheels("treat", [(10.6 - 0.5 * k, -28 + 0.10 * k) for k in range(6)])
    S.rings()
    S.lift_buttons("lift", S.W("lift", "e"), 0.7)
    S.finish(
        "wards_shell",
        [
            ("entry", (0, -0.4, 1.6), (-1.2, 7.6, 1.35), 18),
            ("south", (-2, 8.4, 1.6), (9, 9.2, 1.3)),
            ("west", (-12.3, 12, 1.6), (-12.6, 22, 1.3)),
            ("dorm", (-1.2, 11.4, 1.6), (-7, 18.5, 1.5), 18),
            ("day", (9.8, 11.6, 1.65), (3.2, 20.5, 1.45), 18),
            ("bath", (-10, 22.3, 1.6), (-6.5, 31, 1.3), 18),
            ("chapel", (0, 32.3, 1.65), (0, 22, 2.0), 18),
            ("treat", (10.2, 31.8, 1.65), (5.5, 24, 1.5), 18),
            ("cell", (-14.6, 17.9, 1.6), (-17.6, 16.6, 1.2), 16),
            ("helen", (-14.7, 27.2, 1.55), (-18.5, 31.5, 1.3), 18),
            ("nurse", (14.8, 23.4, 1.6), (18.8, 18, 1.3), 18),
            ("private", (0, 37, 1.6), (-2.4, 44, 1.5), 18),
        ],
    )


# =================================================================== Area 4
def ringpt(r, a, z, c=(0, 20)):
    return (c[0] + r * math.cos(a), c[1] + r * math.sin(a), z)  # a = -90 degrees is the south, where the bridge lands


def railing(S, g, r, gap, sign_, z=0.0, n=44):
    """Round railing with an opening of +-gap metres at the south; sign_: which side the kick plate is on."""
    e = math.asin(gap / r)
    A = [-math.pi / 2 + e + (2 * math.pi - 2 * e) * i / n for i in range(n + 1)]
    m = "steel_rail"
    for h, rr in ((1.05, 0.024), (0.72, 0.014), (0.40, 0.014)):
        g.pipe([ringpt(r, a, h) for a in A], rr, m, 6)
    for i in range(0, n + 1, 2):
        p = ringpt(r, A[i], 0)
        g.pipe([p, (p[0], p[1], 1.05)], 0.021, m, 6, cap=False)
        g.lathe([(0.055, 0.0), (0.055, 0.012), (0.022, 0.014)], p, "steel_dark", 7)
    g.strip([[ringpt(r, a, 0.0) for a in A], [ringpt(r, a, 0.11) for a in A]], "steel_plate_a")
    g.strip([[ringpt(r - 0.006, a, 0.11) for a in A], [ringpt(r - 0.006, a, 0.0) for a in A]], "steel_plate_a")
    for i in range(0, n, 2):
        a = (A[i] + A[i + 2]) / 2
        L = 2 * r * math.sin((A[i + 2] - A[i]) / 2) + 0.04
        p = ringpt(r, a, 0.55)
        S.col("rail", (0.07, L, 1.1), p, a)
    return A


def person_outline():  # a grown person with the arms close to the body, 1.75 high, middle at 0
    R = [
        (0.0, 1.75),
        (0.055, 1.74),
        (0.092, 1.69),
        (0.10, 1.62),
        (0.085, 1.55),
        (0.055, 1.51),
        (0.055, 1.47),
        (0.17, 1.43),
        (0.225, 1.37),
        (0.245, 1.20),
        (0.265, 1.0),
        (0.27, 0.80),
        (0.245, 0.76),
        (0.215, 0.85),
        (0.20, 1.02),
        (0.175, 0.95),
        (0.185, 0.80),
        (0.165, 0.45),
        (0.125, 0.10),
        (0.15, 0.02),
        (0.05, 0.0),
        (0.045, 0.45),
        (0.012, 0.76),
    ]
    return R + [(-x, v) for x, v in R[1:]][::-1]


def core():
    CON = ("conc_raw_a", "conc_raw_b")
    LK = {
        "lift": LIFT,
        "plant": dict(
            low="mortar_plant",
            hl=1.3,
            up=("conc_a", "conc_b"),
            floor=("plain", ("conc_floor_a", "conc_floor_b", "conc_floor_c"), 0.9),
            ceil="flat",
            cm=("conc_a", "conc_b", "conc_c"),
            skirt="trim_dark",
            dado="trim_dark",
        ),
        "corehall": dict(
            low="conc_raw_b",
            hl=0.44,
            up=("conc_raw_a", "conc_raw_c"),
            floor=None,
            ceil="flat",
            cm=("conc_raw_b", "conc_raw_a"),
            skirt=None,
            dado=None,
            step=1.3,
            dirt=0.6,
        ),
        "cabin": dict(
            low="mortar_cabin",
            hl=1.0,
            up=("board_panel_a", "board_panel_b"),
            floor=("plain", ("rub_cabin_a", "rub_cabin_b"), 0.6),
            ceil="board",
            skirt="trim_dark",
            dado="steel_rail",
            step=0.6,
            dirt=0.8,
        ),
        "pump": dict(
            low="mortar_pump",
            hl=1.9,
            up=("conc_a", "conc_c"),
            floor=("plain", ("conc_floor_b", "conc_floor_a", "conc_floor_c"), 1.0),
            ceil="flat",
            cm=("conc_c", "conc_a"),
            skirt="trim_dark",
            dado="trim_sea",
        ),
        "cast": dict(
            low="conc_dust_b",
            hl=1.4,
            up=("conc_dust_a", "conc_dust_b"),
            floor=("plain", ("conc_dust_b", "conc_dust_a", "conc_dust_c"), 0.8),
            ceil="flat",
            cm=("conc_dust_b", "conc_dust_c"),
            skirt=None,
            dado=None,
            dirt=0.55,
        ),
        "tunnel": dict(
            low=("mortar_brick_a", "mortar_brick_b", "mortar_brick_c"),
            hl=2.0,
            up=("mortar_brick_b", "mortar_brick_a"),
            floor=("plain", ("conc_floor_b", "conc_floor_a"), 0.75),
            ceil="flat",
            cm=("conc_raw_b", "conc_raw_a"),
            skirt=None,
            dado=None,
            step=0.5,
        ),
        "private": PRIVATE,
    }
    LK["gas"] = dict(LK["pump"], low="mortar_gas", hl=1.4, dado="trim_dark")
    S = Shell("core", LK, 41)
    S.bare()
    O = S.O
    q = S.q
    H = S.R["hall"]
    g = O["hall"]
    pit = S.P["pit"]
    C = (pit["x"], y_(pit["z"]))
    R0, R1, D = pit["r"], pit["island"], pit["deep"]
    for d in S.P["doors"]:
        S.doorframe(d, "wood_rich_b" if d["id"] == "study" else "steel_dark", 0.09 if d["w"] > 1.2 else 0.075)
    S.window(S.P["windows"][0], "steel_dark", 4)
    # ---- the hall floor: concrete round a square of steel plates, and in it the hole
    Q = 7.2
    xs = spans(H["x0"], H["x1"], 1.3, -Q, Q)
    zs = spans(H["z0"], H["z1"], 1.3, pit["z"] - Q, pit["z"] + Q)
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            if abs((xs[i] + xs[i + 1]) / 2) < Q and abs((zs[j] + zs[j + 1]) / 2 - pit["z"]) < Q:
                continue
            S.cell(
                g,
                H,
                xs[i],
                xs[i + 1],
                zs[j],
                zs[j + 1],
                ("conc_floor_a", "conc_floor_b", "conc_floor_c")[q.choice((0, 0, 0, 1, 1, 2))],
            )
    for k in range(1, 9):
        v = pit["z"] - Q - (k - 4) * 0

    def joint(x0, z0, x1, z1, w=0.012):
        dx, dz = (w, 0) if abs(x1 - x0) < 0.01 else (0, w)
        face(
            g,
            [
                (x0 - dx, y_(z0 - dz), 0.0016),
                (x0 + dx, y_(z0 + dz), 0.0016),
                (x1 + dx, y_(z1 + dz), 0.0016),
                (x1 - dx, y_(z1 - dz), 0.0016),
            ],
            "ink_seam",
            (0, 0, 1),
        )

    for x in (-10.4, 10.4):
        joint(x, H["z0"], x, H["z1"])
    for z in (-31.4, -9.4):
        joint(H["x0"], z, H["x1"], z)
    for x in (-5.2, 0, 5.2):
        joint(x, H["z0"], x, -27.3)
        joint(x, -12.7, x, H["z1"])
    n = 64
    A = [2 * math.pi * i / n for i in range(n + 1)]
    sq = lambda a: Q / max(abs(math.cos(a)), abs(math.sin(a)))
    for i in range(n):
        a, b = A[i], A[i + 1]
        m = ("steel_plate_a", "steel_plate_b", "steel_plate_c", "steel_plate_a")[(i // 4 * 3 + i // 8) % 4]
        for r0, r1 in ((R0 - 0.02, lambda a: 6.9), (6.9, sq)):
            f = lambda r, a: ringpt(r(a) if callable(r) else r, a, 0.004)
            face(g, [f(r0, a), f(r1, a), f(r1, b), f(r0, b)], m, (0, 0, 1))
        if i % 4 == 0:  # seam, bolts and a chequered tread
            u = Vector((math.cos(a), math.sin(a), 0))
            t = Vector((-u.y, u.x, 0)) * 0.006
            p, r = Vector(ringpt(R0, a, 0.0052)), Vector(ringpt(sq(a), a, 0.0052))
            face(g, [p - t, p + t, r + t, r - t], "ink_seam", (0, 0, 1))
            for rr in (6.6, 7.05):
                [screw(g, ringpt(rr, a + s * 0.02, 0.004), (0, 0, 1), 0.016, "steel_worn", h=0.006) for s in (-1, 1)]
        if i % 2 == 0 and abs(((a + math.pi / 2 + math.pi) % (2 * math.pi)) - math.pi) > 0.2:
            f = lambda r, a: ringpt(r, a, 0.0062)
            (
                face(g, [f(6.42, a), f(6.56, a + 0.03), f(6.56, a + 0.06), f(6.42, a + 0.03)], "paint_line_yellow", (0, 0, 1))
                if q.random() > 0.15
                else None
            )
    for s in (-1, 1):
        face(
            g,
            [
                (s * Q - 0.02, C[1] - Q, 0.0058),
                (s * Q + 0.02, C[1] - Q, 0.0058),
                (s * Q + 0.02, C[1] + Q, 0.0058),
                (s * Q - 0.02, C[1] + Q, 0.0058),
            ],
            "ink_seam",
            (0, 0, 1),
        )
        face(
            g,
            [
                (-Q, C[1] + s * Q - 0.02, 0.0058),
                (Q, C[1] + s * Q - 0.02, 0.0058),
                (Q, C[1] + s * Q + 0.02, 0.0058),
                (-Q, C[1] + s * Q + 0.02, 0.0058),
            ],
            "ink_seam",
            (0, 0, 1),
        )
    # ---- the pit
    p = G()
    GL = 7.4
    n = 56
    A = [2 * math.pi * i / n for i in range(n + 1)]
    ZW = [0, -0.32, -1.6, -3.2, -5.0, -6.2, -GL]
    p.strip([[ringpt(R0, a, 0.004) for a in A], [ringpt(R0, a, -0.32) for a in A]][::-1], "steel_plate_b")
    for z0, z1 in zip(ZW[1:], ZW[2:]):
        for i in range(n):
            m = "conc_raw_a" if (i // 4 + int(z0 * -1)) % 3 else "conc_raw_b"
            face(
                p,
                [
                    ringpt(R0 + 0.03, A[i], z0),
                    ringpt(R0 + 0.03, A[i + 1], z0),
                    ringpt(R0 + 0.03, A[i + 1], z1),
                    ringpt(R0 + 0.03, A[i], z1),
                ],
                m,
                (C[0] - ringpt(1, A[i], 0)[0], C[1] - ringpt(1, A[i], 0)[1], 0),
            )
        for i in range(0, n, 2):
            m = "conc_raw_b" if (i // 8) % 2 else "conc_raw_c"
            face(
                p,
                [ringpt(R1, A[i], z0), ringpt(R1, A[i + 2], z0), ringpt(R1, A[i + 2], z1), ringpt(R1, A[i], z1)],
                m,
                (math.cos(A[i]), math.sin(A[i]), 0),
            )
    face_i = [ringpt(R1, a, 0) for a in A[:-1]]
    m0 = 28
    for i in range(m0):
        a, b = 2 * math.pi * i / m0, 2 * math.pi * (i + 1) / m0
        [
            face(
                p,
                (
                    [ringpt(r0, a, 0.004), ringpt(r1, a, 0.004), ringpt(r1, b, 0.004), ringpt(r0, b, 0.004)]
                    if r0
                    else [(*C, 0.004), ringpt(r1, a, 0.004), ringpt(r1, b, 0.004)]
                ),
                ("steel_plate_a", "steel_plate_c", "steel_plate_b")[(i // 7 + k) % 3],
                (0, 0, 1),
            )
            for k, (r0, r1) in enumerate(((0, 1.3), (1.3, 2.35), (2.35, R1)))
        ]
    for k in range(8):
        a = math.pi / 4 * k
        u = Vector((math.cos(a), math.sin(a), 0))
        t = Vector((-u.y, u.x, 0)) * 0.005
        face(
            p,
            [
                Vector(ringpt(0.05, a, 0.0055)) - t,
                Vector(ringpt(0.05, a, 0.0055)) + t,
                Vector(ringpt(R1, a, 0.0055)) + t,
                Vector(ringpt(R1, a, 0.0055)) - t,
            ],
            "ink_seam",
            (0, 0, 1),
        )
    p.strip(
        [
            [ringpt(R1 + 0.03, a, -0.30) for a in A],
            [ringpt(R1 + 0.03, a, 0.004) for a in A],
            [ringpt(R1 - 0.05, a, 0.0045) for a in A],
        ],
        "steel_plate_b",
    )
    p.strip([[ringpt(R1, a, -0.30) for a in A], [ringpt(R1 + 0.03, a, -0.30) for a in A]], "steel_plate_b")
    for z in (-1.6, -3.2, -5.0, -GL, -9.8, -12.2):  # steel hoops hold the shaft
        p.pipe([ringpt(R0 - 0.05, a, z) for a in A[:-1]], 0.085, "iron_dark", 4, closed=True, smooth=False)
        p.pipe([ringpt(R1 + 0.05, a, z) for a in A[:-1:2]], 0.07, "iron_dark", 4, closed=True, smooth=False)
    for i in range(16):  # concrete ribs
        a = 2 * math.pi * (i + 0.5) / 16
        w = 0.030
        for r0, rm in ((R0 + 0.05, R0 - 0.26),):
            V = [ringpt(r, b, z) for z in (-0.34, -D) for r, b in ((r0, a - w), (rm, a - w), (rm, a + w), (r0, a + w))]
            p.add(V, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (0, 3, 2, 1)][0:3] + [(0, 3, 2, 1)], "conc_raw_b")
    for i, (a, r, m) in enumerate(
        (
            (0.35, 0.11, "zinc_duct"),
            (0.42, 0.07, "paint_grey"),
            (1.9, 0.16, "paint_duct"),
            (2.0, 0.06, "steel_worn"),
            (3.5, 0.11, "zinc_duct"),
            (3.6, 0.09, "paint_grey"),
            (4.35, 0.05, "rubber"),
            (4.39, 0.05, "rubber"),
            (4.43, 0.05, "rubber"),
            (5.6, 0.16, "paint_duct"),
            (5.75, 0.07, "steel_worn"),
        )
    ):
        p.pipe([ringpt(R0 - 0.30, a, 0.0 - 0.35), ringpt(R0 - 0.30, a, -D)], r, m, 8, cap=False)
    a = 0.95
    e = Vector((-math.sin(a), math.cos(a), 0)) * 0.22
    b0, b1 = Vector(ringpt(R0 - 0.16, a, 0)), Vector(ringpt(R0 - 0.16, a, -D))  # a ladder that nobody comes up
    for s in (-1, 1):
        p.pipe([b0 + e * s + Vector((0, 0, -0.3)), b1 + e * s], 0.022, "steel_rail", 5)
    for k in range(38):
        z = -0.45 - 0.36 * k
        p.pipe([b0 + e + Vector((0, 0, z)), b0 - e + Vector((0, 0, z))], 0.012, "steel_rail", 4, cap=False)
    for i in range(9):  # cables sag from the rim to the island
        a = 0.6 + 0.75 * i + 0.1 * math.sin(i * 3)
        z0, z1 = -0.9 - 0.3 * (i % 3), -1.2 - 0.45 * (i % 4)
        P0, P1 = Vector(ringpt(R0 - 0.02, a, z0)), Vector(ringpt(R1 + 0.02, a + 0.12, z1))
        if abs((a % (2 * math.pi)) - 1.5 * math.pi) < 0.3:
            continue
        cable(
            p,
            [P0, P0.lerp(P1, 0.3) + Vector((0, 0, -1.0)), P0.lerp(P1, 0.65) + Vector((0, 0, -1.25)), P1],
            0.045 + 0.02 * (i % 2),
            "rubber",
            6,
            4,
        )
    for k in range(5):
        a = 0.5 + 1.257 * k
        P0, P1 = Vector(ringpt(R0, a, -11.2)), Vector(ringpt(R1, a, -11.2))
        p.pipe([P0, P1], 0.13, "iron_dark", 4, smooth=False)
    for i in range(22):
        a = q.random() * 6.28
        r_, z = (R0 + 0.03, q.uniform(-7, -0.6)) if q.random() < 0.7 else (R1, q.uniform(-7, -0.6))
        nn = (-math.cos(a), -math.sin(a), 0) if r_ > 4 else (math.cos(a), math.sin(a), 0)
        drip(
            p,
            ringpt(r_ - (0.02 if r_ > 4 else -0.02), a, z),
            nn,
            q.uniform(0.6, 1.8),
            q.uniform(0.08, 0.25),
            "conc_wet",
            i,
            0.004,
        )
    railing(S, p, 6.7, 0.98, 1)
    railing(S, p, 2.52, 0.98, -1, n=24)
    for s in (-1, 1):  # side rails at the landing, from the round rail to the edge
        for (y0, y1), nn in (((C[1] - 6.63, C[1] - R0 + 0.02), "out"), ((C[1] - 2.31, C[1] - R1 + 0.02), "in")):
            for h_, rr in ((1.05, 0.024), (0.72, 0.014), (0.40, 0.014)):
                p.pipe([(s * 0.98, y0, h_), (s * 0.98, y1, h_)], rr, "steel_rail", 6)
            p.pipe([(s * 0.98, y1, 0), (s * 0.98, y1, 1.05)], 0.024, "steel_rail", 6)
            S.col("rail", (0.07, abs(y1 - y0) + 0.05, 1.1), (s * 0.98, (y0 + y1) / 2, 0.55))
    p.box((1.9, 0.30, 0.03), (0, C[1] - R0 - 0.12, 0.012), "steel_plate_c", b=0.006)
    O["pit"] = p
    # the light from below: its own node, so that it can beat with the machine
    gl = G()
    Zg = [-GL, -8.7, -10.0, -11.3, -12.7, -D]
    n = 40
    A = [2 * math.pi * i / n for i in range(n + 1)]
    gl.strip([[ringpt(R0 + 0.02, a, z) for a in A] for z in Zg][::-1], "pit_glow")
    gl.strip([[ringpt(R1 + 0.0, a, z) for a in A] for z in Zg], "pit_glow")
    gl.strip([[ringpt(r, a, -D) for a in A] for r in (R0 + 0.02, 5.2, 3.9, R1)], "pit_glow")
    base = common._paint

    def glow(objs, *a, **k):
        base(objs, *a, **k)
        for o in objs:
            if o.name != "glow_pit":
                continue
            me = o.data
            ca = me.color_attributes["Color"].data
            for l in me.loops:
                z = me.vertices[l.vertex_index].co.z
                r = math.hypot(me.vertices[l.vertex_index].co.x - C[0], me.vertices[l.vertex_index].co.y - C[1])
                t = max(0, min(1, (-z - GL) / (D - GL)))
                f = t * t * (0.55 + 0.45 * nz(me.vertices[l.vertex_index].co.x * 0.5, me.vertices[l.vertex_index].co.y * 0.5, z))
                ca[l.index].color = (0.80 * f, 0.27 * f * (0.45 + 0.55 * t), 0.06 * f * t, 1)

    # ---- the hall walls: marks of the boards it was cast in, ribs, corbels, beams
    ribs = {
        "e": (-7.4, -10.4, -16.2, -19.6, -23.0, -26.4, -32.4),
        "w": (-7.4, -10.0, -16.2, -19.6, -23.0, -26.4, -29.8),
        "n": (-9.8, -6.4, -3.0, 3.0, 6.4, 9.8),
        "s": (-11.4, -4.0, 4.0, 7.6, 11.2),
    }
    for sd in "nsew":
        W = S.W("hall", sd)
        a0, b0_ = S.span("hall", sd)
        for v in (1.2, 2.4, 3.6, 4.8, 6.0, 7.2, 8.4):
            for a, b in S.free("hall", sd, v - 0.05, v + 0.05, 0.1):
                wquad(g, W, [(a, v - 0.007), (b, v - 0.007), (b, v + 0.007), (a, v + 0.007)], "ink_seam", 0.003)
        for i in range(int((b0_ - a0) / 2.4) + 1):
            u = a0 + 1.2 + 2.4 * i
            if u > b0_ - 0.2:
                continue
            lo = 0 if any(a < u < b for a, b in S.free("hall", sd, 0, 3.4, 0.1)) else 3.6
            wquad(g, W, [(u - 0.007, lo), (u + 0.007, lo), (u + 0.007, 9.5), (u - 0.007, 9.5)], "ink_seam", 0.003)
            for j in range(8):
                for d in (-0.6, 0.6):
                    v = 0.6 + 1.2 * j
                    if (
                        v > lo
                        and a0 < u + d < b0_
                        and (i + j) % 2 == 0
                        and (lo or any(a < u + d < b for a, b in S.free("hall", sd, 0, 3.4, 0.1)))
                    ):
                        blot(g, pt(*W, u + d, v), W[2], 0.028, "conc_dark", 6, 1, 1.0, 0.004)
        for u in ribs[sd]:
            slab(g, *W, u - 0.32, u + 0.32, 0, 9.5, 0, 0.42, "conc_raw_c", b=0.03, cut=1.6, skip="-z+z")
            c0, c1 = pt(*W, u - 0.32, 0, 0), pt(*W, u + 0.32, 2.4, 0.42)
            S.col("rib", tuple(abs(x - y) for x, y in zip(c0, c1)), tuple((x + y) / 2 for x, y in zip(c0, c1)))
            if sd in "ew":
                slab(g, *W, u - 0.32, u + 0.32, 6.75, 7.25, 0.40, 0.85, "conc_raw_c", b=0.03)
            chips(
                g,
                pt(*W, u - 0.30, 0.3, 0.42),
                pt(*W, u - 0.30, 2.6, 0.42),
                W[2],
                (0, 1, 0) if sd in "ew" else (-1, 0, 0),
                6,
                0.05,
                0.03,
                "conc_dust_b",
                int(abs(u) * 7) + ord(sd),
            )
            for k in range(2):
                drip(
                    g,
                    pt(*W, u + q.uniform(-0.2, 0.2), q.uniform(3, 7), 0.42),
                    W[2],
                    q.uniform(0.8, 2.2),
                    q.uniform(0.04, 0.12),
                    "conc_wet",
                    int(abs(u) * 13) + k,
                    0.004,
                )
    for z in (-10.4, -16.2, -23.0, -26.4, -30.6):
        g.box((26, 0.55, 0.75), (0, y_(z), 9.5 - 0.375), "conc_raw_c", b=0.03, cut=2.6, skip="-x+x+z")
    # crane: rails on the corbels, a bridge of two girders at the far end, the hook over the north floor
    for s in (-1, 1):
        X = s * 12.3
        g.box((0.26, 27.8, 0.05), (X, y_(-20.1), 7.28), "steel_rail", cut=3)
        g.box((0.05, 27.8, 0.26), (X, y_(-20.1), 7.43), "steel_rail", cut=3)
        g.box((0.14, 27.8, 0.05), (X, y_(-20.1), 7.58), "steel_worn", cut=3)
        g.box((0.45, 2.3, 0.42), (X - s * 0.05, y_(-29.2), 7.82), "paint_duct", b=0.03)
        [g.lathe([(0.17, -0.05), (0.17, 0.05)], (X, y_(-29.2 + d), 7.72), "steel_worn", 12, "X", cap=(1, 1)) for d in (-0.8, 0.8)]
    for z in (-28.7, -29.7):
        g.box((24.4, 0.24, 0.62), (0, y_(z), 8.18), "paint_duct", b=0.02, cut=2.4)
        [g.box((0.02, 0.26, 0.62), (-11.4 + 1.9 * i, y_(z), 8.18), "steel_dark") for i in range(13)]
    g.box((1.5, 1.5, 0.5), (6.4, y_(-29.2), 8.74), "paint_duct", b=0.04)
    g.lathe([(0.28, -0.5), (0.28, 0.5)], (6.4, y_(-29.2), 8.95), "steel_dark", 12, "X", cap=(1, 1))
    [g.wire((6.4 + a, y_(-29.2), 8.5), (6.4 + a * 0.4, y_(-29.2), 4.9), 0.012, "steel_dark") for a in (-0.22, -0.08, 0.08, 0.22)]
    g.box((0.34, 0.20, 0.50), (6.4, y_(-29.2), 4.70), "red_worn_paint", b=0.04)
    g.pipe(
        [
            (6.4 + 0.17 * math.cos(t) * 1.0, y_(-29.2), 4.15 + 0.17 * math.sin(t))
            for t in [1.57, 0.9, 0.2, -0.5, -1.2, -1.9, -2.6, -3.2]
        ]
        + [(6.4 - 0.13, y_(-29.2), 4.27)],
        0.035,
        "steel_worn",
        7,
    )
    g.pipe([(6.4, y_(-29.2), 4.32), (6.4, y_(-29.2), 4.5)], 0.04, "steel_worn", 7)

    # big air ducts, trays full of cables, and the cables that go to the machine
    def duct(pts, r, m="zinc_duct", n=16):
        g.pipe(pts, r, m, n)
        for a, b in zip(pts, pts[1:]):
            a, b = Vector(a), Vector(b)
            L = (b - a).length
            u = (b - a) / L
            for k in range(1, int(L / 2.2) + 1):
                c = a + u * (L * k / (int(L / 2.2) + 1))
                g.pipe([c - u * 0.03, c + u * 0.03], r + 0.03, m, n)

    duct([(-9.0, y_(-6.3), 6.3), (-9.0, y_(-8.6), 6.3), (-9.0, y_(-32.0), 6.3), (-9.0, y_(-33.9), 6.3)], 0.52)
    duct([(12.95, y_(-31.0), 5.7), (9.2, y_(-31.0), 5.7), (-5.5, y_(-31.0), 5.7), (-8.8, y_(-31.0), 6.3)], 0.40)
    duct([(9.4, y_(-6.3), 7.9), (9.4, y_(-27.0), 7.9), (9.4, y_(-27.0), 9.45)], 0.34, "paint_duct", 12)
    for z in (-12, -18, -24.8):
        [g.wire((-9.0 + s * 0.5, y_(z), 6.5), (-9.0 + s * 0.5, y_(z), 9.5), 0.012, "steel_dark") for s in (-1, 1)]
        g.box((0.16, 0.16, 0.14), (9.4, y_(z), 8.4), "steel_dark")
        g.wire((9.4, y_(z), 8.2), (9.4, y_(z), 9.5), 0.016, "steel_dark")
    for k in range(4):
        z = -10.5 - 6 * k
        g.box((0.7, 0.5, 0.06), (-9.0, y_(z), 5.76), "steel_dark")
        [g.box((0.66, 0.02, 0.05), (-9.0, y_(z) + 0.09 * i, 5.72), "steel_worn", rot=(0.5, 0, 0)) for i in (-2, -1, 0, 1, 2)]
    for sd, X, zz in (("e", 12.35, 4.55), ("w", -12.35, 4.75)):
        for s in (-1, 1):
            g.box((0.02, 27.4, 0.10), (X + s * 0.24, y_(-20.1), zz), "steel_worn", cut=3.4)
        for i in range(36):
            g.box((0.48, 0.03, 0.015), (X, y_(-6.8 - 0.76 * i), zz - 0.035), "steel_worn")
        for z in ribs[sd]:
            g.box((0.62, 0.05, 0.05), (X, y_(z) + 0.0, zz - 0.07), "steel_dark")
        for k in range(7):
            g.pipe(
                [
                    (
                        X - 0.18 + k * 0.058 + 0.015 * math.sin(i * 1.9 + k),
                        y_(-6.6 - i * 1.94),
                        zz + 0.005 + 0.012 * math.sin(i * 2.1 + k * 2),
                    )
                    for i in range(15)
                ],
                (0.028, 0.018, 0.024, 0.014, 0.03, 0.02, 0.024)[k],
                ("rubber", "rubber", "paint_grey", "rubber", "rubber", "steel_dark", "rubber")[k],
                5,
                smooth=True,
            )
    hub = (C[0], C[1], 8.75)
    g.pipe(
        [(hub[0] + 1.25 * math.cos(a), hub[1] + 1.25 * math.sin(a), hub[2]) for a in [2 * math.pi * k / 20 for k in range(20)]],
        0.07,
        "steel_dark",
        6,
        closed=True,
    )
    [
        g.wire(
            (hub[0] + 1.25 * math.cos(a), hub[1] + 1.25 * math.sin(a), hub[2]),
            (hub[0] + 1.6 * math.cos(a), hub[1] + 1.6 * math.sin(a), 9.5),
            0.018,
            "steel_dark",
        )
        for a in (0.4, 1.97, 3.54, 5.11)
    ]
    for i, (X, z, y0) in enumerate(
        (
            (12.3, -19.6, 4.7),
            (12.3, -23, 4.7),
            (-12.3, -19.6, 4.9),
            (-12.3, -23, 4.9),
            (12.3, -16.2, 4.7),
            (-12.3, -16.2, 4.9),
            (-6.4, -33.6, 5.6),
            (3, -33.6, 5.6),
        )
    ):
        P0 = Vector((X * 0.98, y_(z), y0))
        a = math.atan2(y_(z) - hub[1], X)
        P1 = Vector((hub[0] + 1.25 * math.cos(a), hub[1] + 1.25 * math.sin(a), hub[2]))
        for k in range(2):
            o = Vector((0.0, 0.12 * k, 0))
            cable(
                g,
                [
                    P0 + o,
                    P0.lerp(P1, 0.33) + Vector((0, 0, -0.25 - 0.2 * (i % 3) - 0.18 * k)),
                    P0.lerp(P1, 0.68) + Vector((0, 0, -0.55 - 0.15 * (i % 2) - 0.12 * k)),
                    P1 + o,
                ],
                0.045 - 0.012 * k,
                "rubber",
                6,
                4,
            )
    # a gallery high on the west wall, its ladder cut off
    W = S.W("hall", "w")
    g.box((1.0, 13.2, 0.05), (-12.05, y_(-21.4), 5.55), "steel_plate_b", cut=2)
    [g.pipe([(-11.58, y_(-14.9 - 0.0), h), (-11.58, y_(-27.9), h)], r, "steel_rail", 5) for h, r in ((6.6, 0.022), (6.1, 0.014))]
    [g.pipe([(-11.58, y_(-14.9 - 1.3 * i), 5.55), (-11.58, y_(-14.9 - 1.3 * i), 6.6)], 0.018, "steel_rail", 5) for i in range(11)]
    for s in (-1, 1):
        g.pipe([(-11.5, y_(-28.0) + s * 0.2, 5.6), (-11.5, y_(-28.0) + s * 0.2, 2.7 + 0.25 * s)], 0.022, "steel_rail", 5)
    [
        g.pipe([(-11.5, y_(-28.0) - 0.2, 5.4 - 0.33 * k), (-11.5, y_(-28.0) + 0.2, 5.4 - 0.33 * k)], 0.013, "steel_rail", 4)
        for k in range(8)
    ]
    # words
    W = S.W("hall", "n")
    wtext(g, W, "CORE", 1.5, 0, 5.0, "conc_dark", res=2)
    wtext(g, S.W("hall", "e"), "PUMPS", 0.34, -13, 2.95, "conc_dust_a")
    wtext(g, S.W("hall", "e"), "GAS", 0.34, -29.4, 2.75, "conc_dust_a")
    wtext(g, S.W("hall", "w"), "CASTING", 0.34, -12.6, 2.95, "conc_dust_a")
    wtext(g, S.W("hall", "w"), "TUNNEL", 0.26, -32.2, 2.62, "conc_dust_a")
    wtext(g, S.W("hall", "s"), "CONTROL", 0.30, -7.6, 2.62, "conc_dust_a")
    wtext(g, S.W("hall", "s"), "LIFT", 0.34, 0, 3.6, "conc_dust_a")
    slab(g, *W, -0.42, 0.42, 2.34, 2.50, 0, 0.02, "wood_rich_b")
    wtext(g, W, "DR. A. VORNE", 0.085, 0, 2.42, "brass_bright", 0.0215)
    for i in range(14):
        u = -3.0 + 0.45 * i
        ww = S.W("hall", "s")
        (
            wquad(
                g,
                ww,
                [(u, 3.22), (u + 0.22, 3.22), (u + 0.34, 3.40), (u + 0.12, 3.40)],
                "paint_line_yellow" if u < 2.7 else "conc_dark",
                0.004,
            )
            if -3.0 < u < 2.7
            else None
        )
    # a drain across the south floor
    for x0, x1 in ((-12.6, -3.4), (3.4, 12.6)):
        face(
            g,
            [(x0, y_(-8.6), 0.0022), (x1, y_(-8.6), 0.0022), (x1, y_(-8.3), 0.0022), (x0, y_(-8.3), 0.0022)],
            "ink_dark",
            (0, 0, 1),
        )
        m = int((x1 - x0) / 0.09)
        [
            face(
                g,
                [
                    (x0 + 0.09 * i, y_(-8.6), 0.0042),
                    (x0 + 0.09 * i + 0.035, y_(-8.6), 0.0042),
                    (x0 + 0.09 * i + 0.035, y_(-8.3), 0.0042),
                    (x0 + 0.09 * i, y_(-8.3), 0.0042),
                ],
                "steel_worn",
                (0, 0, 1),
            )
            for i in range(m)
        ]
    # ---- dock and store
    W = S.W("dock", "w")
    g = O["dock"]
    wtext(g, W, "LEVEL 3", 0.30, -4.6, 2.15, "conc_dark")
    W = S.W("dock", "e")
    S.extinguisher("dock", W, -4.9)
    S.conduit("dock", W, -1.2, 1.45, 3.1)
    wtext(g, W, "STAFF ONLY", 0.15, -4.6, 2.35, "conc_dark")
    for sd in "ew":
        S.pipe_run("dock", *S.W("dock", sd), -6.1, -0.1, 2.9, 0.07, "paint_grey", 0.16)
        [
            slab(g, *S.W("dock", sd), a, b, 0.28, 0.44, 0, 0.05, "rubber", b=0.01)
            for a, b in S.free("dock", sd, 0.2, 0.5, 0.15, 0.4)
        ]
    for i in range(20):
        x = -2.95 + 0.30 * i
        (
            face(
                g,
                [(x, y_(-5.95), 0.003), (x + 0.15, y_(-5.95), 0.003), (x + 0.27, y_(-5.75), 0.003), (x + 0.12, y_(-5.75), 0.003)],
                "paint_line_yellow",
                (0, 0, 1),
            )
            if q.random() > 0.12
            else None
        )
    g = O["store"]
    [slab(g, *S.W("store", "e"), -5.8, -0.8, v, v + 0.03, 0, 0.05, "steel_dark", cut=1.8) for v in (1.4, 2.0)]
    [
        g.pipe(
            [
                pt(*S.W("store", "e"), -5.5 + 0.7 * i, 1.40, 0.04),
                pt(*S.W("store", "e"), -5.5 + 0.7 * i, 1.36, 0.12),
                pt(*S.W("store", "e"), -5.5 + 0.7 * i, 1.42, 0.15),
            ],
            0.008,
            "steel_worn",
            5,
        )
        for i in range(7)
    ]
    W = S.W("store", "n")
    [
        cable(
            g,
            [
                pt(*W, u + 0.2 * math.cos(t) * (1 + 0.1 * k), 1.65 + 0.26 * math.sin(t), 0.05 + 0.02 * k)
                for t in [0.7 * j for j in range(10)]
            ],
            0.016,
            "rubber",
            5,
            2,
        )
        for k, u in enumerate((5.0, 7.4))
    ]
    # ---- control cabin: perforated panels, and a picture of the whole plant in lamps and lines
    g = O["cabin"]
    W = S.W("cabin", "w")
    a, b = -5.4, -1.2
    slab(g, *W, a, b, 0.95, 2.35, 0, 0.06, "cab_grey", b=0.01)
    wquad(g, W, [(a + 0.06, 1.01), (b - 0.06, 1.01), (b - 0.06, 2.29), (a + 0.06, 2.29)], "dial_face", 0.0605)
    k_ = right(W)
    U = lambda t: (a + b) / 2 + k_ * t
    c = (U(0.9), 1.62)
    for r0, m in ((0.47, "ink_dark"), (0.45, "dial_face"), (0.21, "ink_dark"), (0.19, "dial_face")):
        (
            blot(g, pt(*W, *c), W[2], r0 / 0.9, m, 26, 1, 1.0, 0.0615 + 0.0004 * (0.5 - r0))
            if False
            else face(
                g,
                [
                    pt(
                        *W,
                        c[0] + r0 * math.cos(2 * math.pi * k / 28),
                        c[1] + r0 * math.sin(2 * math.pi * k / 28),
                        {0.47: 0.0615, 0.45: 0.0630, 0.21: 0.0645, 0.19: 0.0660}[r0],
                    )
                    for k in range(28)
                ],
                m,
                W[2],
            )
        )

    def ln(ps, m, w=0.035):
        for (u0, v0), (u1, v1) in zip(ps, ps[1:]):
            hx, hv = (0, w / 2) if abs(v1 - v0) < 1e-4 else (w / 2, 0)
            wquad(
                g,
                W,
                [
                    (min(u0, u1) - hx - (w / 2 if hv else 0), min(v0, v1) - hv - (w / 2 if hx else 0)),
                    (max(u0, u1) + hx + (w / 2 if hv else 0), min(v0, v1) - hv - (w / 2 if hx else 0)),
                    (max(u0, u1) + hx + (w / 2 if hv else 0), max(v0, v1) + hv + (w / 2 if hx else 0)),
                    (min(u0, u1) - hx - (w / 2 if hv else 0), max(v0, v1) + hv + (w / 2 if hx else 0)),
                ],
                m,
                0.0675,
            )

    for v, m, x in ((2.05, "card_red", -1.6), (1.62, "card_blue", -1.75), (1.20, "sticker_yellow_paint", -1.5)):
        ln([(U(x), v), (U(-0.4), v), (U(-0.4), 1.62 + (v - 1.62) * 0.3), (U(0.45), 1.62 + (v - 1.62) * 0.3)], m)
        [
            face(
                g,
                [
                    pt(*W, U(x_) + 0.045 * math.cos(t), v + 0.045 * math.sin(t), 0.0688)
                    for t in [2 * math.pi * k / 10 for k in range(10)]
                ],
                "ink_dark",
                W[2],
            )
            for x_ in (x, -0.85)
        ]
        [
            g.pipe([pt(*W, U(x_), v, 0.06), pt(*W, U(x_), v, 0.075)], 0.022, "lamp_off_glass" if False else "glass_dark_ink", 8)
            for x_ in (x, -0.85)
        ]
    ln([(U(0.9), 1.41), (U(0.9), 1.15)], "ink_dark", 0.05)
    S_ = wsheet(g, W, U(0), 1.65, b - a, 1.3, 0.069)
    [
        S_.type(t, x, v, 0.034, "ink", mono=False, align="C", bold=0.15, wob=0)
        for t, x, v in (("VALVES", -1.2, 0.52), ("BRIDGE", 0.9, -0.60), ("CORE", 0.9, -0.012))
    ]
    S.conduit("cabin", S.W("cabin", "e"), -1.4, 1.45, 2.6)
    S.pipe_run("cabin", *S.W("cabin", "s"), -10.8, -3.4, 2.45, 0.03, "paint_grey", 0.08)
    for sd in "sew":  # holes of the panels, in rows
        W = S.W("cabin", sd)
        for a, b in S.free("cabin", sd, 1.1, 2.4, 0.15, 0.5):
            if sd == "w":
                continue
            for i in range(int((b - a) / 0.60)):
                [
                    wquad(
                        g,
                        W,
                        [(u0 - 0.008, v - 0.008), (u0 + 0.008, v - 0.008), (u0 + 0.008, v + 0.008), (u0 - 0.008, v + 0.008)],
                        "ink_dark",
                        0.003,
                    )
                    for u0 in [a + 0.1 + 0.6 * i + 0.1 * k for k in range(5)]
                    for v in (1.2, 1.35, 1.5, 1.65, 1.8, 1.95, 2.1, 2.25)
                ]
    # ---- pumps and gas: pipes on the walls, a trench with a grating, a beam with a chain hoist
    for rid, x0, x1, z0, z1, h in (("pump", 13.2, 25, -19, -7.4, 5.0), ("gas", 13.2, 23, -33.6, -21.8, 4.0)):
        g = O[rid]
        zc = (z0 + z1) / 2
        g.box((x1 - x0, 0.18, 0.03), ((x0 + x1) / 2, y_(zc), h - 0.02), "steel_dark", cut=2)
        g.box((x1 - x0, 0.03, 0.28), ((x0 + x1) / 2, y_(zc), h - 0.16), "paint_duct", cut=2)
        g.box((x1 - x0, 0.18, 0.03), ((x0 + x1) / 2, y_(zc), h - 0.31), "paint_duct", cut=2)
        for z in (z0 + 2.6, z1 - 2.6):
            g.box((x1 - x0, 0.3, 0.34), ((x0 + x1) / 2, y_(z), h - 0.17), "conc_c", b=0.02, cut=2, skip="-x+x+z")
        T0 = x0 + 1.4
        face(
            g,
            [
                (T0, y_(z0 + 0.95), 0.0022),
                (x1 - 0.9, y_(z0 + 0.95), 0.0022),
                (x1 - 0.9, y_(z0 + 0.55), 0.0022),
                (T0, y_(z0 + 0.55), 0.0022),
            ],
            "ink_dark",
            (0, 0, 1),
        )
        m = int((x1 - 0.9 - T0) / 0.11)
        [
            face(
                g,
                [
                    (T0 + 0.11 * i, y_(z0 + 0.95), 0.0044),
                    (T0 + 0.11 * i + 0.04, y_(z0 + 0.95), 0.0044),
                    (T0 + 0.11 * i + 0.04, y_(z0 + 0.55), 0.0044),
                    (T0 + 0.11 * i, y_(z0 + 0.55), 0.0044),
                ],
                "steel_worn",
                (0, 0, 1),
            )
            for i in range(m)
        ]
    g = O["pump"]
    X = 20.5
    g.box((0.34, 0.42, 0.34), (X, y_(-13.2), 4.45), "paint_duct", b=0.04)
    for k in range(20):
        t = k % 2 * math.pi / 2
        c = Vector((X + 0.05, y_(-13.2), 4.2 - 0.085 * k))
        u = Vector((math.cos(t), math.sin(t), 0))
        g.pipe(
            [
                c + u * 0.022 + Vector((0, 0, 0.045)),
                c + u * 0.022 - Vector((0, 0, 0.045)),
                c - u * 0.022 - Vector((0, 0, 0.045)),
                c - u * 0.022 + Vector((0, 0, 0.045)),
            ],
            0.007,
            "steel_worn",
            4,
            closed=True,
        )
    W = S.W("pump", "n")
    for v, r, m in ((0.75, 0.13, "paint_duct"), (1.25, 0.10, "paint_grey"), (3.1, 0.16, "zinc_duct")):
        S.pipe_run("pump", *W, 13.5, 24.8, v, r, m, r + 0.10, n=10)
    for u in (16.0, 19.6, 23.2):
        g.pipe([pt(*W, u, 0.75, 0.23), pt(*W, u, 3.1, 0.26)], 0.07, "paint_grey", 8)
        g.pipe([pt(*W, u, 1.95, 0.23), pt(*W, u, 2.05, 0.23)], 0.13, "steel_dark", 10)
        c = Vector(pt(*W, u, 2.0, 0.46))
        g.pipe(
            [c + Vector((0.12 * math.cos(t), 0, 0.12 * math.sin(t))) for t in [2 * math.pi * k / 12 for k in range(12)]],
            0.012,
            "red_worn_paint",
            5,
            closed=True,
        )
        g.pipe([pt(*W, u, 2.0, 0.30), tuple(c)], 0.014, "steel_worn", 5)
        [
            g.wire(
                c + Vector((0.12 * math.cos(t), 0, 0.12 * math.sin(t))),
                c - Vector((0.12 * math.cos(t), 0, 0.12 * math.sin(t))),
                0.008,
                "red_worn_paint",
            )
            for t in (0.3, 1.87)
        ]
        a, b = pt(*W, u - 0.15, 0, 0), pt(*W, u + 0.15, 2.2, 0.45)
    a, b = pt(*W, 13.3, 0, 0), pt(*W, 24.9, 2.2, 0.38)
    S.col("pipes", tuple(abs(x - y) for x, y in zip(a, b)), tuple((x + y) / 2 for x, y in zip(a, b)))
    W = S.W("pump", "e")
    slab(g, *W, -15.6, -11.2, 1.2, 2.5, 0, 0.08, "cab_grey", b=0.012)
    [gauge_at(g, W, -15.1 + 0.62 * i, 2.12, 0.17, q.uniform(-40, 220)) for i in range(7)]
    [slab(g, *W, -15.25 + 0.62 * i, -14.95 + 0.62 * i, 1.55, 1.66, 0.08, 0.10, "dial_face") for i in range(7)]
    [g.pipe([pt(*W, -15.1 + 0.62 * i, 1.2, 0.04), pt(*W, -15.1 + 0.62 * i, 0.0, 0.04)], 0.014, "steel_worn", 5) for i in range(7)]
    wtext(g, S.W("pump", "s"), "PUMPS RUN DAY AND NIGHT", 0.20, 19.2, 2.6, "conc_dark", res=1)
    g = O["gas"]
    W = S.W("gas", "e")
    for i in range(9):
        u = -31.6 + 0.95 * i
        g.pipe(
            [pt(*W, u, 0, 0.12), pt(*W, u, 2.7, 0.12), pt(*W, u, 2.9, 0.20)],
            0.045,
            ("paint_grey", "steel_worn", "paint_duct")[i % 3],
            7,
        )
        g.pipe([pt(*W, u, 1.10, 0.12), pt(*W, u, 1.22, 0.12)], 0.075, "brass", 8)
        slab(g, *W, u - 0.10, u + 0.10, 1.14, 1.18, 0.19, 0.21, "iron_dark")
    S.pipe_run("gas", *W, -33.4, -22, 2.95, 0.12, "zinc_duct", 0.22, n=10)
    a, b = pt(*W, -33.2, 0, 0), pt(*W, -23.6, 2.2, 0.22)
    S.col("pipes", tuple(abs(x - y) for x, y in zip(a, b)), tuple((x + y) / 2 for x, y in zip(a, b)))
    W = S.W("gas", "n")
    slab(g, *W, 17.0, 20.4, 2.0, 3.5, 0, 0.05, "steel_dark")
    [
        face(
            g,
            [
                pt(*W, 17.05, 2.05 + 0.145 * i, 0.055),
                pt(*W, 20.35, 2.05 + 0.145 * i, 0.055),
                pt(*W, 20.35, 2.16 + 0.145 * i, 0.13),
                pt(*W, 17.05, 2.16 + 0.145 * i, 0.13),
            ],
            "zinc_duct",
            (0, -1, -0.4),
        )
        for i in range(10)
    ]
    W = S.W("gas", "w")
    wtext(g, W, "NO OPEN FIRE", 0.26, -25.4, 2.4, "paint_line_red")
    W = S.W("gas", "s")
    wtext(g, W, "GAS", 0.7, 18.2, 2.7, "conc_dark")
    # ---- casting room: half moulds of people on the wall, plaster everywhere, bare feet that walked out
    g = O["cast"]
    W = S.W("cast", "n")
    Z = person_outline()
    for i, u in enumerate((-21.9, -20.7, -19.5, -18.3, -17.1)):
        slab(g, *W, u - 0.40, u + 0.40, 0.62, 2.72, 0, 0.13, "conc_white_a", b=0.025, cut=0.7)
        inset = [(u + x * 1.05, 0.80 + v * 1.0) for x, v in Z]
        wquad(g, W, inset, "conc_dust_b", 0.1320)
        wquad(g, W, [(u + x * 0.93, 0.83 + v * 0.975) for x, v in Z], "conc_vest_a", 0.1335)
        [slab(g, *W, u + s * 0.30 - 0.03, u + s * 0.30 + 0.03, 2.70, 2.95, 0.02, 0.05, "iron_dark") for s in (-1, 1)]
        if i == 3:
            blot(g, pt(*W, u, 1.75, 0.134), W[2], 0.5, "conc_lath", 9, 4, 0.35, 0.002)
    slab(g, *W, -22.6, -16.4, 2.92, 2.98, 0, 0.08, "iron_dark")
    wtext(g, W, "WET", 0.16, -15.2, 2.2, "conc_lath", res=1)
    prints = [
        (-19.5 + 0.02 * k, -20.9 + 0.62 * k) if k < 9 else (-19.35 + 0.62 * (k - 8), -15.4 + 0.33 * (k - 8)) for k in range(18)
    ]
    for k, (x, z) in enumerate(prints):
        x2, z2 = prints[min(k + 1, 17)] if k < 17 else (x + 0.5, z + 0.2)
        d = Vector((x2 - x, -(z2 - z), 0)).normalized()
        sd = Vector((-d.y, d.x, 0)) * (0.10 if k % 2 else -0.10)
        c = Vector((x, y_(z), 0)) + sd
        ang = math.atan2(d.y, d.x)
        blot(g, c + d * 0.06, (0, 0, 1), 0.050, "conc_white_a", 9, k, 0.8, 0.003, ang)
        blot(g, c - d * 0.075, (0, 0, 1), 0.034, "conc_white_a", 8, k + 40, 0.9, 0.003)
        [
            blot(
                g,
                c + d * (0.125 - 0.006 * abs(j - 1)) + sd.normalized() * (-0.030 + 0.017 * j),
                (0, 0, 1),
                0.011,
                "conc_white_a",
                5,
                j,
                1.0,
                0.003,
            )
            for j in range(5)
        ]
    for i in range(40):
        r = S.R["cast"]
        x, z = q.uniform(r["x0"] + 0.3, r["x1"] - 0.3), q.uniform(r["z0"] + 0.2, r["z0"] + 7)
        blot(
            g,
            (x, y_(z), 0),
            (0, 0, 1),
            q.uniform(0.03, 0.28) * (1 if q.random() < 0.4 else 0.4),
            "conc_white_a",
            11,
            i,
            q.uniform(0.6, 1),
            0.0022,
        )
    for i in range(26):
        w = S.places(S.R["cast"], 0.2, 2.6, 0.2)
        w and [
            blot(g, pt(*w[0], w[1], w[2]), w[0][2], e := q.uniform(0.02, 0.10), "conc_white_a", 9, i, q.uniform(0.7, 1.2), 0.003),
            drip(g, pt(*w[0], w[1], w[2]), w[0][2], q.uniform(0.1, 0.5), e * 0.5, "conc_white_a", i, 0.0032),
        ]
    for x in (-23.0, -19.6, -16.2):
        g.box((0.09, 13.6, 0.12), (x, y_(-14.8), 3.94), "steel_dark", cut=2.6, skip="-y+y+z")
    for x, z, L in ((-19.6, -18.4, 1.5), (-19.6, -16.6, 1.1), (-16.2, -17.2, 1.7), (-23, -15.4, 1.3)):
        g.wire((x, y_(z), 3.9), (x, y_(z), 3.9 - L), 0.010, "steel_dark")
        g.pipe(
            [(x + 0.05 * math.cos(t), y_(z), 3.9 - L - 0.05 + 0.05 * math.sin(t)) for t in [1.57, 0.7, -0.2, -1.1, -2, -2.9]],
            0.010,
            "steel_worn",
            5,
        )
    S.pipe_run("cast", *S.W("cast", "w"), -21.4, -8.2, 2.9, 0.06, "paint_grey", 0.14)
    # ---- tunnel: rings, pipes on both sides, cages of dead lamps
    for rid, ax, L0, L1, sds in (("tun_a", "z", -33.6, -22.0, ("w", "e")), ("tun_b", "x", -22.8, -13.4, ("n", "s"))):
        g = O[rid]
        r = S.R[rid]
        for k, sd in enumerate(sds):
            W = S.W(rid, sd)
            lo, hi = (L0, L1) if not (rid == "tun_a" and sd == "e") else (-30.6, L1)
            for v, rr, m in (
                ((2.25, 0.09, "zinc_duct"), (2.02, 0.05, "paint_grey"), (1.86, 0.03, "steel_worn"))
                if k == 0
                else ((2.28, 0.06, "paint_duct"), (2.10, 0.04, "rubber"), (2.0, 0.03, "rubber"))
            ):
                S.pipe_run(rid, *W, lo, hi, v, rr, m, rr + 0.05, n=7, step=2.4)
        for i in range(int((L1 - L0) / 2.4) + 1):
            t = L0 + 0.9 + 2.4 * i
            if t > L1:
                continue
            if ax == "z":
                g.box((2.96, 0.12, 0.10), ((r["x0"] + r["x1"]) / 2, y_(t), 2.55), "iron_dark")
                [
                    g.box((0.08, 0.12, 2.6), (x, y_(t), 1.3), "iron_dark")
                    for x in ((r["x0"] + 0.04, r["x1"] - 0.04) if t > -30.6 else (r["x0"] + 0.04,))
                ]
            else:
                g.box((0.12, 2.96, 0.10), (t, y_((r["z0"] + r["z1"]) / 2), 2.55), "iron_dark")
                [g.box((0.12, 0.08, 2.6), (t, y_(z), 1.3), "iron_dark") for z in ((r["z0"] + 0.04, r["z1"] - 0.04))]
    for rid in ("tun_a", "tun_b"):  # brick courses, and the upright joints in patches where the soot came off
        for sd in "nsew":
            W = S.W(rid, sd)
            for a, b in S.free(rid, sd, 0, 2.0, 0.10, 0.2):
                for k in range(1, 34):
                    wquad(
                        O[rid],
                        W,
                        [(a, 0.077 * k - 0.005), (b, 0.077 * k - 0.005), (b, 0.077 * k + 0.005), (a, 0.077 * k + 0.005)],
                        "ink_seam",
                        0.0025,
                    )
                for _ in range(int((b - a) * 1.1)):
                    u, k0 = a + q.uniform(0.2, max(0.3, b - a - 1.2)), q.randrange(1, 24)
                    for j in range(q.randrange(3, 8)):
                        for i in range(q.randrange(2, 5)):
                            x = round(u / 0.225) * 0.225 + 0.225 * i + (0.1125 if (k0 + j) % 2 else 0)
                            a + 0.02 < x < b - 0.02 and wquad(
                                O[rid],
                                W,
                                [
                                    (x - 0.004, 0.077 * (k0 + j)),
                                    (x + 0.004, 0.077 * (k0 + j)),
                                    (x + 0.004, 0.077 * (k0 + j + 1)),
                                    (x - 0.004, 0.077 * (k0 + j + 1)),
                                ],
                                "ink_seam",
                                0.0026,
                            )
    W = S.W("tun_a", "w")
    g = O["tun_a"]
    S_ = wsheet(g, W, -27.4, 1.45, 1.2, 0.6, 0.004)
    S_.hand("do not turn your back", -0.5, 0.06, 0.075, "chalk_ink", bold=0.10)
    W = S.W("tun_b", "n")
    S_ = wsheet(O["tun_b"], W, -17.4, 1.5, 1.2, 0.6, 0.004)
    [S_.ink([(-0.5 + 0.06 * i, 0.1), (-0.49 + 0.06 * i, -0.08)], 0.008, "chalk_ink") for i in range(4)]
    S_.ink([(-0.54, -0.05), (-0.26, 0.07)], 0.008, "chalk_ink")
    [S_.ink([(-0.14 + 0.06 * i, 0.1), (-0.13 + 0.06 * i, -0.08)], 0.008, "chalk_ink") for i in range(3)]
    # ---- study
    panels(S, "study")
    g = O["study"]
    for sd in "nsew":
        W = S.W("study", sd)
        a, b = S.span("study", sd)
        slab(g, *W, a, b, 2.86, 3.0, 0, 0.12, "conc_cream_a", b=0.04, cut=1.8)
    for x0, x1, z0, z1 in (
        (-4.2, 4.2, -41.8, -41.64),
        (-4.2, 4.2, -35.16, -35.0),
        (-4.2, -4.04, -41.8, -35),
        (4.04, 4.2, -41.8, -35),
    ):
        face(g, [(x0, y_(z0), 0.003), (x1, y_(z0), 0.003), (x1, y_(z1), 0.003), (x0, y_(z1), 0.003)], "carpet_edge", (0, 0, 1))
    # ---- the years
    for rid, n in (("hall", 26), ("dock", 14), ("store", 10), ("cabin", 8), ("pump", 12), ("gas", 10), ("lift", 8)):
        S.scuffs(rid, n)
    S.runs("hall", 30, "conc_wet", None, 3.0)
    [S.runs(r_, n, "conc_wet") for r_, n in (("dock", 5), ("store", 4), ("pump", 8), ("gas", 7), ("tun_a", 5), ("tun_b", 4))]
    for rid, n in (("dock", 4), ("store", 4), ("pump", 6), ("gas", 6), ("cast", 5)):
        S.cracks(rid, n)
    S.cracks("hall", 12, 1.0, "conc_dark", 0.32, 9, 0.007)
    for rid, n, m, b in (
        ("hall", 22, "conc_wet", 0.6),
        ("hall", 10, "conc_dark", 0.5),
        ("dock", 5, "conc_wet", 0.4),
        ("store", 4, "conc_wet", 0.4),
        ("pump", 9, "conc_dark", 0.7),
        ("gas", 6, "conc_wet", 0.5),
        ("tun_a", 5, "conc_dark", 0.4),
        ("tun_b", 4, "conc_dark", 0.4),
        ("study", 4, "ink_dark", 0.3),
    ):
        if rid != "hall":
            S.floorstains(rid, n, m, b)
        else:
            for i in range(n):
                x, z = q.uniform(-12.4, 12.4), q.uniform(-33.4, -6.8)
                if math.hypot(x, z + 20) > 10.2 or (abs(x) > 7.6 or abs(z + 20) > 7.6):
                    blot(
                        O["hall"],
                        (x, y_(z), 0),
                        (0, 0, 1),
                        q.uniform(0.1, b),
                        m,
                        13,
                        int(q.random() * 999),
                        q.uniform(0.5, 1),
                        0.0026,
                    )
    for i in range(34):  # concrete that fell
        x, z = q.choice((-1, 1)) * q.uniform(8, 12.4), q.uniform(-33.4, -7)
        S.crumb(O["hall"], x, z, q.uniform(0.03, 0.16), None, "conc_raw_c")
    for rid, n in (("cabin", 9), ("study", 6), ("dock", 3), ("store", 5)):
        S.papers(rid, n, ("SHIFT LOG", "PRESSURE", "NIGHT 31", "ORDERS"))
    S.wheels("dock", [(0.6 + 0.1 * math.sin(k), -0.4 - 0.6 * k) for k in range(10)])
    S.rings()
    S.lift_buttons("lift", S.W("lift", "e"), 0.7)
    gl.obj("glow_pit")
    common._paint = glow
    S.finish(
        "core_shell",
        [
            ("hall", (0, 6.9, 1.65), (-1, 20, 2.6), 15),
            ("hall2", (-11.5, 32.2, 1.65), (5, 17, 3.2), 15),
            ("pit", (4.6, 14.9, 1.65), (1.4, 18.2, -8), 20),
            ("dock", (0.3, 0.3, 1.6), (-0.4, 7, 1.5), 16),
            ("cabin", (-3.6, 1.4, 1.6), (-9.5, 5, 1.3), 16),
            ("pump", (14, 17.6, 1.65), (24, 9.5, 1.6), 16),
            ("gas", (14, 23, 1.65), (22, 32.5, 1.6), 16),
            ("cast", (-14, 9.5, 1.65), (-21, 20.5, 1.3), 16),
            ("tunnel", (-24.5, 22.4, 1.6), (-24.3, 32, 1.3), 16),
            ("study", (0, 35.2, 1.6), (-2.4, 42, 1.4), 18),
        ],
    )
    common._paint = base


def gauge_at(g, W, u, v, r, ang):
    c = Vector(pt(*W, u, v, 0.08))
    n = Vector(W[2])
    e = Vector((0, 0, 1)).cross(n)
    z = Vector((0, 0, 1))
    P = lambda t, rr, w: c + e * rr * math.cos(t) + z * rr * math.sin(t) + n * w
    k = 16
    A = [2 * math.pi * i / k for i in range(k)]
    g.strip(
        [
            [P(t, r * 1.08, 0) for t in A],
            [P(t, r * 1.08, 0.04) for t in A],
            [P(t, r * 0.96, 0.04) for t in A],
            [P(t, r * 0.94, 0.02) for t in A],
        ],
        "steel_dark",
        True,
        True,
    )
    g.add([P(t, r * 0.95, 0.02) for t in A], [tuple(range(k))], "dial_face")
    for i in range(9):
        t = math.radians(225 - 33.75 * i)
        (
            g.quad(
                P(t - 0.02, r * 0.74, 0.022),
                P(t + 0.02, r * 0.74, 0.022),
                P(t + 0.02, r * 0.90, 0.022),
                P(t - 0.02, r * 0.90, 0.022),
                "ink",
            )
            if False
            else g.add(
                [
                    P(t - 0.03, r * 0.74, 0.022),
                    P(t - 0.03, r * 0.90, 0.022),
                    P(t + 0.03, r * 0.90, 0.022),
                    P(t + 0.03, r * 0.74, 0.022),
                ],
                [(0, 1, 2, 3)][::1],
                "ink",
            )
        )
    t = math.radians(ang)
    g.add([P(t - 1.57, r * 0.05, 0.024), P(t, r * 0.80, 0.024), P(t + 1.57, r * 0.05, 0.024)], [(0, 1, 2)], "ink_red")
    g.add([P(a, r * 0.12, 0.026) for a in A[::2]], [tuple(range(8))], "black_crackle")


# =================================================================== Area 5
def echo():
    LK = {
        "memory": dict(
            low="mint_even_ink",
            hl=1.30,
            up=("cream_even_ink",),
            floor=("plain", ("terr_a",), 0.6),
            ceil="board_clean",
            skirt="trim_even_ink",
            dado="trim_even_ink",
            dirt=0.06,
        ),
        "vest": dict(
            low="conc_vest_b",
            hl=1.2,
            up=("conc_vest_a", "conc_vest_b"),
            floor=("plain", ("conc_dark", "conc_vest_a", "conc_dark"), 0.75),
            ceil="flat",
            cm=("conc_vest_a", "conc_vest_b"),
            skirt="iron_dark",
            dado=None,
            dirt=0.8,
        ),
        "home": dict(
            low="mortar_home",
            hl=0.92,
            up=(("paper_home_a", "paper_home_b"),),
            floor=("check", ("rub_home_a", "rub_home_b"), 0.3),
            ceil="flat",
            cm=("conc_home_a", "conc_home_b"),
            skirt="wood_white",
            dado="wood_white",
            step=0.40,
            dirt=0.40,
        ),
    }
    S = Shell("echo", LK, 51)
    S.bare(skip=("vest_b",))
    del S.O["vest_b"]
    O = S.O
    q = S.q
    D = {d["id"]: d for d in S.P["doors"]}
    # the two small rooms are one mesh, set down twice: the frame belongs to it, and so does everything one can see from the door
    va = O["vest_a"]
    S.doorframe(D["in"], "paint_door", g=va)
    S.doorframe(D["home"], "wood_white")
    S.origin["vest_a"] = (0, -0.2, 0)
    S.window(S.P["windows"][0], "wood_white", 2, "wood_white", g=O["home"])
    W = S.W("vest_a", "s")
    g = va
    g.pipe([(0, y_(1.7), 2.7), (0, y_(1.7), 2.2)], 0.006, "rubber", 4)
    g.lathe([(0.0, 0.10), (0.022, 0.09), (0.026, 0.0), (0.018, -0.01)][::-1], (0, y_(1.7), 2.12), "bakelite_plastic", 8)
    g.lathe([(0.016, 0), (0.032, -0.04), (0.030, -0.07), (0.0, -0.095)][::-1], (0, y_(1.7), 2.12), "tube_off_glass", 8)
    S.pipe_run("vest_a", "x", 3.2, (0, 1, 0), -1.45, 1.45, 2.45, 0.04, "steel_dark", 0.10, step=1.5)
    S.conduit("vest_a", S.W("vest_a", "n"), 0.95, 1.35, 2.7)
    for k in range(3):
        slab(g, *W, -0.62 + 0.62 * k - 0.015, -0.62 + 0.62 * k + 0.015, 1.58, 1.66, 0, 0.012, "iron_dark")
        g.pipe(
            [pt(*W, -0.62 + 0.62 * k, 1.60, 0.01), pt(*W, -0.62 + 0.62 * k, 1.57, 0.06), pt(*W, -0.62 + 0.62 * k, 1.62, 0.08)],
            0.007,
            "iron_dark",
            5,
        )
    slab(g, *W, -0.95, 0.95, 1.55, 1.69, 0, 0.008, "wood_beam")
    S.cracks("vest_a", 4)
    S.runs("vest_a", 4, "conc_dark")
    S.floorstains("vest_a", 4, "ink_dark", 0.3)
    S.scuffs("vest_a", 5)
    [S.crumb(g, q.uniform(-1.2, 1.2), q.choice((0.5, 2.9)), q.uniform(0.02, 0.06), None, "conc_vest_a") for _ in range(9)]
    base = common._paint

    def twice(objs, *a, **k):
        base(objs, *a, **k)
        o = bpy.data.objects["room_vest_a"]
        b = link(bpy.data.objects.new("room_vest_b", o.data))
        b.location = (14.2, 19.5, 0)
        b.rotation_euler = (0, 0, math.pi / 2)

    # the corridor: everything that hung in the Laboratories and nothing that happened there
    a, b = O["hall_a"], O["hall_b"]
    W = S.W("hall_a", "e")
    wtext(a, W, "LEVEL 1", 0.30, -3.2, 1.95, "trim_green", res=2)
    wtext(a, W, "LABORATORIES", 0.13, -3.2, 1.68, "trim_green", res=2)
    S.pipe_run("hall_a", "z", -1.5, (1, 0, 0), -0.05, -20.95, 2.50, 0.065, "pipe_even_ink", 0.22, hang=2.7)
    S.pipe_run("hall_a", "z", -1.5, (1, 0, 0), -0.05, -20.7, 2.55, 0.035, "red_even_ink", 0.40, hang=2.7)
    S.pipe_run("hall_a", "z", -1.5, (1, 0, 0), -0.05, -20.9, 2.33, 0.025, "brass", 0.10)
    S.pipe_run("hall_b", "x", -21, (0, -1, 0), -1.28, 13.95, 2.50, 0.065, "pipe_even_ink", 0.22, hang=2.7)
    S.pipe_run("hall_b", "x", -21, (0, -1, 0), -1.10, 13.95, 2.55, 0.035, "red_even_ink", 0.40, hang=2.7)
    S.pipe_run("hall_b", "x", -21, (0, -1, 0), -1.40, 13.95, 2.33, 0.025, "brass", 0.10)
    for rid in ("hall_a", "hall_b"):  # every tile alike: joints on an exact 15 cm grid
        for sd in "nsew":
            W = S.W(rid, sd)
            for j in range(1, 9):
                for u0, u1 in S.free(rid, sd, 0.15 * j - 0.01, 0.15 * j + 0.01, 0.05, 0.05):
                    wquad(
                        O[rid],
                        W,
                        [
                            (u0 - 0.05, 0.15 * j - 0.0025),
                            (u1 + 0.05, 0.15 * j - 0.0025),
                            (u1 + 0.05, 0.15 * j + 0.0025),
                            (u0 - 0.05, 0.15 * j + 0.0025),
                        ],
                        "joint_even_ink",
                        0.0016,
                    )
            for u0, u1 in S.free(rid, sd, 0.0, 1.0, 0.05, 0.05):
                for i in range(math.ceil(u0 / 0.15), int(math.floor(u1 / 0.15)) + 1):
                    wquad(
                        O[rid],
                        W,
                        [
                            (0.15 * i - 0.0025, 0.12),
                            (0.15 * i + 0.0025, 0.12),
                            (0.15 * i + 0.0025, 1.285),
                            (0.15 * i - 0.0025, 1.285),
                        ],
                        "joint_even_ink",
                        0.0016,
                    )
    for s in (-1, 1):
        a.box((0.018, 17.9, 0.07), (1.18 + s * 0.16, 9.0, 2.47), "steel", cut=1.8)
    for i in range(36):
        a.box((0.32, 0.022, 0.012), (1.18, 0.25 + i * 0.5, 2.445), "steel")
    for k, (m, r) in enumerate(
        (("rubber", 0.02), ("rubber", 0.016), ("paint_blue", 0.012), ("rubber", 0.018), ("paint_grey", 0.014))
    ):
        a.pipe([(1.06 + k * 0.055, 0.05 + 17.9 * i / 6, 2.475) for i in range(7)], r, m, 5)

    def line(g, pts, m, w=0.035):
        for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
            dx, dz = (w, 0) if abs(x1 - x0) < 0.01 else (0, w)
            e = w * (1 if dx else 0)
            face(
                g,
                [
                    (min(x0, x1) - w, y_(min(z0, z1) - w), 0.0035),
                    (max(x0, x1) + w, y_(min(z0, z1) - w), 0.0035),
                    (max(x0, x1) + w, y_(max(z0, z1) + w), 0.0035),
                    (min(x0, x1) - w, y_(max(z0, z1) + w), 0.0035),
                ],
                m,
                (0, 0, 1),
            )

    for k, m in enumerate(("paint_line_yellow", "paint_line_blue", "paint_line_red")):
        x = 1.02 - 0.14 * k
        line(a, [(x, -0.3), (x, -17.96)], m)
        line(b, [(x, -18.03), (x, -19.36 - 0.14 * k)], m)
        line(b, [(x + 0.071, -19.36 - 0.14 * k), (13.9, -19.36 - 0.14 * k)], m)
    # the kitchen: grooved boards below, paper with small flowers above
    g = O["home"]
    r = S.R["home"]
    for sd in "nsew":
        W = S.W("home", sd)
        for u0, u1 in S.free("home", sd, 0.12, 0.9, 0.08, 0.1):
            for i in range(1, int((u1 - u0) / 0.115)):
                u = u0 + 0.115 * i
                wquad(g, W, [(u - 0.003, 0.12), (u + 0.003, 0.12), (u + 0.003, 0.90), (u - 0.003, 0.90)], "conc_lath", 0.0022)
        for u0, u1 in S.free("home", sd, 0.95, 2.5, 0.12, 0.15):
            for i in range(int((u1 - u0) / 0.20) + 1):
                for j in range(5):
                    u, v = u0 + 0.10 + 0.20 * i, 1.08 + 0.31 * j + (0.155 if i % 2 else 0)
                    if u > u1 - 0.04 or v > 2.42:
                        continue
                    for s in (-1, 1):
                        wquad(
                            g,
                            W,
                            [(u, v - 0.055), (u + s * 0.022, v - 0.030), (u + s * 0.016, v - 0.008), (u, v - 0.022)],
                            "paper_home_leaf",
                            0.0022,
                        )
                    wquad(
                        g,
                        W,
                        [
                            (
                                u + 0.019 * math.cos(k * math.pi / 3 + 0.2 * i),
                                v + 0.012 + 0.019 * math.sin(k * math.pi / 3 + 0.2 * i),
                            )
                            for k in range(6)
                        ],
                        "paper_home_flower",
                        0.0024,
                    )
                    wquad(
                        g,
                        W,
                        [
                            (u + 0.007 * math.cos(k * math.pi / 2), v + 0.012 + 0.007 * math.sin(k * math.pi / 2))
                            for k in range(4)
                        ],
                        "paper_home_a",
                        0.0032,
                    )
        W = S.W("home", sd)
        u0, u1 = S.span("home", sd)
        slab(g, *W, u0, u1, 2.52, 2.60, 0, 0.05, "wood_white", b=0.012, cut=2)
    g.lathe([(0.20, 0), (0.19, -0.02), (0.10, -0.03), (0.0, -0.035)][::-1], (-5.15, y_(-9.6), 2.6), "conc_home_a", 14)
    for s in (-1, 1):  # a short curtain at the window
        e0 = -8 + s * 1.18
        e1 = -8 + s * 0.62
        n = 8
        R_ = [
            [
                pt(
                    "z",
                    -1.7,
                    (-1, 0, 0),
                    e0 + (e1 - e0) * i / n,
                    2.16 - (0.95 + 0.02 * math.sin(i * 2)) * j / 3,
                    0.10 + 0.022 * math.sin(i * 2.1) * (1 + 0.4 * j),
                )
                for i in range(n + 1)
            ]
            for j in range(4)
        ]
        g.strip(R_, "linen_fabric", True)
        g.strip([[(p[0] + 0.004, p[1], p[2]) for p in r_] for r_ in R_[::-1]], "linen_fabric", True)
    g.pipe([pt("z", -1.7, (-1, 0, 0), -9.25, 2.17, 0.10), pt("z", -1.7, (-1, 0, 0), -6.75, 2.17, 0.10)], 0.010, "brass", 6)
    # how tall the child was, on the door post: five pencil lines, then no more
    S_ = (
        Sheet(g, (-1.783, y_(-12.215), 1.1), (0, 1, 0), (0, 0, 1), 0.08, 1.1)
        if False
        else Sheet(
            g, pt("z", -1.7, (-1, 0, 0), -12.40, 1.15, 0.0035), Vector((0, 0, 1)).cross(Vector((-1, 0, 0))), (0, 0, 1), 0.12, 0.8
        )
    )
    for i, (v, t) in enumerate(((-0.12, "5"), (-0.05, "6"), (0.02, "7"), (0.075, "8"), (0.135, "9"))):
        S_.ink([(-0.045, v), (0.02, v + 0.002)], 0.0022, "print_dark")
        S_.hand(t, 0.028, v - 0.006, 0.018, "print_dark", bold=0.12)
    S.scuffs("home", 7)
    S.floorstains("home", 3, "conc_lath", 0.10)
    common._paint = twice
    S.finish(
        "echo_shell",
        [
            ("hall", (0, 0.5, 1.6), (0.05, 12, 1.4), 18),
            ("corner", (-0.9, 17.2, 1.6), (9, 20, 1.2), 18),
            ("vesta", (0, -0.05, 1.6), (0, -3, 1.2), 16),
            ("vestb", (14.05, 19.5, 1.6), (17, 19.5, 1.2), 16),
            ("marks", (-3.0, 12.4, 1.45), (-1.7, 12.3, 1.15), 35),
            ("home", (-2.0, 12.9, 1.6), (-7.2, 7.2, 1.15), 18),
            ("home2", (-8.2, 6.1, 1.6), (-2.0, 10.0, 1.3), 18),
        ],
    )
    common._paint = base


for f in (wards,) + tuple(globals()[k] for k in ("core", "echo") if k in globals()):
    if not ONLY or f.__name__ + "_shell" in ONLY:
        f()
