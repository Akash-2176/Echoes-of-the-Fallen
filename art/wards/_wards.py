"""Small parts shared by the things of the Wards, the Core papers and the Echo. Not a model.
Everything of the Labs kit (art/labs/_lab.py) is available too."""

import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "labs"))
from _lab import *
import _lab

for _c in [
    ("ward_paint", "7C9A8C", "gloss"),
    ("ward_dark_paint", "4E6A5E", "gloss"),
    ("cell_paint", "737F78", "gloss"),
    ("cell_dark_paint", "4C5552", "gloss"),
    ("white_paint", "D9D6CB", "gloss"),
    ("cream_paint", "CEC3A4", "gloss"),
    ("laminate_brown_wood", "6B4B34", "gloss"),
    ("oak_wood", "7E5C3A", "matte"),
    ("oak_dark_wood", "55392A", "matte"),
    ("walnut_wood", "4A3022", "gloss"),
    ("mahogany_wood", "56291E", "gloss"),
    ("pine_wood", "A5835B", "matte"),
    ("beech_wood", "B08C62", "gloss"),
    ("leather_wine", "4A1D1F", "gloss"),
    ("leather_wine_dark", "2E1214", "gloss"),
    ("leather_brown", "5A3A26", "gloss"),
    ("leather_black", "232325", "gloss"),
    ("leather_green", "34483C", "gloss"),
    ("canvas_fabric", "B3A583", "matte"),
    ("canvas_dark_fabric", "877A5C", "matte"),
    ("linen_white_fabric", "D6D3C8", "matte"),
    ("blanket_wool", "6E6A5C", "matte"),
    ("blanket_grey_wool", "7F8482", "matte"),
    ("stripe_blue_fabric", "6F8299", "matte"),
    ("cloth_white_fabric", "DAD6C9", "matte"),
    ("cloth_red_fabric", "7A3029", "matte"),
    ("quilt_a_fabric", "B7796E", "matte"),
    ("quilt_b_fabric", "8FA3A0", "matte"),
    ("quilt_c_fabric", "CDBB8C", "matte"),
    ("quilt_d_fabric", "D5CDBC", "matte"),
    ("quilt_e_fabric", "75805E", "matte"),
    ("tin_steel", "8D9292", "metal"),
    ("iron_steel", "4A4D4F", "metal"),
    ("pewter_steel", "8B8D88", "metal"),
    ("silver_steel", "B9BBB6", "metal"),
    ("gold_brass", "C09A50", "metal"),
    ("candle_ink", "E3D9BC", "gloss"),
    ("wick_ink", "1A1614", "matte"),
    ("flame_glow", "FFC070", "glow"),
    ("flame_core_glow", "FFF0C8", "glow"),
    ("china_dial", "DDD8C9", "gloss"),
    ("china_blue_ink", "4C6888", "gloss"),
    ("china_gold_ink", "A88A4C", "gloss"),
    ("bakelite_ink", "201A16", "gloss"),
    ("tub_enamel", "D2D0C4", "gloss"),
    ("screen_grey_glow", "8FA6B4", "glow"),
    ("evening_glow", "FFB26A", "glow"),
    ("white_glow", "EAF2FF", "glow"),
    ("pump_plastic", "B9B5A3", "gloss"),
    ("mop_wool", "B9B09B", "matte"),
    ("brick_a", "70443A", "matte"),
    ("brick_b", "7B4E40", "matte"),
    ("brick_c", "5F3A34", "matte"),
    ("mortar_grey", "8A857B", "matte"),
    ("plaster_concrete", "B7B2A4", "matte"),
    ("folder_card", "8E6E44", "matte"),
    ("folder_in_card", "A88A5E", "matte"),
    ("tag_green_ink", "4D7A54", "gloss"),
    ("tag_yellow_ink", "C29B38", "gloss"),
    ("tag_red_ink", "9A3328", "gloss"),
    ("tag_black_ink", "141416", "gloss"),
    ("slate_ink", "26302C", "matte"),
    ("chalk_ink", "C9CCC2", "matte"),
    ("hat_yellow_ink", "C08F2C", "gloss"),
    ("hat_white_ink", "C9C6BA", "gloss"),
    ("hat_red_ink", "8E342A", "gloss"),
    ("coat_oil_fabric", "3F4A3E", "matte"),
    ("coat_blue_fabric", "3A4A5E", "matte"),
    ("coat_brown_fabric", "5A4634", "matte"),
    ("pipe_red_ink", "A5352A", "matte"),
    ("pipe_blue_ink", "33588A", "matte"),
    ("pipe_yellow_ink", "C79A2C", "matte"),
    ("lamp_dead_glass", "55201A", "gloss"),
    ("photo_paper", "FFFFFF", "gloss"),
    ("smoke_ink", "2A241E", "matte"),
    ("cane_wood", "B59568", "matte"),
    ("walltone_ink", "2F3936", "gloss"),
    ("panel_dial", "A3ABA6", "gloss"),
    ("crust_paper", "A9743E", "matte"),
    ("crumb_paper", "D9C596", "matte"),
]:
    if _c[0] not in [k[0] for k in C]:
        C.append(_c)
V3 = Vector
_lab._F[","] = "232211"
_lab._F.update(
    {
        "W": "0812 1227 2732 3248",
        "w": "0612 1225 2532 3246",
        "V": "0822 2248",
        "v": "0622 2246",
        "Y": "0825 2548 2522",
        "K": "0208 4805 0542",
        "k": "0802 4604 0442",
        "M": "0208 0825 2548 4842",
        "N": "0208 0842 4248",
        "A": "0228 2842 1434",
    }
)  # sharp corners as single strokes: no folded print


def add_cols(L):
    [C.append(c) for c in L if c[0] not in [k[0] for k in C]]


def part(g, name, origin=(0, 0, 0), parent=None):
    """The geometry becomes its own node; with a parent it moves with it."""
    o = g.obj(name, origin)
    if parent:
        keep_parent(o, parent)
    return o


def fillet(pts, rad=0.05, k=4, closed=False):
    """Path with round corners, for bent tubes."""
    P = [V3(p) for p in pts]
    n = len(P)
    out = []
    for i, p in enumerate(P):
        if not closed and i in (0, n - 1):
            out.append(p)
            continue
        a, b = P[i - 1], P[(i + 1) % n]
        r = min(rad, (a - p).length * 0.49, (b - p).length * 0.49)
        a = p + (a - p).normalized() * r
        b = p + (b - p).normalized() * r
        for j in range(k + 1):
            t = j / k
            out.append(a * (1 - t) ** 2 + p * 2 * t * (1 - t) + b * t * t)
    return out


def band(g, pts, wd, t, m, smooth=False, cap=True):
    """Flat strap along pts; wd = vector across it, t = thickness (to the upper side, wd x direction)."""
    P = [V3(p) for p in pts]
    wd = V3(wd)
    rows = []
    n = len(P)
    for i, p in enumerate(P):
        d = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized()
        u = wd.cross(d).normalized() * t
        rows.append([p - wd / 2, p + wd / 2, p + wd / 2 - u, p - wd / 2 - u])
    g.strip(rows, m, smooth, True)
    if cap:
        g.add(rows[0], [(3, 2, 1, 0)], m)
        g.add(rows[-1], [(0, 1, 2, 3)], m)


def buckle(g, at, ex, ey, w, l, m="steel_worn", r=0.0028):
    at, ex, ey = V3(at), V3(ex).normalized(), V3(ey).normalized()
    g.pipe([at + ex * a * l / 2 + ey * b * w / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], r, m, 5, closed=True)
    g.pipe([at - ey * w / 2, at + ey * w / 2], r * 0.8, m, 5)
    n = ex.cross(ey)
    g.pipe([at + n * r, at + ex * l * 0.55 + n * r * 1.6], r * 0.7, m, 5)


def castor(g, x, y, h=0.10, r=0.045, a=0.0, m="steel_worn", tyre="rubber", w=0.022):
    """Swivel castor under a leg that ends at height h; the wheel stands on z=0, turned by a."""
    k = G()
    k.lathe(
        [(r - 0.004, -w / 2), (r, -w / 2 + 0.004), (r, w / 2 - 0.004), (r - 0.004, w / 2)],
        (0, 0.018, r),
        tyre,
        14,
        "X",
        cap=(1, 1),
    )
    k.lathe([(r * 0.55, -w / 2 - 0.0015), (r * 0.55, w / 2 + 0.0015)], (0, 0.018, r), m, 9, "X", cap=(1, 1))
    for s in (-1, 1):
        k.add(
            [(s * (w / 2 + 0.005), q, z) for q, z in ((0.004, r), (0.032, r), (0.018 + 0.014, h - 0.012), (-0.014, h - 0.012))],
            [(0, 1, 2, 3)] if s > 0 else [(3, 2, 1, 0)],
            m,
        )
        k.lathe([(0.006, -0.0015), (0.006, 0.0015)], (s * (w / 2 + 0.006), 0.018, r), "steel", 6, "X", cap=(1, 1))
    k.box((w + 0.014, 0.046, 0.005), (0, 0.009, h - 0.012), m)
    k.lathe([(0.011, h - 0.010), (0.011, h + 0.004)], (0, 0, 0), m, 8, cap=(0, 1))
    M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(a, 4, "Z")
    put(g, k, M)


def put(g, k, M):
    """Copy the geometry of k into g, moved by the matrix M. Print keeps its colours."""
    for (m, sm), (V, F) in k.d.items():
        W = []
        for v in V:
            p = M @ V3(v)
            t = _lab._TINT.get(tuple(v))
            W.append(p)
            if t is not None:
                _lab._TINT[tuple(p)] = t
        g.add(W, F, m, sm)


def turned(at=(0, 0, 0), a=0.0, b=0.0, c=0.0):
    return Matrix.Translation(at) @ Euler((b, c, a)).to_matrix().to_4x4()


def show_only(*hide):
    """Previews only: these nodes are not drawn (the game shows one of several)."""
    preview_pose(lambda: [setattr(bpy.data.objects[n], "hide_render", True) for n in hide])


def pile(
    g,
    x,
    y,
    n,
    w=0.21,
    h=0.297,
    a=0.0,
    seed=1,
    t=0.004,
    z=0.0,
    m=("paper_white", "paper_old", "paper_white", "paper_blue"),
    jit=0.09,
):
    q = random.Random(seed)
    for i in range(n):
        d = t * q.uniform(0.5, 1.3)
        g.box(
            (w, h, d - 0.0003),
            (x + q.uniform(-0.006, 0.006), y + q.uniform(-0.006, 0.006), z + d / 2),
            m[i % len(m)],
            rot=(0, 0, a + q.uniform(-jit, jit)),
            skip="-z",
        )
        z += d
    return z


def clip(s, u, v, m="steel_worn", sc=1.0):
    P = [
        (-0.0035, -0.018),
        (-0.0035, 0.006),
        (-0.0018, 0.0085),
        (0.0018, 0.0085),
        (0.0035, 0.006),
        (0.0035, -0.020),
        (0.0018, -0.0225),
        (-0.0012, -0.0225),
        (-0.0024, -0.020),
        (-0.0024, 0.001),
        (-0.001, 0.003),
        (0.001, 0.003),
        (0.0024, 0.001),
        (0.0024, -0.014),
    ]
    s.g.pipe([s.P(u + a * sc, v + b * sc, 0.0016 + s.l) for a, b in P], 0.0006 * sc, m, 4)


def pin(g, x, z, m, y=-0.012):
    g.lathe(
        [(0, -0.011), (0.0035, -0.010), (0.0038, -0.007), (0.0022, -0.005), (0.0045, -0.001), (0.0045, 0)], (x, y, z), m, 7, "Y"
    )


def stamp(s, t, u, v, size, rot=0.12, m="ink_stamp", w=None):
    W = size * 0.8 * len(t) * 0.98
    s.type(t, u - W / 2 * math.cos(rot), v - W / 2 * math.sin(rot), size, m, bold=0.17, rot=rot, wob=0.05)
    c, sn = math.cos(rot), math.sin(rot)
    f = lambda a, b: (u + a * c - b * sn, v + a * sn + b * c)
    s.ink(
        [
            f(-W / 2 - size * 0.6, -size * 0.6),
            f(W / 2 + size * 0.4, -size * 0.6),
            f(W / 2 + size * 0.4, size * 1.6),
            f(-W / 2 - size * 0.6, size * 1.6),
            f(-W / 2 - size * 0.6, -size * 0.6),
        ],
        size * 0.14,
        m,
    )


# ---------------------------------------------------------------- doors made of stiles, rails and panels
def joinery(
    l, W, H, t, holes, m, glassm="glass", pm=None, z0=0.01, inset=0.013, bead=0.016, y=0.0, x=0.0, back=True, cut=0.5, ptk=0.010
):
    """A panelled leaf in the plane y, bottom z0, top H. holes: (u0,u1,v0,v1,'glass'|'panel'|'open')."""
    us = spans(-W / 2, W / 2, cut, *[h[0] for h in holes], *[h[1] for h in holes])
    vs = spans(z0, H, cut, *[h[2] for h in holes], *[h[3] for h in holes])
    inside = lambda u, v: any(a < u < b and c < v < d for a, b, c, d, _ in holes)
    l.plate(us, vs, lambda u, v: not inside(u, v), lambda u, v, w: (x + u, y - t / 2 + w, v), t, m, m if back else None, m)
    for a, b, c, d, k in holes:
        for s in (-1, 1) if back else (-1,):  # sloping bead round the opening
            o = [(a, c), (b, c), (b, d), (a, d)]
            i = [(a + bead, c + bead), (b - bead, c + bead), (b - bead, d - bead), (a + bead, d - bead)]
            yo = y + s * (t / 2 - 0.0015)
            yi = y + s * (t / 2 - inset)
            for j in range(4):
                p, q, r, w = o[j], o[(j + 1) % 4], i[(j + 1) % 4], i[j]
                f = [(x + p[0], yo, p[1]), (x + q[0], yo, q[1]), (x + r[0], yi, r[1]), (x + w[0], yi, w[1])]
                l.add(f, [(0, 1, 2, 3)] if s < 0 else [(3, 2, 1, 0)], m)
        if k == "glass":
            l.box((b - a - bead, 0.004, d - c - bead), (x + (a + b) / 2, y, (c + d) / 2), glassm)
        elif k == "panel":
            l.box((b - a - bead, ptk, d - c - bead), (x + (a + b) / 2, y, (c + d) / 2), pm or m, cut=cut)
            [
                l.box(
                    (b - a - 0.09, 0.008, d - c - 0.09),
                    (x + (a + b) / 2, y + s * (ptk / 2 + 0.002), (c + d) / 2),
                    pm or m,
                    b=0.0035,
                )
                for s in ((-1, 1) if back else (-1,))
                if b - a > 0.2 and d - c > 0.2
            ]


def hinges(l, W, t, zs, m="steel_worn", s=-1, h=0.10, r=0.0085):
    for z in zs:
        l.lathe(
            [(r * 0.7, z - h / 2 - 0.008), (r, z - h / 2), (r, z + h / 2), (r * 0.7, z + h / 2 + 0.008)],
            (-W / 2, s * (t / 2 + 0.006), 0),
            m,
            8,
            cap=(1, 1),
        )
        [
            l.lathe(
                [(r + 0.0006, z + k * h / 6 - 0.001), (r + 0.0006, z + k * h / 6 + 0.001)],
                (-W / 2, s * (t / 2 + 0.006), 0),
                "black_crackle",
                8,
            )
            for k in (-1, 1)
        ]
        l.box((0.034, 0.0022, h), (-W / 2 + 0.019, s * (t / 2 + 0.0011), z), m)
        [screw(l, (-W / 2 + 0.024, s * (t / 2 + 0.0022), z + k * h * 0.34), (0, s, 0), 0.0032, "steel") for k in (-1, 0, 1)]


def doorknob(l, x, z, t, m="brass", r=0.026, plate="brass", key=True):
    for s in (-1, 1):
        P = [
            (0.011, t / 2),
            (0.011, t / 2 + 0.026),
            (r * 0.75, t / 2 + 0.032),
            (r, t / 2 + 0.046),
            (r * 0.85, t / 2 + 0.060),
            (r * 0.35, t / 2 + 0.066),
            (0, t / 2 + 0.066),
        ]
        P = [(a, s * b) for a, b in P]
        l.lathe(P if s > 0 else P[::-1], (x, 0, z), m, 12, "Y")
        l.box((0.052, 0.003, 0.19), (x, s * (t / 2 + 0.0014), z - 0.035), plate, b=0.001)
        [screw(l, (x, s * (t / 2 + 0.0028), z - 0.035 + k * 0.084), (0, s, 0), 0.003, "brass") for k in (-1, 1)]
        if key:
            l.lathe(
                [(0.0055, -0.001), (0.0055, 0.001)], (x, s * (t / 2 + 0.0032), z - 0.070), "black_crackle", 8, "Y", cap=(1, 1)
            )
            l.box((0.0042, 0.0014, 0.014), (x, s * (t / 2 + 0.0034), z - 0.079), "black_crackle")


def scuffs(l, q, k, x0, x1, zs, y, s, ms=("wood_pale", "ink_shoe", "print_mid")):
    n = (0, s, 0)
    for i in range(k):
        x = q.uniform(x0, x1)
        z = q.choice(zs) + q.uniform(-0.04, 0.04)
        L = q.uniform(0.03, 0.16)
        l.quad(
            *[
                (a, y + s * 0.0007, b)
                for a, b in ((x, z), (x + L, z + q.uniform(-0.012, 0.012)), (x + L * 0.9, z + 0.006), (x + 0.008, z + 0.004))
            ][:: (1 if s < 0 else -1)],
            ms[i % len(ms)],
        )


# ---------------------------------------------------------------- photographs: soft shading from the colour of single points
GREY = lambda v: (v, v * 0.965, v * 0.90)


def blob(s, outline, col, centre=None, rings=3, l=None, m="photo_paper"):
    """A filled shape with soft tones: col(u,v) -> colour of that point."""
    l = s.l if l is None else l
    n = len(outline)
    cx, cy = centre or (sum(p[0] for p in outline) / n, sum(p[1] for p in outline) / n)
    V = []
    F = []

    def pt(u, v):
        p = s.P(u, v, l)
        tint(tuple(p), tuple(max(0.004, min(1, c)) for c in col(u, v)))
        return p

    V.append(pt(cx, cy))
    for r in range(1, rings + 1):
        f = r / rings
        V += [pt(cx + (a - cx) * f, cy + (b - cy) * f) for a, b in outline]
    F += [(0, 1 + j, 1 + (j + 1) % n) for j in range(n)]
    for r in range(rings - 1):
        F += [(1 + r * n + j, 1 + (r + 1) * n + j, 1 + (r + 1) * n + (j + 1) % n, 1 + r * n + (j + 1) % n) for j in range(n)]
    A = sum(outline[j][0] * outline[(j + 1) % n][1] - outline[(j + 1) % n][0] * outline[j][1] for j in range(n))
    s.g.add(V, F if A > 0 else [f[::-1] for f in F], m)


def grid(s, u0, v0, u1, v1, nu, nv, col, l=None, m="photo_paper"):
    l = s.l if l is None else l
    rows = []
    for j in range(nv + 1):
        r = []
        for i in range(nu + 1):
            u, v = u0 + (u1 - u0) * i / nu, v0 + (v1 - v0) * j / nv
            p = s.P(u, v, l)
            tint(tuple(p), tuple(max(0.004, min(1, c)) for c in col(u, v)))
            r.append(p)
        rows.append(r)
    s.g.strip(rows, m)


def poly(s, ps, c, l=None):
    if sum(ps[j][0] * ps[(j + 1) % len(ps)][1] - ps[(j + 1) % len(ps)][0] * ps[j][1] for j in range(len(ps))) < 0:
        ps = ps[::-1]
    l = s.l if l is None else l
    V = [s.P(u, v, l) for u, v in ps]
    [tint(tuple(p), c) for p in V]
    s.g.add(V, [tuple(range(len(ps)))], "photo_paper")


def pline(s, P, t, c, l=None):
    l = s.l if l is None else l
    A, B = ribbon(P, t)
    if len(A) < 2:
        return
    k = len(A)
    V = [s.P(p.x, p.y, l) for p in B] + [s.P(p.x, p.y, l) for p in A]
    [tint(tuple(p), c) for p in V]
    s.g.add(V, [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)], "photo_paper")


def gau(x, y, a, b, r, q=None):
    return math.exp(-(((x - a) / r) ** 2) - ((y - b) / (q or r)) ** 2)


def smooth_closed(P, k=3):
    n = len(P)
    out = []
    for i in range(n):
        a, b, c, d = [V3((*P[(i + j) % n], 0)) for j in (-1, 0, 1, 2)]
        for j in range(k):
            t = j / k
            p = 0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3)
            out.append((p.x, p.y))
    return out


def face(
    s,
    u,
    v,
    R,
    skin,
    hairc,
    style,
    age=0.3,
    smile=0.3,
    turn=0.0,
    cols=True,
    brow=None,
    eyes=(0.10, 0.08, 0.07),
    glasses=False,
    det=1.0,
    esc=1.0,
):
    """A printed face. (u,v) middle of the face, R half its width. style of hair: bun, bob, crop, side, wave."""
    dl = 0.00022
    l = s.l
    F = lambda x, y: (u + x * R, v + y * R)
    N = lambda a, b: ((a - u) / R, (b - v) / R)
    mul = lambda c, k: tuple(a * k for a in c)
    child = age < 0.05
    jaw = 0.80 if child else (0.92 if style in ("crop", "side") else 0.84)
    out = [
        (0, -1.32),
        (0.34 * jaw, -1.26),
        (0.66 * jaw, -1.0),
        (0.90 * jaw, -0.58),
        (0.99, -0.05),
        (1.0, 0.45),
        (0.86, 0.95),
        (0.5, 1.28),
        (0, 1.36),
    ]
    ey = -0.04 if child else 0.14
    dy = -0.16 if child else 0.0
    if child:
        out = [
            (0, -1.16),
            (0.26, -1.11),
            (0.60, -0.90),
            (0.90, -0.50),
            (1.0, -0.02),
            (1.0, 0.45),
            (0.86, 0.95),
            (0.5, 1.28),
            (0, 1.36),
        ]
    out = [(x, y) for x, y in out] + [(-x, y) for x, y in out[-2:0:-1]]

    def sk(a, b):
        x, y = N(a, b)
        r = min(1, math.hypot(x, y / 1.3))
        y -= dy
        k = 1.02 - 0.46 * r**3 - 0.24 * (x > 0) * x - 0.10 * max(0, -y - 0.6)
        k -= (0.20 + 0.12 * age) * (gau(x, y, -0.42, 0.16, 0.24, 0.15) + gau(x, y, 0.42, 0.16, 0.24, 0.15))
        k -= 0.17 * gau(x, y, 0.20, -0.18, 0.10, 0.24) - 0.07 * gau(x, y, 0, -0.10, 0.07, 0.25)
        k -= 0.20 * gau(x, y, 0.02, -0.43, 0.20, 0.07)
        k -= 0.15 * gau(x, y, 0, -0.93, 0.28, 0.09)
        k += 0.06 * (gau(x, y, -0.5, -0.25, 0.2) + gau(x, y, 0.5, -0.25, 0.2))
        k -= age * 0.22 * (gau(x, y, -0.50, -0.52, 0.10, 0.24) + gau(x, y, 0.50, -0.52, 0.10, 0.24))
        k -= age * 0.12 * abs(math.sin(y * 22)) * (y > 0.55) * (abs(x) < 0.6)
        if style == "crop":
            k -= 0.09 * (y < -0.55)
        c = mul(skin, k)
        if cols:
            b_ = 0.10 * (gau(x, y, -0.52, -0.30, 0.24) + gau(x, y, 0.52, -0.30, 0.24))
            c = (c[0] * (1 + b_), c[1] * (1 - b_ * 0.8), c[2] * (1 - b_ * 0.8))
        return c

    # hair behind the head, then neck by the caller, ears, face, hair in front
    if style == "bob":
        blob(
            s,
            smooth_closed(
                [
                    F(*p)
                    for p in (
                        (-1.18, -0.75),
                        (-1.30, 0.2),
                        (-1.15, 1.1),
                        (-0.5, 1.62),
                        (0.5, 1.62),
                        (1.15, 1.1),
                        (1.30, 0.2),
                        (1.18, -0.75),
                        (0.7, -0.95),
                        (-0.7, -0.95),
                    )
                ],
                2,
            ),
            lambda a, b: mul(hairc, 0.65 + 0.3 * nz(a * 300 / R * 0.01, b * 3 / R)),
            None,
            2,
            l,
        )
    elif style in ("wave", "bun"):
        blob(
            s,
            smooth_closed(
                [
                    F(*p)
                    for p in (
                        (-1.12, -0.35),
                        (-1.34, 0.35),
                        (-1.12, 1.25),
                        (-0.45, 1.72),
                        (0.45, 1.72),
                        (1.12, 1.25),
                        (1.34, 0.35),
                        (1.12, -0.35),
                        (0, -0.5),
                    )
                ],
                2,
            ),
            lambda a, b: mul(hairc, 0.70),
            None,
            2,
            l,
        )
    if style == "bun":
        blob(
            s,
            [F(0.05 + 0.5 * math.cos(k * 0.63), 1.72 + 0.36 * math.sin(k * 0.63)) for k in range(10)],
            lambda a, b: mul(hairc, 0.9),
            None,
            1,
            l,
        )
    for e in (-1, 1):
        if style != "bob":
            blob(
                s,
                [F(e * (1.02 + 0.13 * math.cos(k * 0.785)), -0.02 + 0.30 * math.sin(k * 0.785)) for k in range(8)],
                lambda a, b: mul(skin, 0.70),
                None,
                1,
                l + dl * 0.5,
            )
    sm = smooth_closed([F(*p) for p in out], 2)
    blob(s, sm, sk, F(0, 0), 7 if det >= 1 else 4, l + dl)
    L = l + 2 * dl
    for e in (-1, 1):
        x = e * 0.42 + turn * 0.08
        y = ey
        w = 0.20 if not child else 0.225
        h = 0.075 if not child else 0.110
        w *= esc
        h *= esc
        poly(
            s,
            [
                F(x - w, y - 0.01),
                F(x - w * 0.4, y - h * 0.8),
                F(x + w * 0.5, y - h * 0.7),
                F(x + w, y),
                F(x + w * 0.45, y + h),
                F(x - w * 0.45, y + h),
            ],
            (0.74, 0.71, 0.66),
            L,
        )
        xi = x + turn * 0.07
        poly(
            s,
            [F(xi + 0.082 * esc * math.cos(k * 0.785), y + 0.012 + 0.088 * esc * math.sin(k * 0.785)) for k in range(8)],
            eyes,
            L + dl,
        )
        poly(s, [F(xi - 0.055, y + 0.05), F(xi - 0.02, y + 0.03), F(xi - 0.02, y + 0.065)], (0.9, 0.9, 0.88), L + dl * 2)
        pline(
            s,
            [
                F(x - e * w * 1.05, y + 0.00),
                F(x - e * w * 0.45, y + h + 0.012),
                F(x + e * w * 0.45, y + h + 0.006),
                F(x + e * w * 1.12, y - 0.01),
            ],
            R * 0.050,
            mul(skin, 0.22),
            L + dl * 2,
        )
        bc = brow or mul(hairc, 0.8)
        pline(
            s,
            [F(x - e * w * 1.15, y + 0.235), F(x, y + 0.315), F(x + e * w * 1.35, y + 0.215)],
            R * (0.075 if style in ("crop", "side") else 0.030 if child else 0.05),
            bc,
            L,
        )
        if age > 0.35:
            pline(
                s,
                [F(x - e * w * 0.8, y - 0.13), F(x + e * 0.02, y - 0.175), F(x + e * w * 0.9, y - 0.12)],
                R * 0.022,
                mul(skin, 0.55),
                L,
            )
        if age > 0.5:
            pline(s, [F(e * 0.27, -0.40), F(e * 0.42, -0.58), F(e * 0.46, -0.78)], R * 0.026, mul(skin, 0.52), L)
            [
                pline(s, [F(x + e * w * 1.25, y + 0.02), F(x + e * w * 1.7, y + 0.05 + 0.09 * q)], R * 0.018, mul(skin, 0.60), L)
                for q in (-1, 1)
            ]
    [
        poly(
            s,
            [
                F(e * 0.10 - 0.045, dy * 0.9 - 0.375),
                F(e * 0.10, dy * 0.9 - 0.40),
                F(e * 0.10 + 0.045, dy * 0.9 - 0.375),
                F(e * 0.10, dy * 0.9 - 0.35),
            ],
            mul(skin, 0.28),
            L,
        )
        for e in (-1, 1)
    ]
    poly(s, [F(0.05, 0.02 + dy), F(0.17, -0.24 + dy), F(0.10, -0.34 + dy), F(0.03, -0.10 + dy)], mul(skin, 0.66), L)
    lip = (0.46, 0.20, 0.17) if cols else mul(skin, 0.50)
    my = -0.68 + dy * 0.75
    c = 0.07 * smile
    pline(
        s,
        [F(-0.32, my + c), F(-0.12, my - 0.01), F(0, my - 0.02), F(0.12, my - 0.01), F(0.32, my + c)],
        R * 0.045,
        mul(lip, 0.55),
        L + dl,
    )
    poly(
        s,
        [F(-0.24, my - 0.005), F(-0.1, my - 0.10), F(0.1, my - 0.10), F(0.24, my - 0.005), F(0.1, my - 0.02), F(-0.1, my - 0.02)],
        lip,
        L,
    )
    poly(
        s,
        [
            F(-0.24, my + 0.02),
            F(-0.1, my),
            F(0.1, my),
            F(0.24, my + 0.02),
            F(0.08, my + 0.065),
            F(0, my + 0.045),
            F(-0.08, my + 0.065),
        ],
        mul(lip, 0.86),
        L,
    )
    hc = lambda a, b: mul(hairc, 0.72 + 0.75 * max(0, gau(*N(a, b), -0.35, 1.35, 0.55, 0.30)) + 0.35 * nz(a / R * 4, b / R * 1.5))
    if style == "bob":
        P = [
            (-1.12, -0.70),
            (-1.22, 0.2),
            (-1.08, 1.05),
            (-0.5, 1.55),
            (0.5, 1.55),
            (1.08, 1.05),
            (1.22, 0.2),
            (1.12, -0.70),
            (0.90, -0.62),
            (0.92, 0.20),
            (0.80, 0.55),
            (0.4, 0.50),
            (0, 0.53),
            (-0.4, 0.49),
            (-0.80, 0.55),
            (-0.92, 0.20),
            (-0.90, -0.62),
        ]
    elif style == "bun":
        P = [
            (-1.02, 0.05),
            (-1.18, 0.55),
            (-1.0, 1.15),
            (-0.5, 1.55),
            (0.5, 1.55),
            (1.0, 1.15),
            (1.18, 0.55),
            (1.02, 0.05),
            (0.88, 0.55),
            (0.55, 0.95),
            (0.05, 1.10),
            (-0.55, 0.95),
            (-0.88, 0.55),
        ]
    elif style == "wave":
        P = [
            (-1.10, -0.35),
            (-1.28, 0.35),
            (-1.05, 1.15),
            (-0.45, 1.62),
            (0.5, 1.60),
            (1.08, 1.12),
            (1.28, 0.35),
            (1.10, -0.35),
            (0.92, 0.10),
            (0.90, 0.60),
            (0.50, 1.02),
            (-0.25, 0.98),
            (-0.75, 0.72),
            (-0.93, 0.10),
        ]
    elif style == "crop":
        P = [
            (-0.98, 0.15),
            (-1.04, 0.65),
            (-0.84, 1.18),
            (-0.42, 1.46),
            (0.42, 1.46),
            (0.84, 1.18),
            (1.04, 0.65),
            (0.98, 0.15),
            (0.86, 0.72),
            (0.52, 1.04),
            (0, 1.08),
            (-0.52, 1.04),
            (-0.86, 0.72),
        ]
    else:
        P = [
            (-1.0, 0.10),
            (-1.08, 0.65),
            (-0.86, 1.22),
            (-0.30, 1.60),
            (0.45, 1.56),
            (0.90, 1.20),
            (1.08, 0.65),
            (1.0, 0.10),
            (0.90, 0.66),
            (0.62, 1.00),
            (-0.05, 0.92),
            (-0.45, 1.12),
            (-0.88, 0.66),
        ]
    q = smooth_closed([F(*p) for p in P], 2)
    n = len(P)
    # hair in front is a band: outer edge first half, hairline second half -> stitched quads
    a = [F(*p) for p in P[:8]]
    b = [F(*p) for p in P[8:]][::-1]
    K = 15

    def along(c, t):
        i = min(len(c) - 2, int(t * (len(c) - 1)))
        f = t * (len(c) - 1) - i
        return (c[i][0] * (1 - f) + c[i + 1][0] * f, c[i][1] * (1 - f) + c[i + 1][1] * f)

    a2 = []
    b2 = []
    for i in range(K + 1):
        a2.append(along(_sm(a), i / K))
        b2.append(along(_sm([a[0]] + b + [a[-1]] if style != "bob" else b), i / K))
    rows = []
    for f in (0, 0.35, 0.7, 1.0):
        r = []
        for i in range(K + 1):
            x = (a2[i][0] * (1 - f) + b2[i][0] * f, a2[i][1] * (1 - f) + b2[i][1] * f)
            p = s.P(x[0], x[1], L + dl * 3)
            st = 0.85 + 0.35 * ((i * 7 + int(f * 10) * 3) % 5) / 5
            tint(tuple(p), tuple(max(0.004, min(1, y * st)) for y in hc(*x)))
            r.append(p)
        rows.append(r)
    s.g.strip(rows, "photo_paper")
    if glasses:
        [
            pline(
                s,
                [F(e * 0.42 + 0.27 * math.cos(k * 0.628), 0.12 + 0.24 * math.sin(k * 0.628)) for k in range(11)],
                R * 0.045,
                (0.05, 0.045, 0.04),
                L + dl * 4,
            )
            for e in (-1, 1)
        ]
        pline(s, [F(-0.14, 0.16), F(0, 0.21), F(0.14, 0.16)], R * 0.045, (0.05, 0.045, 0.04), L + dl * 4)
    s.l = l


def _sm(P, k=3):
    P = [V3((*p, 0)) for p in P]
    out = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for j in range(k):
            t = j / k
            p = 0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3)
            out.append((p.x, p.y))
    out.append((P[-1].x, P[-1].y))
    return out


# ---------------------------------------------------------------- the table: china, cutlery, candles
def dish(g, x, y, z, r, m="china_dial", rim="china_blue_ink", n=22, flip=False):
    P = [
        (r * 0.55, 0),
        (r * 0.60, 0.004),
        (r * 0.97, 0.019),
        (r, 0.021),
        (r * 0.97, 0.0225),
        (r * 0.62, 0.0075),
        (r * 0.55, 0.0060),
        (r * 0.10, 0.0060),
        (0, 0.0060),
    ]
    if flip:
        P = [(a, 0.0225 - b) for a, b in P][::-1]
        g.lathe(
            [
                (0, 0.0195),
                (r * 0.10, 0.0195),
                (r * 0.52, 0.0195),
                (r * 0.53, 0.0225),
                (r * 0.57, 0.0225),
                (r * 0.61, 0.018),
                (r * 0.97, 0.0025),
                (r, 0.001),
                (r * 0.97, 0.0),
            ],
            (x, y, z),
            m,
            n,
        )
        return
    g.lathe(P, (x, y, z), m, n)
    g.lathe([(r * 0.955, 0.0222), (r * 0.915, 0.0212)], (x, y, z), rim, n)


def cup(g, x, y, z, r=0.038, h=0.062, a=0.0, m="china_dial", rim="china_blue_ink", tea=None, saucer=True):
    if saucer:
        g.lathe(
            [(r * 0.7, 0), (r * 0.75, 0.003), (r * 1.75, 0.013), (r * 1.72, 0.0145), (r * 0.8, 0.006), (0, 0.006)],
            (x, y, z),
            m,
            16,
        )
        z += 0.006
    g.lathe(
        [
            (r * 0.55, 0),
            (r * 0.58, 0.006),
            (r * 0.86, h * 0.45),
            (r, h),
            (r * 0.94, h),
            (r * 0.80, h * 0.45),
            (r * 0.5, 0.008),
            (0, 0.008),
        ],
        (x, y, z),
        m,
        14,
    )
    g.lathe([(r * 1.004, h * 0.93), (r * 1.0, h * 0.86)], (x, y, z), rim, 14)
    c, s_ = math.cos(a), math.sin(a)
    f = lambda d, k: (x + c * d, y + s_ * d, z + k)
    cable(g, [f(r * 0.93, h * 0.82), f(r * 1.45, h * 0.80), f(r * 1.50, h * 0.45), f(r * 0.84, h * 0.34)], 0.0032, m, 5, 3)
    if tea:
        g.lathe([(r * 0.90, h * 0.80), (0, h * 0.80)], (x, y, z), tea, 14)


def tumbler(g, x, y, z, r=0.032, h=0.11, m="glass"):
    g.lathe([(r * 0.80, 0), (r * 0.80, 0.004), (r, h), (r * 0.93, h), (r * 0.74, 0.010), (0, 0.010)], (x, y, z), m, 14)


def cutlery(g, x, y, z, kind, a=0.0, m="silver_steel", L=0.19):
    c, s_ = math.cos(a), math.sin(a)
    f = lambda u, v, k=0: (x + c * u - s_ * v, y + s_ * u + c * v, z + k)
    H = [(-0.0042, -L * 0.5), (-0.0050, -L * 0.36), (-0.0030, -L * 0.05), (-0.0028, L * 0.12)]
    H2 = [(-u, v) for u, v in H]

    def slab(P, m=m, t=0.0022):
        n = len(P)
        V = [f(u, v, 0) for u, v in P] + [f(u, v, t) for u, v in P]
        g.add(
            V, [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], m
        )

    slab(H2 + H[::-1])
    if kind == "fork":
        slab(
            [
                (0.0028, L * 0.12),
                (0.011, L * 0.24),
                (0.011, L * 0.30),
                (-0.011, L * 0.30),
                (-0.011, L * 0.24),
                (-0.0028, L * 0.12),
            ]
        )
        [
            slab([(u - 0.0016, L * 0.30), (u + 0.0016, L * 0.30), (u + 0.0009, L * 0.5), (u - 0.0009, L * 0.5)])
            for u in (-0.0094, -0.0031, 0.0031, 0.0094)
        ]
    elif kind == "knife":
        slab(
            [
                (0.0040, L * 0.12),
                (0.0088, L * 0.20),
                (0.0085, L * 0.44),
                (0.0030, L * 0.53),
                (-0.0036, L * 0.55),
                (-0.0040, L * 0.12),
            ],
            t=0.0018,
        )
    else:
        slab(
            [(0.0028, L * 0.12)]
            + [
                (0.0185 * math.cos(k), L * 0.36 + L * 0.17 * math.sin(k))
                for k in (-1.1, -0.6, 0, 0.6, 1.2, 1.94, 2.54, 3.14, 3.74, 4.24)
            ]
            + [(-0.0028, L * 0.12)],
            t=0.0030,
        )


def flame(f, x, y, z, s=1.0, lean=0.004):
    """Candle flame: a bright heart in a warm drop (both glow)."""
    f.lathe(
        [
            (0, 0.004 * s),
            (0.0060 * s, 0.012 * s),
            (0.0078 * s, 0.020 * s),
            (0.0060 * s, 0.032 * s),
            (0.0025 * s, 0.045 * s),
            (0, 0.056 * s),
        ],
        (x, y, z),
        "flame_glow",
        7,
        wave=None,
    )


def taper(g, x, y, z, r, h, seed=1, m="candle_ink", top=True, runs=3):
    """A burnt candle: hollow at the top, wax that ran down, black wick. Returns the height of the wick's tip."""
    q = random.Random(seed)
    g.lathe(
        [
            (r * 1.02, 0),
            (r, 0.004),
            (r * 0.985, h * 0.7),
            (r, h - 0.003),
            (r * 0.90, h + 0.001),
            (r * 0.66, h - 0.004),
            (0, h - 0.006),
        ],
        (x, y, z),
        m,
        10,
        wave=lambda j, k: (0.0035 * math.sin(j * 1.9 + seed) if k in (3, 4) else 0),
    )
    for i in range(runs):
        a = q.random() * 6.28
        L = h * q.uniform(0.15, 0.6)
        c, s_ = math.cos(a), math.sin(a)
        g.pipe(
            [
                (x + c * r * 0.98, y + s_ * r * 0.98, z + h - 0.002),
                (x + c * r * 1.04, y + s_ * r * 1.04, z + h - L * 0.6),
                (x + c * r * 1.05, y + s_ * r * 1.05, z + h - L),
            ],
            r * 0.16,
            m,
            5,
            r2=r * 0.26,
        )
    g.pipe([(x, y, z + h - 0.007), (x + 0.0006, y, z + h + 0.003), (x + 0.002, y + 0.0005, z + h + 0.009)], 0.0009, "wick_ink", 4)
    return z + h


def tablecloth(g, W, D, z, drop, m, nu=20, nv=20, seed=0, r=0.02, wave=0.014, k=11):
    """Cloth over a table top W x D at height z, hanging drop low on all sides, with folds at the edge."""
    U = (
        [-W / 2 - drop + (drop) * i / 4 for i in range(4)]
        + [-W / 2 + W * i / (nu - 8) for i in range(nu - 7)]
        + [W / 2 + drop * (i + 1) / 4 for i in range(4)]
    )
    Vv = (
        [-D / 2 - drop + drop * i / 4 for i in range(4)]
        + [-D / 2 + D * i / (nv - 8) for i in range(nv - 7)]
        + [D / 2 + drop * (i + 1) / 4 for i in range(4)]
    )
    rows = []
    for v in Vv:
        row = []
        for u in U:
            du = max(0, abs(u) - W / 2)
            dv = max(0, abs(v) - D / 2)
            d = max(du, dv)
            a = 1 if u > 0 else -1
            b = 1 if v > 0 else -1
            cu, cv = max(-W / 2, min(W / 2, u)), max(-D / 2, min(D / 2, v))
            w = wave * (d / drop) * math.sin(k * (v if du >= dv else u) * 2 * math.pi / max(W, D) + seed + (2 if du >= dv else 0))
            f = 0.010 + 0.10 * d
            w *= 1 - 0.9 * min(du, dv) / drop
            x = cu + (a * (f + w) if du > 0 else 0) * (1 if du >= dv else du / max(d, 1e-6))
            y = cv + (b * (f + w) if dv > 0 else 0) * (1 if dv >= du else dv / max(d, 1e-6))
            e = 0
            if du > 0 and dv > 0:
                e = min(du, dv) / drop
                x += a * 0.016 * e
                y += b * 0.016 * e
            row.append(
                (
                    x,
                    y,
                    z
                    + 0.002
                    - (d * (1 - 0.05 * nz(u * 5, v * 5, seed)) if d else 0)
                    - 0.34 * drop * e
                    + (0.0015 * nz(u * 9, v * 9, seed) if not d else 0),
                )
            )
        rows.append(row)
    g.strip(rows, m, True)


def coat(g, x, y, z, L, m, seed=1, w=0.40, d=0.13, sleeve=0.56, collar=None, hood=False, buttons="bakelite_ink"):
    """Coat hanging from a hook by its loop, flat side to the wall (+y), at the hook's point x,y,z."""
    q = random.Random(seed)
    n = 15
    Z = [0, 0.035, 0.09, 0.16, 0.26, 0.40, 0.55, 0.72, 0.86, 1.0]
    WD = [0.13, 0.26, 0.62, 0.86, 0.95, 0.97, 1.0, 1.05, 1.10, 1.14]
    DP = [0.45, 0.62, 0.80, 0.95, 1.0, 1.0, 1.0, 1.05, 1.10, 1.16]
    rows = []
    for t, a, b in zip(Z, WD, DP):
        r = []
        for j in range(n):
            f = math.pi * j / (n - 1)
            k = 1 + (0.16 * math.sin(5 * f + seed) + 0.10 * math.sin(9 * f + seed * 2)) * min(1, t * 2.2)
            r.append(
                (
                    x - math.cos(f) * w / 2 * a + 0.02 * math.sin(t * 5 + seed),
                    y - math.sin(f) * d * b * k,
                    z - 0.02 - L * t + 0.012 * math.sin(f * 4 + seed) * (t == 1.0),
                )
            )
        rows.append(r)
    g.strip(rows[::-1], m, True)
    g.strip(
        [
            [(p[0] * 0.97 + x * 0.03, p[1] + 0.010 if 0 < j < n - 1 else p[1], p[2] + 0.03) for j, p in enumerate(rows[-1])],
            rows[-1],
        ],
        m,
        True,
    )
    for s_ in (-1, 1):
        a = (x + s_ * w * 0.40, y - d * 0.45, z - 0.02 - L * 0.11)
        P = [
            (x + s_ * w * 0.24, y - d * 0.42, z - 0.02 - L * 0.105),
            (x + s_ * w * 0.38, y - d * 0.44, z - 0.02 - L * 0.135),
            (a[0] + s_ * 0.028, a[1] - 0.006, a[2] - sleeve * 0.13),
            (a[0] + s_ * 0.045, a[1] - 0.015, a[2] - sleeve * 0.30),
            (a[0] + s_ * 0.055, a[1] - 0.030, a[2] - sleeve * 0.62),
            (a[0] + s_ * 0.040, a[1] - 0.045 + 0.01 * q.random(), a[2] - sleeve),
        ]
        g.pipe(P, 0.058, m, 9, r2=0.046)
        g.pipe([P[-1], (P[-1][0] - s_ * 0.001, P[-1][1] - 0.001, P[-1][2] - 0.004)], 0.040, "black_crackle", 9)
        c = V3(P[-1])
        g.pipe([c + V3((0, 0, 0.045)), c + V3((0, 0, -0.002))], 0.051, m, 9)
    g.pipe(
        fillet(
            [
                (x - 0.055, y - 0.02, z - 0.045),
                (x - 0.05, y - 0.075, z - 0.075),
                (x, y - 0.105, z - 0.13),
                (x + 0.05, y - 0.075, z - 0.075),
                (x + 0.055, y - 0.02, z - 0.045),
            ],
            0.02,
        ),
        0.017,
        collar or m,
        7,
    )
    g.pipe([(x, y - 0.004, z + 0.004), (x - 0.012, y - 0.01, z - 0.03)], 0.0022, m, 4)
    front = lambda t: (lambda i: V3(rows[i][n // 2]))(min(range(10), key=lambda i: abs(Z[i] - t)))
    g.strip(
        [[V3(r[n // 2]) + V3((-0.0035, -0.0025, 0)), V3(r[n // 2]) + V3((0.0035, -0.0025, 0))] for r in rows[2:]][::-1],
        "black_crackle",
    )
    for t in (0.16, 0.26, 0.40, 0.55):
        p = front(t)
        g.lathe([(0, -0.004), (0.0095, -0.003), (0.010, 0)], (p.x + 0.022, p.y + 0.001, p.z - 0.01), buttons, 9, "Y")
    for s_ in (-1, 1):
        p = V3(rows[6][n // 2 + s_ * 3])
        g.box((0.105, 0.010, 0.018), (p.x, p.y - 0.002, p.z), m, rot=(0, s_ * 0.10, s_ * 0.45), b=0.003)
    if hood:
        g.lathe([(0.02, -0.02), (0.085, -0.05), (0.105, -0.12), (0.085, -0.20), (0.03, -0.23)][::-1], (x, y - 0.10, z), m, 10)


# ---------------------------------------------------------------- books, chairs, chess, beds
def openbook(g, W, H, cover, th=0.014, seed=1, ribbon_m="red_worn_paint", paper_="paper_white"):
    """Open bound book lying on z=0; returns the two pages as sheets."""
    g.box((2 * W + 0.012, H + 0.012, 0.003), (0, 0, 0.0015), cover, b=0.001)
    P = []
    for s in (-1, 1):

        def z(x, k=s):
            t = x / W
            return (
                0.003
                + th * (0.30 + 0.70 * min(1, t * 3.2) ** 0.6 if t < 0.32 else 1.0)
                - 0.0035 * max(0, t - 0.32) * 1.2
                - (0.0045 if t < 0.02 else 0)
            )

        X = [0, 0.02, 0.06, 0.13, 0.24, 0.45, 0.75, 1.0]
        row = [(s * W * x, z(W * x)) for x in X]
        [
            g.add(
                [(x, y, 0.003) for x, _ in row] + [(x, y, zz) for x, zz in row],
                (
                    [tuple(range(8)) + tuple(range(15, 7, -1))]
                    if (e * s) < 0
                    else [(tuple(range(8)) + tuple(range(15, 7, -1)))[::-1]]
                ),
                "paper_old",
            )
            for y, e in ((-H / 2, -1), (H / 2, 1))
        ]
        a = s * W
        g.add(
            [(a, -H / 2, 0.003), (a, H / 2, 0.003), (a, H / 2, row[-1][1]), (a, -H / 2, row[-1][1])],
            [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)],
            "paper_old",
        )
        [
            g.quad(
                *[
                    (
                        (s * W * u0, -H / 2 - 0.0003, 0.003 + q_ * (z(W * u0) - 0.003))
                        if 0
                        else (s * W * u, -H / 2 - 0.0003, 0.003 + (z(W * u) - 0.003) * f + d)
                    )
                    for u, f, d in ((u0, q_, 0), (1, q_, 0), (1, q_, 0.0005), (u0, q_, 0.0005))
                ][:: (1 if s > 0 else -1)],
                "paper_dark",
            )
            for u0, q_ in ((0.1, 0.25), (0.05, 0.5), (0.12, 0.75))
        ]
        S_ = Sheet(
            g,
            (s * W / 2, 0, 0),
            (1, 0, 0),
            (0, 1, 0),
            W,
            H,
            lambda u, v, k=s, f=z: f(max(0, min(W, k * u + W / 2))) + 0.0002,
            seed + s,
            0.40,
        )
        S_.body(paper_, 9, 5)
        S_.l += 0.0008
        P.append(S_)
    if ribbon_m:
        band(
            g,
            [
                (0, H / 2 - 0.01, 0.013),
                (0.003, 0, 0.0145) if 0 else (0.002, -H / 2 + 0.02, 0.012),
                (0.004, -H / 2 - 0.012, 0.006),
                (0.010, -H / 2 - 0.05, 0.0012),
            ],
            (0.006, 0, 0),
            0.0004,
            ribbon_m,
        )
    return P


def inkbits(s, n, seed, m="ink_blue"):
    q = random.Random(seed)
    [
        s.ring(q.uniform(-0.09, 0.09), q.uniform(-0.12, 0.12), q.uniform(0.0006, 0.0016), 0.0012, m, 0, 6.28, 6, 0.0006)
        for _ in range(n)
    ]


def chair_(g, s=1.0, seed=3, m="beech_wood"):
    """Kitchen chair, 1940s to 50s: turned front legs, bent back posts, four spindles, a saddled seat at 0.45."""
    W, D, Z = 0.42, 0.41, 0.45
    for x in (-1, 1):
        g.lathe(
            [
                (0.012, 0),
                (0.0135, 0.02),
                (0.0165, 0.20),
                (0.0145, 0.215),
                (0.0195, 0.235),
                (0.0145, 0.255),
                (0.0175, 0.30),
                (0.0185, Z - 0.03),
            ],
            (x * 0.170, -0.160, 0),
            m,
            9,
            cap=(1, 0),
        )
        g.pipe(
            [
                (x * 0.175, 0.205, 0),
                (x * 0.170, 0.170, 0.22),
                (x * 0.168, 0.160, Z),
                (x * 0.176, 0.185, 0.66),
                (x * 0.186, 0.245, 0.90),
            ],
            0.0155,
            m,
            8,
            r2=0.0125,
        )
        g.pipe([(x * 0.170, -0.158, 0.155), (x * 0.171, 0.175, 0.155)], 0.0095, m, 7)
    g.pipe([(-0.170, 0.0, 0.155), (0.170, 0, 0.155)], 0.0095, m, 7)
    g.pipe([(-0.170, -0.160, 0.225), (0.170, -0.160, 0.225)], 0.0095, m, 7)
    X = [-W / 2, -W / 2 + 0.02] + [-W / 2 + 0.02 + (W - 0.04) * i / 6 for i in range(1, 6)] + [W / 2 - 0.02, W / 2]
    Y = [-D / 2, -D / 2 + 0.02] + [-D / 2 + 0.02 + (D - 0.04) * i / 6 for i in range(1, 6)] + [D / 2 - 0.02, D / 2]
    top = (
        lambda x, y: Z
        - 0.012 * math.exp(-(((abs(x) - 0.085) / 0.075) ** 2) - ((y + 0.0) / 0.13) ** 2)
        + (0.0 if y > -0.1 else 0)
        - (0.006 if min(W / 2 - abs(x), D / 2 - abs(y)) < 0.001 else 0)
    )
    wd = lambda y: 1.0 - 0.12 * max(0, (y + D / 2) / D)
    g.strip([[(x * wd(y), y, top(x, y)) for x in X] for y in Y], m, True)
    g.box((W * 0.88, D - 0.004, 0.022), (0, 0, Z - 0.020), m, skip="+z")
    [g.strip([[(sx * W / 2 * wd(y), y, z) for y in Y][::-sx] for z in (Z - 0.031, Z - 0.006)], m) for sx in (-1, 1)]
    g.strip([[(x, -D / 2, z) for x in X] for z in (Z - 0.031, Z - 0.006)], m)
    g.strip([[(x * 0.88, D / 2, z) for x in X][::-1] for z in (Z - 0.031, Z - 0.006)], m)
    P = [(x, 0.243 + 0.026 * (1 - (x / 0.21) ** 2), 0) for x in (-0.215, -0.14, -0.07, 0, 0.07, 0.14, 0.215)]
    g.strip(
        [
            [(x * (1 + 0.02 * k), y - 0.004 * k + dy, z + (0.018 * (1 - (x / 0.215) ** 2) if k > 1 else 0)) for x, y, _ in P]
            for k, (z, dy) in enumerate(
                (
                    (0.835, -0.010),
                    (0.835 - 0.001, -0.0101),
                    (0.925, -0.004),
                    (0.930, 0.006),
                    (0.925, 0.014),
                    (0.835, 0.008),
                    (0.835, -0.010),
                )
            )
        ],
        m,
        True,
    )
    [
        g.pipe(
            [
                (x * 0.80, 0.160 + 0.004 * (1 - abs(x) * 5), Z - 0.01),
                (x * 0.92, 0.180 + 0.010, 0.63),
                (x, 0.243 + 0.026 * (1 - (x / 0.21) ** 2) - 0.0, 0.845),
            ],
            0.0065,
            m,
            6,
        )
        for x in (-0.115, -0.040, 0.040, 0.115)
    ]
    aged(
        lambda p, n, su, c: (
            lerp(
                c,
                (c[0] * 1.25, c[1] * 1.18, c[2] * 1.05),
                0.6 * max(0, min(1, math.exp(-(((abs(p.x) - 0.085) / 0.085) ** 2) - (p.y / 0.14) ** 2))),
            )
            if su == 5 and p.z > 0.43 and p.z < 0.46
            else (
                lerp(c, (c[0] * 0.45, c[1] * 0.40, c[2] * 0.35), max(0, min(0.7, 0.5 + nz(p.x * 20, p.y * 20, p.z * 9))))
                if su == 5 and (0.82 < p.z and abs(p.x) < 0.1 or p.z < 0.05)
                else None
            )
        )
    )
    q = random.Random(seed)
    chips(g, (-0.16, -D / 2, Z - 0.006), (0.16, -D / 2, Z - 0.006), (0, -1, 0), (0, 0, 1), 5, 0.012, 0, "wood_dark", seed)


def chessman(g, x, y, z, k, m, s=1.0):
    B = [(0.0105, 0), (0.0115, 0.003), (0.0105, 0.006), (0.0070, 0.010), (0.0050, 0.017)]
    P = dict(
        p=B + [(0.0042, 0.021), (0.0070, 0.0225), (0.0045, 0.025), (0.0068, 0.030), (0.0055, 0.035), (0, 0.0375)],
        r=B + [(0.0060, 0.030), (0.0085, 0.033), (0.0085, 0.040), (0.0060, 0.040), (0.0060, 0.037), (0, 0.037)],
        b=B + [(0.0045, 0.030), (0.0075, 0.032), (0.0045, 0.035), (0.0068, 0.041), (0.0045, 0.048), (0.0015, 0.052), (0, 0.054)],
        q=B + [(0.0048, 0.036), (0.0085, 0.039), (0.0050, 0.042), (0.0088, 0.054), (0.0060, 0.055), (0, 0.058)],
        k=B + [(0.0050, 0.038), (0.0088, 0.041), (0.0055, 0.044), (0.0085, 0.056), (0.0040, 0.059), (0, 0.060)],
        n=B + [(0.0060, 0.022), (0, 0.0225)],
    )[k]
    g.lathe([(r * s, h * s) for r, h in P], (x, y, z), m, 8, cap=(1, 0))
    if k == "k":
        g.box((0.0022, 0.0022, 0.012), (x, y, z + 0.064 * s), m)
        g.box((0.008, 0.0022, 0.0022), (x, y, z + 0.065 * s), m)
    if k == "n":
        H = [
            (-0.006, 0),
            (0.006, 0),
            (0.0065, 0.010),
            (0.004, 0.018),
            (0.0045, 0.024),
            (0.001, 0.022),
            (-0.0085, 0.015),
            (-0.0095, 0.011),
            (-0.0065, 0.010),
            (-0.0035, 0.011),
        ]
        g.add(
            [(x + a, y - 0.0035, z + 0.022 + b) for a, b in H] + [(x + a, y + 0.0035, z + 0.022 + b) for a, b in H],
            [tuple(range(10)), tuple(range(19, 9, -1))] + [(i, i + 10, (i + 1) % 10 + 10, (i + 1) % 10) for i in range(10)],
            m,
        )


def chessboard(g, M, sq=0.036, men=(), fr=0.016, m1="oak_dark_wood", m2="pine_wood", mf="walnut_wood", lost=()):
    k = G()
    W = 8 * sq
    k.box((W + 2 * fr, W + 2 * fr, 0.014), (0, 0, 0.007), mf, b=0.002)
    s = flat(k, 0, 0, 0.0142, 0, W, W)
    [
        s.rect(
            -W / 2 + i * sq, -W / 2 + j * sq, -W / 2 + (i + 1) * sq, -W / 2 + (j + 1) * sq, m1 if (i + j) % 2 == 0 else m2, 0.0002
        )
        for i in range(8)
        for j in range(8)
    ]
    k.box((0.0012, W + 2 * fr, 0.0006), (0, 0, 0.0146), "black_crackle")
    for c, kind, mm in men:
        chessman(k, -W / 2 + ("abcdefgh".index(c[0]) + 0.5) * sq, -W / 2 + (int(c[1]) - 0.5) * sq, 0.0146, kind, mm)
    put(g, k, M)


def iron_bed(g, L, W, hh, fh, m="white_paint", bars=5, wheels=True, seed=5):
    """Hospital bed of round iron tube: head at +y, foot at -y; returns the inner half width and the ends of the mattress."""
    q = random.Random(seed)
    for s, h in ((-1, fh), (1, hh)):
        y = s * (L / 2 - 0.02)
        g.pipe(
            fillet(
                [
                    (-W / 2 + 0.02, y, 0.115 if wheels else 0),
                    (-W / 2 + 0.02, y, h),
                    (W / 2 - 0.02, y, h),
                    (W / 2 - 0.02, y, 0.115 if wheels else 0),
                ],
                0.10,
                5,
            ),
            0.0165,
            m,
            8,
        )
        [
            g.pipe([(x, y, 0.40), (x, y, h)], 0.0075, m, 6)
            for x in [(-W / 2 + 0.02) + (W - 0.04) * (k + 1) / (bars + 1) for k in range(bars)]
        ]
        g.pipe([(-W / 2 + 0.02, y, 0.40), (W / 2 - 0.02, y, 0.40)], 0.012, m, 7)
        g.pipe([(-W / 2 + 0.02, y, h - 0.16), (W / 2 - 0.02, y, h - 0.16)], 0.009, m, 6)
        for x in (-1, 1):
            X = x * (W / 2 - 0.02)
            (
                castor(g, X, y, 0.12, 0.045, 0.6 * x + s * 0.8 + q.uniform(-0.5, 0.5))
                if wheels
                else g.lathe([(0.022, 0), (0.020, 0.03)], (X, y, 0), "rubber", 9, cap=(1, 1))
            )
            [g.lathe([(0.0205, z - 0.013), (0.022, z), (0.0205, z + 0.013)], (X, y, 0), m, 9) for z in (0.40, h - 0.16)]
            [
                blot(
                    g,
                    (X, y + s * 0.0163, z),
                    (0, s, 0),
                    q.uniform(0.007, 0.014),
                    "rust_spot" if k % 2 else "bare_steel",
                    7,
                    k + int(z * 9),
                    1.9,
                )
                for k, z in enumerate((h - 0.08, 0.50, 0.33, 0.22))
            ]
    for x in (-1, 1):
        X = x * (W / 2 - 0.03)
        g.box((0.004, L - 0.06, 0.05), (X, 0, 0.41), m, cut=0.7)
        g.box((0.026, L - 0.06, 0.004), (X - x * 0.012, 0, 0.387), m, cut=0.7)
        chips(
            g,
            (X + x * 0.002, 0.2 - L / 2, 0.435),
            (X + x * 0.002, L / 2 - 0.2, 0.435),
            (0, 0, 1),
            (x, 0, 0),
            7,
            0.03,
            0,
            seed=x + 3,
        )
    [
        g.pipe(
            [(-W / 2 + 0.04, -L / 2 + 0.14 + 0.20 * i, 0.415), (W / 2 - 0.04, -L / 2 + 0.14 + 0.20 * i, 0.415)],
            0.004,
            "steel_worn",
            4,
            cap=False,
        )
        for i in range(min(10, int((L - 0.2) / 0.2)))
    ]
    [
        g.pipe([(x, -L / 2 + 0.05, 0.411), (x, L / 2 - 0.05, 0.411)], 0.0025, "steel_worn", 3, cap=False)
        for x in (-0.3, -0.15, 0, 0.15, 0.3)
    ]
    return W / 2 - 0.05, -L / 2 + 0.045, L / 2 - 0.045


def mattress(g, hw, y0, y1, z0, top, m="mattress_fabric", stripes=True):
    xs = [-hw, -hw + 0.015, -hw + 0.05] + [-hw + 0.05 + (2 * hw - 0.1) * i / 8 for i in range(1, 8)] + [hw - 0.05, hw - 0.015, hw]
    ys = [y0, y0 + 0.015, y0 + 0.05] + [y0 + 0.05 + (y1 - y0 - 0.1) * i / 14 for i in range(1, 14)] + [y1 - 0.05, y1 - 0.015, y1]
    T = lambda x, y: top(x, y) - 0.028 * min(
        1, max(0, 1 - (hw - abs(x)) / 0.05) ** 2 + max(0, 1 - min(y - y0, y1 - y) / 0.05) ** 2
    )
    g.strip([[(x, y, T(x, y)) for x in xs] for y in ys], m, True)
    zm = (z0 + top(hw, 0)) / 2
    for sx in (-1, 1):
        g.strip(
            [[(sx * (hw + 0.006 * math.sin(k * 1.1)), y, z) for k, y in enumerate(ys)][::-sx] for z in (z0, zm)]
            + [[(sx * hw, y, T(hw, y)) for y in ys][::-sx]],
            m,
            True,
        )
    for sy, yy in ((-1, y0), (1, y1)):
        g.strip([[(x, yy, z) for x in xs][::-sy] for z in (z0, zm)] + [[(x, yy, T(x, yy)) for x in xs][::-sy]], m, True)
    [
        g.pipe(
            fillet(
                [
                    (-hw - 0.003, y0 - 0.003, z),
                    (hw + 0.003, y0 - 0.003, z),
                    (hw + 0.003, y1 + 0.003, z),
                    (-hw - 0.003, y1 + 0.003, z),
                ],
                0.03,
                3,
                True,
            ),
            0.005,
            "linen_fabric",
            4,
            closed=True,
        )
        for z in (z0 + 0.008, top(hw, 0) - 0.026)
    ]
    if stripes:
        [
            g.strip(
                [[(x - 0.005, y, T(x, y) + 0.0012), (x + 0.005, y, T(x, y) + 0.0012)] for y in ys[2:-2]], "stripe_blue_fabric"
            )
            for x in [(-0.36 + 0.09 * i) for i in range(9)]
            if abs(x) < hw - 0.03
        ]
        [
            (
                g.quad(
                    (sx * (hw + 0.008), y - 0.004, z0 + 0.02),
                    (sx * (hw + 0.008), y + 0.004, z0 + 0.02),
                    (sx * (hw + 0.002), y + 0.004, T(hw, y) - 0.012),
                    (sx * (hw + 0.002), y - 0.004, T(hw, y) - 0.012),
                    "stripe_blue_fabric",
                )
                if sx > 0
                else g.quad(
                    (sx * (hw + 0.008), y + 0.004, z0 + 0.02),
                    (sx * (hw + 0.008), y - 0.004, z0 + 0.02),
                    (sx * (hw + 0.002), y - 0.004, T(hw, y) - 0.012),
                    (sx * (hw + 0.002), y + 0.004, T(hw, y) - 0.012),
                    "stripe_blue_fabric",
                )
            )
            for sx in (-1, 1)
            for y in [-0.85 + 0.12 * i for i in range(15)]
        ]
    return T


def pillow(g, cx, cy, w, d, z, h=0.10, m="linen_fabric", dent=0.03, nx=12, ny=8, seed=3):
    f = lambda a: max(0, 1 - abs(a) ** 3.0)
    P = lambda i, j, k: (
        cx - w / 2 + w * i / nx + 0.012 * (1 - abs(2 * j / ny - 1) ** 2) * (2 * i / nx - 1),
        cy - d / 2 + d * j / ny,
        z
        + k * h * (f(2 * i / nx - 1) * f(2 * j / ny - 1)) ** 0.5
        - (dent * math.exp(-(((i - nx / 2) / 2.6) ** 2) - ((j - ny / 2) / 2.2) ** 2) if k == 1 else 0)
        + 0.006 * nz(i * 0.8, j * 0.9, seed) * (k == 1),
    )
    g.strip([[P(i, j, 1) for i in range(nx + 1)] for j in range(ny + 1)], m, True)
    g.strip([[P(i, j, -0.10) for i in range(nx + 1)][::-1] for j in range(ny + 1)], m, True)


def strapset(g, hw, y, top, open_=False, seed=0, m="canvas_dark_fabric", w=0.055, side=1):
    """Canvas strap over the mattress with leather ends and a buckle, looped round the side rails."""
    up = lambda x: top(max(-hw + 0.02, min(hw - 0.02, x)), y) + 0.006
    if not open_:
        P = (
            [(-hw - 0.030, y, 0.40), (-hw - 0.032, y, 0.47), (-hw - 0.012, y, up(-hw) - 0.030), (-hw + 0.03, y, up(-hw) + 0.002)]
            + [(x, y, up(x) + 0.004 * math.sin(x * 20)) for x in (-0.25, -0.12, 0, 0.12, 0.25)]
            + [(hw - 0.03, y, up(hw) + 0.002), (hw + 0.012, y, up(hw) - 0.030), (hw + 0.032, y, 0.47), (hw + 0.030, y, 0.40)]
        )
        band(g, P, (0, -w, 0), 0.004, m, True)
        x = 0.10 * side
        band(
            g,
            [(x - 0.10, y, up(x) + 0.005), (x, y, up(x) + 0.007), (x + 0.10, y, up(x) + 0.005)],
            (0, -w * 0.8, 0),
            0.004,
            "strap_leather",
        )
        buckle(g, (x - 0.055, y, up(x) + 0.011), (1, 0, 0), (0, 1, 0), w * 0.95, 0.034)
        [
            g.lathe([(0.003, 0), (0.003, 0.0006)], (x + 0.02 + 0.022 * i, y, up(x) + 0.0072), "black_crackle", 6, cap=(0, 1))
            for i in range(3)
        ]
    else:
        P = [
            (side * (hw + 0.030), y, 0.40),
            (side * (hw + 0.032), y, 0.47),
            (side * (hw + 0.012), y, up(hw) - 0.030),
            (side * (hw - 0.03), y, up(hw) + 0.002),
            (side * 0.25, y + 0.02, up(0.25) + 0.003),
            (side * 0.12, y + 0.05, up(0.12) + 0.002),
        ]
        band(g, P, (0, -w * side, 0), 0.004, m, True)
        buckle(g, (side * 0.10, y + 0.052, up(0.1) + 0.004), (side, -0.2, 0), (0.2, 1, 0), w * 0.95, 0.034)
        P = [
            (-side * (hw + 0.030), y, 0.40),
            (-side * (hw + 0.033), y, 0.46),
            (-side * (hw + 0.026), y, 0.40),
            (-side * (hw + 0.028), y + 0.012, 0.24),
            (-side * (hw + 0.02), y + 0.02, 0.13),
        ]
        band(g, P, (0, w * side, 0), 0.004, "strap_leather", True)


def stain(cx, cy, rx, ry, k=1.0, col=(0.62, 0.50, 0.34), zmax=0.9):
    aged(
        lambda p, n, s, c: (
            lerp(
                c,
                (c[0] * col[0], c[1] * col[1], c[2] * col[2]),
                max(
                    0,
                    min(
                        0.8, k * 1.5 * math.exp(-(((p.x - cx) / rx) ** 2) - ((p.y - cy) / ry) ** 2) * (0.7 + nz(p.x * 9, p.y * 9))
                    ),
                ),
            )
            if s == 11 and p.z < zmax and n.z > 0.4
            else None
        )
    )


def resample(P, n):
    """Closed loop -> n points at equal distances."""
    P = [V3(p) for p in P]
    P.append(P[0])
    D = [0]
    for a, b in zip(P, P[1:]):
        D.append(D[-1] + (b - a).length)
    out = []
    i = 0
    for k in range(n):
        d = D[-1] * k / n
        while D[i + 1] < d:
            i += 1
        out.append(P[i] + (P[i + 1] - P[i]) * ((d - D[i]) / max(1e-9, D[i + 1] - D[i])))
    return out


def ball(g, c, r, m, n=12, k=7, sq=(1, 1, 1), bump=0.0, seed=0, R=None):
    """Stuffed or worn round thing, squeezed by sq."""
    rows = []
    c = V3(c)
    for i in range(k + 1):
        t = math.pi * i / k
        row = []
        for j in range(n):
            a = 2 * math.pi * j / n
            q = 1 + bump * nz(math.cos(a) * 2 + seed, math.sin(a) * 2, i * 0.9)
            p = V3(
                (
                    max(1e-4, math.sin(t)) * math.cos(a) * r * sq[0] * q,
                    max(1e-4, math.sin(t)) * math.sin(a) * r * sq[1] * q,
                    -math.cos(t) * r * sq[2] * q,
                )
            )
            row.append(tuple(c + (R @ p if R else p)))
        rows.append(row)
    g.strip(rows, m, True, True)


# ---------------------------------------------------------------- smaller files: normals in 4 bytes, colours in 8 (nothing else changes)
def pack(path):
    import json, struct
    import numpy as np

    b = open(path, "rb").read()
    L = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20 : 20 + L])
    bin_ = b[28 + L :]
    job = {}
    for m in j["meshes"]:
        for p in m["primitives"]:
            for k in ("NORMAL", "COLOR_0"):
                a = p["attributes"].get(k)
                if a is not None and j["accessors"][a]["componentType"] == 5126:
                    job[j["accessors"][a]["bufferView"]] = (k, a)
    out = bytearray()
    done_ = 0
    for i, v in enumerate(j["bufferViews"]):
        d = bin_[v.get("byteOffset", 0) : v.get("byteOffset", 0) + v["byteLength"]]
        if i in job:
            k, a = job[i]
            A = j["accessors"][a]
            n = A["count"]
            q = 3 if A["type"] == "VEC3" else 4
            f = np.frombuffer(d, "<f4").reshape(n, q)[:, :3]
            if k == "NORMAL":
                o = np.zeros((n, 4), "<i1")
                o[:, :3] = np.rint(np.clip(f, -1, 1) * 127)
                A["componentType"] = 5120
                v["byteStride"] = 4
            else:
                o = np.zeros((n, 4), "<u2")
                o[:, :3] = np.rint(np.clip(f, 0, 1) * 65535)
                A["componentType"] = 5123
                v["byteStride"] = 8
            A["normalized"] = True
            A["type"] = "VEC3"
            A.pop("min", None)
            A.pop("max", None)
            d = o.tobytes()
            done_ = 1
        while len(out) % 4:
            out.append(0)
        v["byteOffset"] = len(out)
        v["byteLength"] = len(d)
        out += d
    if not done_:
        return
    while len(out) % 4:
        out.append(0)
    j["buffers"][0]["byteLength"] = len(out)
    for k in ("extensionsUsed", "extensionsRequired"):
        j[k] = sorted(set(j.get(k, [])) | {"KHR_mesh_quantization"})
    t = json.dumps(j, separators=(",", ":")).encode()
    t += b" " * (-len(t) % 4)
    open(path, "wb").write(
        struct.pack("<4sIIII", b"glTF", 2, 28 + len(t) + len(out), len(t), 0x4E4F534A)
        + t
        + struct.pack("<II", len(out), 0x004E4942)
        + bytes(out)
    )


_done1 = done


def done(g, name, budget, **k):
    _done1(g, name, budget, **k)
    f = f"{ROOT}/public/models/{name}.glb"
    pack(f)
    print("MODEL packed", name, os.path.getsize(f) // 1024, "KB")
