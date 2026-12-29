"""Small parts used by every model of the Labs. Not a model."""

import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "buildings"))
from _kit import *
import common

rnd = random.Random(3)
C = [
    ("top_black", "22262A", "gloss"),
    ("cab_grey", "8C9490", "gloss"),
    ("cab_green", "5E7A6A", "gloss"),
    ("cab_blue", "40627A", "gloss"),
    ("cream", "CFC5A8", "gloss"),
    ("enamel", "DAD8CC", "gloss"),
    ("amber_glass", "3E2110", "gloss"),
    ("green_glass", "1E3B2C", "gloss"),
    ("clear_jar", "A9BDBE", "gloss"),
    ("liquid_a", "6C7A34", "gloss"),
    ("liquid_b", "7A3A1C", "gloss"),
    ("stripe_yellow_paint", "C79A2C", "matte"),
    ("red_paint", "9C2F26", "gloss"),
    ("vinyl_red_leather", "6E2A24", "gloss"),
    ("vinyl_black_leather", "25272A", "gloss"),
    ("mattress_fabric", "B7B09A", "matte"),
    ("sheet_fabric", "C9C6BC", "matte"),
    ("strap_leather", "4B3020", "matte"),
    ("screen_glass", "0B1512", "gloss"),
    ("screen_ink_glow", "2E8F55", "glow"),
    ("lamp_red_glow", "FF2A1C", "glow"),
    ("lamp_green_glow", "4CFF7A", "glow"),
    ("lamp_amber_glow", "FFB050", "glow"),
    ("tube_glow", "E8F2FF", "glow"),
    ("tube_off_glass", "9AA09E", "gloss"),
    ("dial_face", "E4DEC8", "gloss"),
    ("flesh_a", "8E3A3C", "gloss"),
    ("flesh_b", "B4615A", "gloss"),
    ("flesh_dark", "2A1416", "gloss"),
    ("steel_worn", "7C8489", "metal"),
    ("paint_door", "4C6656", "gloss"),
    ("paint_sealed", "5B6358", "gloss"),
    ("book_a", "5B2A26", "matte"),
    ("book_b", "2B3E55", "matte"),
    ("book_c", "5D5636", "matte"),
    ("book_d", "32423A", "matte"),
    ("carton", "9A7B52", "matte"),
]


def new(ao=0.5):
    start(ao)
    rnd.seed(3)
    for n, h, k in C:
        mat(n, h, k)
    return G()


ONLY = [k for k in os.environ.get("ONLY", "").split(",") if k]


def done(g, name, budget, parts=(), **k):
    if g.d:
        g.obj(name)
    finish(name, budget=budget, samples=24, views=k.pop("views", ("front",)), **k)


def run(table):
    bad = []
    for f in table:
        if not ONLY or f.__name__ in ONLY:
            try:
                f()
            except Exception:
                import traceback

                print("MODEL FAILED", f.__name__)
                traceback.print_exc()
                bad.append(f.__name__)
    if bad:
        sys.exit(1)


def bottle(g, x, y, z, r, h, m, cap="plastic_black", label=True):
    g.lathe(
        [(r * 0.96, 0), (r, 0.006), (r, h * 0.62), (r * 0.8, h * 0.74), (r * 0.38, h * 0.84), (r * 0.36, h * 0.92)],
        (x, y, z),
        m,
        9,
        cap=(1, 1),
    )
    g.lathe([(r * 0.46, h * 0.90), (r * 0.46, h)], (x, y, z), cap, 8, cap=(0, 1))
    if label:
        g.lathe([(r * 1.02, h * 0.18), (r * 1.02, h * 0.5)], (x, y, z), "paper", 9)


def knob(g, at, m="steel", r=0.012, l=0.03, ax="Y", s=-1):
    g.lathe(
        (
            [(r * 0.5, 0), (r * 0.5, s * l * 0.6), (r, s * l * 0.65), (r, s * l)]
            if s > 0
            else [(r, s * l), (r, s * l * 0.65), (r * 0.5, s * l * 0.6), (r * 0.5, 0)]
        ),
        at,
        m,
        8,
        ax,
        cap=(1, 1),
    )


def gauge(g, at, r=0.05, point=None):
    if point is not None:
        a = math.radians(point)
        c, s = math.cos(a), math.sin(a)
        X, Y, Z = at
        g.add(
            [
                (X - s * r * 0.05 - c * r * 0.2, Y - 0.0215, Z + c * r * 0.05 - s * r * 0.2),
                (X + s * r * 0.05 - c * r * 0.2, Y - 0.0215, Z - c * r * 0.05 - s * r * 0.2),
                (X + c * r * 0.8, Y - 0.0215, Z + s * r * 0.8),
            ],
            [(0, 1, 2)],
            "ink_red",
        )
        g.lathe([(r * 0.13, -0.023), (r * 0.1, -0.0245), (0, -0.0245)][::-1], at, "black_crackle", 8, "Y")
    x, y, z = at
    g.lathe([(r, -0.03), (r * 1.12, -0.03), (r * 1.12, 0)], (x, y, z), "steel_dark", 14, "Y")
    g.lathe([(r, -0.018), (r, -0.016)], (x, y, z), "dial_face", 14, "Y", cap=(1, 0))
    for k in range(9):
        a = math.radians(225 - k * 33.75)
        c, s = math.cos(a), math.sin(a)
        g.quad(
            (x + c * r * 0.72 - s * 0.002, y - 0.0195, z + s * r * 0.72 + c * 0.002),
            (x + c * r * 0.72 + s * 0.002, y - 0.0195, z + s * r * 0.72 - c * 0.002),
            (x + c * r * 0.92 + s * 0.002, y - 0.0195, z + s * r * 0.92 - c * 0.002),
            (x + c * r * 0.92 - s * 0.002, y - 0.0195, z + s * r * 0.92 + c * 0.002),
            "ink",
        )


def needle(name, at, r, a=215):
    q = G()
    x, y, z = at
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    q.add(
        [
            (x - s * 0.003, y - 0.022, z + c * 0.003),
            (x + s * 0.003, y - 0.022, z - c * 0.003),
            (x + c * r * 0.8, y - 0.022, z + s * r * 0.8),
        ],
        [(0, 1, 2), (2, 1, 0)],
        "red_paint",
    )
    q.obj(name, (x, y - 0.022, z))


def drawer(g, x, y, z, w, h, m, handle="steel"):
    g.box((w, 0.018, h), (x, y, z), m, b=0.004)
    g.box((min(0.14, w * 0.5), 0.012, 0.018), (x, y - 0.028, z + h * 0.12), handle, b=0.003)
    [g.box((0.012, 0.022, 0.012), (x + s * min(0.06, w * 0.2), y - 0.016, z + h * 0.12), handle) for s in (-1, 1)]


def paper(g, x, y, z, a=0, w=0.21, h=0.297, m="paper", lines=7):
    c, s = math.cos(a), math.sin(a)
    f = lambda u, v, k=0: (x + c * u - s * v, y + s * u + c * v, z + k)
    g.quad(f(-w / 2, -h / 2), f(w / 2, -h / 2), f(w / 2, h / 2), f(-w / 2, h / 2), m)
    for k in range(lines):
        e = h * 0.40 - k * h * 0.105
        q = w * (0.42 if k % 3 else 0.20)
        g.quad(
            f(-w * 0.42, e - 0.004, 0.0008),
            f(q, e - 0.004, 0.0008),
            f(q, e + 0.002, 0.0008),
            f(-w * 0.42, e + 0.002, 0.0008),
            "ink",
        )


# ---------------------------------------------------------------- colours added for the second set
for _c in [
    ("bare_steel", "B4B9BC", "metal"),
    ("steel_edge", "8E9598", "metal"),
    ("rust_spot", "6B4028", "matte"),
    ("rust_stain", "7A4A2C", "matte"),
    ("chrome_bright", "C9CED1", "metal"),
    ("brass_bright", "B79A58", "metal"),
    ("black_crackle", "1B1D1F", "gloss"),
    ("grey_hammer_paint", "7B8789", "gloss"),
    ("cream_dark_paint", "B3A886", "gloss"),
    ("jar_flint_glass", "84928C", "gloss"),
    ("red_worn_paint", "6E241E", "gloss"),
    ("glass_dark_ink", "10161A", "gloss"),
    ("mirrorface_ink", "9FB0B8", "metal"),
    ("saline_ink", "A3B4B4", "gloss"),
    ("archive_carton", "7F7058", "matte"),
    ("archive_lid_carton", "8A7B60", "matte"),
    ("paper_white", "E6E1D2", "matte"),
    ("paper_old", "D8CBA8", "matte"),
    ("paper_green", "BFD0B4", "matte"),
    ("paper_blue", "B4C4CE", "matte"),
    ("paper_pink", "DDB9AE", "matte"),
    ("paper_yellow", "E3D28C", "matte"),
    ("paper_brown", "B08F5E", "matte"),
    ("paper_dark", "8F8468", "matte"),
    ("card_red", "A23B30", "matte"),
    ("card_blue", "3C5E7E", "matte"),
    ("card_green", "4D6B52", "matte"),
    ("card_black", "2A2B2C", "matte"),
    ("card_grey", "8D8F89", "matte"),
    ("cork_carton", "A37B4B", "matte"),
    ("ink", "2B2C31", "matte"),
    ("ink_soft", "4A4A4C", "matte"),
    ("ink_blue", "2C4378", "matte"),
    ("ink_red", "A62B22", "matte"),
    ("ink_green", "3C6A48", "matte"),
    ("ink_stamp", "7C3A66", "matte"),
    ("ink_coffee", "8A6236", "matte"),
    ("ink_coffee_thin", "B99B6C", "matte"),
    ("ink_shoe", "77705F", "matte"),
    ("ink_line", "8F9AA0", "matte"),
    ("print_sky", "8FA9B6", "matte"),
    ("print_hill", "5E7566", "matte"),
    ("print_hill_far", "7E9596", "matte"),
    ("print_tree", "33473B", "matte"),
    ("print_white", "E4E8E8", "matte"),
    ("print_skin", "C9A58A", "matte"),
    ("print_dark", "3A3C40", "matte"),
    ("print_mid", "85857F", "matte"),
    ("print_light", "C8C6BC", "matte"),
    ("wax_black_ink", "26221F", "matte"),
    ("wax_red_ink", "B33A2C", "matte"),
    ("wax_yellow_ink", "D9AE33", "matte"),
    ("wax_blue_ink", "3A62A3", "matte"),
    ("wax_green_ink", "4A7D45", "matte"),
    ("wax_brown_ink", "7A4C2B", "matte"),
    ("wax_pink_ink", "D08A80", "matte"),
    ("linen_fabric", "C9C6BC", "matte"),
    ("tape_clear_paper", "CDBD8A", "matte"),
    ("coat_fabric", "D3D1C6", "matte"),
    ("coat_fabric_dark", "A9A598", "matte"),
    ("strap_canvas_fabric", "6E6A52", "matte"),
    ("vinyl_green_leather", "3E5A4C", "gloss"),
    ("bakelite_plastic", "1C1713", "gloss"),
    ("mesh_steel", "5E676C", "metal"),
    ("ink_stain", "6B5A3C", "matte"),
    ("dust_ink", "B9B3A4", "matte"),
    ("water_plain_ink", "2D2A25", "gloss"),
    ("fluff_paper", "CFC9B8", "matte"),
    ("butt_paper", "C9A46C", "matte"),
    ("ash_ink", "8C8A86", "matte"),
    ("sticker_yellow_paint", "D0A530", "gloss"),
    ("sticker_white_paint", "DEDCD2", "gloss"),
    ("exit_green_paint", "2F6A4B", "gloss"),
    ("exit_glow_off", "B9C4B4", "gloss"),
]:
    if _c[0] not in [k[0] for k in C]:
        C.append(_c)

# ---------------------------------------------------------------- age: colours of single points, laid on after the shading is baked
_TINT = {}
_AGE = []


def tint(p, c):
    _TINT[tuple(p)] = c


def aged(f):
    _AGE.append(f)  # f(world position, normal, surface number, colour) -> new colour or None


import _kit

_pose = _kit._pose
_text0 = G.text


def _text(
    s,
    body,
    size,
    at,
    m="paint_cream",
    rot=(math.pi / 2, 0, 0),
    depth=0.008,
    bold=0.0,
    spacing=1.0,
    res=1,
    align="CENTER",
    back=False,
):
    """Blender's own bold spoils the letter M (it folds over itself): set such words in runs, the M without the extra weight."""
    if not bold or "M" not in body or "\n" in body:
        return _text0(s, body, size, at, m, rot, depth, bold, spacing, res, align, back)
    ex = lambda t: _text0(G(), t, size, (0, 0, 0), m, (0, 0, 0), 0, 0, spacing, 1, "LEFT")
    H = ex("H")
    import re

    runs = re.findall(r"M+|[^M]+", body)
    W = [ex(r + "H") - H for r in runs]
    tot = sum(W)
    x = {"CENTER": -tot / 2, "LEFT": 0, "RIGHT": -tot}[align]
    R = Euler(rot).to_matrix()
    for r, w in zip(runs, W):
        _text0(
            s,
            r,
            size,
            tuple(Vector(at) + R @ Vector((x, 0, 0))),
            m,
            rot,
            depth,
            0 if r[0] == "M" else bold,
            spacing,
            res,
            "LEFT",
            back,
        )
        x += w
    return tot


G.text = _text
_paint0 = common._paint


def _paint(objs, ao, samples, ground):
    _paint0(objs, ao, samples, ground)
    from mathutils import kdtree

    kd = None
    if _TINT:
        K = list(_TINT)
        kd = kdtree.KDTree(len(K))
        [kd.insert(k, i) for i, k in enumerate(K)]
        kd.balance()
    if not kd and not _AGE:
        return
    for o in objs:
        me = o.data
        M = o.matrix_world
        A = me.color_attributes["Color"].data
        U = me.uv_layers["surface"].data
        W = [M @ v.co for v in me.vertices]
        T = [None] * len(W)
        if kd:
            for i, p in enumerate(W):
                q, ix, d = kd.find(p)
                if d < 2e-5:
                    T[i] = _TINT[K[ix]]
        for p in me.polygons:
            for li in p.loop_indices:
                vi = me.loops[li].vertex_index
                c = A[li].color
                c = [c[0], c[1], c[2]]
                ch = False
                if T[vi]:  # paper and print: take back most of the baked shade, ink lying on a sheet is no corner
                    o_ = 1 - U[li].uv[1]
                    k = (0.80 + 0.20 * min(1, o_ * 1.05)) / (0.38 + 0.62 * min(1, o_ * 1.05))
                    c = [a * b * k for a, b in zip(c, T[vi])]
                    U[li].uv = (U[li].uv[0], (1 - o_) * 0.3)
                    ch = True
                if (
                    _AGE
                    and p.material_index < len(me.materials)
                    and me.materials[p.material_index].name not in ("k_glow", "k_glass")
                ):
                    s = int(U[li].uv[0] + 0.02)
                    for f in _AGE:
                        r = f(W[vi], p.normal, s, c)
                        if r:
                            c = r
                            ch = True
                if ch:
                    A[li].color = (*[max(0, min(1, x)) for x in c], 1)


common._paint = _paint


def lerp(a, b, t):
    return [x + (y - x) * t for x, y in zip(a, b)]


DUST = (0.30, 0.275, 0.235)
MUD = (0.055, 0.045, 0.034)


def dusty(k=0.35, low=0.0, lowk=0.6, sc=3.0):
    """Eleven years of dust on everything that faces up; dirt near the floor up to height `low`."""

    def f(p, n, s, c):
        if s in (15,):
            return None
        kk = k * (0.45 if s in (11, 12, 13) else 1)
        r = None
        if n.z > 0.7:
            t = kk * (0.55 + 0.9 * (nz(p.x * sc, p.y * sc, p.z) + 0.3))
            r = lerp(c, DUST, max(0, min(0.8, t)))
        if low and p.z < low:
            t = lowk * (1 - p.z / low) * (0.7 + 0.6 * nz(p.x * 5, p.y * 5, p.z * 5))
            r = lerp(r or c, MUD, max(0, min(0.85, t)))
        return r

    aged(f)


_start0 = start


def new(ao=0.5, dust=0.30, low=0.12):
    _TINT.clear()
    _AGE.clear()
    _pose.clear()
    _start0(ao)
    rnd.seed(3)
    for n, h, k in C:
        mat(n, h, k)
    if dust or low:
        dusty(dust, low)
    return G()


# ---------------------------------------------------------------- wear and small parts
def _on(v):
    v = Vector(v)
    return v.normalized()


def chips(g, a, b, n1, n2, k=6, s=0.012, bev=0.004, m="bare_steel", seed=0, both=True):
    """Paint knocked off along an edge a-b between the faces n1 and n2 (bev: width of the edge's bevel)."""
    q = random.Random(seed * 7 + k)
    a, b = Vector(a), Vector(b)
    d = b - a
    L = d.length
    u = d / L
    n1, n2 = _on(n1), _on(n2)
    e = 0.0006
    for i in range(k):
        l = min(L * 0.45, s * q.uniform(0.6, 2.6))
        t = q.uniform(l / 2, L - l / 2)
        c = a + u * t
        mm = m if q.random() < 0.75 else "rust_spot"
        A, B = c - u * l / 2, c + u * l / 2
        x1, x2 = A - n2 * bev + n1 * e, B - n2 * bev + n1 * e
        y1, y2 = A - n1 * bev + n2 * e, B - n1 * bev + n2 * e
        F = [(x1, y1, y2, x2)]
        for p, r, nn in ((x1, x2, n2), (y2, y1, n1)):
            if not both and nn is n1:
                continue
            w = r - p
            F.append(
                (
                    p,
                    r,
                    r - w * q.uniform(0.02, 0.2) - nn * s * q.uniform(0.1, 0.55),
                    p + w * q.uniform(0.3, 0.6) - nn * s * q.uniform(0.25, 0.9),
                    p + w * q.uniform(0.02, 0.2) - nn * s * q.uniform(0.1, 0.55),
                )
            )
        for f in F:
            nn = (f[1] - f[0]).cross(f[2] - f[0])
            g.add(f if nn.dot(n1 + n2) > 0 else f[::-1], [tuple(range(len(f)))], mm)


def boxchips(g, size, at, k=5, s=0.012, bev=0.004, seed=0, edges="tftltrflfr", m="bare_steel"):
    """chips on the front/top edges of a box: tf top-front, tl/tr top-side, fl/fr front-side, bf bottom-front."""
    x, y, z = [h / 2 for h in size]
    X, Y, Z = at
    P = lambda a, b, c: (X + a * x, Y + b * y, Z + c * z)
    f, t, l, r, bt = (0, -1, 0), (0, 0, 1), (-1, 0, 0), (1, 0, 0), (0, 0, -1)
    E = {
        "tf": (P(-1, -1, 1), P(1, -1, 1), t, f),
        "tl": (P(-1, -1, 1), P(-1, 1, 1), t, l),
        "tr": (P(1, -1, 1), P(1, 1, 1), t, r),
        "fl": (P(-1, -1, -1), P(-1, -1, 1), f, l),
        "fr": (P(1, -1, -1), P(1, -1, 1), f, r),
        "bf": (P(-1, -1, -1), P(1, -1, -1), bt, f),
    }
    for i in range(0, len(edges), 2):
        a, b, n1, n2 = E[edges[i : i + 2]]
        chips(g, a, b, n1, n2, k, s, bev, m, seed + i)


def basis(n):
    n = _on(n)
    r = Vector((0, 0, 1)).cross(n) if abs(n.z) < 0.9 else Vector((1, 0, 0))
    r.normalize()
    return r, n.cross(r), n


def screw(g, at, n=(0, -1, 0), r=0.004, m="steel", slot=None, h=None):
    ex, ey, nn = basis(n)
    at = Vector(at)
    h = h or r * 0.45
    k = 7
    q = (at.x * 37 + at.z * 51 + at.y * 13) % 3.14
    V = [at + (ex * math.cos(j * 2 * math.pi / k) + ey * math.sin(j * 2 * math.pi / k)) * r for j in range(k)] + [
        at + nn * h + (ex * math.cos(j * 2 * math.pi / k) + ey * math.sin(j * 2 * math.pi / k)) * r * 0.72 for j in range(k)
    ]
    g.add(V, [(j, (j + 1) % k, (j + 1) % k + k, j + k) for j in range(k)] + [tuple(range(k, 2 * k))], m)
    u, v = ex * math.cos(q) + ey * math.sin(q), -ex * math.sin(q) + ey * math.cos(q)
    c = at + nn * (h + 0.0003)
    g.add(
        [
            c - u * r * 0.62 - v * r * 0.13,
            c + u * r * 0.62 - v * r * 0.13,
            c + u * r * 0.62 + v * r * 0.13,
            c - u * r * 0.62 + v * r * 0.13,
        ],
        [(0, 1, 2, 3)],
        slot or "black_crackle",
    )


def blot(g, at, n, r, m="ink_stain", k=9, seed=0, sq=1.0, lift=0.0008, rot=0.0):
    q = random.Random(seed)
    ex, ey, nn = basis(n)
    c, s = math.cos(rot), math.sin(rot)
    ex, ey = ex * c + ey * s, -ex * s + ey * c
    at = Vector(at) + nn * lift
    g.add(
        [
            at + (ex * math.cos(j * 2 * math.pi / k) + ey * math.sin(j * 2 * math.pi / k) * sq) * r * q.uniform(0.65, 1.15)
            for j in range(k)
        ],
        [tuple(range(k))],
        m,
    )


def drip(g, at, n, L, w=0.006, m="rust_stain", seed=0, lift=0.0007):
    """A stain that ran down a standing face."""
    q = random.Random(seed)
    ex, ey, nn = basis(n)
    at = Vector(at) + nn * lift
    rows = []
    for i in range(6):
        t = i / 5
        ww = w * (1 - 0.75 * t) * q.uniform(0.7, 1.25)
        x = w * 0.5 * (q.random() - 0.5)
        rows.append([at - ey * L * t + ex * (x - ww / 2), at - ey * L * t + ex * (x + ww / 2)])
    g.strip(rows[::-1], m)


def plug(g, at, d, m="plastic_black", s=1.0):
    """Mains plug at the end of a cable, pointing along d."""
    d = _on(d)
    at = Vector(at)
    g.pipe([at, at + d * 0.012 * s, at + d * 0.018 * s, at + d * 0.042 * s], 0.006 * s, m, 7)
    g.pipe([at + d * 0.018 * s, at + d * 0.044 * s], 0.014 * s, m, 8)
    ex = basis(d)[0]
    [
        g.pipe([at + d * 0.042 * s + ex * x * s, at + d * 0.062 * s + ex * x * s], 0.0024 * s, "brass_bright", 5)
        for x in (-0.0065, 0.0065)
    ]


def cable(g, pts, r=0.004, m="rubber", n=5, k=4):
    """Smooth lead through points."""
    P = [Vector(p) for p in pts]
    out = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for j in range(k):
            t = j / k
            out.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))
    out.append(P[-1])
    g.pipe(out, r, m, n)


def plaque(g, at, w, h, s, size=None, m="sticker_white_paint", tm="ink", n=2, t=0.0015, bold=0.02):
    """Name plate facing -Y with real letters and little screws."""
    x, y, z = at
    g.box((w, t, h), (x, y - t / 2, z), m)
    L = s.split("\n")
    size = size or min(h / len(L) * 0.62, w / (max(len(l) for l in L) * 0.62 + 0.6))
    for i, l in enumerate(L):
        g.text(l, size, (x, y - t - 0.0004, z + ((len(L) - 1) / 2 - i) * size * 1.25), tm, depth=0, bold=bold, res=1)
    if n:
        [screw(g, (x + a * (w / 2 - 0.006), y - t, z), (0, -1, 0), 0.0028, "steel") for a in (-1, 1)]


def tape(g, at, ex, ey, w, h, m="tape_clear_paper", lift=0):
    at, ex, ey = Vector(at), Vector(ex), Vector(ey)
    k = ex.cross(ey) * lift
    g.add([at + ex * a * w / 2 + ey * b * h / 2 + k for a, b in ((-1, -1), (1, -1), (1.03, 1), (-0.97, 1))], [(0, 1, 2, 3)], m)


# ---------------------------------------------------------------- letters from single strokes: typewriter and handwriting for a few triangles each
_F = {
    "A": "022842 1434",
    "B": "02083847463505 3544433202",
    "C": "4738180703123243",
    "D": "02082846442202",
    "E": "42020848 0535",
    "F": "020848 0535",
    "G": "47381807031232434525",
    "H": "0208 4248 0545",
    "I": "1232 1838 2228",
    "J": "4843321203",
    "K": "0208 480542",
    "L": "080242",
    "M": "0208254842",
    "N": "02084248",
    "O": "180703123243473818",
    "P": "02083847463505",
    "Q": "180703123243473818 2442",
    "R": "02083847463505 2542",
    "S": "473818070615354443321203",
    "T": "0848 2822",
    "U": "080312324348",
    "V": "082248",
    "W": "0812273248",
    "X": "0248 0842",
    "Y": "082548 2522",
    "Z": "08480242",
    "a": "16364542 44140312 1243",
    "b": "0802 0516364543321203",
    "c": "4536160503123243",
    "d": "4842 4536160503123243",
    "e": "04444536160503123243",
    "f": "382722 1636",
    "g": "4641301001 4536160503123243",
    "h": "0802 0516364542",
    "i": "1626 2622 2829 1232",
    "j": "2621100 2829",
    "k": "0802 460442",
    "l": "182822 1232",
    "m": "0602 05162522 25364542",
    "n": "0602 0516364542",
    "o": "160503123243453616",
    "p": "0600 0516364543321203",
    "q": "4640 4536160503123243",
    "r": "0602 04152636",
    "s": "45361605143443321203",
    "t": "28233243 1636",
    "u": "0603123243 4642",
    "v": "062246",
    "w": "0612253246",
    "x": "0246 0642",
    "y": "0622 4610",
    "z": "06460242",
    "0": "180703123243473818",
    "1": "172822 1232",
    "2": "07183847450242",
    "3": "07183847463515 354443321203",
    "4": "380444 3832",
    "5": "480805354443321203",
    "6": "4738180703123243443505",
    "7": "084822",
    "8": "180706153546473818 150403123243443515",
    "9": "0312324347381807061545",
    ".": "2223",
    ",": "2312",
    ":": "2223 2526",
    ";": "2312 2526",
    "-": "1535",
    "/": "0248",
    "(": "38262432",
    "(": "38262432",
    ")": "18262412",
    "'": "2927",
    '"': "1917 3937",
    "!": "2824 2322",
    "?": "07183847452524 2322",
    "+": "2327 0545",
    "=": "0444 0646",
    "%": "0248 08180717 3342",
    "#": "1228 3238 0444 0646",
    "*": "2428 0838 0838",
    "&": "42081838 0412 3245",
    "_": "0242",
    ">": "084502",
    "<": "480542",
    "~": "05162536",
}
_F["a"] = "16364542 441403123243"
_F["j"] = "26211001 2829"
_F["*"] = "2428 0547 0745"
_F["%"] = "0248 0817 3342"
_H = {
    "a": "4536160503123243 4642",
    "1": "172822",
    "I": "2822",
    "l": "2822",
    "i": "2622 2829",
    "j": "26211001 2829",
    "t": "28233243 1737",
    "f": "48382721 1636",
}


def _glyph(ch, hand=False):
    return [
        [(int(p[i]), int(p[i + 1]) - 2) for i in range(0, len(p) - 1, 2)]
        for p in (_H.get(ch) if hand and ch in _H else _F.get(ch, "")).split()
    ]


def strokes(s, size, mono=True, wob=0.0, slant=0.0, q=None, wide=0.80):
    """-> (list of polylines in metres, width). size: height of a capital."""
    u = size / 6
    out = []
    x = 0
    q = q or random.Random(len(s))
    for ch in s:
        g_ = _glyph(ch, slant > 0)
        w = 4
        if not mono and ch != " " and g_:
            lo = min(a for p in g_ for a, _ in p)
            w = max(a for p in g_ for a, _ in p) - lo
            g_ = [[(a - lo, b) for a, b in p] for p in g_]
        dy = q.uniform(-1, 1) * wob * 0.5
        for p in g_:
            out.append(
                [
                    ((x + a * wide + slant * b + q.uniform(-1, 1) * wob * 0.35) * u, (b + dy + q.uniform(-1, 1) * wob * 0.35) * u)
                    for a, b in p
                ]
            )
        x += (w * wide + 1.7) if not mono else 6 * wide
        if ch == " " and not mono:
            x -= 1.2 * wide
    return out, x * u


def ribbon(P, t):
    """2-D polyline -> (points left, points right) of a band of width t."""
    k = len(P)
    V = [Vector((a, b)) for a, b in P]
    V = [v for i, v in enumerate(V) if i == 0 or (v - V[i - 1]).length > 1e-7]
    k = len(V)
    if k < 2:
        return [], []
    closed = (V[0] - V[-1]).length < 1e-7 and k > 3
    A = []
    B = []
    for i, p in enumerate(V):
        a = (p - V[i - 1]).normalized() if i else (p - V[-2]).normalized() if closed else None
        b = (V[i + 1] - p).normalized() if i < k - 1 else (V[1] - p).normalized() if closed else None
        d = (a or b) + (b or a)
        d = d.normalized() if d.length > 1e-3 else (a or b)
        n = Vector((-d.y, d.x))
        q = 1 / max(0.5, abs(d.dot(b or a)))
        A.append(p + n * t / 2 * q)
        B.append(p - n * t / 2 * q)
    if a is not None and not closed:
        A[-1] += V[-1] * 0
    return A, B


class Sheet:
    """A sheet of paper (or any printed plate) somewhere in space. u to the right, v up, both from the middle; curl(u,v) lifts it off."""

    def __init__(s, g, o, ex, ey, w, h, curl=None, seed=0, old=0.25):
        s.g = g
        s.o = Vector(o)
        s.ex = _on(ex)
        s.ey = _on(ey)
        s.n = s.ex.cross(s.ey)
        s.w, s.h = w, h
        s.curl = curl
        s.q = random.Random(seed)
        s.old = old
        s.l = 0.0004
        s.seed = seed

    def P(s, u, v, l=0.0):
        p = s.o + s.ex * u + s.ey * v + s.n * (l + (s.curl(u, v) if s.curl else 0))
        _TINT.setdefault(tuple(p), (1, 1, 1))
        return p

    def tone(s, u, v):
        e = min(s.w / 2 - abs(u), s.h / 2 - abs(v))
        k = s.old * (max(0, 1 - e / 0.02) * 0.9 + max(0, 0.4 + 1.3 * nz(u * 22 + s.seed * 3.1, v * 22, s.seed)) * 0.6)
        return (1 - 0.35 * k, 1 - 0.50 * k, 1 - 0.85 * k)

    def body(s, m="paper_white", nu=None, nv=None, cut=None, back=None):
        """cut(u,v)->(u,v): bends the outline (torn edges)."""
        nu = nu or (6 if s.curl else 3)
        nv = nv or (8 if s.curl else 4)
        rows = []
        for j in range(nv + 1):
            r = []
            for i in range(nu + 1):
                u, v = s.w * (i / nu - 0.5), s.h * (j / nv - 0.5)
                if cut:
                    u, v = cut(u, v)
                p = s.P(u, v)
                tint(tuple(p), s.tone(u, v))
                r.append(p)
            rows.append(r)
        if s.curl and not cut:  # from here on ink lies on the real, faceted sheet
            H = [[(r[i] - s.o).dot(s.n) for i in range(nu + 1)] for r in rows]

            def on(u, v):
                a = max(0, min(nu - 1e-6, (u / s.w + 0.5) * nu))
                b = max(0, min(nv - 1e-6, (v / s.h + 0.5) * nv))
                i, j = int(a), int(b)
                a -= i
                b -= j
                return max(
                    (H[j][i] * (1 - a) + H[j][i + 1] * a) * (1 - b) + (H[j + 1][i] * (1 - a) + H[j + 1][i + 1] * a) * b,
                    (
                        H[j][i] * (1 - a - b) + H[j][i + 1] * a + H[j + 1][i] * b
                        if a + b < 1
                        else H[j + 1][i + 1] * (a + b - 1) + H[j + 1][i] * (1 - a) + H[j][i + 1] * (1 - b)
                    ),
                    (
                        H[j][i] * (1 - a) + H[j][i + 1] * (a - b) + H[j + 1][i + 1] * b
                        if a >= b
                        else H[j][i] * (1 - b) + H[j + 1][i] * (b - a) + H[j + 1][i + 1] * a
                    ),
                )

            s.curl = on
            s.l += 0.0003
        s.g.strip(rows, m, bool(s.curl))
        return s

    def ink(s, P, t=0.0005, m="ink", l=None):
        l = s.l if l is None else l
        if s.curl:  # follow the bend
            Q = [P[0]]
            for a, b in zip(P, P[1:]):
                n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 0.045 + 0.8))
                Q += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(1, n + 1)]
            P = Q
        A, B = ribbon(P, t)
        if len(A) < 2:
            return
        k = len(A)
        s.g.add(
            [s.P(p.x, p.y, l) for p in B] + [s.P(p.x, p.y, l) for p in A],
            [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)],
            m,
            bool(s.curl),
        )

    def rule(s, u0, v0, u1, v1, t=0.0004, m="ink_soft"):
        s.ink([(u0, v0), (u1, v1)], t, m)

    def frame(s, u0, v0, u1, v1, t=0.0005, m="ink_soft"):
        [
            s.rule(*k, t, m)
            for k in ((u0 - t / 2, v0, u1 + t / 2, v0), (u0 - t / 2, v1, u1 + t / 2, v1), (u0, v0, u0, v1), (u1, v0, u1, v1))
        ]

    def fill(s, ps, m, l=None):
        s.g.add([s.P(u, v, (s.l if l is None else l)) for u, v in ps], [tuple(range(len(ps)))], m)

    def rect(s, u0, v0, u1, v1, m, l=None):
        s.fill([(u0, v0), (u1, v0), (u1, v1), (u0, v1)], m, l)

    def type(
        s,
        t,
        u,
        v,
        size=0.0032,
        m="ink",
        gap=1.75,
        bold=0.115,
        mono=True,
        wob=0.10,
        slant=0.0,
        align="L",
        wide=0.80,
        rot=0.0,
        l=None,
    ):
        """Typed text, lines split at \\n. v: base of the first line. Returns v of the next line."""
        for ln in t.split("\n"):
            P, w = strokes(ln, size, mono, wob, slant, s.q, wide)
            x = u - (w / 2 if align == "C" else w if align == "R" else 0)
            c, sn = math.cos(rot), math.sin(rot)
            for p in P:
                s.ink([(x + (a * c - b * sn), v + (a * sn + b * c)) for a, b in p], size * bold, m, l)
            v -= size * gap
        return v

    def hand(s, t, u, v, size=0.006, m="ink_blue", gap=1.6, bold=0.10, wob=0.75, slant=0.18, rot=0.0, align="L", wide=0.8):
        return s.type(t, u, v, size, m, gap, bold, False, wob, slant, align, wide, rot)

    def head(s, t, size, u, v, m="ink", bold=0.015, align="CENTER", res=2):
        k = G()
        w = k.text(t, size, (0, 0, 0), m, rot=(0, 0, 0), depth=0, bold=bold, res=res, align=align)
        for (mm, sm), (V, F) in k.d.items():
            s.g.add([s.P(u + p[0], v + p[1], s.l) for p in V], F, mm)
        return w

    def ring(s, u, v, r, t=0.003, m="ink_coffee", a0=0.0, a1=6.0, k=26, l=0.0002):
        for i in range(k):
            if s.q.random() < 0.12:
                continue
            a, b = a0 + (a1 - a0) * i / k, a0 + (a1 - a0) * (i + 1) / k
            f = t * s.q.uniform(0.5, 1.3)
            s.fill(
                [
                    (u + r * math.cos(a), v + r * math.sin(a)),
                    (u + (r + f) * math.cos(a), v + (r + f) * math.sin(a)),
                    (u + (r + f) * math.cos(b), v + (r + f) * math.sin(b)),
                    (u + r * math.cos(b), v + r * math.sin(b)),
                ],
                m,
                l,
            )

    def table(s, u, v, cols, rows, rh=0.007, size=0.0028, m="ink", hand=(), line="ink_soft", head=True):
        """cols: widths; rows: lists of words. v: top edge. Columns in `hand` are filled in by pen."""
        W = sum(cols)
        n = len(rows)
        [s.rule(u, v - rh * i, u + W, v - rh * i, 0.0004 if i not in (0, 1, n) else 0.0006, line) for i in range(n + 1)]
        x = u
        for c in [0] + list(cols):
            x += c
            s.rule(x, v, x, v - rh * n, 0.0004, line)
        for i, r in enumerate(rows):
            x = u
            for j, t in enumerate(r):
                if t:
                    (
                        s.hand(t, x + size * 0.5, v - rh * (i + 1) + rh * 0.28, size * 1.15)
                        if (j in hand and i >= head)
                        else s.type(t, x + size * 0.5, v - rh * (i + 1) + rh * 0.30, size, m, bold=0.15 if i < head else 0.115)
                    )
                x += cols[j]
        return v - rh * n


def flat(g, x, y, z, a=0.0, w=0.21, h=0.297, curl=None, seed=0, old=0.25):
    return Sheet(
        g, (x, y, z), (math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0), w, h, curl, seed, old
    )  # lying on a table


def hung(g, x, z, y=-0.001, a=0.0, w=0.21, h=0.297, curl=None, seed=0, old=0.25):
    return Sheet(
        g, (x, y, z), (math.cos(a), 0, math.sin(a)), (-math.sin(a), 0, math.cos(a)), w, h, curl, seed, old
    )  # on a wall, facing -Y


def corner(w, h, cu, cv, r, k):
    """curl: the corner (cu,cv = -1/1) comes up over the last r metres by k."""

    def f(u, v):
        d = (u * cu - w / 2 + v * cv - h / 2) / 1.414 + r
        return k * (max(0, d) / r) ** 2

    return f


# ---------------------------------------------------------------- preview with the game's own photo textures, in a room
_TILE = [
    1,
    1.7,
    1.9,
    0.85,
    0.45,
    1.05,
    1.9,
    0.7,
    1.5,
    0.9,
    0.7,
    0.15,
    0.24,
    0.22,
    0.4,
    0.35,
    1.4,
    1.8,
    0.11,
    1.6,
    0.9,
    1.1,
    3.6,
    0.26,
]
_KC = [0, 0.5, 0.95, 1, 0.55, 0.95, 0.95, 0.85, 1, 1, 0.8, 0.7, 0.9, 0.8, 0.6, 0.7, 1, 0.8, 0.55, 0.55, 0.95, 0.8, 0.9, 0.9]
_KG = [0, 0, 0.5, 0.4, 0, 0.5, 0.5, 0.4, 0.7, 0.7, 0.7, 0, 0, 0.5, 0.4, 0, 0.5, 0, 0.2, 0, 0.85, 0.5, 0.3, 0.6]
STRIPS = os.environ.get("STRIPS", f"{ROOT}/public/textures")


class _S:
    def __init__(s, nt, k):
        s.nt, s.k = nt, k

    def op(s, o, b=None, c=None, r=False):
        n = s.nt.nodes.new("ShaderNodeMath")
        n.operation = o
        v = [s, b, c]
        if r:
            v = [b, s, c]
        for i, x in enumerate(v):
            if x is None:
                continue
            if isinstance(x, _S):
                s.nt.links.new(x.k, n.inputs[i])
            else:
                n.inputs[i].default_value = x
        return _S(s.nt, n.outputs[0])

    __add__ = lambda s, b: s.op("ADD", b)
    __radd__ = __add__
    __sub__ = lambda s, b: s.op("SUBTRACT", b)
    __rsub__ = lambda s, b: s.op("SUBTRACT", b, r=True)
    __mul__ = lambda s, b: s.op("MULTIPLY", b)
    __rmul__ = __mul__
    __truediv__ = lambda s, b: s.op("DIVIDE", b)

    def step(s, a, b):
        t = ((s - a) / (b - a)).op("MAXIMUM", 0.0).op("MINIMUM", 1.0)
        return t * t * (3 - 2 * t)


def _texture(m, k):
    nt = m.node_tree
    N_ = nt.nodes
    Lk = nt.links.new
    pr = N_["Principled BSDF"]
    n = len(_TILE)

    def sep(o):
        q = N_.new("ShaderNodeSeparateXYZ")
        Lk(o, q.inputs[0])
        return [_S(nt, x) for x in q.outputs]

    X, Y, Z = sep(N_.new("ShaderNodeTexCoord").outputs["Object"])
    a, b, c = sep(N_.new("ShaderNodeNewGeometry").outputs["Normal"])
    p = [X, Z, Y * -1]
    nn = [a, c, b]
    uv = N_.new("ShaderNodeUVMap")
    uv.uv_map = "surface"
    u, ao, _ = sep(uv.outputs[0])
    ao = 1 - ao
    sl = (u + 0.02).op("FLOOR")
    gr = (u + 0.02).op("FRACT")

    def pick(vals, sc):
        r = N_.new("ShaderNodeValToRGB")
        r.color_ramp.interpolation = "CONSTANT"
        e = r.color_ramp.elements
        while len(e) < len(vals):
            e.new(0.99)
        for i, v in enumerate(vals):
            e[i].position = i / 32
            e[i].color = (v / sc,) * 3 + (1,)
        Lk(((sl + 0.5) / 32).k, r.inputs[0])
        return _S(nt, r.outputs[0]) * sc

    fq = pick([1 / t for t in _TILE], 10.0)
    kc = pick(_KC, 1.0)
    kg = pick(_KG, 1.0)
    g4 = gr.op("GREATER_THAN", 0.4)
    g1 = gr.op("GREATER_THAN", 0.15) * (1 - g4)
    g0 = 1 - g4 - g1
    mix = lambda v: [v[0] * g0 + v[2] * g4 + v[1] * g1, v[1] * g0 + v[1] * g4 + v[0] * g1, v[2] * g0 + v[0] * g4 + v[2] * g1]
    p = [q * fq for q in mix(p)]
    w = [(q.op("ABSOLUTE") + 1e-4).op("POWER", 6.0) for q in mix(nn)]
    W = w[0] + w[1] + w[2]
    acc = {}
    for i, (s, t) in enumerate(((2, 1), (0, 2), (0, 1))):
        cb = N_.new("ShaderNodeCombineXYZ")
        Lk(p[s].op("FRACT").k, cb.inputs[0])
        Lk((1 - (sl + p[t].op("FRACT").op("MINIMUM", 0.998).op("MAXIMUM", 0.002)) / float(n)).k, cb.inputs[1])
        for f in ("surf_c", "surf_n", "surf_m"):
            im = N_.new("ShaderNodeTexImage")
            im.image = bpy.data.images.load(f"{STRIPS}/{f}.webp", check_existing=True)
            im.image.colorspace_settings.name = "Non-Color"
            Lk(cb.outputs[0], im.inputs[0])
            q = N_.new("ShaderNodeSeparateColor")
            Lk(im.outputs[0], q.inputs[0])
            for j in range(3):
                z = _S(nt, q.outputs[j]) * (w[i] / W)
                acc[f, j] = acc[f, j] + z if (f, j) in acc else z

    def noise_(sx, sy, sz, o=0.0):
        cb = N_.new("ShaderNodeCombineXYZ")
        [Lk((q * f + o).k, cb.inputs[i]) for i, (q, f) in enumerate(((X, sx), (Y, sy), (Z, sz)))]
        t = N_.new("ShaderNodeTexNoise")
        t.inputs["Detail"].default_value = 0
        Lk(cb.outputs[0], t.inputs[0])
        return (_S(nt, t.outputs[0]) - 0.5) * 1.6 + 0.5

    vc = N_.new("ShaderNodeVertexColor")
    vc.layer_name = "Color"
    q = N_.new("ShaderNodeSeparateColor")
    Lk(vc.outputs[0], q.inputs[0])
    col = [_S(nt, x) for x in q.outputs]
    C2 = [acc["surf_c", j] * acc["surf_c", j] for j in range(3)]
    det = [1 + (x * 2.5 - 1) * kc for x in C2]
    is_ = lambda a, b: sl.op("GREATER_THAN", a - 0.5) * sl.op("LESS_THAN", b + 0.5)
    man = is_(5, 10) + is_(20, 22)
    big = noise_(1.7, 1.7, 1.7, 3.0)
    wear = (big * 0.75 + 0.35 * noise_(7.0, 7.0, 7.0)).step(0.34, 0.72)
    kk = acc["surf_m", 0] * (0.25 + 0.75 * wear) * is_(8, 10)
    dirt = ((1 - ao) * 0.85 + noise_(3.1, 3.1, 3.1, 9.0) * 0.55).step(0.45, 1.05) * man * 0.75
    run = (
        noise_(9.0, 9.0, 0.9).step(0.62, 0.86)
        * noise_(1.3, 1.3, 1.3, 20.0).step(0.35, 0.6)
        * (1 - nn[1].op("ABSOLUTE").step(0.5, 0.9))
        * man
        * 0.7
    )
    out = []
    for j in range(3):
        x = col[j] * det[j] * (1 - kk) + C2[j] * (0.35 + 0.65 * ao) * kk
        x = x * (1 + ((0.42, 0.36, 0.30)[j] - 1) * dirt) * (1 + ((0.62, 0.36, 0.22)[j] - 1) * run)
        out.append(x)
    cb = N_.new("ShaderNodeCombineColor")
    [Lk(out[j].k, cb.inputs[j]) for j in range(3)]
    Lk(cb.outputs[0], pr.inputs["Base Color"])
    r0, me = KIND.get(k, (0.2, 0))
    Lk((r0 * (1 - kg) + acc["surf_n", 2] * kg).op("MAXIMUM", 0.05).k, pr.inputs["Roughness"])
    Lk((acc["surf_m", 1] * 0 + me * (1 - kk)).k, pr.inputs["Metallic"])
    bm = N_.new("ShaderNodeBump")
    bm.inputs["Strength"].default_value = 0.12
    bm.inputs["Distance"].default_value = 0.01
    Lk((acc["surf_m", 2] * sl.op("GREATER_THAN", 0.5)).k, bm.inputs["Height"])
    Lk(bm.outputs[0], pr.inputs["Normal"])


WALL = [False]
LOOKS = {
    "front": (0.55, -1, 0.38),
    "face": (0, -1, 0.0),
    "back": (-0.6, 1, 0.4),
    "left": (-0.75, -1, 0.3),
    "top": (0.02, -0.3, 1),
    "low": (0.5, -1, -0.35),
    "desk": (0.12, -1, 0.85),
}


def _studio(name, objs, views, look, dist, shots):
    for f in _pose:
        f()
    sc = bpy.context.scene
    bpy.context.view_layer.update()
    for o in sc.objects:
        if o.name.startswith("col_"):
            o.hide_render = True
    for k in KIND:
        if "k_" + k in bpy.data.materials:
            _texture(bpy.data.materials["k_" + k], k)
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    c = (lo + hi) / 2
    R = (hi - lo).length
    bk = bpy.data.materials.new("__b")
    bk.use_nodes = True
    bk.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.20, 0.20, 0.185, 1)

    def plane(vs):
        o = mesh("__b", vs, [(0, 1, 2, 3)])
        o.data.materials.clear()
        o.data.materials.append(bk)

    S_ = 60
    if WALL[0]:
        plane([(-S_, 0.0008, -S_), (S_, 0.0008, -S_), (S_, 0.0008, S_), (-S_, 0.0008, S_)])
    elif lo.z > -0.02:
        plane([(-S_, -S_, -0.0008), (S_, -S_, -0.0008), (S_, S_, -0.0008), (-S_, S_, -0.0008)])
    w = sc.world or bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.62, 0.72, 0.85, 1)
    bg.inputs[1].default_value = 0.38
    for e, cl, rot, an in ((2.6, (1, 0.97, 0.9), (38, 0, -34), 0.12), (0.8, (0.75, 0.85, 1), (70, 0, 60), 0.3)):
        l = bpy.data.lights.new("s", "SUN")
        l.energy = e
        l.color = cl
        l.angle = an
        o = link(bpy.data.objects.new("s", l))
        o.rotation_euler = [math.radians(a) for a in rot]
    cam = bpy.data.cameras.new("c")
    co = link(bpy.data.objects.new("c", cam))
    sc.camera = co
    cam.clip_end = 500
    cam.clip_start = 0.005
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.eevee.taa_render_samples = 32
    sc.render.resolution_x = 1200
    sc.render.resolution_y = 900
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    jobs = []
    for v in views:
        d = Vector(LOOKS[v]).normalized()
        ce = Vector(look) if look else c
        r = 0.02
        rt = d.cross(Vector((0, 0, 1)))
        rt = (rt if rt.length > 1e-3 else Vector((1, 0, 0))).normalized()
        up = rt.cross(d)
        for p in pts:
            q = p - ce
            r = max(r, q.dot(d) + max(abs(q.dot(rt)) / 0.36, abs(q.dot(up)) / 0.265))
        jobs.append((v, ce + d * (dist or r * 1.04), ce, None, 1, 45))
    for lab, pos, tgt, clip, fr, lens in jobs + list(shots):
        cam.lens = lens
        co.location = pos
        d = Vector(tgt) - Vector(pos)
        co.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = f"{ROOT}/art/previews/{name}_{lab}.png"
        bpy.ops.render.render(write_still=True)


common.render = _studio


def shot(lab, pos, tgt, lens=45):
    return (lab, pos, tgt, None, 1, lens)


def done(g, name, budget, parts=(), wall=False, **k):
    WALL[0] = wall
    if g.d:
        g.obj(name)
    if wall:
        k.setdefault("ground", False)
    finish(name, budget=budget, samples=24, views=k.pop("views", ("front",)), **k)
    print(
        "MODEL size",
        name,
        " x ".join(f"{b-a:.3f}" for a, b in zip(*_span())),
        "m;",
        os.path.getsize(f"{ROOT}/public/models/{name}.glb") // 1024,
        "KB",
    )


def _span():
    P = [
        o.matrix_world @ v.co
        for o in bpy.context.scene.objects
        if o.type == "MESH" and not o.name.startswith(("col_", "__"))
        for v in o.data.vertices
    ]
    return [min(p[i] for p in P) for i in range(3)], [max(p[i] for p in P) for i in range(3)]


# ---------------------------------------------------------------- shared by the furniture and the instruments
def rloop(w, d, r, z, cx=0.0, cy=0.0, k=3):
    """Rounded rectangle, counter-clockwise."""
    r = min(r, w / 2 - 1e-4, d / 2 - 1e-4)
    P = []
    for a, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for i in range(k + 1):
            t = math.pi / 2 * (a + i / k)
            P.append((cx + sx * (w / 2 - r) + r * math.cos(t), cy + sy * (d / 2 - r) + r * math.sin(t), z))
    return P


def crumple(g, x, y, z, r, sd, m="paper_white", n=8, k=6, sq=0.85):
    q = random.Random(sd)
    V = []
    for i in range(k):
        for j in range(n):
            t = math.pi * i / (k - 1)
            p = 2 * math.pi * j / n + i * 0.5
            e = r * q.uniform(0.70, 1.12)
            V.append((x + e * math.sin(t) * math.cos(p), y + e * math.sin(t) * math.sin(p), z + e * math.cos(t) * sq))
    g.add(
        V,
        [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(k - 1) for j in range(n)],
        m,
    )


def label(g, x, y, z, r, w, h, lines, size=0.007, m="paper_white", a=0.0, seed=1, old=0.6, tm="ink", nu=6):
    """Paper stuck round a bottle, facing -Y (turned by a)."""
    c, s_ = math.cos(a), math.sin(a)
    s = Sheet(
        g,
        (x + s_ * r * 1.03, y - c * r * 1.03, z),
        (c, s_, 0),
        (0, 0, 1),
        w,
        h,
        lambda u, v: -(r - math.sqrt(max(1e-9, r * r * 1.06 - min(u * u, r * r * 0.98))) + 0.03 * r),
        seed,
        old,
    )
    s.body(m, nu, 2)
    n = len(lines)
    for i, t in enumerate(lines):
        sz = min(size, w * 0.80 / (len(t) * 0.80 * 0.92 + 0.1))
        s.type(t, 0, h * 0.5 - (i + 0.5) * h / n - sz * 0.45, sz, tm, mono=False, align="C", wob=0.05, bold=0.16)
    return s


CHEM = (
    ("ETHANOL", "95 %"),
    ("ACETONE",),
    ("IODINE", "TINCTURE"),
    ("SALINE", "0.9 %"),
    ("GLYCERIN",),
    ("AMMONIA", "25 %"),
    ("FORMALIN", "10 %"),
    ("ETHER", "NO FLAME"),
    ("DISTILLED", "WATER"),
    ("SILVER", "NITRATE"),
    ("SODIUM", "CHLORIDE"),
)


def jar(g, x, y, z, r, h, m, txt, a=0.0, cap_="bakelite_plastic", fill=None, seed=1, tm="ink", n=11, nu=6):
    g.lathe(
        [
            (r * 0.90, 0),
            (r, 0.005),
            (r, h * 0.60),
            (r * 0.93, h * 0.68),
            (r * 0.60, h * 0.77),
            (r * 0.42, h * 0.81),
            (r * 0.42, h * 0.86),
        ],
        (x, y, z),
        m,
        n,
        cap=(1, 0),
    )
    g.lathe(
        [(r * 0.50, h * 0.855), (r * 0.50, h * 0.875), (r * 0.46, h * 0.88), (r * 0.46, h * 0.985), (r * 0.40, h)],
        (x, y, z),
        cap_,
        9,
        cap=(1, 1),
    )
    label(
        g,
        x,
        y,
        z + h * 0.31,
        r,
        r * 1.50,
        h * 0.36,
        txt,
        0.0090,
        ("paper_white", "paper_old", "paper_yellow")[seed % 3],
        a,
        seed,
        tm=tm,
        nu=nu,
    )


def card(
    g,
    x,
    z,
    y,
    w,
    h,
    s,
    size=None,
    m="paper_white",
    tm="ink",
    a=0.0,
    hand=False,
    seed=1,
    old=0.5,
    bold=0.15,
    screws=0,
    al="C",
    gap=1.55,
):
    """Small label or plate facing -Y with its lines of text; m=None writes straight on the surface."""
    L = s.split("\n")
    n = len(L)
    S_ = hung(g, x, z, y - (0.0006 if m else 0), a, w, h, None, seed, old)
    if m:
        S_.body(m, 2, 1)
    size = size or min(
        h * 0.80 / (n * gap - gap + 1), w * 0.88 / (max(sum(0.72 if c in "I1 .," else 0.84 for c in l) for l in L) + 0.05)
    )
    v = ((n - 1) * gap * size - size) / 2
    u = 0 if al == "C" else -w * 0.44
    for i, l in enumerate(L):
        (
            S_.hand(l, u, v - i * gap * size, size, tm, bold=max(0.10, bold * 0.8), align=al)
            if hand
            else S_.type(l, u, v - i * gap * size, size, tm, mono=False, align=al, bold=bold, wob=0.0)
        )
    if screws:
        [screw(g, (x + k * (w / 2 - 0.005), y - 0.0008, z), (0, -1, 0), 0.0026, "steel") for k in (-1, 1)]
    return S_


def holder(g, x, y, z, s, w=0.075, h=0.032, hand=False, seed=1, m="steel_worn"):
    """Label frame on a drawer front (at y, facing -Y) with a card in it."""
    [g.box((w + 0.010, 0.004, 0.005), (x, y - 0.002, z + k * (h / 2 + 0.002)), m) for k in (-1, 1)]
    g.box((0.005, 0.004, h + 0.008), (x - w / 2 - 0.002, y - 0.002, z), m)
    g.box((0.005, 0.004, h + 0.008), (x + w / 2 + 0.002, y - 0.002, z), m)
    return card(g, x, z, y - 0.0012, w, h, s, None, ("paper_white", "paper_old")[seed % 2], hand=hand, seed=seed)


def flatcard(g, x, y, z, w, h, s, size, a=0.0, m="paper_white", tm="ink", hand=False, seed=1, old=0.5):
    S_ = flat(g, x, y, z, a, w, h, None, seed, old)
    S_.body(m, 2, 1)
    L = s.split("\n")
    n = len(L)
    for i, l in enumerate(L):
        v = (n - 1) * 0.8 * size - size / 2 - i * 1.6 * size
        S_.hand(l, -w * 0.44, v, size, tm) if hand else S_.type(l, 0, v, size, tm, mono=False, align="C", bold=0.15, wob=0)
    return S_


def streaks(g, x0, x1, z, y, k, L, w=0.008, m="rust_stain", seed=0):
    q = random.Random(seed)
    [
        drip(g, (q.uniform(x0, x1), y, z), (0, -1, 0), L * q.uniform(0.4, 1.2), w * q.uniform(0.6, 1.4), m, seed * 31 + i)
        for i in range(k)
    ]
