"""Mid-1980s estate car, worn, no brand. Front -Y, driver on +X. Real size 4.79 x 1.71 x 1.46, wheelbase 2.64."""

import sys, os

sys.path.insert(0, os.path.dirname(__file__))
from _carkit import *

reset()
ao_reach(0.16)
FAST = "--fast" in sys.argv
# ---------- colours ----------
M = lambda n, h, k="matte": mat(n, h, k)
M("body", "1B3238", "paint")
M("bodyin", "1C2224")
M("black", "1F2224", "gloss")
M("rub", "25282A")
M("tyre", "26282A")
M("under", "121415")
M("bright", "9DA3A6", "metal")
M("alu", "9EA4A6", "metal")
M("wheelp", "8F9496", "metal")
M("refl", "D3D8DA", "metal")
M("lens", "A9AEAE", "gloss")
M("flute", "C9CDCB", "gloss")
M("red_lens", "6A1F1D", "gloss")
M("red_dark", "431615", "gloss")
M("clear_lens", "8E8D86", "gloss")
M("smoke_lens", "6B6454", "gloss")
M("snowc", "C6D1DE")
M("scut", "25292B")
M("platec", "A3A196")
M("mirrorf", "D9E2E8", "mirror")
M("slat", "2E3234", "gloss")
M("void", "0B0C0D")
M("dash", "726E69", "leather")
M("dtop", "938E86")
M("dash2", "75726D")
M("face", "3F4143")
M("knob", "2B2D30", "gloss")
M("knobp", "83868A", "gloss")
M("mark", "C9C7BC")
M("thread", "B9B1A0")
M("strip", "8E9293", "metal")
M("seat", "8B7B66", "leather")
M("seat2", "9C8C76", "cloth")
M("seatd", "6B6052")
M("head", "A7A399")
M("visor", "B2AEA3")
M("trim", "A19D96")
M("carpet", "7A7268", "cloth")
M("mat", "4A4B4B")
M("belt", "3A3B3D", "cloth")
M("dial", "15181B")
M("wheelr", "35373A", "leather")
M("hub", "6B6A6A")
M("flask", "5E7466", "gloss")
M("map1", "B9C2B0")
M("map2", "8FA3A0")
M("ticket", "D6D4C8")
M("lampglow", "DDEBFF", "glow")
M("dialglow", "B9CCD2", "glow")
M("telltale", "3A6B58", "glow")
BODY = []
INT = []
DOOR = []
DGL = []
WGL = []
LGL = []
LAMP = []
GLOW = []
FA, RA, WZ = -1.53, 1.11, 0.307
UP = lambda c: (0, 0, 1)
OUT = lambda c: (c.x, 0, (c.z - 0.75) * 0.6)
# ---------- skin of the sides: x as a function of (y, height) ----------
PL = [(0.15, 0.780), (0.22, 0.800), (0.32, 0.826), (0.44, 0.846), (0.56, 0.856), (0.66, 0.858), (0.72, 0.855)]
PU = [(0.72, 0.855), (0.78, 0.848), (0.84, 0.836), (0.89, 0.822), (0.93, 0.806)]
SK = 0.72  # soft crease under the rubbing strip


def T(y):
    return 0.935 - 0.118 * (max(0, -0.75 - y) / 1.5) ** 1.25  # bonnet line drops to the front


def flare(y, v):
    f = 0
    for c in (FA, RA):
        d = math.hypot(y - c, v - WZ)
        k = sm(1 - (d - 0.372) / 0.115)
        f = max(f, k * 0.021 * sm((v - 0.16) / 0.2))
    return f


def X(y, v):
    if v <= 0.93:
        x = cspline(PL, v) if v <= SK else cspline(PU, v)
    else:
        t = (v - 0.93) / 0.455
        x = 0.801 - 0.173 * t + 0.011 * math.sin(math.pi * min(1, max(0, t)))
    if y < -1.1:
        x -= 0.080 * ((-1.1 - y) / 1.15) ** 2.2
    if y > 1.3:
        x -= 0.042 * ((y - 1.3) / 0.95) ** 2
    return x + flare(y, v)


def side(s, off=0):
    return lambda y, v: (s * (X(y, v) + off), y, v)


def zs(y):
    return T(y) - 0.062


def wingpt(y, q):
    """Side, shoulder and wing top in one sweep. q: height up to .72, then stretched to the shoulder, .86-.94 round it, .94-1.16 inward."""
    if q <= 0.72:
        return Vector((X(y, q), y, q))
    z1 = zs(y)
    g = lambda q: X(y, 0.72 + (q - 0.72) * 1.0)
    if q <= 0.86:
        z = 0.72 + (q - 0.72) * (z1 - 0.72) / 0.14
        return Vector((X(y, min(0.90, 0.72 + (z - 0.72) * 0.86)), y, z))
    x1 = X(y, min(0.90, 0.72 + (z1 - 0.72) * 0.86))
    x2, z2 = x1 - 0.060, T(y) + 0.001
    if q <= 0.94:
        t = (q - 0.86) / 0.08
        a = (-0.012, 0.085)
        b = (-0.080, 0.012)
        h0, h1, h2, h3 = 2 * t**3 - 3 * t * t + 1, t**3 - 2 * t * t + t, 3 * t * t - 2 * t**3, t**3 - t * t
        return Vector((h0 * x1 + h1 * a[0] + h2 * x2 + h3 * b[0], y, h0 * z1 + h1 * a[1] + h2 * z2 + h3 * b[1]))
    t = (q - 0.94) / 0.22
    return Vector((x2 + (0.592 - x2) * t, y, z2 + 0.010 * t * (1 - 0.35 * t)))


def wing_f(s):
    return lambda y, q: (lambda p: (s * p.x, p.y, p.z))(wingpt(y, q))


def arc(cy, r, a0, a1, n):
    return [
        (cy + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), WZ + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
        for i in range(n + 1)
    ]


def scr(u, t):
    """Windscreen: u across -1..1, t up 0..1."""
    k = 1 - u * u
    b = Vector((0.765 * u, -0.800 - 0.16 * k, 0.922 + 0.012 * k))
    q = Vector((0.612 * u, -0.262 - 0.07 * k, 1.383 + 0.030 * k))
    p = b.lerp(q, t)
    p.y -= 0.012 * math.sin(math.pi * t)
    return p


def wingtop():
    r = []
    for q in (0.98, 1.04, 1.10, 1.16):
        y = -0.80
        for _ in range(4):
            y = scr(min(1, wingpt(y, q).x / 0.765), 0).y - 0.030
        r.append((y, q))
    return r


R = 0.372
wing = (
    [(-0.757, 0.205), (-0.765, 0.93)]
    + wingtop()
    + [(-2.236, 1.16), (-2.236, 0.862), (-2.128, 0.862), (-2.128, 0.50), (-2.10, 0.36), (-1.95, 0.29)]
    + arc(FA, R, 183, -14.8, 20)
)
fdoor = [(-0.750, 0.205), (-0.759, 0.915), (-0.735, 0.930), (-0.215, 1.375), (0.248, 1.375), (0.267, 0.925), (0.267, 0.205)]
fwin = [(-0.630, 0.955), (-0.195, 1.335), (0.212, 1.335), (0.228, 0.955)]
rdoor = [(0.273, 0.205), (0.273, 0.925), (0.254, 1.375), (1.022, 1.375), (1.065, 0.925), (1.065, 0.69)] + arc(
    RA, 0.386, 99, 195.4, 10
)
rwin = [(0.317, 0.955), (0.300, 1.335), (0.985, 1.335), (1.020, 0.955)]
quart = [
    (1.071, 0.925),
    (1.028, 1.375),
    (2.020, 1.375),
    (2.225, 0.925),
    (2.232, 0.900),
    (2.155, 0.898),
    (2.155, 0.50),
    (2.13, 0.40),
    (1.90, 0.36),
    (1.475, 0.29),
] + arc(RA, R, 2.6, 96, 11)
qwin = [(1.125, 0.955), (1.075, 1.335), (1.945, 1.335), (2.105, 0.955)]
YS = (
    [-2.18, -2.06]
    + [FA + k * 0.115 for k in range(-4, 5)]
    + [-0.9, -0.6, -0.42, -0.2, 0.05]
    + [0.45]
    + [RA + k * 0.115 for k in range(-4, 5)]
    + [1.72, 1.86, 2.02]
)
VS = [0.30, 0.41, 0.52, 0.62, 0.72, 0.82, 0.92]
WVS = VS[:-2] + [0.79, 0.86, 0.888, 0.914, 0.94, 1.05]
GVS = VS + [1.07, 1.22]


def cuts(p, ls, k):
    lo = min(q[k] for q in p)
    hi = max(q[k] for q in p)
    return [l for l in ls if lo + 0.012 < l < hi - 0.012]


def skin(nm, poly, win, s, f=None, vs=GVS):
    return skinpanel(
        nm, poly, [rounded(win, 0.035, 3)] if win else [], f or side(s), cuts(poly, YS, 0), cuts(poly, vs, 1), "body", want=OUT
    )


def window(nm, win, s, out, gl):
    """Black rubber frame that stands a little proud, then the pane."""
    a = dense(rounded(win, 0.035, 2), 0.30)
    g = lambda d, o: [side(s, o)(*p) for p in inset(a, d)]
    out.append(
        orient(loft(nm + "_seal", [g(-0.012, 0.0005), g(-0.010, 0.0055), g(0.010, 0.002), g(0.014, -0.014)], "black", 50), OUT)
    )
    b = inset(a, 0.012)
    gl.append(orient(surfpoly(nm + "_g", b, side(s, -0.008)), OUT))


def surfpoly(nm, b, f, m="glass"):
    return skinpanel(nm, b, [], f, (), cuts(b, [1.08, 1.21], 1), m, r=0, step=0.6)[0]


def ribbon(nm, pts, sec, s, off, m, f=None):
    """Moulding on the skin along (y, height): sec is a list of (out, up)."""
    P = [Vector((f or side(s, off))(y, v)) for y, v in pts]
    k = len(sec)
    vs = [(p.x + s * o, p.y, p.z + u) for p in P for o, u in sec]
    n = len(P)
    return orient(
        soft(
            mesh(
                nm,
                vs,
                [(i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1) for i in range(n - 1) for j in range(k - 1)]
                + [tuple(range(k)), tuple((n - 1) * k + j for j in reversed(range(k)))],
                m,
            ),
            40,
        ),
        lambda c: (s, 0, 0),
    )


STR = [(-0.006, -0.017), (0.007, -0.014), (0.010, -0.007), (0.010, 0.007), (0.007, 0.014), (-0.006, 0.017)]
BRI = [(0.009, -0.0045), (0.0125, -0.003), (0.0125, 0.003), (0.009, 0.0045)]


def strip(y0, y1, s):
    n = max(1, round(abs(y1 - y0) / 0.45))
    p = [(y0 + (y1 - y0) * i / n, 0.735) for i in range(n + 1)]
    return [ribbon("st", p, STR, s, 0, "black"), ribbon("st", p, BRI, s, 0, "bright")]


def handle(y, s):
    z = 0.812
    x = X(y, z)
    t = math.atan((X(y, 0.84) - X(y, 0.78)) / 0.06)
    q = (0, s * t, 0)
    fr = [(a, b) for a, b in squircle(0.158, 0.050, 12, 0.35)]
    W = lambda a, b, d: (s * (x + d + (b) * math.tan(t)), y + a, z + b)
    o = [
        loft(
            "hf",
            [
                [W(a, b, -0.002) for a, b in fr],
                [W(a * 0.985, b * 0.96, 0.0045) for a, b in fr],
                [W(a * 0.93, b * 0.80, 0.0045) for a, b in fr],
                [W(a * 0.90, b * 0.70, -0.009) for a, b in fr],
            ],
            "black",
            40,
            cap1=True,
        )
    ]
    o += [
        rb("hl", (0.010, 0.118, 0.021), (s * (x + 0.000), y, z + 0.004), "bright", q, 0.004),
        cyl("hk", 0.008, 0.004, (s * (X(y + 0.02, 0.765) + 0.001), y + 0.095 * 0 + 0.01, 0.765), "alu", (0, math.pi / 2, 0), 10),
    ]
    return [orient(o[0], lambda c: (s, 0, 0))] + o[1:]


for s in (1, -1):
    BODY += skin("wing", wing, None, s, wing_f(s), WVS)
    BODY += skin("quart", quart, qwin, s)
    window("qw", qwin, s, BODY, WGL)
    BODY += skin("rdoor", rdoor, rwin, s)
    window("rw", rwin, s, BODY, WGL)
    BODY += handle(0.94, s)
    D, G = (DOOR, DGL) if s == 1 else (BODY, WGL)
    D += skin("fdoor", fdoor, fwin, s)
    window("fw", fwin, s, D, G)
    D += handle(0.145, s)
    D += strip(-0.742, 0.260, s)
    BODY += strip(0.281, 1.058, s) + strip(1.078, 2.135, s) + strip(-2.118, -0.766, s)
    # belt moulding under the windows
    for y0, y1, L in ((-0.70, 0.262, D), (0.279, 1.060, BODY), (1.076, 2.19, BODY)):
        L.append(
            ribbon(
                "bm",
                [(y0 + (y1 - y0) * i / 3, 0.938) for i in range(4)],
                [(-0.004, -0.008), (0.006, -0.006), (0.006, 0.006), (-0.004, 0.008)],
                s,
                0.001,
                "black",
            )
        )
    # sill with its step
    BODY.append(
        orient(
            ext_y(
                "sill",
                [
                    (s * 0.800, 0.222),
                    (s * 0.806, 0.214),
                    (s * 0.802, 0.165),
                    (s * 0.770, 0.150),
                    (s * 0.70, 0.150),
                    (s * 0.70, 0.222),
                ],
                -1.165,
                0.735,
                "rub",
            ),
            lambda c: (s * (abs(c.x) - 0.74), 0, (c.z - 0.19) * 2),
        )
        if 0
        else rb("sill", (0.10, 1.90, 0.075), (s * 0.756, -0.215, 0.183), "rub", (0, 0, 0), 0.012)
    )
    # rolled arch lips and wheel wells
    for c in (FA, RA):
        A = arc(c, R - 0.001, 196, -16, 16)
        n = len(A)
        f = wing_f(s) if c == FA else side(s)
        P = [Vector(f(*p)) for p in A]
        nn = []
        vs = (
            P
            + [p + Vector((s * 0.002, -(p.y - c) * 0.022, -(p.z - WZ) * 0.022)) for p in P]
            + [p + Vector((-s * 0.030, -(p.y - c) * 0.03, -(p.z - WZ) * 0.03)) for p in P]
        )
        BODY.append(
            orient(
                soft(
                    mesh(
                        "lip",
                        vs,
                        [(k * n + i, k * n + i + 1, (k + 1) * n + i + 1, (k + 1) * n + i) for k in (0, 1) for i in range(n - 1)],
                        "body",
                    ),
                    60,
                ),
                lambda q: (s * 0.3, (c - q.y), WZ - q.z),
            )
        )
        C = arc(c, R + 0.004, 205, -25, 14)
        n = 15
        BODY.append(
            orient(
                soft(
                    mesh(
                        "well",
                        [(s * 0.80, y, z) for y, z in C] + [(s * 0.50, y, z) for y, z in C] + [(s * 0.50, c, 0.2)],
                        [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)] + [(n + i, n + i + 1, 2 * n) for i in range(n - 1)],
                        "under",
                    )
                ),
                lambda q: (s * 0.4, c - q.y, WZ - q.z),
            )
        )
        # mud flap
        y = c + R + 0.028
        BODY.append(rb("flap", (0.20, 0.010, 0.235), (s * 0.742, y + 0.012, 0.205), "rub", (math.radians(7), 0, 0), 0.004))
    # dark jambs behind the shut lines
    for ln in (
        [(-0.754, 0.2), (-0.762, 0.925)],
        [(0.270, 0.2), (0.270, 0.925), (0.251, 1.375)],
        [(1.068, 0.70), (1.068, 0.925), (1.025, 1.375)],
    ):
        for a, b in zip(ln, ln[1:]):
            f = side(s, -0.020)
            k = 4
            BODY.append(
                orient(
                    mesh(
                        "jamb",
                        [
                            f(a[0] + (b[0] - a[0]) * i / k + d, a[1] + (b[1] - a[1]) * i / k)
                            for i in range(k + 1)
                            for d in (-0.03, 0.03)
                        ],
                        [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(k)],
                        "under",
                    ),
                    OUT,
                )
            )


# fuel flap on the right rear wing, air outlets behind the side glass
def patch(s, poly, off, m, k=3, r=0.02, seg=1):
    return skinpanel(
        "patch", rounded(poly, r, k), [], side(s, off), (), (), m, r=0.0022, depth=0.004, step=0.20, seg=seg, want=OUT
    )


ff = [(1.62, 0.60), (1.62, 0.79), (1.80, 0.79), (1.80, 0.60)]
ff = [(y, z + 0.0) for y, z in ff]
BODY += patch(-1, [(1.665, 0.535), (1.665, 0.705), (1.835, 0.705), (1.835, 0.535)], 0.0006, "under", 4, 0.03) + patch(
    -1, [(1.6695, 0.5395), (1.6695, 0.7005), (1.8305, 0.7005), (1.8305, 0.5395)], 0.0032, "body", 4, 0.028
)
for s in (1, -1):
    BODY += patch(s, [(1.985, 0.785), (1.985, 0.850), (2.115, 0.850), (2.115, 0.785)], 0.003, "black", 2, 0.010)
    for i in range(6):
        y = 2.003 + i * 0.0188
        BODY.append(
            orient(
                mesh(
                    "lv",
                    [
                        side(s, 0.0045)(y, 0.795),
                        side(s, 0.0045)(y + 0.009, 0.795),
                        side(s, 0.0045)(y + 0.012, 0.840),
                        side(s, 0.0045)(y + 0.003, 0.840),
                    ],
                    [(0, 1, 2, 3)],
                    "void",
                ),
                OUT,
            )
        )
# ---------- windscreen, bonnet, cowl ----------
WS = [surf("ws", lambda a, t: scr((a * 2 - 1) * 0.968, 0.03 + 0.932 * t), 8, 4, "glass")]


def frame(u0, u1, t0, t1, m, o0, n, k=1):
    f = lambda a, t: scr(u0 + (u1 - u0) * a, t0 + (t1 - t0) * t) + Vector((0, -1, 0.62)).normalized() * (
        o0 * math.sin(math.pi * min(1, max(0, (t if abs(u1 - u0) > 0.5 else a)))) + 0.001
    )
    return surf("ring", f, n if abs(u1 - u0) > 0.5 else 3, 3 if abs(u1 - u0) > 0.5 else n, m)


BODY += [
    frame(-1, 1, -0.002, 0.040, "rub", 0.006, 14),
    frame(-1, 1, 0.952, 1.004, "black", 0.006, 14),
    frame(-1.004, -0.950, 0, 1, "black", 0.006, 7),
    frame(0.950, 1.004, 0, 1, "black", 0.006, 7),
]
FY = lambda x: -2.266 + 0.030 * (x / 0.585) ** 2  # front line in plan


def bz(x, y):
    w = 0.335 + 0.075 * max(0, min(1, (y + 2.27) / 1.35))
    return T(y) + 0.0062 + 0.020 * (1 - (x / 0.585) ** 2) + 0.011 * sm((w - abs(x)) / 0.028 + 0.5)


def bon(a, t):
    x = (a * 2 - 1) * 0.585
    y1 = scr(x / 0.765, 0).y - 0.112
    y0 = FY(x)
    y = y0 + (y1 - y0) * t
    return (x, y, bz(x, y))


BA = sorted(
    {0, 1} | {0.5 + k * d for k in (-1, 1) for d in (0, 0.1, 0.2, 0.27, 0.285, 0.30, 0.315, 0.33, 0.345, 0.36, 0.42, 0.47)}
)
BT = [0, 0.03, 0.10, 0.25, 0.45, 0.65, 0.83, 1]
BODY.append(orient(surf("bonnet", bon, BA, BT, "body"), UP))


def edge(nm, f, pts, out, r, depth, seg=3, m="body", want=None, flat=False):
    P = [Vector(f(*p)) for p in pts]
    N = []
    O = []
    for p, q in zip(pts, P):
        n = Vector((0, 0, 1)) if flat else fnormal(f, *p)
        n = -n if n.dot(Vector(want(q))) < 0 else n
        d = Vector(out)
        d = (d - n * d.dot(n)).normalized()
        N.append(n)
        O.append(d)
    return orient_soft(lip(nm, P, N, O, r, depth, m, seg, False))


def level(o, n, z):
    for v in list(o.data.vertices)[-n:]:
        v.co.z = z
    return o


BODY.append(
    level(
        edge(
            "nose",
            bon,
            [(a if 0 < a < 1 else abs(a - 0.001), 0.001) for a in BA],
            (0, -1, 0),
            0.020,
            0.052,
            4,
            want=UP,
            flat=True,
        ),
        len(BA),
        0.762,
    )
)
BODY += [
    edge("bs", bon, [(k, t if 0 < t < 1 else abs(t - 0.001)) for t in BT], (k * 2 - 1, 0, 0), 0.003, 0.02, 1, want=UP)
    for k in (0.001, 0.999)
] + [edge("br", bon, [(a if 0 < a < 1 else abs(a - 0.001), 0.999) for a in BA], (0, 1, 0), 0.004, 0.02, 1, want=UP)]
QS = [0.862, 0.875, 0.89, 0.905, 0.92, 0.94, 1.0, 1.08, 1.158]
for s in (1, -1):
    f = wing_f(s)
    BODY.append(
        level(
            edge(
                "wnose",
                f,
                [(-2.235, q) for q in QS],
                (0, -1, 0),
                0.020,
                0.050,
                4,
                want=lambda c: (s * max(0, abs(c.x) - 0.70) * 8, 0, 0.3),
            ),
            len(QS),
            0.752,
        )
    )
    BODY.append(
        orient(
            surf("gap", lambda a, t: (s * (0.578 + 0.022 * a), -2.25 + 1.36 * t, T(-2.25 + 1.36 * t) - 0.018), 1, 8, "under"), UP
        )
    )


def cow(a, t):
    x = (a * 2 - 1) * 0.600
    p = Vector((x, scr(x / 0.765, 0).y - 0.106, 0))
    p.z = bz(min(0.585, max(-0.585, x)), p.y) - 0.002
    q = scr(x / 0.765, -0.01)
    r = p.lerp(q, t)
    r.z -= 0.010 * math.sin(math.pi * t)
    return r


BODY.append(orient(surf("cowl", cow, 12, 4, "scut"), UP))
for s in (1, -1):
    for i in range(11):
        x = s * (0.175 + i * 0.0235)
        a = (x / 0.6 + 1) / 2
        BODY.append(
            orient(
                mesh(
                    "slot",
                    [
                        Vector(cow(a + da, t)) + Vector((0, 0, 0.0012))
                        for da, t in ((-0.004, 0.18), (0.004, 0.18), (0.004, 0.66), (-0.004, 0.66))
                    ],
                    [(0, 1, 2, 3)],
                    "void",
                ),
                UP,
            )
        )


# ---------- roof and tail ----------
def Yr(v):
    return cspline([(0.36, 2.262), (0.52, 2.280), (0.72, 2.279), (0.90, 2.262), (1.00, 2.222), (1.15, 2.157), (1.385, 2.050)], v)


def tail(x, v, off=0):
    xr = x / 0.80
    return (x, Yr(v) + 0.030 * (1 - xr * xr) + off, v)


RP = [(0, 0.0), (0.25, 0.004), (0.5, 0.013), (0.72, 0.026), (0.88, 0.042), (0.96, 0.056), (1, 0.075)]


def roof(a, t):
    u = a * 2 - 1
    yf = scr(u, 1).y - 0.004
    yr = 2.045 + 0.028 * (1 - u * u)
    y = yf + (yr - yf) * t
    e = max(0, 0.12 - t) / 0.12
    return (
        0.630 * u,
        y,
        1.460 - cspline(RP, abs(u)) - 0.030 * e * e * (1 - abs(u) ** 4) - 0.030 * max(0, (t - 0.88) / 0.12) ** 2,
    )


RA_ = [0, 0.02, 0.05, 0.12, 0.25, 0.5, 0.75, 0.88, 0.95, 0.98, 1]
BODY.append(orient(surf("roof", roof, RA_, [0, 0.025, 0.06, 0.12, 0.30, 0.50, 0.70, 0.88, 0.93, 0.965, 1], "body"), UP))
BODY.append(edge("rback", roof, [(min(0.999, max(0.001, a)), 0.999) for a in RA_], (0, 1, 0), 0.016, 0.030, 3, want=UP))
for s in (1, -1):
    # screen pillar
    def ap(a, t):
        q = side(s, -0.002)
        y0, z0 = (-0.745, 0.932)
        y1, z1 = (-0.222, 1.379)
        e = Vector(q(y0 + (y1 - y0) * t, z0 + (z1 - z0) * t))
        b = scr(s, t) + Vector((0, -0.004, 0.0025))
        p = b.lerp(e, a)
        n = Vector((s * 0.75, -0.55, 0.35))
        return p + n * 0.010 * math.sin(math.pi * a)

    BODY.append(orient(surf("apil", ap, 3, 7, "body"), lambda c: (s, -1, 0.5)))
    BODY.append(
        orient(
            surf(
                "apil2",
                lambda a, t: Vector(side(s, -0.002 - 0.016 * a)(-0.745 + 0.523 * t + 0.030 * a, 0.932 + 0.447 * t - 0.006 * a)),
                1,
                6,
                "under",
            ),
            lambda c: (s, -0.2, 0.3),
        )
    )
    BODY.append(
        tube(
            "gutter",
            [
                (s * 0.796, -0.812, 0.936),
                (s * 0.716, -0.52, 1.180),
                (s * 0.640, -0.268, 1.386),
                (s * 0.638, -0.20, 1.390),
                (s * 0.638, 0.9, 1.390),
                (s * 0.636, 2.02, 1.387),
            ],
            0.0075,
            "black",
            6,
        )
    )
    # roof rail on feet
    rz = 1.482
    BODY.append(
        limb(
            "rail",
            [
                (s * 0.545, 0.36, 1.425),
                (s * 0.545, 0.40, 1.470),
                (s * 0.545, 0.47, rz),
                (s * 0.545, 1.10, rz + 0.003),
                (s * 0.545, 1.76, rz - 0.006),
                (s * 0.545, 1.83, 1.462),
                (s * 0.545, 1.87, 1.415),
            ],
            [0.0125] * 7,
            "black",
            6,
        )
    )
    for y in (0.44, 1.11, 1.79):
        BODY.append(rb("rfoot", (0.034, 0.075, 0.05), (s * 0.545, y, 1.448), "black", (0, 0, 0), 0.002, 1))
    # rounded rear corner between side and tailgate
    gx = lambda v: cspline([(0.50, 0.712), (0.90, 0.712), (1.0, 0.676), (1.15, 0.624), (1.375, 0.548)], v)
    ye = lambda v: cspline([(0.50, 2.16), (0.88, 2.20), (0.925, 2.225), (1.15, 2.123), (1.375, 2.020)], v)

    def rc(a, v):
        p = Vector(side(s)(ye(v), v))
        q = Vector(tail(s * gx(v), v))
        L = (q - p).length * 0.9
        t = a
        h0, h1, h2, h3 = 2 * t**3 - 3 * t * t + 1, t**3 - 2 * t * t + t, 3 * t * t - 2 * t**3, t**3 - t * t
        m0 = Vector((0, L * 1.15, 0))
        m1 = Vector((-s * L * 1.15, 0, 0))
        return p * h0 + m0 * h1 + q * h2 + m1 * h3

    BODY.append(orient(surf("rcor", rc, 6, [0.898, 0.94, 1.0, 1.08, 1.17, 1.26, 1.34, 1.385], "body"), lambda c: (s, 1, 0)))
    BODY.append(orient(surf("rcor", lambda a, v: rc(a, v), 7, [0.50, 0.7, 0.9], "under"), lambda c: (s, 1, 0)))
gate = [
    (0.704, 0.500),
    (0.704, 0.90),
    (0.668, 1.0),
    (0.616, 1.15),
    (0.541, 1.366),
    (-0.541, 1.366),
    (-0.616, 1.15),
    (-0.668, 1.0),
    (-0.704, 0.90),
    (-0.704, 0.500),
]
gwin = [(0.600, 0.972), (0.508, 1.312), (-0.508, 1.312), (-0.600, 0.972)]
gw = rounded(gwin, 0.055, 4)
BK = lambda c: (0, 1, 0.1)


def gatef(x, v):
    d = 0.010 * sm((0.255 - abs(x)) / 0.03 + 0.5) * sm((v - 0.63) / 0.03 + 0.5) * sm((0.80 - v) / 0.03 + 0.5)
    p = tail(x, v)
    return (p[0], p[1] - d - 0.004 * sm((v - 0.585) / -0.02 + 0.5), p[2])


BODY += skinpanel(
    "gate",
    gate,
    [gw],
    gatef,
    [-0.45, -0.272, -0.238, 0.238, 0.272, 0.45],
    [0.575, 0.614, 0.646, 0.72, 0.784, 0.816, 0.92, 1.12],
    "body",
    want=BK,
)
BODY.append(orient(surf("gbk", lambda a, v: tail((a * 2 - 1) * (gx(v) + 0.012), v, -0.020), 1, [0.48, 0.9, 1.0], "under"), BK))
BODY.append(orient(surf("gbk", lambda a, v: tail((a * 2 - 1) * (gx(v) + 0.012), v, -0.020), 1, [1.345, 1.39], "under"), BK))
for s in (1, -1):
    BODY.append(
        orient(surf("gbk", lambda a, v: tail(s * (gx(v) - 0.03 + 0.045 * a), v, -0.020), 1, [0.98, 1.1, 1.2, 1.35], "under"), BK)
    )
g = lambda d, o: [tail(*p, o) for p in inset(dense(gw, 0.4), d)]
BODY.append(
    orient(
        loft("gseal", [g(-0.014, 0.0005), g(-0.012, 0.006), g(-0.003, 0.007), g(0.012, 0.002), g(0.016, -0.016)], "black", 50), BK
    )
)
b = inset(gw, 0.014)
WGL.append(orient(skinpanel("gg", b, [], lambda x, v: tail(x, v, -0.008), [-0.3, 0, 0.3], [1.14], "glass", r=0, step=0.6)[0], BK))


# ---------- lamps ----------
def wrap(nm, path, z0, z1, m, nb, rip, out=0.0, na=None, ends=True, crown=0.004, lean=0):
    """Lens that runs round a corner. path: smooth (x,y) points; ripples across its height."""
    P = [Vector(p) for p in path]
    L = [0]
    for a, b in zip(P, P[1:]):
        L.append(L[-1] + (b - a).length)
    fx = [(l / L[-1], p.x) for l, p in zip(L, P)]
    fy = [(l / L[-1], p.y) for l, p in zip(L, P)]
    c = sum(P, Vector((0, 0))) / len(P)

    def f(a, b):
        x, y = cspline(fx, a), cspline(fy, a)
        e = 1e-3
        t = Vector((cspline(fx, a + e) - cspline(fx, a - e), cspline(fy, a + e) - cspline(fy, a - e))).normalized()
        n = Vector((t.y, -t.x))
        if n.dot(Vector((x, y)) - Vector((0, 0 if y > 0 else 0))) < 0:
            n = -n
        d = (
            out
            + crown * (1 - (2 * b - 1) ** 8) * (1 - (2 * a - 1) ** 10)
            + (0.0016 * abs(math.sin(math.pi * b * rip)) if rip else 0)
        )
        return (x + n.x * d, y + n.y * d + lean * (b), z0 + (z1 - z0) * b)

    na = na or 10
    o = surf(
        nm, f, [0, 0.02] + [i / na for i in range(1, na)] + [0.98, 1], [0, 0.03] + [i / nb for i in range(1, nb)] + [0.97, 1], m
    )
    return orient(o, lambda q: (q.x, q.y * 0.6, 0))


for s in (1, -1):
    TP = [
        (s * 0.716, 2.292),
        (s * 0.745, 2.290),
        (s * 0.772, 2.283),
        (s * 0.795, 2.266),
        (s * 0.808, 2.240),
        (s * 0.814, 2.205),
        (s * 0.818, 2.160),
    ]
    BODY.append(wrap("tback", TP, 0.516, 0.896, "black", 1, 0, -0.004, 8, crown=0))
    for z0, z1, m, r in (
        (0.522, 0.612, "red_lens", 2),
        (0.616, 0.690, "smoke_lens", 2),
        (0.694, 0.766, "clear_lens", 2),
        (0.770, 0.890, "red_lens", 3),
    ):
        BODY.append(wrap("tl", TP, z0, z1, m, r * 2, r, 0.006, 5))
    BODY.append(
        loft(
            "tcap",
            [
                [(x * 1.0, y, 0.8915) for x, y in TP] + [(s * 0.716, 2.16, 0.8915)],
                [(x + s * 0.006, y + 0.006, 0.8915) for x, y in TP] + [(s * 0.716, 2.16, 0.8915)],
            ],
            "black",
            30,
            cap1=True,
        )
    )
    # front: lamp unit between the grille and the indicator
    x0, x1, z0, z1 = 0.352, 0.640, 0.560, 0.744
    y0, y1 = FY(x0) + 0.006, FY(x1) + 0.006
    LF = lambda a, b, d: (s * (x0 + (x1 - x0) * a), y0 + (y1 - y0) * a - d, z0 + (z1 - z0) * b + 0.010 * d)

    def bowl(a, b, l=0):
        u, w = (2 * a - 1) * 1.35, (2 * b - 1)
        return LF(
            a, b, -0.010 - 0.062 * max(0, 1 - (u * u * 0.60 + w * w * 0.62) / 1.02) - 0.006 * max(0, 1 - abs(b - 0.5) * 8) * 0 + l
        )

    BODY.append(orient(surf("bowl", bowl, 10, 7, "refl"), lambda c: (0, -1, 0)))
    c = Vector(LF(0.5, 0.5, -0.045))
    BODY += [
        cyl("bulb", 0.011, 0.040, c, "lens", (math.pi / 2, 0, 0), 10),
        cyl("bulbs", 0.0165, 0.010, c + Vector((0, 0.022, 0)), "alu", (math.pi / 2, 0, 0), 12),
        cyl("bulbt", 0.0105, 0.006, c + Vector((0, -0.022, 0)), "slat", (math.pi / 2, 0, 0), 10),
        rb("shade", (0.034, 0.018, 0.004), c + Vector((0, -0.004, -0.016)), "alu", (0, 0, 0), 0.001, 1),
    ]
    LAMP += [
        orient(
            surf("lit", lambda a, b: bowl(a, b, 0.007), [i / 10 for i in range(1, 10)], [i / 7 for i in range(1, 7)], "lampglow"),
            lambda c: (0, -1, 0),
        ),
        cyl("litb", 0.013, 0.044, c, "lampglow", (math.pi / 2, 0, 0), 8),
    ]

    # glass with flutes: pale ribs, a plain band, and a clear pane in front
    def rib(a0, a1, b0, b1, d=0.001):
        return orient(
            mesh("rib", [LF(a0, b0, d), LF(a1, b0, d), LF(a1, b1, d), LF(a0, b1, d)], [(0, 1, 2, 3)], "flute"),
            lambda c: (0, -1, 0),
        )

    for i in range(1, 24):
        a = i / 24
        mid = 0.24 < a < 0.76
        BODY += (
            [rib(a - 0.0024, a + 0.0024, 0.02, 0.27)]
            + ([rib(a - 0.0016, a + 0.0016, 0.27, 0.74)] if (i % 2 == 0 or not mid) else [])
            + [rib(a - 0.0024, a + 0.0024, 0.74, 0.98)]
        )
    BODY += [rib(0, 1, b - 0.006, b + 0.006, 0.0015) for b in (0.27, 0.74)]
    LGL.append(
        orient(
            surf(
                "glass_l",
                lambda a, b: LF(a, b, 0.004 + 0.010 * (1 - (2 * a - 1) ** 4) * (1 - (2 * b - 1) ** 4)),
                8,
                [0, 0.08, 0.5, 0.92, 1],
                "glass",
            ),
            lambda c: (0, -1, 0),
        )
    )
    fr = lambda e, d: [
        LF(a, b, d) for a, b in rounded([(-e, -e * 1.5), (1 + e, -e * 1.5), (1 + e, 1 + e * 1.5), (-e, 1 + e * 1.5)], 0.03, 2)
    ]
    BODY.append(
        orient_soft(weigh(loft("lframe", [fr(-0.002, 0.004), fr(0.008, 0.006), fr(0.020, 0.002), fr(0.024, -0.020)], "lens", 50)))
    )
    # indicator round the corner, thin dark gap between
    IP = [
        (s * 0.654, FY(0.654) + 0.004),
        (s * 0.700, FY(0.70) + 0.006),
        (s * 0.738, FY(0.72) + 0.016),
        (s * 0.762, FY(0.72) + 0.040),
        (s * 0.775, FY(0.72) + 0.075),
        (s * 0.781, -2.134),
    ]
    BODY.append(wrap("iback", IP, 0.553, 0.750, "black", 1, 0, -0.006, 8, crown=0))
    BODY.append(wrap("ind", IP, 0.628, 0.744, "clear_lens", 6, 3, 0.001, 5))
    BODY.append(wrap("ind", IP, 0.560, 0.624, "smoke_lens", 4, 2, 0.001, 5))
    BODY.append(
        orient(
            surf(
                "uplamp",
                lambda a, b: (
                    s * (0.34 + 0.42 * a),
                    FY(min(0.72, 0.34 + 0.42 * a)) + 0.02 + 0.05 * max(0, a - 0.85) / 0.15,
                    0.50 + 0.055 * b,
                ),
                6,
                1,
                "body",
            ),
            lambda c: (0, -1, 0),
        )
    )
    BODY.append(
        ribbon("chr", [(0, 0), (1, 0)], [(0, 0)], s, 0, "bright")
        if 0
        else orient(
            weigh(
                loft(
                    "chr",
                    [
                        [
                            (s * x, FY(min(x, 0.72)) - 0.004 + e + max(0, x - 0.72) * 0.5, 0.751 + h)
                            for x in (0.345, 0.45, 0.55, 0.65, 0.70, 0.735, 0.755)
                        ]
                        for e, h in ((0.012, -0.004), (-0.006, -0.004), (-0.009, 0), (-0.006, 0.004), (0.012, 0.004))
                    ],
                    "bright",
                )
            ),
            lambda c: (0, -1, 0.3),
        )
    )
BODY.append(
    orient(
        surf("fback", lambda a, b: ((a * 2 - 1) * 0.74, FY((a * 2 - 1) * 0.6) + 0.085, 0.50 + 0.27 * b), 6, 1, "void"),
        lambda c: (0, -1, 0),
    )
)
# grille: bright frame, deep horizontal slats, three uprights
gf = lambda e, d: [
    (x, FY(x) + 0.004 - d, z)
    for x, z in dense(
        rounded([(-0.336 - e, 0.556 - e), (0.336 + e, 0.556 - e), (0.336 + e, 0.746 + e), (-0.336 - e, 0.746 + e)], 0.018, 3),
        0.12,
    )
]
BODY.append(
    orient_soft(weigh(loft("gframe", [gf(-0.012, 0.012), gf(-0.007, 0.017), gf(-0.001, 0.016), gf(0.002, -0.02)], "bright", 50)))
)
for i in range(8):
    z = 0.5755 + i * 0.0215
    BODY.append(
        orient(
            soft(
                mesh(
                    "gs",
                    [
                        (x, FY(x) + dy, z + dz)
                        for dy, dz in ((0.040, 0.004), (-0.001, 0.0065), (-0.004, 0.002), (-0.001, -0.003), (0.038, -0.001))
                        for x in (-0.324, 0, 0.324)
                    ],
                    [(j * 3 + k, j * 3 + k + 1, j * 3 + k + 4, j * 3 + k + 3) for j in range(4) for k in range(2)],
                    "slat",
                ),
                30,
            ),
            lambda c: (0, -0.4 if abs(c.z - z - 0.0015) < 0.0035 else 0, c.z - z - 0.0015),
        )
    )
for x in (-0.243, -0.162, -0.081, 0, 0.081, 0.162, 0.243):
    BODY.append(box("gu", (0.006, 0.030, 0.172), (x, FY(x) + 0.012, 0.651), "slat"))


# ---------- bumpers ----------
def bump(p0, sg):
    p = [(x, y * sg) for x, y in p0]
    p = p + [(-x, y) for x, y in reversed(p) if x]
    if sg > 0:
        p = p[::-1]
    P = [Vector(q) for q in p]
    n = len(P)
    N = []
    for i in range(n):
        d = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized()
        v = Vector((d.y, -d.x))
        v = v if v.dot(P[i]) > 0 else -v
        N.append(v)

    def sw(nm, sec, m, z, a=35, cap=True, rng=None):
        ii = rng or range(n)
        k = len(sec)
        vs = [(P[i].x + N[i].x * o, P[i].y + N[i].y * o, z + u) for i in ii for o, u in sec]
        r = len(ii)
        fs = [(i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1) for i in range(r - 1) for j in range(k - 1)]
        if cap:
            fs += [tuple(range(k)), tuple((r - 1) * k + j for j in reversed(range(k)))]
        o = weld(soft(mesh(nm, vs, fs, m), a))
        return o

    BODY.append(
        sw(
            "bump",
            [
                (-0.055, -0.088),
                (0.010, -0.088),
                (0.030, -0.070),
                (0.036, -0.030),
                (0.036, -0.012),
                (0.030, -0.007),
                (0.030, 0.003),
                (0.036, 0.008),
                (0.036, 0.034),
                (0.031, 0.052),
                (0.018, 0.064),
                (-0.055, 0.070),
            ],
            "rub",
            0.440,
            28,
        )
    )
    BODY.append(
        sw("bch", [(-0.004, 0.070), (0.004, 0.075), (0.004, 0.085), (-0.006, 0.090), (-0.050, 0.090)], "bright", 0.440, 40)
    )
    BODY.append(sw("bln", [(0.0345, 0.0140), (0.0385, 0.0155), (0.0385, 0.0205), (0.0345, 0.022)], "bright", 0.440, 20))
    for i in (6, n - 7):
        BODY.append(
            rb(
                "bclip",
                (0.026, 0.060, 0.030),
                (P[i].x + N[i].x * -0.018, P[i].y + N[i].y * -0.018, 0.440 + 0.080),
                "black",
                (0, 0, math.atan2(N[i].y, N[i].x) - math.pi / 2),
                0.002,
                1,
            )
        )


FBP = [
    (0.842, 1.945),
    (0.846, 2.03),
    (0.847, 2.12),
    (0.842, 2.19),
    (0.826, 2.245),
    (0.796, 2.285),
    (0.750, 2.312),
    (0.68, 2.330),
    (0.50, 2.346),
    (0.25, 2.357),
    (0, 2.361),
]
RBP = [
    (0.842, 1.60),
    (0.849, 1.75),
    (0.850, 1.95),
    (0.849, 2.12),
    (0.842, 2.20),
    (0.826, 2.255),
    (0.796, 2.293),
    (0.750, 2.318),
    (0.68, 2.334),
    (0.40, 2.350),
    (0, 2.357),
]
bump(FBP, -1)
bump(RBP, 1)
BODY += [
    orient(
        surf(
            "val",
            lambda a, b: ((a * 2 - 1) * 0.74, -2.262 + 0.05 * abs(a * 2 - 1) ** 3 + 0.10 * (1 - b) ** 1.5, 0.215 + 0.15 * b),
            10,
            3,
            "under",
        ),
        lambda c: (0, -1, -0.2),
    ),
    orient(
        surf(
            "valr",
            lambda a, b: ((a * 2 - 1) * 0.76, 2.24 - 0.05 * abs(a * 2 - 1) ** 3 - 0.12 * (1 - b) ** 1.5, 0.235 + 0.15 * b),
            8,
            3,
            "body",
        ),
        lambda c: (0, 1, -0.2),
    ),
    orient(surf("ltail", lambda a, v: tail((a * 2 - 1) * 0.71, v, -0.004), 8, [0.37, 0.45, 0.52], "body"), BK),
]
BODY += [
    box("under", (1.36, 3.5, 0.04), (0, -0.12, 0.215), "under"),
    box("under2", (1.1, 0.8, 0.10), (0, 1.85, 0.33), "under"),
    lathe(
        "exh",
        [(0.018, -0.02), (0.021, -0.05), (0.021, 0.12), (0.023, 0.122), (0.024, 0.12), (0.024, -0.30)],
        12,
        "alu",
        "Y",
        (-0.50, 2.235, 0.262),
    ),
    lathe("exhi", [(0, 0.03), (0.0205, 0.03)], 12, "void", "Y", (-0.50, 2.235, 0.262)),
]
# rear: number plate in its recess, handle bar, wiper, hinges
BODY += (
    [
        rb("plate", (0.305, 0.006, 0.152), (0, 2.309, 0.7145), "platec", (math.radians(1), 0, 0), 0.004, 1),
        letters("num", "KLR 482", 0.078, (0, 2.3128, 0.708), "fabric_navy", (math.radians(91), 0, math.pi)),
        letters("num", "MOUNTAIN STATE", 0.014, (0, 2.3126, 0.772), "fabric_navy", (math.radians(91), 0, math.pi)),
        rb("ph", (0.34, 0.022, 0.016), (0, 2.306, 0.806), "black", (0, 0, 0), 0.005),
        rb("gh", (0.30, 0.022, 0.020), (0, 2.322, 0.602), "bright", (0, 0, 0), 0.007),
    ]
    + [rb("ghf", (0.03, 0.022, 0.026), (x, 2.312, 0.602), "black", (0, 0, 0), 0.005) for x in (-0.13, 0.13)]
    + [
        cyl("gk", 0.012, 0.012, (-0.21, 2.311, 0.602), "alu", (math.pi / 2, 0, 0), 12),
        cyl("rwp", 0.020, 0.030, (0.02, 2.286, 0.944), "black", (math.radians(100), 0, 0), 12),
        beam("rwa", (0.02, 2.300, 0.946), (0.30, 2.258, 1.000), 0.010, 0.014, "black", (0, 1, 0)),
        limb("rwb", [(-0.06, 2.263, 0.998), (0.20, 2.265, 0.992), (0.46, 2.236, 1.004)], [0.005, 0.006, 0.004], "rub", 5),
    ]
)
for x in (-0.40, 0.40):
    BODY.append(rb("hinge", (0.055, 0.10, 0.016), (x, 2.045, 1.432), "body", (math.radians(-14), 0, 0), 0.006))
# ---------- wipers, aerial, wing mirrors ----------
nrmS = Vector((0, -0.62, 0.78)).normalized()
for u0, u1, t1 in ((0.05, 0.70, 0.080), (-0.70, -0.06, 0.070)):
    piv = scr(u0, -0.03) + Vector((0, -0.035, 0.004))
    BODY += [cyl("wp", 0.017, 0.020, piv, "black", (math.radians(25), 0, 0), 12)]
    tip = scr((u0 + u1) / 2 + 0.06, (t1 + 0.035) / 2 + 0.012) + nrmS * 0.026
    BODY.append(
        limb(
            "wa", [piv + Vector((0, 0, 0.012)), piv.lerp(tip, 0.22) + nrmS * 0.012, tip], [0.008, 0.007, 0.0045], "black", 5, True
        )
    )
    e0, e1 = u0 + 0.03, u1
    q = [scr(e0 + (e1 - e0) * k / 6, 0.030 + (t1 - 0.030) * k / 6) for k in range(7)]
    BODY.append(
        orient(
            soft(
                mesh(
                    "wbl",
                    [
                        p + nrmS * d + Vector((0, 0, h))
                        for d, h in ((0.004, 0), (0.013, 0.002), (0.014, 0.006), (0.004, 0.004))
                        for p in q
                    ],
                    [
                        (j * 7 + i, j * 7 + i + 1, ((j + 1) % 4) * 7 + i + 1, ((j + 1) % 4) * 7 + i)
                        for j in range(4)
                        for i in range(6)
                    ],
                    "rub",
                ),
                40,
            ),
            lambda c: nrmS,
        )
    )
    BODY.append(limb("wbf", [p + nrmS * 0.019 for p in q[1:6]], [0.003, 0.0038, 0.0045, 0.0038, 0.003], "black", 5))
BODY += [
    limb("aer", [(-0.735, -0.98, 0.92), (-0.752, -0.93, 1.12), (-0.765, -0.885, 1.43)], [0.004, 0.0022, 0.0013], "steel", 5),
    lathe("aerb", [(0, 0.03), (0.008, 0.028), (0.015, 0.004), (0.016, 0)], 10, "black", "Z", (-0.735, -0.98, 0.918)),
]
MYAW = math.radians(17)


def wingmirror(s):
    c = Vector((s * 0.925, -0.520, 1.010))
    R_ = Matrix.Rotation(s * MYAW, 3, "Z") @ Matrix.Rotation(math.radians(3), 3, "X")
    n = 22
    W = lambda sq, d, dx=0: [c + R_ @ Vector((s * dx + x, d, z)) for x, z in sq]
    S = lambda w, h, p=0.42: squircle(w, h, n, p)
    o = [
        weigh(
            loft(
                "mh",
                [
                    W(S(0.186, 0.116), 0.010),
                    W(S(0.194, 0.124), 0.010),
                    W(S(0.202, 0.132), 0.004),
                    W(S(0.204, 0.134), -0.010),
                    W(S(0.200, 0.130), -0.036),
                    W(S(0.184, 0.116), -0.062),
                    W(S(0.150, 0.092), -0.082),
                    W(S(0.090, 0.055), -0.092),
                ],
                "black",
                60,
                cap1=True,
            ),
            75,
        ),
        loft("mi", [W(S(0.186, 0.116), 0.010), W(S(0.180, 0.110), -0.004)], "black", 60),
    ]

    def face(r, k):
        t = 2 * math.pi * k / n
        x, z = S(0.182, 0.112)[k % n]
        return c + R_ @ Vector((x * r, -0.003 - 0.0 * r, z * r))

    vs = [face(r, k) for r in (1, 0.66, 0.33) for k in range(n)] + [c + R_ @ Vector((0, -0.003, 0))]
    fs = [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for j in (0, 1) for k in range(n)] + [
        (2 * n + k, 2 * n + (k + 1) % n, 3 * n) for k in range(n)
    ]
    g = mesh("mg", vs, fs, "mirrorf")
    g = orient(
        setN(
            g,
            lambda p, vi: (lambda q: (R_ @ Vector((q.x * 1.3, 1, q.z * 2.2)) + Vector((0, 0, 0.060))).normalized())(
                R_.transposed() @ (g.data.vertices[vi].co - c)
            ),
        ),
        lambda q: (0, 1, 0),
    )
    o.append(g)
    o += [
        orient(
            weigh(
                loft(
                    "ma",
                    [
                        [
                            Vector((s * (0.775 + 0.058 * t), -0.555 - 0.012 * t + dy * (1 - 0.25 * t), 0.985 - 0.012 * t + dz))
                            for dy, dz in (
                                (-0.050, -0.030),
                                (0.040, -0.030),
                                (0.045, -0.018),
                                (0.026, 0.030),
                                (0.012, 0.038),
                                (-0.030, 0.034),
                                (-0.052, 0.0),
                            )
                        ]
                        for t in (0, 0.5, 1)
                    ],
                    "black",
                    40,
                    True,
                    True,
                )
            ),
            lambda q: (0, q.y + 0.56, q.z - 0.98),
        )
    ]
    return o


DOOR += wingmirror(1)
BODY += wingmirror(-1)


# ---------- wheels ----------
def wheel(nm, s, y, seed):
    A = lambda r, t, h: (s * h, r * math.cos(t), r * math.sin(t))
    o = []
    tr = [
        (0.182, -0.070),
        (0.250, -0.0940),
        (0.288, -0.080),
        (0.297, -0.064),
        (0.2985, -0.030),
        (0.292, -0.027),
        (0.2985, -0.024),
        (0.2985, 0.024),
        (0.292, 0.027),
        (0.2985, 0.030),
        (0.297, 0.064),
        (0.288, 0.080),
        (0.258, 0.0930),
        (0.200, 0.0905),
        (0.182, 0.070),
    ]
    o.append(lathe("ty", [(r, s * h) for r, h in tr], 24, "tyre", "X", a=32))
    vs = []
    fs = []
    K = 22
    for row, (h0, h1, h2) in enumerate(((0.034, 0.066, 0.082), (-0.034, -0.066, -0.082), (-0.019, 0.019, None))):
        for k in range(K):
            t0 = 2 * math.pi * (k + (0.5 if row % 2 else 0)) / K
            w = 2 * math.pi / K * 0.64
            sk = 0.06 * (1 if row < 2 else 2) * (1 if row % 2 else -1)
            b = len(vs)
            r1 = 0.307
            if h2:
                P = [
                    (r1, t0, h0),
                    (r1, t0 + w, h0),
                    (r1 - 0.001, t0 + w + sk, h1),
                    (r1 - 0.001, t0 + sk, h1),
                    (0.284, t0 + w + sk, h2 + math.copysign(0.005, h2)),
                    (0.284, t0 + sk, h2 + math.copysign(0.005, h2)),
                    (0.296, t0, h0),
                    (0.296, t0 + w, h0),
                ]
                vs += [A(*p) for p in P]
                fs += [tuple(b + i for i in q) for q in ((0, 1, 2, 3), (3, 2, 4, 5), (0, 3, 5, 6), (1, 7, 4, 2))]
            else:
                P = [
                    (r1, t0, h0),
                    (r1, t0 + w, h0),
                    (r1, t0 + w + sk, h1),
                    (r1, t0 + sk, h1),
                    (0.296, t0, h0),
                    (0.296, t0 + w, h0),
                    (0.296, t0 + w + sk, h1),
                    (0.296, t0 + sk, h1),
                ]
                vs += [A(*p) for p in P]
                fs += [tuple(b + i for i in q) for q in ((0, 1, 2, 3), (0, 3, 7, 4), (1, 5, 6, 2))]
    T_ = mesh("tread", vs, fs, "tyre")
    bm = bmesh.new()
    bm.from_mesh(T_.data)
    bm.normal_update()

    def outw(f):
        c = f.calc_center_median()
        return Vector((0, c.y, c.z)).normalized()

    # orient each block about its own centre
    vis = set()
    for f0 in bm.faces:
        if f0 in vis:
            continue
        st = [f0]
        isl = []
        while st:
            f = st.pop()
            if f in vis:
                continue
            vis.add(f)
            isl.append(f)
            st += [g for e in f.edges for g in e.link_faces if g not in vis]
        c = sum((f.calc_center_median() for f in isl), Vector()) / len(isl)
        c -= outw(isl[0]) * 0.006
        for f in isl:
            if f.normal.dot(f.calc_center_median() - c) < 0:
                f.normal_flip()
    bm.to_mesh(T_.data)
    bm.free()
    o.append(T_)
    # steel wheel: rim well, face with ten windows, cap
    rim = [(0.186, 0.080), (0.186, 0.0885), (0.180, 0.0885), (0.175, 0.076), (0.170, 0.050), (0.160, 0.044), (0.152, 0.050)]
    o.append(lathe("rim", [(r, s * h) for r, h in rim], 24, "wheelp", "X", a=40))
    fh = lambda r: cspline(
        [(0.040, 0.076), (0.066, 0.074), (0.085, 0.060), (0.105, 0.058), (0.130, 0.066), (0.142, 0.062), (0.152, 0.050)], r
    )
    NW = 10
    for k in range(NW):
        t0 = 2 * math.pi * k / NW
        dt = 2 * math.pi / NW
        g = lambda r, q, d=0: A(r, t0 + q * dt, fh(r) - d)
        hl = [(0.110, 0.24), (0.108, 0.5), (0.110, 0.76), (0.136, 0.80), (0.141, 0.5), (0.136, 0.20)]
        o.append(
            orient(
                skinpanel(
                    "sp",
                    [(0.152, 0), (0.152, 0.33), (0.152, 0.67), (0.152, 1), (0.095, 1), (0.066, 1), (0.066, 0), (0.095, 0)],
                    [hl],
                    lambda r, q: g(r, q),
                    (),
                    (),
                    "wheelp",
                    r=0,
                    step=1,
                )[0],
                lambda c: (s, 0, 0),
            )
        )
        o.append(
            orient(
                soft(
                    mesh(
                        "spw",
                        [g(*p) for p in hl] + [g(p[0], p[1], 0.022) for p in hl],
                        [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)],
                        "wheelp",
                    ),
                    50,
                ),
                lambda c: -(Vector((0, c.y, c.z)) - Vector((0, A(0.125, t0 + 0.5 * dt, 0)[1], A(0.125, t0 + 0.5 * dt, 0)[2]))),
            )
        )
    o.append(lathe("dr", [(0.060, s * 0.030), (0.150, s * 0.030)], 10, "void", "X"))
    o.append(
        lathe(
            "cap",
            [(0.066, s * 0.072), (0.064, s * 0.080), (0.056, s * 0.085), (0.030, s * 0.087), (0, s * 0.088)],
            14,
            "bright",
            "X",
            a=50,
        )
    )
    for k in range(5):
        t = 2 * math.pi * (k + 0.5) / 5
        o.append(cyl("nut", 0.0075, 0.012, A(0.0785, t, 0.070), "alu", (0, math.pi / 2, 0), 6))

    # snow packed into the rim well
    def sn(a, b):
        t = 2 * math.pi * a
        h = max(0, 0.35 + 1.5 * nz(math.cos(t), math.sin(t), seed, 1.3, seed))
        r = 0.176 - (0.006 + 0.030 * h) * b
        return A(r, t, 0.050 + 0.026 * (1 - (2 * b - 1) ** 2) * min(1, h * 2.0 + 0.2) + 0.018 * (1 - b))

    o.append(
        orient(
            surf(
                "wsnow",
                sn,
                20,
                2,
                "snow",
                keep=lambda a, b: 0.35 + 1.5 * nz(math.cos(2 * math.pi * a), math.sin(2 * math.pi * a), seed, 1.3, seed) > 0.12,
            ),
            lambda c: (s, 0, 0),
        )
    )
    w = kjoin(o, nm)
    w.location = (s * 0.722, y, WZ) if y < 0 else (s * 0.712, y, WZ)
    return w


for i, (nm, s, y) in enumerate((("wheel_fl", 1, FA), ("wheel_fr", -1, FA), ("wheel_rl", 1, RA), ("wheel_rr", -1, RA))):
    wheel(nm, s, y, i + 3)


# ---------- snow ----------
def lay(
    name,
    f,
    outline,
    H,
    seed=0,
    lipw=0.006,
    rings=((1.0, -0.25), (None, 0.30), (0.985, 0.62), (0.94, 0.86), (0.84, 0.97), (0.62, 1.0), (0.32, 1.0)),
    lump=0.35,
    scale=2.2,
    edge=0.03,
    up=None,
):
    """Settled snow on any surface f(u,v): outline in (u,v) metres, wavering edge, soft rolled lip."""
    n = len(outline)
    cu = sum(p[0] for p in outline) / n
    cv = sum(p[1] for p in outline) / n
    vs = []
    UPV = Vector(up or (0, 0, 1))
    O = []
    for i, (u, v) in enumerate(outline):
        d = Vector((u - cu, v - cv))
        O.append(d * (1 + edge * (1.7 * nz(u, v, 1, 5.0, seed) + 0.30 * nz(u, v, 2, 13.0, seed)) / max(0.05, d.length)))
    for k, (q, h) in enumerate(rings):
        for d in O:
            L = d.length or 1e-6
            e = d * (1 + lipw / L) if q is None else d * q
            p = Vector(f(cu + e.x, cv + e.y))
            g = 1 + lump * 2 * nz(cu + e.x, cv + e.y, 0, scale, seed) + lump * 0.7 * nz(cu + e.x, cv + e.y, 3, scale * 3, seed)
            vs.append(p + UPV * (H * h * (g if h > 0 else 1)))
    vs.append(Vector(f(cu, cv)) + UPV * H)
    R_ = len(rings)
    fs = [
        (k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(R_ - 1) for i in range(n)
    ] + [((R_ - 1) * n + i, (R_ - 1) * n + (i + 1) % n, R_ * n) for i in range(n)]
    o = soft(mesh(name, vs, fs, "snowc"), 80)
    return orient(o, lambda c: UPV if 0 else (0, 0, 1)) if 0 else recalc(o)


def recalc(o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    up = sum((f.normal.z * f.calc_area() for f in bm.faces), 0)
    if up < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    return o


def box_out(u0, u1, v0, v1, n, p=0.30):
    return [
        (
            (u0 + u1) / 2 + (u1 - u0) / 2 * math.copysign(abs(math.cos(t)) ** p, math.cos(t)),
            (v0 + v1) / 2 + (v1 - v0) / 2 * math.copysign(abs(math.sin(t)) ** p, math.sin(t)),
        )
        for t in [2 * math.pi * (i + 0.5) / n for i in range(n)]
    ]


def roofxy(x, y):
    u = max(-0.985, min(0.985, x / 0.630))
    yf = scr(u, 1).y
    yr = 2.045 + 0.028 * (1 - u * u)
    return roof((u + 1) / 2, max(0, min(1, (y - yf) / (yr - yf))))


BODY.append(
    lay(
        "sroof",
        roofxy,
        box_out(-0.612, 0.612, -0.19, 2.04, 52, 0.22),
        0.046,
        3,
        0.004,
        ((1.0, -0.25), (None, 0.34), (0.975, 0.70), (0.90, 0.92), (0.62, 1.0)),
        edge=0.022,
        scale=1.7,
    )
)
hood_ = lambda x, y: (x, y, bz(max(-0.585, min(0.585, x)), y) + 0.0005)


# wiper well: low drift that climbs the foot of the glass at both ends
def well(x, t):
    q = scr(max(-1, min(1, x / 0.765)), 0)
    p = (
        Vector(cow(max(0, min(1, (x / 0.6 + 1) / 2)), max(0, min(1, t * 1.15))))
        if t < 0.87
        else scr(x / 0.765, (t - 0.87) * 0.45) + nrmS * 0.002
    )
    p.x = x
    return p


for s in (1, -1):
    BODY.append(
        lay(
            "swell",
            lambda a, b, s=s: well(s * a, b),
            [(a if 1 else 0, b) for a, b in box_out(0.20, 0.70, 0.02, 1.10, 22, 0.60)],
            0.020,
            5 + s,
            0.002,
            edge=0.09,
            scale=5,
            rings=((1, -0.25), (None, 0.35), (0.92, 0.75), (0.60, 1)),
        )
    )
BODY.append(
    lay(
        "swell",
        well,
        box_out(-0.24, 0.17, 0.20, 0.90, 18, 0.7),
        0.010,
        9,
        0.002,
        edge=0.09,
        scale=6,
        rings=((1, -0.3), (None, 0.35), (0.85, 0.85), (0.45, 1)),
    )
)
# along the leading edge and corners of the bonnet
BR = ((1, -0.3), (None, 0.38), (0.93, 0.80), (0.62, 1.0))
for i, (u0, u1, v0, v1, h, p, e) in enumerate(
    ((-0.56, 0.30, -2.250, -2.10, 0.015, 0.60, 0.07), (0.34, 0.57, -2.245, -2.16, 0.012, 0.6, 0.045))
):
    BODY.append(lay("sbon", hood_, box_out(u0, u1, v0, v1, 26 if i == 0 else 14, p), h, 14 + i, 0.002, BR, edge=e, scale=6))
for s in (1, -1):
    BODY.append(
        lay(
            "swing",
            lambda a, q, s=s: wing_f(s)(a, q),
            box_out(-1.42 if s > 0 else -1.75, -0.84, 0.935, 1.14, 16, 0.6),
            0.010,
            20 + s,
            0.002,
            BR,
            edge=0.07,
            scale=6,
        )
    )


# bumper tops and the tail
def btop(P0, sg):
    P = [Vector((x, y * sg)) for x, y in P0]
    P = P + [Vector((-p.x, p.y)) for p in reversed(P) if p.x]
    L = [0]
    for a, b in zip(P, P[1:]):
        L.append(L[-1] + (b - a).length)
    m = L[-1] / 2
    fx = [(l - m, p.x) for l, p in zip(L, P)]
    fy = [(l - m, p.y) for l, p in zip(L, P)]

    def f(u, v):
        p = Vector((cspline(fx, u), cspline(fy, u), 0.530))
        e = 0.004
        d = Vector((cspline(fx, u + e) - cspline(fx, u - e), cspline(fy, u + e) - cspline(fy, u - e), 0)).normalized()
        n = Vector((d.y, -d.x, 0))
        n = n if n.dot(Vector((p.x, p.y, 0))) > 0 else -n
        return p + n * v

    return f


SR = ((1, -0.3), (None, 0.40), (0.70, 0.95))
fb = btop(FBP, -1)
rbk = btop(RBP, 1)
for f, rs in (
    (fb, ((-0.98, -0.42, 0.030), (-0.36, 0.62, 0.026), (0.68, 1.02, 0.034))),
    (rbk, ((-1.02, -0.30, 0.036), (-0.26, 0.98, 0.042))),
):
    for k, (a, b, h) in enumerate(rs):
        BODY.append(lay("sbump", f, box_out(a, b, -0.050, 0.012, 20, 0.42), h, 30 + k, 0.004, SR, edge=0.006, scale=5))
BODY.append(
    lay(
        "sgate",
        lambda x, v: Vector(tail(x, v)) + Vector((0, 0.004, 0)),
        box_out(-0.57, 0.52, 0.958, 0.985, 30, 0.45),
        0.022,
        41,
        0.003,
        SR,
        edge=0.006,
        scale=5,
        up=(0, 0.8, 0.6),
    )
)
for s, L in ((1, DOOR), (-1, BODY)):
    c = Vector((s * 0.925, -0.520, 1.010))
    Rm = Matrix.Rotation(s * MYAW, 3, "Z")
    L.append(
        lay(
            "smir",
            lambda x, y, c=c, Rm=Rm: c
            + Rm @ Vector((x, y - 0.035, 0.066 - 0.30 * max(0, abs(x) - 0.06) ** 1.5 - 0.5 * max(0, -y - 0.02) ** 1.4)),
            box_out(-0.090, 0.090, -0.038, 0.036, 20, 0.55),
            0.022,
            44 + s,
            0.004,
            SR,
            edge=0.006,
            scale=7,
        )
    )
    # snow that has slid against the side glass, and clots on the arch and flap
    BODY.append(
        lay(
            "sq",
            lambda y, v, s=s: side(s, 0.006)(y, v),
            box_out(1.15, 1.62 if s > 0 else 1.9, 0.944, 0.972, 14, 0.5),
            0.014,
            50 + s,
            0.002,
            SR,
            edge=0.008,
            scale=6,
            up=(s * 0.75, 0, 0.65),
        )
    )


# ================= INTERIOR =================
def ext(nm, prof, x0, x1, m, a=40, caps=True, ax="X"):
    """Extrude a (y,z) profile along x, with soft shading over its rounded corners."""
    n = len(prof)
    g = (lambda x, p: (x, p[0], p[1])) if ax == "X" else (lambda y, p: (p[0], y, p[1]))
    vs = [g(x0, p) for p in prof] + [g(x1, p) for p in prof]
    fs = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    if caps:
        fs += [tuple(range(n)), tuple(reversed(range(n, 2 * n)))]
    o = mesh(nm, vs, fs, m)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    return weigh(o, a)


EX = 0.36
HUB = Vector((EX, -0.290, 0.797))
AX = Vector((0, math.cos(math.radians(25)), math.sin(math.radians(25))))
TILT = math.radians(-65)
I = INT.append
PI2 = math.pi / 2
INT += [
    box("floor", (1.50, 1.80, 0.02), (0, 0.10, 0.215), "carpet"),
    box("load", (1.36, 1.12, 0.03), (0, 1.70, 0.56), "carpet"),
    box("fire", (1.5, 0.03, 0.72), (0, -0.80, 0.55), "carpet"),
    ext("kick", [(-0.79, 0.22), (-0.62, 0.22), (-0.79, 0.42)], -0.74, 0.74, "carpet"),
    ext(
        "tun", rounded([(-0.79, 0.10), (1.0, 0.10), (1.0, 0.35), (-0.30, 0.37), (-0.79, 0.46)], 0.02, 2), -0.125, 0.125, "carpet"
    ),
    rb("fm", (0.40, 0.52, 0.012), (0.36, -0.44, 0.234), "mat", (0, 0, 0), 0.005),
    rb("fm", (0.40, 0.52, 0.012), (-0.36, -0.44, 0.234), "mat", (0, 0, 0), 0.005),
]


# ---- dash top pad ----
def pad(a, t):
    u = a * 2 - 1
    p = scr(u, 0)
    y0 = p.y + 0.012
    y = y0 + (-0.462 - y0) * t
    z = 0.914 - 0.010 * u * u - 0.006 * t + 0.006 * math.sin(math.pi * t)
    return (p.x * (0.985 - 0.005 * t), y, z)


I(orient(surf("dashtop", pad, 14, 6, "dash"), UP))
for x0, x1 in ((-0.66, -0.30), (-0.20, 0.12), (0.25, 0.62)):
    n = round((x1 - x0) / 0.022)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        a = (x / 0.765 + 1) / 2
        y = pad(a, 0.20)[1]
        z = pad(a, 0.20)[2] + 0.001
        I(
            mesh(
                "defr",
                [(x - 0.008, y - 0.010, z), (x + 0.008, y - 0.010, z), (x + 0.008, y + 0.010, z), (x - 0.008, y + 0.010, z)],
                [(0, 1, 2, 3)],
                "void",
            )
        )
I(
    orient(
        surf(
            "bulk",
            lambda a, b: Vector((scr(a * 2 - 1, 0).x * 0.99, scr(a * 2 - 1, 0).y + 0.004, 0.60 + 0.345 * b)),
            10,
            1,
            "scut",
        ),
        lambda c: (0, 1, 0),
    )
)
# passenger side: rounded pad, ledge, glovebox
low = rounded([(-0.62, 0.900), (-0.452, 0.904), (-0.424, 0.880), (-0.436, 0.800), (-0.448, 0.772), (-0.62, 0.772)], 0.016, 3)
I(ext("plow", low, -0.752, -0.217, "dash"))
low2 = rounded(
    [(-0.62, 0.772), (-0.424, 0.770), (-0.418, 0.700), (-0.455, 0.545), (-0.60, 0.505), (-0.70, 0.60), (-0.70, 0.772)], 0.014, 2
)
I(ext("plow2", low2, -0.752, -0.180, "dash2"))
low3 = rounded(
    [(-0.62, 0.756), (-0.440, 0.756), (-0.436, 0.700), (-0.462, 0.560), (-0.60, 0.515), (-0.70, 0.60), (-0.70, 0.756)], 0.014, 2
)
I(ext("dlow", low3, 0.115, 0.752, "dash2"))
I(
    ext(
        "dlow2",
        rounded([(-0.62, 0.900), (-0.452, 0.902), (-0.424, 0.880), (-0.432, 0.756), (-0.62, 0.756)], 0.014, 3),
        0.700,
        0.752,
        "dash",
    )
)


def gb_(x0, x1, z0, z1, m, t=0.006, r=0.012):
    f = lambda x, z: (x, -0.421 - (0.765 - z) * 0.215 - (0 if z < 0.70 else 0.0), z)
    return f


def lowf(x, z):
    return (x, (-0.419 - (0.700 - z) * 0.239) if z < 0.700 else (-0.4185 - (z - 0.700) * 0.075), z)


FRONT = lambda c: (0, 1, 0)
INT += skinpanel(
    "glove",
    rounded([(-0.250, 0.752), (-0.655, 0.752), (-0.655, 0.560), (-0.250, 0.560)], 0.014, 3),
    [],
    lambda x, z: (lambda p: (p[0], p[1] + 0.006, p[2]))(lowf(x, z)),
    (),
    [0.700],
    "dash",
    r=0.004,
    depth=0.012,
    step=0.2,
    seg=2,
    want=FRONT,
)
INT += [
    lathe(
        "gl",
        [(0, 0.012), (0.011, 0.012), (0.012, 0.009), (0.017, 0.009), (0.019, 0.006), (0.020, 0)],
        16,
        "strip",
        "Y",
        (-0.452, lowf(0, 0.722)[1] + 0.006, 0.722),
    ),
    box("gls", (0.002, 0.002, 0.012), (-0.452, lowf(0, 0.722)[1] + 0.019, 0.722), "void"),
]


def bar(x0, x1, z, y, h=0.007):
    return ext(
        "bar",
        rounded([(y - 0.01, z - h / 2), (y + 0.004, z - h / 2), (y + 0.004, z + h / 2), (y - 0.01, z + h / 2)], 0.0025, 1),
        x0,
        x1,
        "strip",
    )


I(bar(-0.74, -0.217, 0.762, -0.424))
# ---- binnacle: hooded, from the driver's door to past the centre ----
hood = rounded(
    [
        (-0.86, 0.884),
        (-0.63, 0.944),
        (-0.520, 0.957),
        (-0.432, 0.957),
        (-0.394, 0.947),
        (-0.391, 0.929),
        (-0.408, 0.924),
        (-0.505, 0.926),
        (-0.86, 0.875),
    ],
    0.016,
    1,
)
HX0, HX1 = -0.215, 0.700
HL = [0]
for p_, q_ in zip(hood, hood[1:]):
    HL.append(HL[-1] + math.dist(p_, q_))


def hoodf(a, t):
    """Crowned across, rolled down and drawn back at both ends."""
    x = HX0 + (HX1 - HX0) * a
    e = abs(2 * a - 1) ** 10
    k = t * HL[-1]
    y = cspline([(l, p[0]) for l, p in zip(HL, hood)], k)
    z = cspline([(l, p[1]) for l, p in zip(HL, hood)], k)
    w = sm((y + 0.75) / 0.25)
    return (x, y - 0.014 * e * w, z - 0.012 * e * w + 0.004 * (1 - (2 * a - 1) ** 2) * w)


I(
    orient(
        surf(
            "hood",
            hoodf,
            [0, 0.006, 0.02, 0.05, 0.10, 0.3, 0.5, 0.7, 0.90, 0.95, 0.98, 0.994, 1],
            [l / HL[-1] for l in HL],
            "dash",
        ),
        lambda c: (0, (c.y + 0.47) * 0.4, c.z - 0.936 + 0.02 * (c.y < -0.55)),
    )
)


def hz(y):
    return cspline([(-0.86, 0.884), (-0.63, 0.944), (-0.520, 0.956), (-0.432, 0.957), (-0.394, 0.947)], y)


for yy in (-0.4400, -0.4290):
    n = 68
    vs = []
    fs = []
    HZ = lambda x, y: hz(y) + 0.0014 + 0.004 * (1 - ((x - HX0) / (HX1 - HX0) * 2 - 1) ** 2)
    for i in range(n):
        x = HX0 + 0.040 + (HX1 - HX0 - 0.080) * i / n
        b = len(vs)
        vs += [
            (x, yy - 0.0007, HZ(x, yy)),
            (x + 0.0074, yy - 0.0007, HZ(x, yy)),
            (x + 0.0074, yy + 0.0007, HZ(x, yy)),
            (x, yy + 0.0007, HZ(x, yy)),
        ]
        fs.append((b, b + 1, b + 2, b + 3))
    I(orient(mesh("stitch", vs, fs, "thread"), UP))
chk = rounded([(-0.86, 0.862), (-0.505, 0.930), (-0.418, 0.934), (-0.412, 0.918), (-0.436, 0.770), (-0.86, 0.770)], 0.008, 1)
for x0, x1, m in ((0.688, 0.702, "dash"), (0.592, 0.600, "face"), (0.134, 0.142, "face"), (-0.219, -0.205, "dash")):
    I(ext("chk", chk if m == "dash" else [(y - 0.012, z - 0.001) for y, z in chk], x0, x1, m))
I(
    ext(
        "binlip",
        rounded([(-0.56, 0.764), (-0.424, 0.764), (-0.414, 0.772), (-0.416, 0.784), (-0.430, 0.790), (-0.56, 0.784)], 0.006, 2),
        HX0,
        HX1,
        "dash",
    )
)
I(bar(HX0 + 0.003, HX1 - 0.003, 0.762, -0.412))
# instruments. Face leans back 15 degrees.
FR = math.radians(-75)
fm = Matrix.Rotation(FR, 3, "X")


def face(x, z, dx, dy, dz=0):
    return Vector((x, -0.507, z)) + fm @ Vector((dx, dy, dz))  # dx left(+X), dy down, dz to the driver


SP = (EX, 0.838)
FN = tuple(fm @ Vector((0, 0, 1)))


def plate(nm, cx, cz, w, h, m, d0=0.0, d1=0.003, r=0.004, k=2):
    q = rounded([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], r, k)
    n = len(q)
    e = min(0.0015, r * 0.4)
    vs = (
        [face(cx, cz, x, y, d0) for x, y in q]
        + [face(cx, cz, x, y, d1 - e) for x, y in q]
        + [face(cx, cz, x * (1 - 2 * e / w), y * (1 - 2 * e / h), d1) for x, y in q]
    )
    return orient(
        soft(
            mesh(
                nm,
                vs,
                [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in (0, 1) for i in range(n)]
                + [tuple(range(2 * n, 3 * n))],
                m,
            ),
            30,
        ),
        lambda c: (Vector(c) - face(cx, cz, 0, 0, -0.02)),
    )


C0 = (0.367, 0.846)
I(plate("fp", *C0, 0.450, 0.158, "face", -0.004, 0.0, 0.004, 1))
fr = lambda w, h, d, r=0.012: [
    face(*C0, x, y, d) for x, y in rounded([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], r, 3)
]
I(
    orient(
        weigh(loft("fun", [fr(0.402, 0.124, 0.001), fr(0.408, 0.130, 0.002), fr(0.436, 0.150, 0.060)], "dash2", 30)),
        lambda c: Vector((C0[0], c.y, C0[1])) - Vector(c) + Vector((0, 0.02, 0)),
    )
)
I(orient(loft("fun2", [fr(0.396, 0.118, 0.0008), fr(0.402, 0.124, 0.0014)], "strip"), lambda c: FN))


def dial(cx, cz, r, ticks, a0, a1, big=5, tl=0.012, w=0.0022):
    N = 24 if r > 0.03 else 12
    I(lathe("dd", [(0, 0.003), (r, 0.003)], N, "dial", "Z", face(cx, cz, 0, 0), 35, 1.0, (FR, 0, 0)))
    I(
        lathe(
            "dr",
            [(r - 0.001, 0.002), (r + 0.001, 0.0072), (r + 0.0035, 0.0072), (r + 0.0055, 0)],
            N,
            "strip",
            "Z",
            face(cx, cz, 0, 0),
            50,
            1.0,
            (FR, 0, 0),
        )
    )
    for i in range(ticks + 1):
        t = math.radians(a0 + (a1 - a0) * i / ticks)
        b = i % big == 0
        L = tl if b else tl * 0.55
        hw = (w if b else w * 0.6) / 2
        q = lambda rr, o: face(cx, cz, -rr * math.cos(t) + o * math.sin(t), -rr * math.sin(t) - o * math.cos(t), 0.0045)
        GLOW.append(
            orient(
                mesh(
                    "tk",
                    [q(r - 0.004 - L, -hw), q(r - 0.004 - L, hw), q(r - 0.004, hw), q(r - 0.004, -hw)],
                    [(0, 1, 2, 3)],
                    "dialglow",
                ),
                lambda c: FN,
            )
        )


dial(*SP, 0.0525, 24, 225, -45, 4)
RT = (math.radians(105), 0, math.pi)
for i in range(7):
    t = math.radians(225 - 45 * i)
    GLOW.append(
        letters("n", str(i * 20), 0.0110, face(*SP, -0.0290 * math.cos(t), -0.0290 * math.sin(t), 0.0045), "dialglow", RT)
    )
GLOW.append(letters("mph", "MPH", 0.0072, face(*SP, 0, 0.030, 0.0045), "dialglow", RT))
I(plate("odo", *[SP[0], SP[1] - 0.0125], 0.026, 0.0065, "knob", 0.003, 0.0042, 0.001, 1))
GLOW.append(letters("od", "084217", 0.0058, face(SP[0], SP[1] - 0.0125, 0, 0, 0.0045), "dialglow", RT))
CL = (0.226, 0.838)
dial(*CL, 0.043, 12, 90, -270, 3, 0.009)


def hand(cx, cz, L, a, w, back=0.004):
    t = math.radians(a)
    d = Vector((-math.cos(t), -math.sin(t)))
    e = Vector((-d.y, d.x))
    q = lambda r, o: face(cx, cz, d.x * r + e.x * o, d.y * r + e.y * o, 0.0062)
    GLOW.append(
        orient(
            mesh("hand", [q(-back, -w / 2), q(-back, w / 2), q(L, w / 4), q(L, -w / 4)], [(0, 1, 2, 3)], "dialglow"), lambda c: FN
        )
    )
    I(
        lathe(
            "hc",
            [(0, 0.0085), (0.0045, 0.0085), (0.006, 0.006), (0.006, 0.003)],
            10,
            "knob",
            "Z",
            face(cx, cz, 0, 0),
            50,
            1.0,
            (FR, 0, 0),
        )
    )


hand(*CL, 0.022, -5, 0.0036)
hand(*CL, 0.034, 48, 0.0026)
for i, n_ in enumerate(("12", "3", "6", "9")):
    t = math.radians(90 - 90 * i)
    GLOW.append(letters("cn", n_, 0.0088, face(*CL, -0.0245 * math.cos(t), -0.0245 * math.sin(t), 0.0045), "dialglow", RT))
for cz, k, l in ((0.866, 0.3, "C   H"), (0.814, 0.72, "E   F")):
    dial(0.502, cz, 0.0215, 4, 160, 20, 2, 0.006)
    hand(0.502, cz, 0.016, 160 - 140 * k, 0.0022, 0.002)
    GLOW.append(letters("gl", l, 0.0062, face(0.502, cz, 0, 0.009, 0.0045), "dialglow", RT))
# warning lamps in a row under the dials, and the two arrows
for i, (m, on) in enumerate(
    (
        ("head", 0),
        ("knob", 0),
        ("telltale", 1),
        ("red_dark", 0),
        ("red_dark", 0),
        ("knob", 0),
        ("map2", 0),
        ("knob", 0),
        ("head", 0),
        ("red_dark", 0),
    )
):
    q = [(-0.0085, -0.0034), (0.0085, -0.0034), (0.0085, 0.0034), (-0.0085, 0.0034)]
    vs = [face(C0[0], C0[1], 0.118 - i * 0.0262 + a, 0.0525 + b, 0.0022) for a, b in q]
    (GLOW if on else INT).append(orient(mesh("wl", vs, [(0, 1, 2, 3)], m), lambda c: FN))
for s in (1, -1):
    I(
        orient(
            mesh(
                "arr",
                [face(EX, 0.892, s * a + s * 0.075, b, 0.002) for a, b in ((0, -0.0055), (0, 0.0055), (0.010, 0))],
                [(0, 1, 2)],
                "telltale" if 0 else "map2",
            ),
            lambda c: FN,
        )
    )


# ---- vents ----
def vent(cx, cz, w, h, y=-0.424, n=5, v=3):
    I(box("vb", (w, 0.004, h), (cx, y - 0.034, cz), "void"))
    q = lambda e, d: [
        (cx + a, y + d, cz + b)
        for a, b in rounded(
            [(-w / 2 - e, -h / 2 - e), (w / 2 + e, -h / 2 - e), (w / 2 + e, h / 2 + e), (-w / 2 - e, h / 2 + e)], 0.006, 2
        )
    ]
    I(
        orient_soft(
            weigh(
                loft(
                    "vf",
                    [q(0.007, -0.014), q(0.007, 0.002), q(0.0055, 0.004), q(0.002, 0.004), q(0.000, 0.001), q(0, -0.034)],
                    "face",
                    35,
                )
            )
        )
    )
    for i in range(v):
        I(box("vv", (0.0022, 0.012, h), (cx - w / 2 + w * (i + 1) / (v + 1), y - 0.020, cz), "knob"))
    for i in range(n):
        I(box("vl", (w, 0.014, 0.0036), (cx, y - 0.006, cz - h / 2 + h * (i + 0.5) / n), "trim", (math.radians(-24), 0, 0)))
    I(rb("vk", (0.012, 0.012, 0.011), (cx, y + 0.004, cz), "knobp", (0, 0, 0), 0.002, 1))


vent(0.645, 0.874, 0.062, 0.070, -0.420, 5, 2)
INT += [
    rb("swp", (0.080, 0.006, 0.050), (0.646, -0.437, 0.808), "face", (math.radians(14), 0, 0), 0.004),
    lathe(
        "lk",
        [(0, 0.030), (0.010, 0.030), (0.0135, 0.026), (0.0140, 0.008), (0.019, 0.006), (0.020, 0)],
        16,
        "knobp",
        "Y",
        (0.660, -0.438, 0.808),
    ),
    rb("lkm", (0.003, 0.004, 0.012), (0.660, -0.408, 0.812), "knob", (0, 0, 0), 0.001, 1),
    rb("rk", (0.016, 0.012, 0.026), (0.625, -0.431, 0.808), "knob", (math.radians(14), 0, 0), 0.003),
]
# ---- centre stack: radio over two vents ----
I(rb("cpan", (0.336, 0.02, 0.158), (-0.036, -0.448, 0.850), "face", (math.radians(-5), 0, 0), 0.004))
vent(0.046, 0.808, 0.142, 0.052, -0.428, 5, 4)
vent(-0.118, 0.808, 0.142, 0.052, -0.428, 5, 4)
R = Vector((-0.036, -0.434, 0.882))
r_ = lambda dx, dy, dz: R + Vector((dx, dy, dz))
INT += [
    rb("rad", (0.228, 0.022, 0.066), R, "knob", (0, 0, 0), 0.004),
    rb("radf", (0.118, 0.004, 0.052), r_(0, 0.0115, 0), "face", (0, 0, 0), 0.002),
    rb("rslot", (0.090, 0.003, 0.012), r_(0.006, 0.0135, -0.0155), "void", (0, 0, 0), 0.001, 1),
    rb("rsl2", (0.084, 0.002, 0.0025), r_(0.006, 0.0150, -0.0085), "strip", (0, 0, 0), 0.0005, 1),
    rb("rwin", (0.056, 0.002, 0.0145), r_(0.022, 0.0135, 0.0135), "dial", (0, 0, 0), 0.001, 1),
]
GLOW += [letters("rt", "AM 1040", 0.0095, r_(0.022, 0.0150, 0.0133), "dialglow", (PI2, 0, math.pi))]
for i in range(3):
    for j in range(2):
        I(rb("rb", (0.0125, 0.006, 0.0065), r_(-0.0165 - i * 0.0155, 0.0145, 0.0182 - j * 0.0098), "knobp", (0, 0, 0), 0.0015, 1))
I(rb("rej", (0.012, 0.006, 0.012), r_(-0.050, 0.0145, -0.0155), "knobp", (0, 0, 0), 0.0015, 1))
for s in (1, -1):
    INT += [
        lathe(
            "kn",
            [(0, 0.032), (0.0105, 0.032), (0.0125, 0.029), (0.0130, 0.012), (0.0165, 0.010), (0.0175, 0.004), (0.0175, 0)],
            14,
            "knobp",
            "Y",
            r_(s * 0.087, 0.006, 0.002),
        ),
        rb("knm", (0.002, 0.003, 0.008), r_(s * 0.087, 0.038, 0.008), "void", (0, 0, 0), 0.0005, 1),
    ]
    GLOW.append(
        orient(
            mesh(
                "kd",
                [r_(s * 0.087 + a, 0.0118, 0.026 + b) for a, b in ((-0.006, 0), (0.006, 0), (0.006, 0.0012), (-0.006, 0.0012))],
                [(0, 1, 2, 3)],
                "dialglow",
            ),
            FRONT,
        )
    )
# ---- lower console ----
con = rounded(
    [
        (-0.70, 0.745),
        (-0.412, 0.756),
        (-0.372, 0.742),
        (-0.378, 0.722),
        (-0.402, 0.700),
        (-0.455, 0.470),
        (-0.430, 0.375),
        (-0.36, 0.36),
        (-0.36, 0.24),
        (-0.70, 0.24),
    ],
    0.010,
    2,
)
I(ext("con", con, -0.178, 0.118, "dash2"))


def cf(z):
    return -0.402 - (0.700 - z) * 0.230


CR = math.radians(-13)
cn = lambda x, z, d: (x, cf(z) + d * 0.974, z + d * 0.225)
INT += [
    rb("cp1", (0.268, 0.006, 0.056), cn(-0.03, 0.664, 0.000), "face", (CR, 0, 0), 0.003),
    rb("cp2", (0.268, 0.006, 0.062), cn(-0.03, 0.598, 0.000), "face", (CR, 0, 0), 0.003),
]
I(
    lathe(
        "cig",
        [(0, 0.020), (0.009, 0.020), (0.011, 0.017), (0.011, 0.004), (0.015, 0.003), (0.015, 0)],
        14,
        "knobp",
        "Y",
        cn(0.082, 0.664, 0.004),
    )
)
for k, (m) in enumerate(("knob", "knob", "knob", "knob")):
    x = 0.040 - k * 0.036
    INT += [
        rb("swb", (0.024, 0.004, 0.040), cn(x, 0.664, 0.004), "void", (CR, 0, 0), 0.002, 1),
        rb("sw", (0.019, 0.012, 0.034), cn(x, 0.664, 0.006), m, (CR + math.radians(7 if k % 2 else -7), 0, 0), 0.003),
        rb("swm", (0.009, 0.002, 0.004), cn(x, 0.6745, 0.0125), "mark" if k != 2 else "red_lens", (CR, 0, 0), 0.0005, 1),
    ]
I(rb("blank", (0.024, 0.005, 0.040), cn(-0.108, 0.664, 0.003), "dash2", (CR, 0, 0), 0.002, 1))
I(rb("blk", (0.016, 0.005, 0.034), cn(-0.142, 0.664, 0.003), "red_dark", (CR, 0, 0), 0.002, 1))
for z, xk, ln in ((0.612, 0.055, 0.110), (0.584, 0.012, 0.110)):
    INT += [
        rb("sl", (ln, 0.003, 0.0045), cn(0.030, z, 0.0035), "void", (CR, 0, 0), 0.001, 1),
        rb("slk", (0.010, 0.020, 0.016), cn(xk, z, 0.012), "knobp", (CR, 0, 0), 0.003),
    ]
    for i in range(5):
        I(
            orient(
                mesh(
                    "slm",
                    [
                        cn(0.030 - ln / 2 + ln * i / 4 + a, z + 0.0095 + b, 0.0036)
                        for a, b in ((-0.0006, 0), (0.0006, 0), (0.0006, 0.0035), (-0.0006, 0.0035))
                    ],
                    [(0, 1, 2, 3)],
                    "mark",
                ),
                FRONT,
            )
        )
for k in range(3):
    INT += [
        rb("hb", (0.019, 0.012, 0.017), cn(-0.050 - k * 0.0225, 0.598, 0.005), "knob", (CR, 0, 0), 0.0025),
        rb("hbm", (0.007, 0.002, 0.003), cn(-0.050 - k * 0.0225, 0.598, 0.0117), "mark", (CR, 0, 0), 0.0005, 1),
    ]
I(
    lathe(
        "fan",
        [(0, 0.024), (0.012, 0.024), (0.0145, 0.021), (0.0155, 0.006), (0.019, 0.004), (0.019, 0)],
        16,
        "knobp",
        "Y",
        cn(-0.139, 0.598, 0.003),
    )
)
I(rb("fanm", (0.003, 0.003, 0.012), cn(-0.139, 0.603, 0.027), "void", (CR, 0, 0), 0.0008, 1))
INT += [
    rb("ash", (0.17, 0.014, 0.066), cn(-0.03, 0.510, 0.002), "dash", (CR, 0, 0), 0.006),
    rb("ashp", (0.050, 0.012, 0.010), cn(-0.03, 0.532, 0.010), "strip", (CR, 0, 0), 0.003),
    rb("tray", (0.18, 0.09, 0.012), (-0.03, -0.33, 0.366), "dash2", (0, 0, 0), 0.004),
]
# gear lever, handbrake, pedals
INT += [
    rb("gb", (0.17, 0.21, 0.026), (0, -0.20, 0.366), "dash2", (0, 0, 0), 0.009),
    loft(
        "gait",
        [
            [
                (
                    math.copysign(abs(math.cos(t)) ** p, math.cos(t)) * r,
                    -0.20 + math.copysign(abs(math.sin(t)) ** p, math.sin(t)) * r * 1.15,
                    z,
                )
                for t in [2 * math.pi * (k + 0.5) / 12 for k in range(12)]
            ]
            for r, z, p in (
                (0.062, 0.372, 0.4),
                (0.060, 0.386, 0.5),
                (0.047, 0.398, 0.6),
                (0.050, 0.408, 0.6),
                (0.036, 0.424, 0.7),
                (0.039, 0.434, 0.7),
                (0.024, 0.450, 0.9),
                (0.013, 0.470, 1),
                (0.009, 0.480, 1),
            )
        ],
        "hub",
        65,
    ),
    limb("gst", [(0, -0.20, 0.46), (0, -0.192, 0.565)], [0.0065, 0.0055], "strip", 8),
    lathe(
        "gk",
        [(0, 0.548), (0.013, 0.550), (0.017, 0.562), (0.0225, 0.580), (0.024, 0.594), (0.021, 0.606), (0.012, 0.612), (0, 0.613)],
        14,
        "knob",
        "Z",
        (0, -0.190, 0),
        60,
    ),
    lathe("gkt", [(0, 0.6140), (0.010, 0.6135), (0.012, 0.6125)], 12, "mark", "Z", (0, -0.190, 0), 60),
]
INT += [
    rb("hbb", (0.075, 0.32, 0.035), (0, 0.19, 0.372), "dash2", (0, 0, 0), 0.012),
    limb("hbl", [(0, 0.32, 0.385), (0, 0.22, 0.420), (0, 0.10, 0.452)], [0.013, 0.0125, 0.0115], "strip", 8),
    limb(
        "hbg",
        [(0, 0.20, 0.427), (0, 0.17, 0.436), (0, 0.11, 0.452), (0, 0.065, 0.464), (0, 0.055, 0.466)],
        [0.012, 0.0175, 0.0165, 0.0165, 0.008],
        "hub",
        10,
        True,
    ),
    cyl("hbt", 0.006, 0.016, (0, 0.049, 0.468), "knobp", (math.radians(75), 0, 0), 8),
]
for x, w, h in ((0.265, 0.050, 0.12), (0.365, 0.078, 0.062), (0.470, 0.062, 0.062)):
    INT += [
        rb("ped", (w, 0.014, h), (x, -0.640, 0.345), "mat", (math.radians(-35), 0, 0), 0.004),
        beam("pa", (x, -0.65, 0.36), (x, -0.72, 0.55), 0.014, 0.012, "steel_dark", (1, 0, 0)),
    ]
    for k in range(3):
        I(
            box(
                "pr",
                (w * 0.8, 0.004, 0.004),
                (x, -0.640 + 0.0065 + (k - 1) * h * 0.16, 0.345 + 0.0065 + (k - 1) * h * 0.22),
                "knob",
                (math.radians(-35), 0, 0),
            )
        )
# ---- steering column, stalks, key ----
c = HUB - AX * 0.120
zx = Matrix.Rotation(TILT, 3, "X")
col_ = lambda sq, h: [HUB + zx @ Vector((x, y, h)) for x, y in sq]
sq_ = lambda w, h, dy=0: [(x, y + dy) for x, y in squircle(w, h, 20, 0.5)]
INT += [
    weigh(
        loft(
            "shroud",
            [
                col_(sq_(0.120, 0.115, 0.012), -0.250),
                col_(sq_(0.116, 0.110, 0.010), -0.180),
                col_(sq_(0.104, 0.096, 0.006), -0.095),
                col_(sq_(0.092, 0.086, 0.004), -0.070),
                col_(sq_(0.070, 0.066, 0.003), -0.066),
            ],
            "dash2",
            50,
            cap1=True,
        ),
        60,
    ),
    cyl("colm", 0.026, 0.05, HUB - AX * 0.060, "knob", (TILT, 0, 0), 14),
]
I(
    orient(
        mesh(
            "shs",
            [HUB + zx @ Vector((s * (0.0530 + 0.0035 * k), 0.012, h)) for h, k in ((-0.100, 0), (-0.185, 2)) for s in (1,)]
            + [HUB + zx @ Vector((s * (0.0530 + 0.0035 * k), 0.0135, h)) for h, k in ((-0.100, 0), (-0.185, 2)) for s in (1,)],
            [(0, 1, 3, 2)],
            "void",
        ),
        lambda c: (1, 0, 0),
    )
)
for s in (1, -1):
    st = HUB - AX * 0.092
    INT += [
        limb(
            "stk",
            [
                st + Vector((s * 0.040, 0, 0)),
                st + Vector((s * 0.075, 0.004, 0.004)),
                st + Vector((s * 0.105, 0.012, 0.012)),
                st + Vector((s * 0.122, 0.016, 0.015)),
            ],
            [0.0065, 0.0055, 0.0055, 0.0075],
            "knob",
            8,
        ),
        rb(
            "stke",
            (0.046, 0.014, 0.020),
            st + Vector((s * 0.142, 0.020, 0.018)),
            "knob",
            (math.radians(20), s * math.radians(-8), s * math.radians(12)),
            0.005,
        ),
        rb(
            "stkm",
            (0.018, 0.002, 0.003),
            st + Vector((s * 0.142, 0.0275, 0.021)),
            "mark",
            (math.radians(20), s * math.radians(-8), s * math.radians(12)),
            0.0005,
            1,
        ),
    ]
kc = HUB - AX * 0.130 + Vector((-0.060, 0.0, -0.018))
INT += [
    lathe("ign", [(0, 0.012), (0.010, 0.012), (0.013, 0.009), (0.015, 0)], 14, "strip", "Y", kc),
    rb("keyb", (0.004, 0.020, 0.012), kc + Vector((0, 0.022, 0)), "strip", (0, 0, 0), 0.001, 1),
    rb("keyh", (0.007, 0.022, 0.026), kc + Vector((0, 0.040, -0.002)), "knob", (0, 0, 0), 0.004),
    limb(
        "ring",
        [
            kc + Vector((0, 0.048 + 0.011 * math.sin(t) * 0.4, -0.022 + 0.011 * math.cos(t)))
            for t in [2 * math.pi * k / 10 for k in range(11)]
        ],
        [0.0011] * 11,
        "strip",
        4,
    ),
    rb("fob", (0.005, 0.022, 0.042), kc + Vector((0, 0.050, -0.056)), "fabric_navy", (math.radians(6), 0, 0), 0.004),
]


# ---- seats ----
def gro(x, xs, w=0.0075, d=0.010):
    return sum(-d * math.exp(-(((x - q) / w) ** 2)) for q in xs)


def cushion(nm, x0, W, path, chan, cross, bol, th, m, mside, N_=6):
    """Upholstery: path is the centre profile [(y,z)], seams sink in, bolsters rise, sides roll down."""
    P = [Vector(p) for p in path]
    L = [0]
    for a, b in zip(P, P[1:]):
        L.append(L[-1] + (b - a).length)
    fy = [(l, p.x) for l, p in zip(L, P)]
    fz = [(l, p.y) for l, p in zip(L, P)]
    H = W / 2

    def f(u, t):
        l = t
        y, z = cspline(fy, l), cspline(fz, l)
        e = 2e-3
        d = Vector((cspline(fy, l + e) - cspline(fy, l - e), cspline(fz, l + e) - cspline(fz, l - e))).normalized()
        n = Vector((-d.y, d.x))
        a = abs(u)
        s = 1 if u > 0 else -1
        r = 0.040
        if a <= H - r:
            x = u
            h = bol * sm((a - (H - 0.155)) / 0.085) + gro(a, chan) + gro(l, cross, 0.008, 0.009) * sm((H - 0.10 - a) / 0.03 + 0.5)
        elif a <= H - r + r * PI2:
            q = (a - (H - r)) / r
            x = s * (H - r + r * math.sin(q))
            h = bol - r * (1 - math.cos(q))
        else:
            x = s * H
            h = bol - r - (a - (H - r + r * PI2))
        return (x0 + x, y + n.x * h, z + n.y * h)

    A = sorted(
        {round(v, 4) for c in chan for v in (c - 0.011, c, c + 0.011)}
        | {0, H - 0.155, H - 0.10, H - 0.07, H - 0.040, H - 0.040 + 0.031, H - 0.040 + 0.0628, H - 0.040 + 0.0628 + th}
    )
    A = [-a for a in reversed(A) if a] + A
    B = sorted(
        {round(L[-1] * k / N_, 4) for k in range(N_ + 1)} | {round(v, 4) for c in cross for v in (c - 0.012, c, c + 0.012)}
    )
    lim = H - 0.10
    o = surf(nm, f, A, B, m)
    return o


ring_ = lambda c: (0, 0, 1)


def seat(x):
    o = [
        cushion(
            "cu",
            x,
            0.500,
            [
                (-0.150, 0.320),
                (-0.180, 0.350),
                (-0.188, 0.395),
                (-0.160, 0.440),
                (-0.100, 0.462),
                (0.02, 0.456),
                (0.16, 0.440),
                (0.30, 0.432),
            ],
            [0.058],
            [0.33],
            0.026,
            0.10,
            "seat",
            "seat",
        )
    ]
    a = math.radians(14)
    0
    o += [
        cushion(
            "bk",
            x,
            0.490,
            [
                (0.262, 0.440),
                (0.272, 0.560),
                (0.285, 0.690),
                (0.300, 0.800),
                (0.325, 0.930),
                (0.345, 1.005),
                (0.375, 1.036),
                (0.408, 1.030),
                (0.420, 1.000),
            ],
            [0.058],
            [0.345],
            0.026,
            0.085,
            "seat",
            "seat",
        )
    ]
    o += [
        ext(
            "bkp",
            rounded([(0.345, 0.44), (0.385, 0.44), (0.462, 0.98), (0.415, 1.02), (0.38, 0.98)], 0.012, 2),
            x - 0.232,
            x + 0.232,
            "seatd",
        ),
        rb("sb", (0.42, 0.44, 0.12), (x, 0.05, 0.300), "seatd", (0, 0, 0), 0.012),
        rb("spk", (0.36, 0.012, 0.30), (x, 0.438, 0.72), "seatd", (math.radians(-8), 0, 0), 0.005),
    ]
    o += [
        weigh(
            loft(
                "hr",
                [
                    [
                        (x + px, 0.402 + py * 0.115 + 0.10 * (z - 1.07) * 0.5, z)
                        for px, py in [(a_ * w, b_ * d) for a_, b_ in squircle(1, 0.62, 12, 0.6)]
                    ]
                    for z, w, d in (
                        (1.062, 0.19, 0.55),
                        (1.070, 0.225, 0.85),
                        (1.095, 0.245, 1.0),
                        (1.150, 0.245, 1.0),
                        (1.185, 0.232, 0.92),
                        (1.203, 0.200, 0.70),
                        (1.209, 0.12, 0.35),
                    )
                ],
                "seat",
                60,
                True,
                True,
            ),
            70,
        )
    ]
    for s in (1, -1):
        o.append(cyl("hp", 0.0055, 0.075, (x + s * 0.06, 0.398, 1.040), "strip", (math.radians(-10), 0, 0), 8))
    s = 1 if x > 0 else -1
    o += [
        cyl("rcl", 0.026, 0.018, (x - s * 0.256, 0.300, 0.440), "knob", (0, PI2, 0), 14),
        rb("sbk", (0.026, 0.045, 0.090), (x - s * 0.275, 0.215, 0.430), "knob", (math.radians(-15), 0, 0), 0.006),
        rb("sbr", (0.018, 0.020, 0.012), (x - s * 0.275, 0.204, 0.476), "red_lens", (math.radians(-15), 0, 0), 0.002, 1),
    ]
    return o


INT += seat(EX) + seat(-EX)
INT += [
    cushion(
        "rc",
        0,
        1.24,
        [(0.560, 0.33), (0.545, 0.40), (0.575, 0.468), (0.66, 0.482), (0.80, 0.468), (0.98, 0.455)],
        [0.10, 0.40],
        [],
        0.012,
        0.08,
        "seat",
        "seat",
        5,
    ),
    cushion(
        "rk",
        0,
        1.24,
        [(0.960, 0.46), (0.990, 0.70), (1.020, 0.86), (1.045, 0.970), (1.075, 1.000), (1.105, 0.985)],
        [0.10, 0.40],
        [],
        0.012,
        0.05,
        "seat",
        "seat",
        5,
    ),
    ext("rkp", [(1.03, 0.44), (1.09, 0.44), (1.15, 0.96), (1.10, 0.98)], -0.60, 0.60, "carpet"),
]
# ---- things left in the car ----
SQ = Matrix.Rotation(math.radians(24), 3, "Z") @ Matrix.Rotation(math.radians(-2), 3, "X")
sc = Vector((-0.375, 0.005, 0.4905))
Q = lambda x, y, z=0: sc + SQ @ Vector((x, y, z))


def sheet(nm, q, m, z, curl=0):
    return orient(
        surf(
            nm,
            lambda a, b: q((a - 0.5) * z[0], (b - 0.5) * z[1], z[2] + curl * ((2 * a - 1) ** 2) + 0.004 * math.sin(3 * b)),
            5,
            4,
            m,
        ),
        UP,
    )


INT += [
    sheet("env", lambda x, y, z: Q(x + 0.045, y - 0.040, z), "ticket", (0.225, 0.115, 0.000), 0.002),
    sheet("let", Q, "paper", (0.150, 0.205, 0.006), 0.010),
]
for i in range(11):
    w = 0.115 if i % 4 != 3 else 0.070
    y = -0.075 + i * 0.0135
    I(
        orient(
            surf(
                "ink",
                lambda a, b: (
                    lambda x: Q(
                        x,
                        y + 0.0022 * b + 0.0006 * math.sin(x * 400),
                        0.0072 + 0.010 * (x / 0.075) ** 2 + 0.004 * math.sin(3 * ((y + 0.1025) / 0.205)),
                    )
                )(-0.0575 + (w) * (1 - a) if 0 else 0.0575 - w * a),
                4,
                1,
                "fabric_navy",
            ),
            UP,
        )
    )
TH = lambda pr, m, n=12: lathe("fl", pr, n, m, "X", (-0.62 if 0 else -0.545, 0.232, 0.515), 40, 1.0, (0, 0, math.radians(8)))
INT += [
    TH([(0, 0), (0.036, 0), (0.0405, 0.004), (0.0405, 0.018), (0.039, 0.020)], "strip"),
    TH([(0.0395, 0.020), (0.0395, 0.185)], "flask"),
    TH([(0.0405, 0.185), (0.0405, 0.190), (0.036, 0.205), (0.033, 0.210)], "strip"),
    TH([(0.0345, 0.210), (0.0355, 0.214), (0.0345, 0.262), (0.031, 0.267), (0, 0.268)], "knobp"),
]
for h in (0.055, 0.062, 0.145):
    I(TH([(0.0400, h), (0.0400, h + 0.0035)], "mark"))
# folded map on the dash, ticket in the corner of the screen
MR = Matrix.Rotation(math.radians(-14), 3, "Z")
mc = Vector((-0.445, -0.600, 0.9135))
mp = lambda x, y, z: mc + MR @ Vector((x, y, z))
for j in range(3):
    for i in range(4):
        x0 = -0.115 + i * 0.0575
        up = 0.010 * (i % 2)
        I(
            orient(
                surf(
                    "map",
                    lambda a, b: mp(
                        x0 + 0.0575 * a,
                        -0.075 + 0.15 * b + j * 0.004,
                        0.002 + j * 0.0045 + (0.010 * (a if i % 2 == 0 else 1 - a)) * (0.4 + 0.6 * j / 2),
                    ),
                    1,
                    1,
                    "map1" if j % 2 == 0 else "mark",
                ),
                UP,
            )
        )
for k, (pts, m) in enumerate(
    (
        (((-0.10, -0.05), (-0.05, -0.02), (0.0, -0.035), (0.05, 0.02), (0.11, 0.03)), "fabric_navy"),
        (((-0.08, 0.06), (-0.03, 0.02), (0.02, 0.04), (0.10, -0.05)), "red_dark"),
        (((-0.11, 0.01), (-0.04, 0.045), (0.03, 0.0), (0.08, 0.06)), "map2"),
    )
):
    f = lambda x, y, z=0.0125: mp(x, y + 0.008, z + 0.010 * (1 - abs(((x + 0.115) / 0.0575) % 2 - 1)))
    d = dense(list(pts) + [pts[-1]], 0.028)[:-1]
    I(
        orient(
            mesh(
                "mapl",
                [f(x, y + e) for x, y in d for e in (-0.0012, 0.0012)],
                [
                    (2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2)
                    for i in range(len(d) - 1)
                    if (Vector(d[i]) - Vector(d[i + 1])).length < 0.05
                ],
                m,
            ),
            UP,
        )
    )
tk = lambda a, b, d=0: scr(0.70 + 0.085 * a, 0.055 + 0.165 * b) - nrmS * (0.006 + d)
I(orient(surf("tkt", tk, 2, 2, "ticket"), lambda c: -nrmS))
I(orient(surf("tkb", lambda a, b: tk(0.06 + 0.88 * a, 0.78 + 0.14 * b, 0.0008), 1, 1, "fabric_navy"), lambda c: -nrmS))
for i in range(5):
    I(
        orient(
            surf("tkl", lambda a, b: tk(0.12 + (0.6 if i % 2 else 0.74) * a, 0.12 + 0.12 * i + 0.03 * b, 0.0008), 1, 1, "ink"),
            lambda c: -nrmS,
        )
    )


# ---- doors ----
def bary(nm, prof, y0, y1, s, m, a=40):
    return ext(nm, [(s * (0.752 - d), z) for d, z in prof], y0, y1, m, a, True, "Y")


def card(y0, y1, s, front):
    f = lambda y, z, d=0: (s * (0.752 - d), y, z)
    yc = (y0 + y1) / 2
    L = y1 - y0
    IN = lambda c: (-s, 0, 0)
    o = [
        bary(
            "ctop",
            rounded([(-0.048, 0.936), (0.014, 0.934), (0.038, 0.912), (0.040, 0.855), (0.020, 0.804), (-0.02, 0.802)], 0.010, 2),
            y0,
            y1,
            s,
            "dtop",
            50,
        ),
        box("card", (0.020, L, 0.60), f(yc, 0.515), "seatd"),
    ]
    o += skinpanel(
        "cins",
        rounded([(y0 + 0.018, 0.500), (y1 - 0.018, 0.500), (y1 - 0.018, 0.796), (y0 + 0.018, 0.796)], 0.010, 2),
        [],
        lambda y, z: f(y, z, 0.016 + 0.006 * math.sin(math.pi * (z - 0.5) / 0.296)),
        (),
        [0.56, 0.62, 0.68, 0.74],
        "seat2",
        r=0.004,
        depth=0.01,
        step=0.4,
        seg=1,
        want=IN,
    )
    o += [
        rb("cbr", (0.006, L - 0.04, 0.007), f(yc, 0.492, 0.016), "strip", (0, 0, 0), 0.002, 1),
        rb("clow", (0.016, L - 0.02, 0.25), f(yc, 0.355, 0.014), "dash2", (0, 0, 0), 0.002),
    ]
    if front:
        g0 = (-0.600, 0.722)
        o.append(rb("spk", (0.014, 0.128, 0.100), f(*g0, 0.026), "face", (0, 0, 0), 0.006))
        for k in range(8):
            o.append(box("spl", (0.006, 0.114, 0.0050), f(g0[0], g0[1] - 0.038 + k * 0.011, 0.034), "trim"))
        arm = [
            (-0.500, 0.782, 0.024),
            (-0.492, 0.784, 0.050),
            (-0.468, 0.765, 0.064),
            (-0.430, 0.715, 0.068),
            (-0.392, 0.668, 0.068),
            (-0.350, 0.646, 0.066),
        ]
        o.append(limb("pull", [f(a, b, c) for a, b, c in arm], [0.018, 0.021, 0.022, 0.022, 0.024, 0.026], "dash2", 8, True))
        o += [
            weigh(
                loft(
                    "arm",
                    [
                        [
                            f(y, 0.640 + pz * (1 if pz > 0 else 1.0) * h, 0.012 + (pd + 0.5) * 0.070)
                            for pd, pz in squircle(1, 1, 14, 0.45)
                        ]
                        for y, h in (
                            (-0.395, 0.040),
                            (-0.370, 0.054),
                            (-0.330, 0.060),
                            (-0.05, 0.060),
                            (0.080, 0.054),
                            (0.115, 0.036),
                        )
                    ],
                    "dash2",
                    60,
                    True,
                    True,
                ),
                65,
            )
        ]
        la = (-0.345, 0.752)
        ck = (-0.560, 0.610)
        pk = (y0 + 0.02, 0.16)
    else:
        o += [rb("arm", (0.062, 0.34, 0.052), f(yc, 0.640, 0.042), "dash2", (0, 0, 0), 0.014, 1)]
        la = (yc + 0.02, 0.752)
        ck = (yc - 0.19, 0.590)
    o += [
        rb("lat", (0.012, 0.108, 0.052), f(*la, 0.024), "dash2", (0, 0, 0), 0.008),
        rb("latv", (0.004, 0.084, 0.034), f(*la, 0.030), "void", (0, 0, 0), 0.001, 1),
        rb("latp", (0.012, 0.013, 0.036), f(la[0] + 0.012, la[1], 0.034), "strip", (math.radians(-8), 0, 0), 0.004),
    ]
    a = math.radians(28)
    h = 0.085
    e = (ck[0] - math.sin(a) * h * -1, ck[1] - math.cos(a) * h)
    o += [
        lathe(
            "crk",
            [(s * -0.026, 0), (0.018 * 0, 0)][:0]
            or [(0, -s * 0.030), (0.012, -s * 0.030), (0.019, -s * 0.022), (0.022, -s * 0.006), (0.024, 0)],
            12,
            "knob",
            "X",
            f(*ck, 0.020),
        ),
        weigh(beam("crh", f(*ck, 0.046), f(*e, 0.052), 0.018, 0.010, "strip", (1, 0, 0), 0.003)),
        lathe(
            "crn",
            [(0, -s * 0.034), (0.008, -s * 0.034), (0.0115, -s * 0.028), (0.0105, -s * 0.006), (0.007, 0)],
            10,
            "knob",
            "X",
            f(*e, 0.052),
        ),
    ]
    o.append(
        limb(
            "pin",
            [(s * 0.778, y1 - 0.055, 0.93), (s * 0.777, y1 - 0.055, 0.965), (s * 0.777, y1 - 0.055, 0.972)],
            [0.0035, 0.0035, 0.006],
            "knob",
            5,
            True,
        )
    )
    if not front:
        for q in [q for q in o if q.name.split(".")[0] in ("crn", "latv", "crk", "crh")]:
            o.remove(q)
            bpy.data.objects.remove(q, do_unlink=True)
    if front:
        o += [
            rb("pock", (0.050, 0.62, 0.110), f(-0.350, 0.315, 0.036), "dash2", (0, 0, 0), 0.012),
            rb("pocv", (0.036, 0.560, 0.004), f(-0.350, 0.3705, 0.036), "void", (0, 0, 0), 0.001, 1),
        ]
        if s < 0:
            o.append(rb("pocm", (0.010, 0.16, 0.13), f(-0.42, 0.365, 0.036), "map1", (math.radians(6), 0, 0), 0.002, 1))
        else:
            o.append(rb("pocc", (0.012, 0.20, 0.10), f(-0.30, 0.360, 0.036), "ticket", (math.radians(-4), 0, 0), 0.002, 1))
    return o


DOOR += card(-0.730, 0.250, 1, True)
INT += card(-0.730, 0.250, -1, True)
B_ = lambda *a: weigh(beam(*a))
for s in (1, -1):
    INT += card(0.300, 0.98, s, False)
    INT += [
        rb("sidet", (0.03, 1.16, 0.40), (s * 0.715, 1.66, 0.73), "dash2", (0, 0, 0), 0.006),
        rb("wh", (0.16, 0.74, 0.32), (s * 0.63, 1.11, 0.50), "carpet", (0, 0, 0), 0.04),
    ]
    A = scr(s * 0.985, 0.0)
    B = scr(s * 0.985, 1.0)
    I(B_("Ap", (s * 0.742, A.y + 0.035, 0.905), (s * 0.594, B.y + 0.030, 1.372), 0.050, 0.034, "trim", (0, 1, 0.6), 0.012))
    I(
        orient(
            mesh(
                "Aps",
                [
                    (s * (0.742 - 0.0145), A.y + 0.045, 0.915),
                    (s * (0.594 - 0.0125), B.y + 0.040, 1.365),
                    (s * (0.594 - 0.0125), B.y + 0.0425, 1.365),
                    (s * (0.742 - 0.0145), A.y + 0.0475, 0.915),
                ],
                [(0, 1, 2, 3)],
                "seatd",
            ),
            lambda c: (-s, 0.5, 0),
        )
    )
    I(B_("Bp", (s * 0.752, 0.272, 0.93), (s * 0.594, 0.255, 1.37), 0.085, 0.028, "trim", (s, 0, 0.4), 0.010))
    I(B_("Cp", (s * 0.752, 1.070, 0.93), (s * 0.594, 1.03, 1.37), 0.085, 0.028, "trim", (s, 0, 0.4), 0.010))
    I(B_("Dp", (s * 0.735, 2.17, 0.93), (s * 0.575, 1.99, 1.37), 0.10, 0.05, "trim", (s, 0, 0.4), 0.012))
    I(B_("hrl", (s * 0.592, -0.25, 1.362), (s * 0.592, 2.02, 1.362), 0.050, 0.034, "trim", (0, 0, 1), 0.012))
    # belt with its runner, grab handle, visor
    I(B_("belt", (s * 0.724, 0.292, 0.40), (s * 0.582, 0.270, 1.255), 0.044, 0.003, "belt", (s, 0, 0.3), 0.001))
    I(rb("bku", (0.024, 0.060, 0.034), (s * 0.580, 0.262, 1.262), "knob", (0, 0, 0), 0.007))
    I(rb("bkt", (0.006, 0.045, 0.055), (s * 0.640, 0.262, 0.93), "strip", (0, s * math.radians(-18), 0), 0.002, 1))
    (
        I(
            limb(
                "grab",
                [
                    (s * 0.575, -0.10 + k, 1.352 - 0.0 * k) if j in (0, 3) else (s * 0.548, -0.10 + k, 1.338)
                    for j, k in enumerate((0, 0.03, 0.17, 0.20))
                ],
                [0.010, 0.009, 0.009, 0.010],
                "trim",
                8,
                True,
            )
        )
        if s < 0
        else None
    )
    VR = Matrix.Rotation(math.radians(11), 3, "X")
    vc = Vector((s * 0.335, -0.196, 1.360))
    vq = lambda w, h, d: [
        vc + VR @ Vector((x, y, d))
        for x, y in rounded([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2 - 0.012, h / 2), (-w / 2 + 0.012, h / 2)], 0.030, 2)
    ]
    I(
        weigh(
            loft(
                "visor",
                [vq(0.385, 0.135, -0.012), vq(0.405, 0.152, -0.009), vq(0.410, 0.158, 0), vq(0.405, 0.152, 0.009)],
                "visor",
                50,
                True,
                True,
            ),
            40,
        )
    )
    I(
        limb(
            "vpin",
            [
                vc + VR @ Vector((s * 0.21, -0.066, 0.0)),
                vc + VR @ Vector((s * 0.235, -0.066, 0.004)),
                vc + VR @ Vector((s * 0.245, -0.060, 0.018)),
            ],
            [0.005, 0.005, 0.007],
            "knob",
            6,
        )
    )
    I(rb("vclip", (0.018, 0.020, 0.014), vc + VR @ Vector((-s * 0.200, -0.066, 0.006)), "knob", (0, 0, 0), 0.004))
    (
        I(
            rb(
                "vband",
                (0.060, 0.150, 0.003),
                vc + VR @ Vector((s * 0.07, 0, -0.0125)),
                "trim",
                (math.radians(11), 0, 0),
                0.001,
                1,
            )
        )
        if s > 0
        else I(
            rb("vmir", (0.13, 0.065, 0.002), vc + VR @ Vector((0, 0, -0.0128)), "mirrorf", (math.radians(11), 0, 0), 0.0005, 1)
        )
    )
I(
    rb(
        "vcard",
        (0.075, 0.052, 0.002),
        Vector((0.335, -0.196, 1.360)) + Matrix.Rotation(math.radians(11), 3, "X") @ Vector((0.055, 0.018, -0.0155)),
        "ticket",
        (math.radians(11), 0, math.radians(6)),
        0.0005,
        1,
    )
)


def lining(a, t):
    p = roof(a, t)
    return (
        p[0] * 0.965,
        p[1] + 0.02 * (1 - t),
        p[2] - 0.034 + 0.004 * (math.exp(-(((t - 0.24) / 0.006) ** 2)) + math.exp(-(((t - 0.55) / 0.006) ** 2))),
    )


I(
    orient(
        surf("head", lining, 8, [0, 0.05, 0.12, 0.225, 0.24, 0.255, 0.4, 0.535, 0.55, 0.565, 0.8, 1], "head"),
        lambda c: (0, 0, -1),
    )
)
I(
    orient(
        surf(
            "hdr",
            lambda a, t: scr((a * 2 - 1) * 0.965, 1.0 - 0.060 * t)
            + Vector(
                (0, 0.030 + 0.018 * (1 - t) - 0.010 * math.sin(math.pi * t), -0.022 + 0.004 * t - 0.004 * math.sin(math.pi * t))
            ),
            12,
            4,
            "trim",
        ),
        lambda c: (0, 0.6, -1),
    )
)
INT += [
    rb("dome", (0.110, 0.070, 0.014), (0, 0.10, 1.419), "strip", (0, 0, 0), 0.004),
    rb("domel", (0.080, 0.050, 0.012), (0, 0.10, 1.412), "clear_lens", (0, 0, 0), 0.005),
]
# ---- inner mirror ----
MC = Vector((0, -0.352, 1.302))
d = Vector((EX, 0.20, 1.16)) - MC
yaw = math.atan2(-(d.x / 2), d.y)
MM = Matrix.Rotation(yaw, 3, "Z") @ Matrix.Rotation(math.radians(4), 3, "X")
n = 24
sq = lambda w, h: squircle(w, h, n, 0.36)
W_ = lambda q, y: [MC + MM @ Vector((x, y, z)) for x, z in q]
I(
    weigh(
        loft(
            "mir",
            [
                W_(sq(0.224, 0.050), 0.013),
                W_(sq(0.232, 0.058), 0.0145),
                W_(sq(0.242, 0.068), 0.012),
                W_(sq(0.245, 0.071), 0.004),
                W_(sq(0.236, 0.063), -0.010),
                W_(sq(0.200, 0.044), -0.018),
            ],
            "knob",
            60,
            cap1=True,
        ),
        70,
    )
)
vs = [MC + MM @ Vector((x * r, 0.0126, z * r)) for r in (1, 0.62, 0.3) for x, z in sq(0.226, 0.052)] + [
    MC + MM @ Vector((0, 0.0126, 0))
]
g = mesh(
    "mig",
    vs,
    [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for j in (0, 1) for k in range(n)]
    + [(2 * n + k, 2 * n + (k + 1) % n, 3 * n) for k in range(n)],
    "mirrorf",
)
I(
    orient(
        setN(
            g,
            lambda p, vi: (lambda q: (MM @ Vector((q.x * 0.9, 1, q.z * 3.2)) + Vector((0, 0, -0.115))).normalized())(
                MM.transposed() @ (g.data.vertices[vi].co - MC)
            ),
        ),
        FRONT,
    )
)
INT += [
    limb(
        "ms",
        [MC + MM @ Vector((0, -0.012, 0.010)), MC + Vector((0, -0.026, 0.045)), (0, -0.350, 1.372)],
        [0.009, 0.007, 0.010],
        "knob",
        8,
    ),
    rb("msb", (0.055, 0.045, 0.014), (0, -0.338, 1.379), "knob", (math.radians(-20), 0, 0), 0.005),
    rb("mlev", (0.014, 0.012, 0.014), MC + MM @ Vector((0, 0.004, -0.039)), "knob", (0, 0, 0), 0.003),
]
# ================= MOVING PARTS =================
W = [
    lathe(
        "rim",
        [(0.178 + 0.0135 * math.cos(a), 0.0135 * math.sin(a)) for a in [2 * math.pi * k / 10 for k in range(11)]],
        42,
        "wheelr",
        "Z",
        a=80,
    )
]
hp = lambda w, h, z, dy=0, tp=0.0: [(x * (1 + tp * (y / h)), y + 0.008 + dy, z) for x, y in squircle(w, h, 26, 0.34)]
W += [
    weigh(
        loft(
            "pad",
            [
                hp(0.150, 0.090, -0.055),
                hp(0.178, 0.118, -0.040),
                hp(0.186, 0.126, -0.022),
                hp(0.182, 0.122, -0.008),
                hp(0.170, 0.110, -0.001),
                hp(0.150, 0.092, 0.0015),
            ],
            "hub",
            50,
            True,
            True,
        ),
        60,
    ),
    lathe("boss", [(0.045, -0.075), (0.050, -0.050)], 16, "knob", "Z"),
]
W += [
    orient(
        loft(
            "padg",
            [
                [(x, y, 0.0022) for x, y, z in hp(0.142, 0.030, 0, -0.024)],
                [(x, y, 0.0022) for x, y, z in hp(0.138, 0.026, 0, -0.024)],
            ],
            "void",
        ),
        UP,
    ),
    rb("badge", (0.040, 0.018, 0.003), (0, 0.030, 0.0025), "strip", (0, 0, 0), 0.0015),
    rb("badgei", (0.034, 0.012, 0.003), (0, 0.030, 0.0033), "knob", (0, 0, 0), 0.001, 1),
]


def spoke(nm, p, q, w0, w1, t0=0.017, t1=0.013):
    p, q = Vector(p), Vector(q)
    d = (q - p).normalized()
    x = Vector((0, 0, 1)).cross(d).normalized()
    y = d.cross(x)
    R_ = []
    for k in range(5):
        t = k / 4
        c = p.lerp(q, t) + y * (-0.004 * math.sin(math.pi * t))
        w = w0 + (w1 - w0) * sm(t)
        h = t0 + (t1 - t0) * t
        R_.append([c + x * a * w + y * b * h for a, b in squircle(1, 1, 12, 0.5)])
    return weigh(loft(nm, R_, "hub", 60), 60)


for s in (1, -1):
    W += [
        spoke("sp", (s * 0.070, -0.012, -0.022), (s * 0.176, -0.016, -0.001), 0.066, 0.046),
        spoke("sp2", (s * 0.066, 0.045, -0.024), (s * 0.094, 0.152, -0.001), 0.052, 0.040),
    ]
SW = kjoin(W, "steering_wheel")
SW.location = HUB
SW.rotation_euler = (TILT, 0, 0)
nd = join(
    [
        mesh(
            "nd", [(-0.0024, 0.010, 0), (0.0024, 0.010, 0), (0.0008, -0.043, 0), (-0.0008, -0.043, 0)], [(3, 2, 1, 0)], "lampglow"
        )
    ],
    "needle0",
)
nd.data.transform(Matrix.Rotation(math.radians(135), 4, "Z"))
cap = cyl("ncap", 0.0075, 0.004, (0, 0, 0.001), "knob", n=14)
NS = join([nd, cap], "needle_speed")
NS.location = face(*SP, 0, 0, 0.0075)
NS.rotation_euler = (FR, 0, 0)
# ================= WEAR =================
SALT = (0.072, 0.075, 0.074)
MUD = (0.034, 0.031, 0.027)


def dirt(o, k, p, c):
    if o.startswith(("glass", "lamps", "dials", "steer", "needle")) or k in (
        "k_glow",
        "k_mirror",
        "k_glass",
        "k_leather",
        "k_cloth",
    ):
        return None
    y = p.y
    a = abs(p.x)
    big = nz(p.x * 1.0, y * 1.4, p.z * 2.2, 2.6, 3)
    fine = nz(p.x, y * 1.2, p.z * 0.7, 11, 5)
    if o.startswith("wheel_"):
        if c[2] > 0.55:
            return None
        r = math.hypot(p.y - (FA if y < 0 else RA), p.z - WZ)
        d = 0.42 + 0.5 * big + 0.35 * fine
        d *= 1.0 if r > 0.18 else 0.75
        return lerp3(c, tuple(q * 0.62 for q in SALT), max(0, min(0.62, d)))
    if k == "k_metal" and y < -2.16 and y > -2.27 and 0.562 < p.z < 0.742 and 0.354 < a < 0.638 and c[2] > 0.05:
        u, w = (a - 0.496) / 0.144, (p.z - 0.652) / 0.092
        q = (
            0.34
            + 0.66 * min(1, (u * u * 0.8 + w * w * 0.5)) ** 0.8
            - 0.20 * math.exp(-(((abs(u) - 0.42) / 0.16) ** 2) - ((w + 0.15) / 0.5) ** 2)
        )
        return (0.46 * q, 0.48 * q, 0.49 * q)
    if min(c) > 0.45:
        return None  # snow stays clean
    outside = a > 0.735 or y < -2.0 or y > 2.10 or p.z > 1.40
    if not outside or p.z > 1.0:
        return None
    d = 0.90 * sm((0.56 - p.z + 0.22 * big + 0.08 * fine) / 0.40)
    for ax in (FA, RA):
        t = y - (ax + 0.36)
        if 0 < t < 0.75 and p.z < 0.80:
            d = max(d, 0.95 * sm(1 - t / 0.62 + 0.35 * big) * sm((0.74 - p.z) / 0.30 + 0.25 * fine))
    if y > 2.10:
        d = max(d, 0.60 * sm((0.86 - p.z + 0.25 * big) / 0.45))
    if y < -2.0:
        d = max(d * 0.8, 0.30 * sm((0.78 - p.z + 0.2 * big) / 0.3))
    d *= 0.80 if k == "k_paint" else 0.60 if k == "k_matte" else 0.42 if k == "k_gloss" else 0.35
    return lerp3(c, lerp3(SALT, MUD, 0.35 + 0.6 * sm((0.36 - p.z) / 0.18)), min(0.88, d))


# inner skins: the game culls back faces, so the outer panels round the windows would be see-through from the seats
def liner(nm, win, out, s, o=-0.017):
    a = rounded(inset(dense(win, 9), 0.0175), 0.035, 3)
    n = len(a)
    q = [min(out, key=lambda c: (c[0] - p[0]) ** 2 + (c[1] - p[1]) ** 2) for p in a]
    f = side(s, o)
    vs = [f(*p) for p in a] + [f(*p) for p in out]
    fs = []
    for i in range(n):
        j = (i + 1) % n
        u, v = n + out.index(q[i]), n + out.index(q[j])
        fs.append((i, j, u) if u == v else (i, j, v, u))
    return orient(mesh(nm, vs, fs, "trim"), lambda c: (-s, 0, 0))


for s in (1, -1):
    (DOOR if s > 0 else INT).append(liner("lin", fwin, [(-0.742, 0.915), (-0.222, 1.378), (0.262, 1.378), (0.267, 0.915)], s))
    INT += [
        liner("lin", rwin, [(0.273, 0.915), (0.254, 1.378), (1.030, 1.378), (1.068, 0.915)], s),
        liner("lin", qwin, [(1.071, 0.915), (1.028, 1.378), (2.02, 1.378), (2.20, 0.915)], s),
    ]

    def pil(a, t):
        g = scr(s * 0.934, t)
        h = scr(s, t)
        e = Vector(side(s, -0.018)(-0.745 + 0.523 * t, 0.925 + 0.454 * t))
        p = g.lerp(h, a * 2) if a <= 0.5 else h.lerp(e, a * 2 - 1)
        return p + Vector((-s * 0.003, 0.006, -0.003))

    INT.append(orient(surf("lin", pil, 2, 3, "trim"), lambda c: (-s, 1, -0.3)))
    INT.append(
        orient(
            mesh(
                "lin",
                [(s * 0.747, y, z) for y, z in ((0.235, 0.18), (0.320, 0.18), (0.320, 0.945), (0.235, 0.945))],
                [(0, 1, 2, 3)],
                "trim",
            ),
            lambda c: (-s, 0, 0),
        )
    )
DIRT[0] = dirt
# ================= JOIN =================
report(BODY, 200)
report(INT + DOOR, 200)
kjoin(BODY + INT, "car")
H = Vector((X(-0.745, 0.6) - 0.01, -0.748, 0.60))
D = kjoin(DOOR, "door_driver", H)
g = kjoin(DGL, "glass_door", H)
keep_parent(g, D)
kjoin(WGL, "glass_windows")
kjoin(WS, "glass_windscreen")
kjoin(LGL, "glass_lamps")
kjoin(LAMP, "lamps_on")
kjoin(GLOW, "dials_on")
_lap_ = time.time()
print("TIME joined")
for o in bpy.context.scene.objects:
    if o.type == "MESH":
        print("MODEL node", o.name, tris(o))
EYE = Vector((EX, 0.200, 1.160))
marker("at_eye", EYE)
marker("at_light_l", (0.49, -2.33, 0.65))
marker("at_light_r", (-0.49, -2.33, 0.65))
marker("at_exit", (1.55, -0.20, 0))
col("body", (1.72, 4.78, 0.95), (0, 0, 0.475))
col("cabin", (1.40, 2.75, 0.55), (0, 0.75, 1.20))
finish(
    "car",
    48000,
    views=("front", "back"),
    dist=6.2,
    look=(0, 0, 0.65),
    samples=24 if FAST else 64,
    shots=[
        ("side", (7, 0, 1.0), (0, 0, 0.72), None, 1, 50),
        ("eye_fwd", EYE, EYE + Vector((0, -1, -0.12)), None, 1, 20),
        ("eye_down", EYE, EYE + Vector((-0.05, -0.75, -0.42)), None, 1, 24),
        ("eye_left", EYE, EYE + Vector((1, -0.45, -0.2)), None, 1, 20),
        ("eye_right", EYE, EYE + Vector((-1, -0.55, -0.25)), None, 1, 20),
        ("seats", (0, -0.45, 1.25), (0, 1.2, 0.62), None, 1, 18),
        ("dials", EYE, EYE + Vector((-0.08, -0.72, -0.29)), None, 1, 50),
        ("walk", (2.3, -1.9, 1.65), (0.3, -0.4, 0.8), None, 1, 30),
        ("lamp", (0.9, -3.3, 0.95), (0.45, -2.2, 0.62), None, 1, 60),
        ("wheel", (1.9, -2.0, 0.6), (0.8, -1.53, 0.35), None, 1, 50),
        ("tail", (1.5, 3.5, 1.1), (0.55, 2.2, 0.75), None, 1, 50),
        ("dash", (-0.1, 0.35, 1.18), (-0.05, -0.6, 0.78), None, 1, 24),
    ],
)
