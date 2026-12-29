"""Rooms from a ground plan, for the shells of Areas 3, 4 and 5. Not a model.
Game x = Blender x, game z = -Blender y. Only the inside faces are made; walls are as thick as the plan says."""

import sys, os, json

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in ("buildings", "labs"):
    sys.path.insert(0, os.path.join(HERE, "..", _p))
from _lab import *
import _lab, common

# colour names carry the texture: conc_ concrete, mortar_ smooth old paint on plaster, tile_ tiles, rub_ rubber or lino, wood_ wood, fabric cloth, paper_ paper, steel_ bare metal, paint_ paint on metal
MATS = (
    ("conc_a", "7F858B", "matte"),
    ("conc_b", "8A9095", "matte"),
    ("conc_c", "6E747A", "matte"),
    ("conc_wet", "55565A", "matte"),
    ("conc_cream_a", "C9BD9B", "matte"),
    ("conc_cream_b", "BEB08C", "matte"),
    ("conc_cream_wet", "8C7A56", "matte"),
    ("conc_white_a", "C4C2B4", "matte"),
    ("conc_white_b", "B6B3A3", "matte"),
    ("conc_yellow_a", "BDB083", "matte"),
    ("conc_yellow_b", "B0A274", "matte"),
    ("conc_grey_a", "A6A99F", "matte"),
    ("conc_grey_b", "9B9E95", "matte"),
    ("conc_chapel", "BFB596", "matte"),
    ("conc_dust_a", "B4B0A6", "matte"),
    ("conc_dust_b", "A5A198", "matte"),
    ("conc_lath", "5A5044", "matte"),
    ("conc_dust_c", "A29E93", "matte"),
    ("mint_even_ink", "8DB3A0", "gloss"),
    ("joint_even_ink", "5F7F72", "matte"),
    ("cream_even_ink", "CFC4A2", "matte"),
    ("trim_even_ink", "2E4A3C", "gloss"),
    ("pipe_even_ink", "6C757C", "gloss"),
    ("red_even_ink", "6E241E", "gloss"),
    ("mortar_gas", "77735F", "gloss"),
    ("mortar_home", "A9B39C", "gloss"),
    ("conc_home_a", "CFC6A9", "matte"),
    ("conc_home_b", "CBC1A3", "matte"),
    ("conc_raw_a", "777C80", "matte"),
    ("conc_raw_b", "6C7176", "matte"),
    ("conc_raw_c", "83888B", "matte"),
    ("conc_dark", "3E4246", "matte"),
    ("conc_floor_a", "666A6C", "matte"),
    ("conc_floor_b", "5C6063", "matte"),
    ("conc_floor_c", "70736F", "matte"),
    ("conc_vest_a", "3A3D3F", "matte"),
    ("conc_vest_b", "34373A", "matte"),
    ("mortar_sea", "6E8A7E", "gloss"),
    ("mortar_sea_dark", "36544A", "gloss"),
    ("mortar_treat", "7F938C", "gloss"),
    ("mortar_pump", "62756A", "gloss"),
    ("mortar_cabin", "6F7F76", "gloss"),
    ("mortar_plant", "66747C", "gloss"),
    ("mortar_nurse", "9DAE9C", "gloss"),
    ("mortar_office", "8D8262", "gloss"),
    ("mortar_dorm", "8FA3A0", "gloss"),
    ("mortar_day", "A8925C", "gloss"),
    ("mortar_brick_a", "6A5A50", "matte"),
    ("mortar_brick_b", "5C4E46", "matte"),
    ("mortar_brick_c", "75655A", "matte"),
    ("tile_mint", "86AE9A", "gloss"),
    ("tile_white", "D2D0C4", "gloss"),
    ("tile_grey", "9AA39F", "gloss"),
    ("tile_floor_a", "A9AAA2", "gloss"),
    ("tile_floor_b", "9C9E97", "gloss"),
    ("tile_treat", "92A7A0", "gloss"),
    ("tile_edge", "2F5548", "gloss"),
    ("terr_a", "A7A296", "gloss"),
    ("terr_b", "979286", "gloss"),
    ("terr_c", "B3AEA1", "gloss"),
    ("terr_dark", "4E5552", "gloss"),
    ("terr_stain", "6F6858", "gloss"),
    ("rub_lino_a", "5B4C3C", "gloss"),
    ("rub_lino_b", "524536", "gloss"),
    ("rub_lino_c", "635443", "gloss"),
    ("rub_dorm_a", "6F7A72", "gloss"),
    ("rub_dorm_b", "99988A", "gloss"),
    ("rub_home_a", "B9AF95", "gloss"),
    ("rub_home_b", "6E8272", "gloss"),
    ("rub_child_a", "9C8C80", "gloss"),
    ("rub_child_b", "8F8076", "gloss"),
    ("rub_cabin_a", "33383A", "matte"),
    ("rub_cabin_b", "2D3234", "matte"),
    ("wood_pq_a", "7C5A38", "gloss"),
    ("wood_pq_b", "6D4E30", "gloss"),
    ("wood_pq_c", "8A6842", "gloss"),
    ("wood_floor_a", "4E3A2A", "matte"),
    ("wood_floor_b", "443224", "matte"),
    ("wood_floor_c", "584230", "matte"),
    ("wood_panel_a", "6A4C32", "gloss"),
    ("wood_panel_b", "5E432C", "gloss"),
    ("wood_rich_a", "3E271A", "gloss"),
    ("wood_rich_b", "362115", "gloss"),
    ("wood_rich_c", "482E1F", "gloss"),
    ("wood_frame", "5A3F2A", "gloss"),
    ("wood_beam", "3F2E22", "matte"),
    ("wood_white", "B9B3A2", "gloss"),
    ("wood_lath", "8A6B49", "matte"),
    ("carpet_a", "3A3F38", "matte"),
    ("carpet_b", "353A34", "matte"),
    ("carpet_edge", "6B5A3E", "matte"),
    ("carpet_aisle", "34424C", "matte"),
    ("canvas_fabric_a", "A79C82", "matte"),
    ("canvas_fabric_b", "9A8F76", "matte"),
    ("canvas_fabric_c", "B1A78E", "matte"),
    ("canvas_floor_leather", "6C6352", "matte"),
    ("wool_stuffing", "C5BDA8", "matte"),
    ("paper_child_a", "C9A09A", "matte"),
    ("paper_child_b", "C59B94", "matte"),
    ("paper_child_star", "EADFC6", "matte"),
    ("paper_child_back", "D9CDB5", "matte"),
    ("paper_home_a", "C9BD98", "matte"),
    ("paper_home_b", "C1B48D", "matte"),
    ("paper_home_leaf", "7F8F6E", "matte"),
    ("paper_home_flower", "B07F6E", "matte"),
    ("board_a", "C6C1B2", "matte"),
    ("board_b", "B5AF9E", "matte"),
    ("board_wet", "8A7450", "matte"),
    ("board_ring", "4E3F2A", "matte"),
    ("board_old", "75644A", "matte"),
    ("board_panel_a", "8E8E80", "matte"),
    ("board_panel_b", "85857A", "matte"),
    ("void", "050607", "matte"),
    ("ink_dark", "16181A", "matte"),
    ("ink_seam", "2A2D2F", "matte"),
    ("ink_scratch", "3B3226", "matte"),
    ("canvas_stain_fabric", "85775A", "matte"),
    ("trim_green", "2E4A3C", "gloss"),
    ("trim_dark", "2A2E31", "gloss"),
    ("trim_sea", "2C4F47", "gloss"),
    ("paint_door", "4C6656", "gloss"),
    ("paint_rad", "8E9488", "gloss"),
    ("paint_line_yellow", "8F7A48", "matte"),
    ("paint_line_red", "8E3A2E", "matte"),
    ("paint_line_blue", "3C6488", "matte"),
    ("paint_line_white", "B9BAB2", "matte"),
    ("paint_duct", "59686A", "gloss"),
    ("paint_crane", "8A7440", "gloss"),
    ("sheet_lift", "8E979B", "metal"),
    ("zinc_duct", "8B9296", "metal"),
    ("steel_plate_a", "545B60", "metal"),
    ("steel_plate_b", "4B5257", "metal"),
    ("steel_plate_c", "5F666A", "metal"),
    ("steel_rail", "6F777C", "metal"),
    ("iron_dark", "33373A", "metal"),
    ("iron_col", "4B534F", "metal"),
    ("opal_glass_a", "8FA0A4", "gloss"),
    ("opal_glass_b", "7D9090", "gloss"),
    ("opal_glass_c", "6C7F72", "gloss"),
    ("opal_glass_d", "53675A", "gloss"),
    ("blind_glass_a", "4A5C66", "gloss"),
    ("blind_glass_b", "5C5040", "gloss"),
    ("blind_glass_c", "3F5548", "gloss"),
    ("blind_glass_d", "6B6456", "gloss"),
    ("pit_glow", "FF8A30", "glow"),
    ("chalk_ink", "B5B6AE", "matte"),
)


def y_(z):
    return -z


def face(g, ps, m, inn):
    n = Vector((0, 0, 0))
    V = [Vector(p) for p in ps]
    for a, b in zip(V, V[1:] + V[:1]):
        n += a.cross(b)
    g.add(ps if n.dot(Vector(inn)) > 0 else ps[::-1], [tuple(range(len(ps)))], m)


def pt(ax, pos, inn, u, v, w=0.0):  # a point on a wall, w metres into the room
    x, z = (u, pos) if ax == "x" else (pos, u)
    return (x + inn[0] * w, y_(z) + inn[1] * w, v)


def slab(g, ax, pos, inn, u0, u1, v0, v1, w0, w1, m, b=0, cut=0, skip=""):
    if w0 <= 0.001:
        skip += "+y" if inn[1] < -0.5 else "-y" if inn[1] > 0.5 else "-x" if inn[0] > 0.5 else "+x"
    if b < 0.0065:
        b = 0
    a = Vector(pt(ax, pos, inn, u0, v0, w0))
    c = Vector(pt(ax, pos, inn, u1, v1, w1))
    g.box(tuple(abs(k) for k in (c - a)), tuple((a + c) / 2), m, b=b, cut=cut, skip=skip)


def wquad(g, W, ps, m, w):
    ax, pos, inn = W
    face(g, [pt(ax, pos, inn, u, v, w) for u, v in ps], m, inn)


def yaw(inn):
    return 0 if inn[1] < -0.5 else math.pi if inn[1] > 0.5 else math.pi / 2 if inn[0] > 0.5 else -math.pi / 2


def right(W):  # +1 if u grows to the right for somebody who looks at the wall
    ax, pos, inn = W
    e = Vector((0, 0, 1)).cross(Vector(inn))
    return 1 if (e.x if ax == "x" else -e.y) > 0 else -1


def wtext(g, W, s, size, u, v, m="trim_dark", w=0.003, bold=0.018, res=1, align="CENTER"):
    g.text(s, size, pt(*W, u, v, w), m, rot=(math.pi / 2, 0, yaw(W[2])), depth=0, bold=bold, res=res, align=align)


def wsheet(g, W, u, v, w, h, lift=0.026, a=0.0, seed=1, old=0.6, curl=None):
    e = Vector((0, 0, 1)).cross(Vector(W[2]))
    c, s = math.cos(a), math.sin(a)
    return Sheet(g, pt(*W, u, v, lift), e * c + Vector((0, 0, s)), Vector((0, 0, c)) - e * s, w, h, curl, seed, old)


def arrow(g, W, u, v, s, d, m, w=0.003):  # d: +1 to the right of the reader
    k = right(W) * d
    wquad(
        g,
        W,
        [
            (u - k * s * 0.5, v - s * 0.09),
            (u + k * s * 0.15, v - s * 0.09),
            (u + k * s * 0.15, v + s * 0.09),
            (u - k * s * 0.5, v + s * 0.09),
        ],
        m,
        w,
    )
    wquad(g, W, [(u + k * s * 0.15, v - s * 0.28), (u + k * s * 0.55, v), (u + k * s * 0.15, v + s * 0.28)], m, w)


class Shell:
    """look: per room kind dict(low, hl, up, floor, ceil, skirt, dado, dirt)."""

    def __init__(s, group, looks, seed=11, ao=1.0):
        new(ao, dust=0, low=0)
        random.seed(seed)
        [mat(*k) for k in MATS]
        s.P = json.load(open(os.path.join(HERE, "..", group, "plan.json")))
        s.T = s.P["wall"]
        s.R = {r["id"]: r for r in s.P["rooms"]}
        s.L = looks
        s.q = random.Random(seed)
        s.O = {r["id"]: G() for r in s.P["rooms"]}
        s.group = group
        s.WHOLE = []
        s.cols = []
        s.n = 0
        s.origin = {}
        s.WALLS = []
        for r in s.P["rooms"]:
            s.WALLS += [
                (r, "n", "x", r["z0"], r["x0"], r["x1"], (0, -1, 0)),
                (r, "s", "x", r["z1"], r["x0"], r["x1"], (0, 1, 0)),
                (r, "w", "z", r["x0"], r["z0"], r["z1"], (1, 0, 0)),
                (r, "e", "z", r["x1"], r["z0"], r["z1"], (-1, 0, 0)),
            ]
        aged(s.wear)

    def W(s, rid, side):
        r = s.R[rid]
        return {
            "n": ("x", r["z0"], (0, -1, 0)),
            "s": ("x", r["z1"], (0, 1, 0)),
            "w": ("z", r["x0"], (1, 0, 0)),
            "e": ("z", r["x1"], (-1, 0, 0)),
        }[side]

    def span(s, rid, side):
        r = s.R[rid]
        return (r["x0"], r["x1"]) if side in "ns" else (r["z0"], r["z1"])

    def at(s, x, z):
        for r in s.P["rooms"]:
            if r["x0"] - 0.02 <= x <= r["x1"] + 0.02 and r["z0"] - 0.02 <= z <= r["z1"] + 0.02:
                return r

    def look(s, r):
        return s.L.get(r["id"]) or s.L[r["look"]]

    def wear(s, p, n, _s, c):
        """Eleven years without a cleaner: dirt in the corners and along the walls, a trodden way, brown water in the ceiling."""
        x, z = p.x, -p.y
        r = s.at(x, z)
        if not r or p.z < -0.05:
            return None
        k0 = s.look(r).get("dirt", 1.0)
        if not k0:
            return None
        v = 0.5 + 0.5 * nz(x * 1.3, z * 1.3, p.z * 1.3)
        if n.z > 0.8 and p.z < 0.02:
            d = sorted((x - r["x0"], r["x1"] - x, z - r["z0"], r["z1"] - z))
            inn_ = [
                o
                for o in s.P["rooms"]
                if o is not r and o["x0"] - 0.05 <= x <= o["x1"] + 0.05 and o["z0"] - 0.05 <= z <= o["z1"] + 0.05
            ]
            if inn_:
                d = [1.0, 1.0]
            pa = s.look(r).get("path")
            if pa:
                t = max(0, min(1, (d[0] - 0.45) / 0.75))
                c = lerp(c, pa, t * t * (3 - 2 * t) * max(0, min(0.62, 0.30 + 0.75 * nz(x * 0.8, z * 0.8, 5.0))))
            k = (
                0.60 * math.exp(-max(0, d[0]) / 0.20) * (0.55 + 0.8 * v)
                + 0.25 * math.exp(-max(0, d[1]) / 0.35) * math.exp(-max(0, d[0]) / 0.35)
                + 0.55 * max(0, nz(x * 0.6, z * 0.6, 2.0) - 0.02)
            )
            return lerp(c, [min(a_, b_) for a_, b_ in zip(c, (0.075, 0.062, 0.045))], max(0, min(0.85, k * k0)))
        if n.z < -0.8 and p.z > r["h"] - 0.05:
            return lerp(
                c, (c[0] * 0.52, c[1] * 0.36, c[2] * 0.18), max(0, min(0.8, (nz(x * 0.42, z * 0.42, 7.0) - 0.10) * 2.2 * k0))
            )
        if abs(n.z) < 0.3:
            k = 0
            if p.z < 0.46:
                k = 0.62 * (1 - p.z / 0.46) * (0.45 + 0.9 * v)
            elif p.z > r["h"] - 0.40:
                k = 0.42 * (1 - (r["h"] - p.z) / 0.40) * (0.3 + v)
            k += 0.35 * max(0, nz(x * 0.7, z * 0.7, p.z * 0.5 + 4.0) - 0.12)
            return lerp(c, [min(a_, b_) for a_, b_ in zip(c, (0.085, 0.066, 0.042))], max(0, min(0.8, k * k0)))

    def holes(s, r, side, ax, pos, a, b):
        H = []
        for d in s.P["doors"]:
            if d["axis"] == ax and abs(d["z" if ax == "x" else "x"] - pos) < s.T * 0.75:
                c = d["x" if ax == "x" else "z"]
                H.append((c - d["w"] / 2, c + d["w"] / 2, 0, d["h"], "door", d))
        for d in s.P["windows"]:
            if d["axis"] == ax and abs(d["z" if ax == "x" else "x"] - pos) < s.T * 0.75:
                c = d["x" if ax == "x" else "z"]
                H.append((c - d["w"] / 2, c + d["w"] / 2, d["y0"], d["y1"], "window", d))
        H = [h for h in H if h[0] > a - 0.05 and h[1] < b + 0.05]
        for o in s.P["rooms"]:
            if o is r:
                continue
            e = {"n": o["z1"], "s": o["z0"], "w": o["x1"], "e": o["x0"]}[side]
            u0, u1 = (o["x0"], o["x1"]) if ax == "x" else (o["z0"], o["z1"])
            lo, hi = max(a, u0), min(b, u1)
            if abs(e - pos) < 0.05 and hi - lo > 0.1:
                H.append((lo, hi, 0, min(r["h"], o["h"]), "open", None))
        return H

    def free(s, rid, side, v0, v1, m=0.12, least=0.3):  # stretches of a wall without door, window or opening between the heights
        r, sd, ax, pos, a, b, inn = next(w for w in s.WALLS if w[0]["id"] == rid and w[1] == side)
        c = a + 0.02
        out = []
        for q in sorted(h for h in s.holes(r, sd, ax, pos, a, b) if h[2] < v1 and h[3] > v0):
            out.append((c, q[0] - m))
            c = q[1] + m
        out.append((c, b - 0.02))
        return [(p, q) for p, q in out if q - p > least]

    def places(s, r, vmin, vmax, wd):
        q = s.q
        ws = [w for w in s.WALLS if w[0] is r]
        for _ in range(40):
            rr, side, ax, pos, a, b, inn = (
                q.choice(ws) if q.random() < 0.35 else max(ws, key=lambda w: (w[5] - w[4]) * q.random())
            )
            if b - a < wd + 0.5:
                continue
            u = q.uniform(a + 0.2, b - 0.2 - wd)
            v = q.uniform(vmin, vmax)
            if all(u + wd < h[0] - 0.12 or u > h[1] + 0.12 for h in s.holes(r, side, ax, pos, a, b)):
                return (ax, pos, inn), u, v

    def col(s, name, size, at, rz=0):
        s.n += 1
        s.cols.append((f"col_{name}_{s.n}", size, at, rz))

    # ------------------------------------------------ the bare room
    def cell(s, g, r, x0, x1, z0, z1, m):  # floor piece; beside a wall it is cut once more, so that the dirt line stays narrow
        xs = [x0] + [e for e in (r["x0"] + 0.20, r["x1"] - 0.20) if x0 + 0.05 < e < x1 - 0.05] + [x1]
        zs = [z0] + [e for e in (r["z0"] + 0.20, r["z1"] - 0.20) if z0 + 0.05 < e < z1 - 0.05] + [z1]
        for a, b in zip(xs, xs[1:]):
            for c, d in zip(zs, zs[1:]):
                face(g, [(a, y_(c), 0), (b, y_(c), 0), (b, y_(d), 0), (a, y_(d), 0)], m, (0, 0, 1))

    def floor(s, r):
        g = s.O[r["id"]]
        kind, m, S = s.look(r)["floor"]
        x0, x1, z0, z1 = r["x0"], r["x1"], r["z0"], r["z1"]
        q = s.q
        pick = lambda: m[0] if (k := q.random()) < 0.62 else m[1 % len(m)] if k < 0.86 else m[2 % len(m)]
        if kind in ("plain", "check"):
            xs, zs = spans(x0, x1, S), spans(z0, z1, S)
            for i in range(len(xs) - 1):
                for j in range(len(zs) - 1):
                    s.cell(g, r, xs[i], xs[i + 1], zs[j], zs[j + 1], m[(i + j) % 2] if kind == "check" else pick())
        elif kind == "planks":  # boards along z
            n = round((x1 - x0) / S)
            w = (x1 - x0) / n
            g.quad((x0, y_(z1), -0.004), (x1, y_(z1), -0.004), (x1, y_(z0), -0.004), (x0, y_(z0), -0.004), "ink_dark")
            for i in range(n):
                z = z0 - q.uniform(0, 1.2)
                while z < z1 - 0.01:
                    L = q.uniform(1.3, 2.4)
                    a, b = max(z, z0), min(z + L, z1)
                    z += L
                    if b - a < 0.12:
                        continue
                    mm = pick()
                    X0, X1 = x0 + i * w + 0.0025, x0 + (i + 1) * w - 0.0025
                    zs = spans(a + 0.0015, b - 0.0015, 1.1, *[e for e in (z0 + 0.2, z1 - 0.2) if a + 0.05 < e < b - 0.05])
                    g.add(
                        [p for zz in zs for p in ((X0, y_(zz), 0), (X1, y_(zz), 0))],
                        [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(len(zs) - 1)],
                        mm,
                    )
        elif kind == "parquet":  # basket pattern: squares of three staves, turned every other one
            nx, nz_ = round((x1 - x0) / S), round((z1 - z0) / S)
            a, b = (x1 - x0) / nx, (z1 - z0) / nz_
            g.quad((x0, y_(z1), -0.004), (x1, y_(z1), -0.004), (x1, y_(z0), -0.004), (x0, y_(z0), -0.004), "ink_dark")
            for i in range(nx):
                for j in range(nz_):
                    for k in range(3):
                        if q.random() < 0.006:
                            continue  # a lost stave
                        X, Z = x0 + i * a, z0 + j * b
                        e = 0.0018
                        if (i + j) % 2:
                            p = (X + a * k / 3 + e, Z + e, X + a * (k + 1) / 3 - e, Z + b - e)
                        else:
                            p = (X + e, Z + b * k / 3 + e, X + a - e, Z + b * (k + 1) / 3 - e)
                        g.quad((p[0], y_(p[3]), 0), (p[2], y_(p[3]), 0), (p[2], y_(p[1]), 0), (p[0], y_(p[1]), 0), pick())

    def ceiling(s, r):
        g = s.O[r["id"]]
        kind = s.look(r)["ceil"]
        x0, x1, z0, z1, h = r["x0"], r["x1"], r["z0"], r["z1"], r["h"]
        rnd = s.q
        cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        up = (0, 0, -1)
        if kind in ("board", "board_clean"):
            xs, zs = spans(x0, x1, 0.6), spans(z0, z1, 0.6)
            gone = set()
            cl = kind == "board_clean"
            for i in range(len(xs) - 1):
                for j in range(len(zs) - 1):
                    k = rnd.random()
                    Q = [
                        (xs[i], y_(zs[j]), h),
                        (xs[i + 1], y_(zs[j]), h),
                        (xs[i + 1], y_(zs[j + 1]), h),
                        (xs[i], y_(zs[j + 1]), h),
                    ]
                    near = any(abs(xs[i] + 0.3 - a) < 1.0 and abs(zs[j] + 0.3 - b) < 1.0 for a, b in gone)
                    lost = not cl and (k < 0.028 or (near and k < 0.28))
                    if not lost:
                        face(
                            g,
                            Q,
                            (
                                "board_a"
                                if cl
                                else "board_wet" if (near and k < 0.6) or k > 0.97 else "board_a" if k < 0.7 else "board_b"
                            ),
                            up,
                        )
                        s.WHOLE.append((r["id"], xs[i], xs[i + 1], zs[j], zs[j + 1], h, near)) if not cl else None
                        continue
                    gone.add((xs[i] + 0.3, zs[j] + 0.3))
                    u = 0.42
                    mx, my = (Q[0][0] + Q[2][0]) / 2, (Q[0][1] + Q[2][1]) / 2
                    for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)):
                        m_ = (Vector(Q[a]) + Vector(Q[b])) / 2
                        face(g, [Q[a], Q[b], (*Q[b][:2], h + u), (*Q[a][:2], h + u)], "void", tuple(Vector((mx, my, h)) - m_))
                    face(g, [(a, b, h + u) for a, b, _ in Q], "void", up)
                    g.pipe([(Q[0][0], my, h + 0.2), (Q[1][0], my, h + 0.2)], 0.05, "zinc_duct", 6, cap=False)
                    if rnd.random() < 0.4:
                        a = rnd.random() * 6.28
                        fx, fy = mx + rnd.uniform(-0.3, 0.3), my + rnd.uniform(-0.3, 0.3)
                        if x0 + 0.6 < fx < x1 - 0.6 and z0 + 0.6 < -fy < z1 - 0.6:
                            g.box((0.56, 0.42, 0.018), (fx, fy, 0.03), "board_b", rot=(rnd.uniform(-0.05, 0.05), 0.04, a))
                    if rnd.random() < 0.6:
                        L = rnd.uniform(0.25, 0.7)
                        g.pipe(
                            [(mx, my, h + 0.35), (mx + 0.05, my + 0.03, h - 0.1), (mx + 0.02, my - 0.04, h - L)],
                            0.008,
                            "rubber",
                            4,
                        )
                        g.pipe(
                            [(mx - 0.1, my, h + 0.35), (mx - 0.12, my + 0.05, h - 0.05), (mx - 0.05, my + 0.02, h - L * 0.6)],
                            0.006,
                            "paint_grey",
                            4,
                        )
            for v in xs:
                g.box(
                    (0.024, z1 - z0, 0.006),
                    (v, y_(cz), h - 0.002),
                    "cream_b" if "cream_b" in bpy.data.materials else "cream",
                    cut=2.4,
                    skip="-x+x-y+y+z",
                )
            for v in zs:
                g.box((x1 - x0, 0.024, 0.006), (cx, y_(v), h - 0.002), "cream", cut=2.4, skip="-x+x-y+y+z")
            return
        m = s.look(r).get("cm", ("conc_white_a", "conc_white_b"))
        xs, zs = spans(x0, x1, 1.2), spans(z0, z1, 1.2)
        for i in range(len(xs) - 1):
            for j in range(len(zs) - 1):
                face(
                    g,
                    [(xs[i], y_(zs[j]), h), (xs[i + 1], y_(zs[j]), h), (xs[i + 1], y_(zs[j + 1]), h), (xs[i], y_(zs[j + 1]), h)],
                    m[rnd.randrange(len(m))],
                    up,
                )
        if kind == "plaster":  # plaster that came down: laths show, the pieces lie below
            for _ in range(max(1, int((x1 - x0) * (z1 - z0) / 26))):
                if min(x1 - x0, z1 - z0) < 1.7:
                    break
                x, z = rnd.uniform(x0 + 0.7, x1 - 0.7), rnd.uniform(z0 + 0.7, z1 - 0.7)
                s.fallen(g, (x, y_(z), h), (0, 0, -1), rnd.uniform(0.35, 0.75), int(rnd.random() * 999))
                for _ in range(6):
                    a = rnd.random() * 6.28
                    d = 0.75 * rnd.random() ** 0.6
                    X, Z = x + d * math.cos(a), z + d * math.sin(a)
                    s.crumb(g, X, Z, rnd.uniform(0.03, 0.10), r)

    def crumb(s, g, X, Z, e, r=None, m="conc_white_a"):
        if r and not (r["x0"] + 0.1 < X < r["x1"] - 0.1 and r["z0"] + 0.1 < Z < r["z1"] - 0.1):
            return
        q = s.q
        k = 4
        a0 = q.random() * 6.28
        P = [
            (
                X + e * math.cos(a0 + 6.283 * i / k) * q.uniform(0.6, 1.2),
                y_(Z) + e * math.sin(a0 + 6.283 * i / k) * q.uniform(0.6, 1.2),
            )
            for i in range(k)
        ]
        t = 0.006 + 0.012 * q.random()
        g.add(
            [(*p, 0.0) for p in P] + [(*p, t) for p in P],
            [tuple(range(k, 2 * k))] + [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)],
            m,
        )

    def fallen(s, g, at, n, R, sd, edge="conc_white_b", lath=True):
        blot(g, at, n, R * 1.10, edge, 15, sd, 0.75, 0.0022)
        blot(g, at, n, R, "conc_lath", 15, sd, 0.75, 0.0040)
        if not lath:
            return
        ex, ey, nn = basis(n)
        q = random.Random(sd)
        at = Vector(at) + nn * 0.0058
        for k in range(-7, 8):
            d = k / 7.6 * R * 0.75
            L = R * 0.70 * math.sqrt(max(0, 1 - (d / (R * 0.75)) ** 2))
            if L < 0.06 or q.random() < 0.12:
                continue
            a, b = -L * q.uniform(0.8, 1), L * q.uniform(0.75, 1)
            w = 0.016
            g.add(
                [at + ex * a + ey * (d - w), at + ex * b + ey * (d - w), at + ex * b + ey * (d + w), at + ex * a + ey * (d + w)],
                [(0, 1, 2, 3)],
                "wood_lath",
            )

    def walls(s, r):
        g = s.O[r["id"]]
        lk = s.look(r)
        hl, h, low, ups = lk["hl"], r["h"], lk["low"], lk["up"]
        sk, da = lk.get("skirt"), lk.get("dado")
        step = lk.get("step", 0.9)
        for rr, side, ax, pos, a, b, inn in s.WALLS:
            if rr is not r:
                continue
            H = s.holes(r, side, ax, pos, a, b)
            us = spans(a, b, step, *[e for q in H for e in q[:2]])
            vs = spans(0, h, 0.8 if h < 5 else 1.2, *sorted({0, 0.44, h - 0.38, hl, h, *[e for q in H for e in q[2:4] if e < h]}))
            sh = [s.q.random() for _ in us]
            for i in range(len(us) - 1):
                for j in range(len(vs) - 1):
                    uc, vc = (us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2
                    if any(q[0] < uc < q[1] and q[2] < vc < q[3] for q in H):
                        continue
                    m = low if vc < hl else ups[(sh[i] < 0.35) % len(ups)]
                    m = m if isinstance(m, str) else m[i % len(m)]
                    wquad(
                        g, (ax, pos, inn), [(us[i], vs[j]), (us[i + 1], vs[j]), (us[i + 1], vs[j + 1]), (us[i], vs[j + 1])], m, 0
                    )
            if r["look"] == "lift":
                for u in (a + 0.02, b - 0.02):
                    slab(g, ax, pos, inn, u - 0.02, u + 0.02, 0, h, 0, 0.03, "steel_dark")
                if not H:
                    slab(g, ax, pos, inn, a + 0.1, b - 0.1, 0.92, 0.98, 0.03, 0.07, "steel", b=0.01)
                continue
            for q, (v0, v1, t, m) in ((0, (0, 0.12, 0.018, sk)), (1, (hl - 0.018, hl + 0.018, 0.012, da))):
                if not m:
                    continue
                c = a
                for o in sorted(o for o in H if o[2] < v1 and o[3] > v0) + [(b, b)]:
                    if o[0] - c > 0.05:
                        slab(g, ax, pos, inn, c, o[0], v0, v1, 0, t, m, cut=1.4)
                    c = o[1]

    def owner(s, d, sg=None):
        ax = d["axis"]
        e = s.T
        P_ = [(d["x"], d["z"] + k * e) if ax == "x" else (d["x"] + k * e, d["z"]) for k in (-1, 1)]
        rs = [s.at(*p) for p in P_]
        ids = [r["id"] for r in s.P["rooms"]]
        rs = sorted([r for r in rs if r], key=lambda r: (r["look"] in ("lift", "padded", "vest"), ids.index(r["id"])))
        return rs[0]["id"]

    def doorframe(s, d, m="paint_door", FR=0.075, g=None):
        ax, x, z, w, h = d["axis"], d["x"], d["z"], d["w"], d["h"]
        g = g or s.O[s.owner(d)]
        D = s.T + 0.07
        wood = m.startswith("wood")

        def B(sz, at, mm=m, **k):
            if ax == "x":
                g.box(sz, (x + at[0], y_(z) + at[1], at[2]), mm, **k)
            else:
                g.box((sz[1], sz[0], sz[2]), (x + at[1], y_(z) + at[0], at[2]), mm, **k)

        for k in (-1, 1):
            B((FR, D, h + FR), (k * (w / 2 + FR / 2 - 0.02), 0, (h + FR) / 2), b=0.008)
        B((w + 2 * FR - 0.04, D, FR), (0, 0, h + FR / 2), b=0.008)
        B((w, s.T + 0.02, 0.012), (0, 0, 0.004), "steel", cut=0.7, skip="-z")
        if wood:  # architrave on both sides
            for sd in (-1, 1):
                [B((0.05, 0.02, h + 0.12), (k * (w / 2 + FR + 0.004), sd * (D / 2 + 0.004), (h + 0.12) / 2)) for k in (-1, 1)]
                B((w + 2 * FR + 0.07, 0.026, 0.07), (0, sd * (D / 2 + 0.006), h + 0.125))
        for k in (-1, 1):
            B((0.012, s.T * 0.5, h), (k * (w / 2 - 0.026), 0, h / 2), "trim_dark")

    def window(s, d, m="paint_door", n=2, sill="steel", g=None):
        g = g or s.O[s.owner(d)]
        x, z, hw, a, b, ax = d["x"], d["z"], d["w"] / 2, d["y0"], d["y1"], d["axis"]
        q = random.Random(d["id"])
        D = s.T + 0.05

        def pw(u, v, w):
            return (x + u, y_(z) + w, v) if ax == "x" else (x + w, y_(z) + u, v)

        def B(su, sw, sv, u, v, mm=m, w=0, **k):
            g.box((su, sw, sv) if ax == "x" else (sw, su, sv), pw(u, v, w), mm, **k)

        for v in (a - 0.02, b + 0.02):
            B(2 * hw + 0.1, D, 0.05, 0, v, b=0.006, cut=0.8)
        for k in range(n + 1):
            e = k in (0, n)
            B(0.05, D if e else 0.06, b - a, -hw - 0.005 + (2 * hw + 0.01) * k / n, (a + b) / 2, b=0.006, cut=0.6)
        B(2 * hw + 0.14, D + 0.12, 0.022, 0, a + 0.01, sill, b=0.004, cut=0.8)
        for k in range(n):
            p0, p1 = -hw + 2 * hw * k / n + 0.03, -hw + 2 * hw * (k + 1) / n - 0.03
            broken = d["broken"] == 2 or (d["broken"] == 1 and k == 0)
            if not broken:
                B(p1 - p0, 0.006, b - a - 0.05, (p0 + p1) / 2, (a + b) / 2, "glass")
                continue
            E = []
            c = 9
            for i in range(c):
                E.append((p0 + (p1 - p0) * i / c, a + 0.025, 1.0))
            for i in range(6):
                E.append((p1, a + 0.025 + (b - a - 0.05) * i / 6, 1.0))
            for i in range(c):
                E.append((p1 - (p1 - p0) * i / c, b - 0.025, 0.8))
            for i in range(6):
                E.append((p0, b - 0.025 - (b - a - 0.05) * i / 6, 1.0))
            I = []
            cu, cv = (p0 + p1) / 2, (a + b) / 2
            for u, v, f in E:
                L = q.choice((0.02, 0.05, 0.10, 0.16, 0.26)) * f
                l = math.hypot(cu - u, cv - v)
                I.append((u + (cu - u) / l * L, v + (cv - v) / l * L))
            for i in range(len(E)):
                j = (i + 1) % len(E)
                V = [pw(*E[i][:2], 0), pw(*E[j][:2], 0), pw(*I[j], 0), pw(*I[i], 0)] + [
                    pw(*E[i][:2], 0.004),
                    pw(*E[j][:2], 0.004),
                    pw(*I[j], 0.004),
                    pw(*I[i], 0.004),
                ]
                g.add(V, [(0, 1, 2, 3), (7, 6, 5, 4)], "glass")
            for i in range(40):
                sg = q.choice((-1, -1, 1))
                u, w = q.uniform(p0 - 0.1, p1 + 0.1), sg * (0.14 + 0.7 * q.random() ** 1.6)
                e = 0.012 + 0.05 * q.random() ** 2
                a0 = q.random() * 6.28
                X, Y, _ = pw(u, 0, w)
                g.add(
                    [
                        (
                            X + e * math.cos(a0 + k_ * 2.1) * (1 + 0.6 * (k_ == 1)),
                            Y + e * math.sin(a0 + k_ * 2.1),
                            0.006 + 0.004 * (k_ == 0),
                        )
                        for k_ in range(3)
                    ],
                    [(0, 1, 2)],
                    "glass",
                )

    # ------------------------------------------------ what the years did
    def scuffs(s, rid, n, mats=("ink_shoe", "trim_dark", "trim_dark", "conc_a"), heights=(0.24, 0.81, 0.81, 0.90, 0.90, 0.55)):
        r = s.R[rid]
        q = s.q
        g = s.O[rid]
        for _ in range(n):
            w = s.places(r, 0, 1, 0.55)
            if w:
                W, u, _v = w
                v = q.choice(heights) + q.gauss(0, 0.018)
                L = q.uniform(0.06, 0.55)
                a = q.uniform(-0.02, 0.02)
                t = q.uniform(0.004, 0.011)
                wquad(
                    g,
                    W,
                    [(u, v), (u + L, v + a), (u + L * 0.92, v + a + t), (u + L * 0.05, v + t * 0.7)],
                    q.choice(mats),
                    0.0034 + 0.0004 * q.random(),
                )

    def runs(s, rid, n, m, top=None, lo=None):
        r = s.R[rid]
        q = s.q
        g = s.O[rid]
        hl = s.look(r)["hl"]
        T_ = top or r["h"]
        for _ in range(n):
            w = s.places(r, 0, 1, 0.3)
            if not w:
                continue
            W, u, _v = w
            L = q.uniform(0.35, max(0.5, T_ - (lo if lo is not None else hl)))
            b = q.uniform(0.02, 0.07)
            rows = [
                (u + b * math.sin(k * 1.7) * 0.25, b * (1 - 0.75 * k / 5) * q.uniform(0.7, 1.2), T_ - L * k / 5) for k in range(6)
            ]
            for (a0, b0, v0), (a1, b1, v1) in zip(rows, rows[1:]):
                wquad(g, W, [(a0 - b0, v0), (a0 + b0, v0), (a1 + b1, v1), (a1 - b1, v1)], m, 0.0030)

    def cracks(s, rid, n, lo=None, m="ink_seam", step=0.11, k_=7, t0=0.0032):
        r = s.R[rid]
        q = s.q
        g = s.O[rid]
        hl = s.look(r)["hl"] if lo is None else lo
        hi = r["h"]
        for _ in range(n):
            w = s.places(r, hl + 0.15, hi - 0.15, k_ * step)
            if not w:
                continue
            W, u, v = w
            a = q.choice((0.5, 2.6, 0.2, -0.6))
            pp = [(u, v)]
            for k in range(k_):
                a += q.uniform(-0.7, 0.7)
                pp.append((pp[-1][0] + step * math.cos(a), min(hi - 0.03, max(hl + 0.05, pp[-1][1] + step * math.sin(a)))))
            for k, ((a0, v0), (a1, v1)) in enumerate(zip(pp, pp[1:])):
                t = t0 * (1 - k / (k_ + 1))
                wquad(g, W, [(a0, v0 - t), (a1, v1 - t * 0.85), (a1, v1 + t * 0.85), (a0, v0 + t)], m, 0.0032)

    def holesinplaster(s, rid, n, lo=None, edge="conc_white_b", lath=False):
        r = s.R[rid]
        g = s.O[rid]
        hl = s.look(r)["hl"] if lo is None else lo
        for _ in range(n):
            w = s.places(r, hl + 0.35, max(hl + 0.4, r["h"] - 0.4), 0.6)
            if w:
                W, u, v = w
                R = s.q.uniform(0.14, 0.34)
                s.fallen(g, pt(*W, u + 0.3, v), W[2], R, int(s.q.random() * 999), edge, lath)
                for _ in range(3):
                    p = pt(*W, u + 0.3 + s.q.uniform(-0.3, 0.3), 0, s.q.uniform(0.06, 0.3))
                    s.crumb(g, p[0], -p[1], s.q.uniform(0.02, 0.07), r)

    def floorstains(s, rid, n, m, big=0.30, at=0.0024):
        r = s.R[rid]
        q = s.q
        for _ in range(n):
            x, z = q.uniform(r["x0"] + 0.35, r["x1"] - 0.35), q.uniform(r["z0"] + 0.35, r["z1"] - 0.35)
            blot(s.O[rid], (x, y_(z), 0), (0, 0, 1), q.uniform(0.07, big), m, 13, int(q.random() * 999), q.uniform(0.5, 1), at)

    def badtiles(
        s, rid, n, n2=0, other="tile_grey"
    ):  # tiles that fell off, on the 15 cm grid of the tile picture, and tiles from another box
        r = s.R[rid]
        g = s.O[rid]
        lk = s.look(r)
        low, hl = lk["low"], lk["hl"]
        q = s.q
        for _ in range(n):
            w = s.places(r, 0.15, hl - 0.5, 0.75)
            if not w:
                continue
            W, u, v = w
            i0, j0 = round(u / 0.15), max(1, round(v / 0.15))
            cells = {(0, 0)}
            while len(cells) < q.choice((2, 4, 5, 7)):
                a, b = q.choice(sorted(cells))
                cells.add(q.choice(((a + 1, b), (a, b + 1), (max(0, a - 1), b), (a, max(0, b - 1)))))
            for a, b in sorted(cells):
                U, V = (i0 + a) * 0.15, (j0 + b) * 0.15
                if V + 0.15 > hl - 0.02:
                    continue
                wquad(g, W, [(U, V), (U + 0.15, V), (U + 0.15, V + 0.15), (U, V + 0.15)], "conc_wet", 0.0030)
                wquad(
                    g,
                    W,
                    [(U + 0.006, V + 0.004), (U + 0.146, V + 0.006), (U + 0.144, V + 0.138), (U + 0.005, V + 0.141)],
                    ("conc_a", "conc_b")[(a + b) % 2],
                    0.0045,
                )
                if q.random() < 0.6:
                    c = pt(*W, U + q.uniform(-0.1, 0.25), 0, q.uniform(0.08, 0.42))
                    s.crumb(g, c[0], -c[1], q.uniform(0.03, 0.07), r, low)
        for _ in range(n2):
            w = s.places(r, 0.15, hl - 0.4, 0.3)
            if w:
                W, u, v = w
                U, V = round(u / 0.15) * 0.15, max(1, round(v / 0.15)) * 0.15
                wquad(g, W, [(U, V), (U + 0.15, V), (U + 0.15, V + 0.15), (U, V + 0.15)], other, 0.0026)

    def papers(s, rid, n, heads=("REPORT", "WARD LOG", "LIST", "NOTES")):
        r = s.R[rid]
        g = s.O[rid]
        q = s.q
        for i in range(n):
            x, z = q.uniform(r["x0"] + 0.3, r["x1"] - 0.3), q.uniform(r["z0"] + 0.3, r["z1"] - 0.3)
            a = q.random() * 6.28
            S_ = flat(g, x, y_(z), 0.0045 + 0.0006 * i, a, seed=i)
            S_.body(q.choice(("paper_white", "paper_old", "paper_old")), 1, 1)
            (
                S_.type(heads[i % len(heads)], -0.085, 0.115, 0.0115, "ink", mono=False, bold=0.17, wob=0)
                if i % 3 == 0
                else S_.rect(-0.085, 0.113, -0.02, 0.124, "ink")
            )
            for k in range(5):
                e = 0.080 - 0.038 * k
                S_.rect(-0.085, e, 0.085 - 0.05 * (k % 3 == 2), e + 0.006, "ink_soft")

    def wheels(s, rid, pts, gap=0.42):
        g = s.O[rid]
        q = s.q
        for sd in (-1, 1):
            P_ = []
            for i, (x, z) in enumerate(pts):
                a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
                d = math.hypot(b[0] - a[0], b[1] - a[1])
                nx, n_ = -(b[1] - a[1]) / d, (b[0] - a[0]) / d
                P_.append(((x + nx * gap / 2 * sd, z + n_ * gap / 2 * sd), (nx, n_)))
            for (p0, n0), (p1, n1) in zip(P_, P_[1:]):
                if q.random() < 0.22:
                    continue
                t = q.uniform(0.004, 0.009)
                face(
                    g,
                    [
                        (p0[0] - n0[0] * t, y_(p0[1] - n0[1] * t), 0.0034),
                        (p0[0] + n0[0] * t, y_(p0[1] + n0[1] * t), 0.0034),
                        (p1[0] + n1[0] * t, y_(p1[1] + n1[1] * t), 0.0034),
                        (p1[0] - n1[0] * t, y_(p1[1] - n1[1] * t), 0.0034),
                    ],
                    "trim_dark",
                    (0, 0, 1),
                )

    def rings(s):  # old water in the boards that still hang
        q = s.q
        for rid, a, b, c, d, h, near in s.WHOLE:
            if q.random() > (0.34 if near else 0.05):
                continue
            e = min(q.uniform(0.12, 0.24), (b - a) / 2.4, (d - c) / 2.4)
            x = q.uniform(a + e + 0.03, b - e - 0.03) if b - a > 2 * e + 0.07 else (a + b) / 2
            z = q.uniform(c + e + 0.03, d - e - 0.03) if d - c > 2 * e + 0.07 else (c + d) / 2
            sd = int(q.random() * 999)
            for k, (f, m) in enumerate(((1.0, "board_ring"), (0.90, "board_old"), (0.58, "board_ring"), (0.50, "board_old"))):
                blot(s.O[rid], (x, y_(z), h), (0, 0, -1), e * f / 1.15, m, 8, sd, 0.85, 0.0030 + 0.0012 * k)

    # ------------------------------------------------ fixed things
    def pipe_run(s, rid, ax, pos, inn, u0, u1, v, r, m, off=0.12, hang=None, n=6, step=3.6):
        """Pipe along a wall at height v, `off` from the wall, with clamps to the wall or up to the ceiling."""
        g = s.O[rid]
        k = max(2, int(abs(u1 - u0) / step))
        g.pipe([pt(ax, pos, inn, u0 + (u1 - u0) * i / k, v, off) for i in range(k + 1)], r, m, n)
        d = "X" if ax == "x" else "Y"
        for i in range(k):
            u = u0 + (u1 - u0) * (i + 0.5) / k
            g.lathe([(r + 0.012, -0.03), (r + 0.012, 0.03)], pt(ax, pos, inn, u, v, off), "steel_dark", n, d, cap=(1, 1))
            if hang:
                p = pt(ax, pos, inn, u, (v + hang) / 2, off)
                g.box((0.02, 0.02, hang - v), p, "steel_dark")
            else:
                slab(g, ax, pos, inn, u - 0.012, u + 0.012, v - 0.012, v + 0.012, 0, off, "steel_dark")

    def conduit(s, rid, W, u, h0, h1, sw=True):
        g = s.O[rid]
        g.pipe([pt(*W, u, h0, 0.02), pt(*W, u, h1, 0.02)], 0.013, "steel", 5)
        slab(g, *W, u - 0.06, u + 0.06, h0 - 0.18, h0, 0.0, 0.055, "paint_grey", b=0.006)
        if sw:
            slab(g, *W, u - 0.018, u + 0.018, h0 - 0.12, h0 - 0.06, 0.055, 0.075, "plastic_black")

    def radiator(s, rid, W, u, n=12, h=0.62):
        g = s.O[rid]
        p = 0.074
        L = n * p
        for i in range(n):
            U = u - L / 2 + (i + 0.5) * p
            g.pipe(
                [pt(*W, U, 0.13, 0.05), pt(*W, U, 0.10 + h, 0.05), pt(*W, U, 0.10 + h, 0.15), pt(*W, U, 0.13, 0.15)],
                0.026,
                "paint_rad",
                4,
                closed=True,
                smooth=False,
            )
        for v, w in ((0.15, 0.10), (0.08 + h, 0.10)):
            g.pipe([pt(*W, u - L / 2 - 0.02, v, w), pt(*W, u + L / 2 + 0.02, v, w)], 0.020, "paint_rad", 6)
        for k in (-1, 1):
            g.pipe(
                [
                    pt(*W, u + k * (L / 2 + 0.02), 0.15, 0.10),
                    pt(*W, u + k * (L / 2 + 0.09), 0.15, 0.10),
                    pt(*W, u + k * (L / 2 + 0.09), 0.0, 0.10),
                ],
                0.013,
                "paint_rad",
                6,
            )
            slab(g, *W, u + k * L * 0.3 - 0.02, u + k * L * 0.3 + 0.02, 0.0, 0.11, 0.03, 0.17, "iron_dark")
        g.lathe(
            [(0.0, 0.0), (0.026, 0.0), (0.026, 0.03), (0.018, 0.045)][::-1],
            pt(*W, u + L / 2 + 0.09, 0.19, 0.10),
            "bakelite_plastic",
            8,
        )
        a = pt(*W, u - L / 2, 0, 0.0)
        b = pt(*W, u + L / 2, 0.74, 0.18)
        s.col("radiator", tuple(abs(x - y) for x, y in zip(a, b)), tuple((x + y) / 2 for x, y in zip(a, b)))
        q = s.q
        [
            drip(g, pt(*W, u + q.uniform(-L / 2, L / 2), 0.13, 0.176), W[2], 0.0 + q.uniform(0.02, 0.05), 0.012, "rust_spot", i)
            for i in range(3)
        ]

    def lift_buttons(s, rid, W, u, words=("STOP", "DOWN", "UP", "BELL")):
        g = s.O[rid]
        slab(g, *W, u - 0.09, u + 0.09, 1.0, 1.42, 0, 0.015, "steel", b=0.004)
        S_ = wsheet(g, W, u, 1.21, 0.18, 0.42, 0.0156)
        S_.l = 0.0006
        k_ = right(W)
        for k in range(4):
            p = pt(*W, u + k_ * 0.045, 1.10 + 0.09 * k, 0.0155)
            c = Vector(W[2])
            g.pipe([Vector(p), Vector(p) + c * 0.012], 0.018, "cream", 8)
        [S_.type(t, -0.080, -0.115 + 0.09 * k, 0.0125, "ink", mono=False, bold=0.17, wob=0) for k, t in enumerate(words)]
        S_.type("6 PEOPLE", 0, -0.185, 0.0115, "ink_red", mono=False, align="C", bold=0.16, wob=0)
        [screw(g, pt(*W, u + a * 0.078, 1.21 + b * 0.195, 0.015), W[2], 0.005, "steel") for a in (-1, 1) for b in (-1, 1)]

    def board(s, rid, W, u, NOTES, sd, w=1.3, m="wood_dark"):
        g = s.O[rid]
        q = random.Random(sd)
        slab(g, *W, u - w / 2, u + w / 2, 1.35, 2.1, 0, 0.02, m, b=0.004)
        slab(g, *W, u - w / 2 + 0.03, u + w / 2 - 0.03, 1.38, 2.07, 0.02, 0.024, "cork_carton")
        k_ = right(W)
        for i, (du, dv, w_, h_, m_, a, T_) in enumerate(NOTES):
            S_ = wsheet(
                g,
                W,
                u + k_ * du * w / 1.3,
                1.725 + dv,
                w_,
                h_,
                0.0255 + 0.0014 * i,
                a,
                sd * 10 + i,
                0.6,
                corner(w_, h_, q.choice((-1, 1)), -1, w_ * 0.35, 0.014),
            )
            S_.body(m_, 3, 3)
            v = h_ / 2 - 0.012
            for t, k, sz in T_:
                v -= sz * (1.0 if k == "h" else 1.25)
                f = min(sz, w_ * 0.88 / (max(len(l) for l in t.split("\n")) * (0.62 if k == "h" else 0.84 if k == "t" else 0.74)))
                if k == "h":
                    S_.type(t, 0, v, f, "ink", mono=False, align="C", bold=0.19, wob=0)
                elif k == "t":
                    S_.type(t, -w_ * 0.44, v, f, "ink")
                    v -= 1.75 * f * t.count("\n")
                else:
                    S_.hand(t, -w_ * 0.44, v, f, "ink_red" if k == "r" else "ink_blue")
                    v -= 1.6 * f * t.count("\n")
                v -= sz * 0.55
            blot(
                g,
                S_.P(0, h_ / 2 - 0.010, 0.003),
                W[2],
                0.006,
                ("card_red", "card_blue", "card_grey", "card_green")[(i + sd) % 4],
                8,
                i,
                1.0,
                0.001,
            )

    def extinguisher(s, rid, W, u):
        g = s.O[rid]
        x, y, _ = pt(*W, u, 0, 0.10)
        g.lathe(
            [(0.0, 0.0), (0.075, 0.01), (0.078, 0.05), (0.078, 0.46), (0.06, 0.52), (0.025, 0.55), (0.025, 0.60)],
            (x, y, 0.95),
            "red_worn_paint",
            12,
        )
        slab(g, *W, u - 0.05, u + 0.05, 1.55, 1.61, 0.07, 0.13, "plastic_black")
        g.pipe([pt(*W, u + 0.04, 1.56, 0.12), pt(*W, u + 0.11, 1.45, 0.16), pt(*W, u + 0.10, 1.1, 0.15)], 0.011, "rubber", 5)
        slab(g, *W, u - 0.06, u + 0.06, 1.1, 1.4, 0, 0.02, "steel_dark")

    def bare(s, skip=()):
        for r in s.P["rooms"]:
            if r["id"] in skip:
                continue
            s.floor(r) if s.look(r)["floor"] else None
            s.ceiling(r)
            s.walls(r)

    def finish(s, name, shots, budget=100000, res=62, extra=()):
        tot = 0
        for k, g in s.O.items():
            if g.d:
                n = g.tris()
                tot += n
                print(
                    "MODEL part",
                    k,
                    n,
                    (
                        ""
                        if n < 4000
                        else " ".join(
                            f"{a[0]}:{c}"
                            for c, a in sorted(((sum(len(f) - 2 for f in v[1]), m_) for m_, v in g.d.items()), reverse=True)[:9]
                        )
                    ),
                )
                g.obj("room_" + k, s.origin.get(k))
        for n, sz, at, rz in s.cols:
            col(n, sz, at, rz)

        def lights():
            bpy.context.scene.render.resolution_percentage = res
            for r in s.P["rooms"]:
                w, d = r["x1"] - r["x0"], r["z1"] - r["z0"]
                k = max(1, round(max(w, d) / 7))
                for i in range(k):
                    l = bpy.data.lights.new("pv", "POINT")
                    l.energy = min(420, 14 + w * d / k * (2.2 if r["h"] < 5 else 4))
                    l.color = (0.95, 0.97, 1)
                    l.shadow_soft_size = 0.12
                    o = link(bpy.data.objects.new("pv", l))
                    f = (i + 0.5) / k
                    o.location = (r["x0"] + w * (f if w > d else 0.5), y_(r["z0"] + d * (f if d >= w else 0.5)), r["h"] * 0.86)

        _lab._pose.append(lights)
        only = [k for k in os.environ.get("SHOTS", "").split(",") if k]
        sh = [shot(n_, a, b, l[0] if l else 20) for n_, a, b, *l in shots if not only or n_ in only]
        if os.environ.get("COUNT"):
            sys.exit()
        finish(name, budget=budget, samples=20, ground=False, views=(), shots=sh)
        print(
            "MODEL size",
            name,
            os.path.getsize(f"{ROOT}/public/models/{name}.glb") // 1024,
            "KB",
            tot,
            "triangles",
            len(s.cols),
            "col boxes",
        )
